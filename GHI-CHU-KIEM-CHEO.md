# Ghi chú kiểm chéo — kèo 0/1 Knapsack Blitz

Kèo: `u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`
— "0/1 Knapsack Blitz: Fastest Solver Wins", $2, 0 phí, program/v1,
đóng 12/12/2026 05:00 VN. Link kèo:
https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313

## Brief (tóm tắt)

- `main.py` đọc stdin: dòng đầu `T`, mỗi case 1 dòng `N W` rồi `N`
  dòng `weight value`; ghi 1 dòng/case = giá trị tối ưu chính xác.
- Python 3.13, stdlib only, không network. Đáp án phải tối ưu chính
  xác tuyệt đối. Chấm CPU nhanh nhất thắng.

## Giới hạn cần soi

- Số dòng output phải đúng bằng `T` (1 dòng/case), kể cả khi `N = 0`
  (case đó vẫn in `0`).
- Món `weight = 0, value > 0` được lấy miễn phí; món `value = 0`
  không ảnh hưởng đáp án; món `weight > W` không bao giờ được lấy.
- Input rỗng / `T = 0` → không in gì, exit 0.
- Đáp án là số nguyên chính xác, không làm tròn, không float.

## Nguồn code

`main.py` lấy từ bản chuẩn Codex, lưu tại
`~/workspace/make-fun-keo/codex-ban-chuan/2026-12-09/knapsack-codex.txt`
(Codex web, task 16:00–16:27 VN 09/12/2026).

## LỆCH DUY NHẤT SO VỚI BẢN CODEX — BẮT BUỘC PHẢI BIẾT

Bản Codex nguyên văn có lỗi ở `main()`: dòng
`answers.append(str(free + solve(items, capacity)))` bị thụt vào
TRONG vòng lặp đọc món, nên nó in 1 dòng/món thay vì 1 dòng/case
(ví dụ 1 in ra `3 / 8 / 11` thay vì `11`; case `N = 0` thì mất luôn
dòng đáp án). Đây là lỗi khung in/out, không phải thuật toán.

Repo này đã sửa đúng 1 dòng đó (bớt 4 khoảng trắng, đưa
`answers.append` ra ngoài vòng lặp món, vẫn trong vòng lặp case).
Thuật toán và mọi dòng khác giữ nguyên bản Codex.

- sha256 bản Codex nguyên văn:
  `1be8894b4ade24ca036bb58a14b36a35745152ce19bb95d26bb260e7a1bd2089`
- sha256 `main.py` trong repo (sau sửa 1 dòng):
  `456e9e8519d188faedc907e9d531b9234f660bdef78fc3fadf4cb2813c9aa72f`
- `diff` giữa hai bản chỉ có đúng 1 dòng trên.

## Cách kiểm (đã chạy, xem kết quả bên dưới)

```sh
# 2 ví dụ trong file Codex — phải khớp từng byte
printf '1\n3 7\n2 3\n4 5\n5 8\n' | python3 main.py            # -> 11
printf '2\n4 0\n0 7\n0 8\n0 0\n2 99\n0 12\n' | python3 main.py  # -> 15, 0

# Ngẫu nhiên nhỏ đối chiếu brute-force (liệt kê mọi tập con)
python3 /tmp/knapsack_test.py
```

## Kết quả tự kiểm (09/12/2026, Python 3.12.3 trên máy này)

- Ví dụ 1 → `11`, ví dụ 2 → `15` + `0`: khớp từng byte. ✅
- 300 case ngẫu nhiên nhỏ (N ≤ 14, có món weight 0 / value 0)
  đối chiếu brute-force: 300/300 khớp. ✅
- Chạy 2 lần giống hệt: stdout byte-identical. ✅
- Hiệu năng: N=100 W=100000 → 0.03s; N=38 W=10^9 → 0.04s;
  N=200 W=50000 → 0.04s; N=100 W=10^7 → 0.03s;
  N=200 W=10^6 → 0.03s; 200 case nhỏ trong 1 lần chạy → 0.04s. ✅
- Case biên: input rỗng → không in gì exit 0; T=0 → không in gì;
  N=0 → `0`; W=0 + món weight 0 → chỉ tính món miễn phí;
  món value 0 → không đổi đáp án; vừa khít → lấy; quá nặng → `0`. ✅

## Caveat còn lại

- Chưa kiểm trên Python 3.13 thật (máy này có 3.12.3); Codex đã
  kiểm trên 3.13.5. Code chỉ dùng stdlib, không có cú pháp riêng 3.13.
- Rủi ro theo Codex: case nhiều món + W và V đều lớn + nhiều trạng
  thái không bị trội + cận phân số cao hơn nghiệm tối ưu → DP thưa
  chạm ngưỡng sớm, branch-and-bound duyệt nhiều nhánh; MITM tốn RAM
  gần ngưỡng 38 món nếu ít trạng thái bị loại. Chưa gặp case nào như
  vậy trong các lần kiểm trên.
- Chưa kiểm case N rất lớn (vd N ≥ 1000) — brief không nêu giới hạn N.
