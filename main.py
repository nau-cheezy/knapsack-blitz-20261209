import sys
from bisect import bisect_right
from collections import Counter
from functools import cmp_to_key
from math import gcd


def dense_dp(items, size, capacity, by_value):
    if by_value:
        dp = [0] + [capacity + 1] * size
        end = 0
        for weight, value in items:
            end += value
            for score in range(end, value - 1, -1):
                candidate = dp[score - value] + weight
                if candidate < dp[score]:
                    dp[score] = candidate
            while dp[end] > capacity:
                end -= 1
        return end

    dp = [0] * (size + 1)
    for weight, value in items:
        for room in range(size, weight - 1, -1):
            candidate = dp[room - weight] + value
            if candidate > dp[room]:
                dp[room] = candidate
    return dp[size]


def packed_dp(items, size, capacity, by_value, bits):
    # One lane per state; its top bit prevents borrows between lanes.
    guard_shift = bits - 1
    full = (1 << (bits * (size + 1))) - 1
    ones = full // ((1 << bits) - 1)
    guards = ones << guard_shift
    dp = capacity + 1 if by_value else 0
    for weight, value in items:
        if by_value:
            # A lane stores capacity + 1 - minimum weight, or zero.
            reduced = (dp | guards) - weight * ones
            valid = reduced & guards
            mask = (valid << 1) - (valid >> guard_shift)
            candidate = ((reduced ^ valid) & mask) << (value * bits)
        else:
            # A lane stores the maximum value at its capacity.
            candidate = (dp + value * ones) << (weight * bits)
            candidate &= full
            wins = ((candidate | guards) - dp) & guards
            mask = (wins << 1) - (wins >> guard_shift)
        dp ^= (dp ^ candidate) & mask
    return (dp.bit_length() - 1) // bits if by_value else dp >> (size * bits)


def frontier_step(states, weight, value, capacity):
    end = bisect_right(states, (capacity - weight + 1,))
    candidates = states + [
        (load + weight, score + value) for load, score in states[:end]
    ]
    candidates.sort()
    result = []
    best = -1
    for load, score in candidates:
        if score > best:
            if result and result[-1][0] == load:
                result[-1] = (load, score)
            else:
                result.append((load, score))
            best = score
    return result


def meet_in_middle(items, capacity):
    middle = len(items) // 2
    left = right = [(0, 0)]
    for weight, value in items[:middle]:
        left = frontier_step(left, weight, value, capacity)
    for weight, value in items[middle:]:
        right = frontier_step(right, weight, value, capacity)
    best = 0
    index = len(right) - 1
    for weight, value in left:
        while weight + right[index][0] > capacity:
            index -= 1
        best = max(best, value + right[index][1])
    return best


def sparse_dp(items, capacity, total_weight, total_value):
    states = [(0, 0)]
    work = 0
    for weight, value in items:
        work += len(states)
        if len(states) > 65_536 or work > 1_000_000:
            return False, states[-1][1]
        states = frontier_step(states, weight, value, capacity)
        total_weight -= weight
        total_value -= value
        if states[-1][0] + total_weight <= capacity:
            return True, states[-1][1] + total_value
    return True, states[-1][1]


def density_order(a, b):
    difference = b[1] * a[0] - a[1] * b[0]
    if difference:
        return -1 if difference < 0 else 1
    return (a[0] > b[0]) - (a[0] < b[0])


def branch_and_bound(items, capacity):
    items.sort(key=cmp_to_key(density_order))
    n = len(items)
    weights = [0]
    values = [0]
    best = 0
    room = capacity
    for weight, value in items:
        weights.append(weights[-1] + weight)
        values.append(values[-1] + value)
        if weight <= room:
            best += value
            room -= weight
    best = max(best, max(value for _, value in items))

    stack = [(0, capacity, 0)]
    seen = {}
    visits = 0
    while stack:
        index, room, score = stack.pop()
        visits += 1
        if visits == 4096:
            exact, lower = sparse_dp(items, capacity, weights[-1], values[-1])
            if exact:
                return lower
            best = max(best, lower)
        while index < n and items[index][0] > room:
            index += 1
        stop = bisect_right(weights, weights[index] + room, index, n + 1) - 1
        feasible = score + values[stop] - values[index]
        if feasible > best:
            best = feasible
        if stop == n:
            continue
        weight, value = items[stop]
        leftover = room - (weights[stop] - weights[index])
        if feasible + leftover * value // weight <= best:
            continue

        key = (index, room)
        previous = seen.get(key, -1)
        if previous >= score:
            continue
        if previous >= 0 or len(seen) < 100_000:
            seen[key] = score

        weight, value = items[index]
        stack.append((index + 1, room, score))
        stack.append((index + 1, room - weight, score + value))
    return best


def common_divisor(numbers):
    divisor = 0
    for number in numbers:
        divisor = gcd(divisor, number)
        if divisor == 1:
            break
    return divisor


def solve(items, capacity):
    if not items:
        return 0
    total_weight = sum(weight for weight, _ in items)
    total_value = sum(value for _, value in items)
    if total_weight <= capacity:
        return total_value
    first_weight = items[0][0]
    if all(weight == first_weight for weight, _ in items):
        return sum(sorted((value for _, value in items), reverse=True)
                   [:capacity // first_weight])
    if len(items) >= 24:
        # Binary bundles preserve every feasible multiplicity of identical items.
        counts = Counter(items)
        if len(counts) < len(items):
            items = []
            for (weight, value), count in counts.items():
                count = min(count, capacity // weight)
                chunk = 1
                while count:
                    take = min(chunk, count)
                    items.append((weight * take, value * take))
                    count -= take
                    chunk <<= 1
            total_weight = sum(weight for weight, _ in items)
            total_value = sum(value for _, value in items)
            if total_weight <= capacity:
                return total_value

    weight_gcd = common_divisor(weight for weight, _ in items)
    value_gcd = common_divisor(value for _, value in items)
    if weight_gcd > 1 or value_gcd > 1:
        items = [(w // weight_gcd, v // value_gcd) for w, v in items]
        capacity //= weight_gcd
        total_value //= value_gcd

    n = len(items)
    mitm_cost = 1 << ((n + 1) // 2) if n <= 38 else sys.maxsize

    # Proportional values reduce to exact subset sum over reachable weights.
    words = capacity // 30 + 1
    if (capacity <= 16_000_000 and n * words <= 40_000_000
            and n * words <= 8 * mitm_cost
            and all(weight == value for weight, value in items)):
        reachable = 1
        mask = (1 << (capacity + 1)) - 1
        for weight, _ in items:
            reachable |= (reachable << weight) & mask
        if reachable >> capacity:
            return capacity * value_gcd
        return (reachable.bit_length() - 1) * value_gcd

    # Estimate dense DP work in scalar updates or Python integer digits.
    choice = None
    best_cost = 8 * mitm_cost
    for by_value, size, limit in (
        (False, capacity, total_value),
        (True, total_value, capacity + 1),
    ):
        bits = limit.bit_length() + 1
        width = bits * (size + 1)
        digits = (width + 29) // 30
        packed = bits <= 60 and width <= 8_000_000 and n * digits <= 8_000_000
        if packed:
            cost = n * (16 + digits * (2 if by_value else 1))
        elif size <= 250_000 and n * size <= 5_000_000:
            cost = n * (1 + size)
        else:
            continue
        if cost < best_cost:
            best_cost = cost
            choice = by_value, size, bits, packed

    if choice is not None:
        by_value, size, bits, packed = choice
        if packed:
            return packed_dp(items, size, capacity, by_value, bits) * value_gcd
        return dense_dp(items, size, capacity, by_value) * value_gcd
    if n <= 38:
        return meet_in_middle(items, capacity) * value_gcd
    return branch_and_bound(items, capacity) * value_gcd


def main():
    sys.set_int_max_str_digits(0)
    data = iter(map(int, sys.stdin.buffer.read().split()))
    cases = next(data, 0)
    answers = []
    for _ in range(cases):
        n, capacity = next(data), next(data)
        free = 0
        items = []
        for _ in range(n):
            weight, value = next(data), next(data)
            if value > 0:
                if weight == 0:
                    free += value
                elif weight <= capacity:
                    items.append((weight, value))
        answers.append(str(free + solve(items, capacity)))
    if answers:
        sys.stdout.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
