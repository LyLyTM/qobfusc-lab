# qobfusc-lab

Làm rối (obfuscation) cổ điển cho kênh lượng tử: một lab census exact tự
hình thức hoá từ abstract của
[arXiv:2612.41419](https://arxiv.org/abs/2612.41419) — *Classical
Obfuscation of Quantum Channels* (Atul Mantri, nộp 24/12/2026).

Abstract nói: tồn tại một classical obfuscator dùng lại được, không tương
tác, cho mọi mạch lượng tử kích thước đa thức trong mô hình classical
oracle, giả định hàm một chiều hậu lượng tử. Chương trình đã làm rối gồm
một chuỗi công khai và các hàm cổ điển ẩn được truy vấn ở trạng thái chồng
chập; đánh giá áp dụng kênh của mạch với lỗi nhỏ theo hàm mũ, kể cả trên
đầu vào vướng víu, và không cần bộ nhớ lượng tử giữa các lần dùng. Bộ đánh
giá chuẩn bị một trạng thái không phụ thuộc mạch bằng cách truy vấn các hàm
cổ điển, rồi dịch chuyển (teleport) mọi cổng — kể cả cổng non-Clifford —
qua các cặp Bell, phép đo cũng thực hiện bằng truy vấn tiếp. Bảo mật là
simulation-based so với một ideal functionality trả lời truy vấn forward,
inverse và complex-conjugate tới một Stinespring dilation ngẫu nhiên của
kênh; các truy vấn đó là cố hữu của chương trình cổ điển (chạy lại được,
đảo ngược được, liên hợp được). Trong mô hình oracle, một trạng thái lượng
tử dùng lại được kích thước siêu-log là cần và đủ để bỏ truy vấn liên hợp;
trong mô hình plain, ngay cả có truy vấn liên hợp cũng không có obfuscator
cổ điển đúng nào đạt simulation-based security cho một họ cổng pha một
qubit tường minh, và iO plain-model đúng cho họ đó kéo theo hàm một chiều
hậu lượng tử.

Lab này chỉ đọc abstract, **không tái lập** construction hay bất kỳ chứng
minh nào của bài gốc. Nó hình thức hoá phần tổ hợp mà abstract chỉ tới,
exact bằng `Fraction` và census liệt kê toàn bộ ở mọi chỗ có thể. Thư viện
chuẩn thuần, không phụ thuộc ngoài.

## Phát hiện chính

1. **Ideal functionality rò gần như mọi thứ trừ một bit dấu — và đó là cố
   hữu.** Với họ cổng pha `P(k) = diag(1, e^{2πik/N})`, truy vấn inverse và
   conjugate đều gửi `k → −k`, nên thứ bị rò là quỹ đạo `{k, −k}`. Census:
   `N=8` có 5 quỹ đạo (2 điểm cố định, 3 cặp), xác suất đoán đúng cổng khi
   thấy quỹ đạo là `5/8`, entropy còn lại `3/4` bit; `N=256` đoán đúng
   `129/256`, còn lại `127/128` bit. Khi `N` lớn, xác suất đoán → `1/2` và
   entropy còn lại → đúng 1 bit: bảo mật simulation-based ở đây nghĩa là
   "không rò hơn bit dấu", không phải "không rò gì".
2. **Bốn loại truy vấn là nhóm Klein bốn, và sụp đổ trên họ đặc biệt.**
   Forward/inverse/conjugate/transpose hợp thành theo XOR trên
   `(conj, transpose)` — mỗi phép khác identity tự nghịch đảo, tích hai
   phép khác nhau là phép thứ ba. Nhưng số unitary phân biệt thực tế:
   cổng S cho 2 (inverse = conjugate, transpose = forward), Hadamard cho
   1 (cả bốn trùng), phép quay thực cho 2, ma trận phức tổng quát cho 4.
   Họ cổng pha nằm ở trường hợp sụp đổ 2 — đó là lý do nó là họ phản ví dụ
   tự nhiên trong mô hình plain.
3. **Teleport cổng non-Clifford rời khỏi nhóm Pauli.** Dịch chuyển cổng
   chéo `D(θ)` qua cặp Bell để lại hiệu chỉnh `D X D† = cos θ·X + sin θ·Y`,
   là Pauli (sai khác pha) khi và chỉ khi `θ` là bội của `π/2`. Census:
   `N=8` chỉ 4/8 cổng pha có hiệu chỉnh Pauli (k chẵn, gồm S và Z), cổng T
   (`k=1`) không; `N=64` chỉ còn 4/64. Đây là chỗ abstract phải "teleport
   mọi cổng kể cả non-Clifford, phép đo bằng truy vấn tiếp" thay vì hiệu
   chỉnh Pauli cổ điển. Tài nguyên: mạch 100 cổng (20 non-Clifford) dùng
   1000 lần tốn 100.000 cặp Bell, 200.000 bit đo, 20.000 tài nguyên magic,
   và 0 bộ nhớ lượng tử giữa các lần dùng.
4. **Lỗi nhỏ theo hàm mũ là điều kiện để dùng lại được.** Lỗi mỗi lần
   `ε=1/1000`, dùng 1000 lần: xác suất hỏng exact `1−(1−ε)^1000 ≈ 0,632`.
   Nhưng `ε=2^{−λ}` với số lần dùng `λ^3`: union bound là `2^{−107}` tại
   `λ=128` (và `2^{−93}` ngay cả với `λ^5` lần dùng). Đa thức lần dùng
   không ăn được lỗi hàm mũ — đó là nội dung định lượng của "reusable".
5. **Ngân sách truy vấn oracle cổ điển là tuyến tính theo bit, mô tả hàm
   là hàm mũ.** Hàm ẩn `f:{0,1}^n→{0,1}` có mô tả `2^n` bit; `q` truy vấn
   cổ điển rò tối đa `q` bit: `n=20, q=1000` còn `2^{1047576}` ứng viên.
   Nhưng một truy vấn chồng chập (phase kickback) đọc được toàn bộ biến
   đổi Walsh: census Deutsch–Jozsa `n=3`: 256 hàm, 2 hằng + 70 cân bằng
   (promise `9/32`), cổ điển tệ nhất 5 truy vấn, lượng tử 1; census Walsh
   `n=2`: 8/16 hàm có xác suất đầu ra cực đại 1 (hàm affine), 8/16 còn lại
   đúng `1/4` (kiểu bent) — một truy vấn chồng chập không bao giờ cho đáp
   án mơ hồ ở giữa.
6. **Dilation ngẫu nhiên có gauge đếm được.** Kênh hạng Kraus `r` có các
   Stinespring dilation liên hệ bởi unitary trên môi trường `r` chiều;
   riêng nhóm hoán vị đã cho `r!` dilation phân biệt của cùng một kênh:
   `r=4` là 24 (đoán đúng `1/24`, entropy gauge ≥ 4,585 bit), `r=6` là
   720. Truy vấn forward chỉ thấy kênh; inverse/conjugate tới dilation là
   thứ ideal functionality phải cấp vì chương trình cổ điển tự nó làm
   được.
7. **Cùng một kênh, rất nhiều chương trình — iO phải giấu cái nào.**
   Census chuỗi độ dài `L` trên bảng chữ `{T, T†, S, Z}` (số mũ mod 8):
   `L=4`, 256 chương trình chia cho 8 kênh — kênh identity có 32 chương
   trình, kênh T có 40, kênh S chỉ 20; `L=8` phân bố 7648–8736 trên
   65536. Phân bố không đều: ngay cả độ dài chương trình cũng rò thông
   tin về kênh nếu không đệm, trước khi xét tới bảo mật mật mã.
8. **Hàm một chiều: truy vấn lượng tử chỉ thắng căn bậc hai.** Bí mật
   `λ=128` bit, `q=2^40` truy vấn: đoán cổ điển `2^{−88}`, proxy Grover
   `2^{−48}`. Trạng thái dùng lại được `s` qubit có `2^s` trạng thái trực
   giao; mô hình đóng gói thô cho sàn đoán `2^{s−λ}`: `s=7` (log) là
   `2^{−121}`, `s=14` (siêu-log kiểu `(log λ)^2`) là `2^{−114}`, `s=128`
   là 1 (không giấu được gì trong mô hình thô này). Ngưỡng siêu-log của
   abstract nằm giữa hai cực đó.
9. **"Lỗi nhỏ kể cả trên đầu vào vướng víu" là phát biểu diamond, mạnh
   hơn hẳn fidelity trung bình.** Lỗi pha `θ`: khoảng cách diamond
   `|sin(θ/2)|` tuyến tính theo `θ`, infidelity trung bình
   `(1−cos θ)/3` bậc hai. `θ=0,01`: diamond `0,005` nhưng infidelity chỉ
   `1,67e−5` — tỉ lệ 300 lần, và tỉ lệ ≈ `3/θ` khi `θ` nhỏ. Báo cáo
   fidelity trung bình đẹp không chứng nhận được gì về đầu vào vướng víu.

## Chạy

```bash
python3 -m unittest discover -s tests   # 24 test
python3 -m benchmarks.bench             # 10 bảng census
```

## Cấu trúc

- `qobfusc/core.py` — toàn bộ mô hình exact (quỹ đạo cổng pha, nhóm truy
  vấn Klein bốn, hiệu chỉnh teleport, tích luỹ lỗi dùng lại, ngân sách
  oracle, Deutsch–Jozsa/Walsh, gauge dilation, census chương trình cùng
  kênh, đoán hàm một chiều, diamond vs fidelity).
- `tests/test_qobfusc.py` — 24 test exact.
- `benchmarks/bench.py` — in 10 bảng số liệu sau các phát hiện trên.

## Giới hạn

Chỉ đọc abstract của arXiv:2612.41419; không tái lập construction
obfuscator, chứng minh simulation-based security, chứng minh cần/đủ của
trạng thái siêu-log, hay bất khả thi plain-model cho họ cổng pha. Các mô
hình ở đây là hình thức hoá đồ chơi tự dựng (quỹ đạo pha, hiệu chỉnh
teleport một cổng chéo, đóng gói trạng thái thô, proxy Grover) để đếm
exact phần tổ hợp mà abstract chỉ tới; chúng không phải bằng chứng cho
hay chống lại các định lý gốc.

## English summary

Exact census lab formalising the combinatorics pointed at by the abstract
of arXiv:2612.41419 (classical obfuscation of quantum channels), without
reproducing its construction or proofs. Findings: for the phase-gate family
the ideal functionality leaks the orbit {k, −k} — guessing probability
5/8 at N=8, 129/256 at N=256, remaining entropy tending to exactly 1 bit;
the four query types form a Klein four-group collapsing to 2 distinct
unitaries on phase gates (1 for Hadamard, 4 generically); gate-teleportation
corrections cos θ·X + sin θ·Y are Pauli iff θ is a multiple of π/2 (4/8 at
N=8, 4/64 at N=64 — the T gate is not); per-use error 1/1000 fails with
probability 0.632 after 1000 uses while 2^−128 error survives λ^5 uses at
2^−93; q classical oracle queries reveal at most q bits of a 2^n-bit
function description, while one superposition query reads the full Walsh
transform (Deutsch–Jozsa n=3: promise 9/32, classical worst 5 vs quantum
1); Stinespring gauge gives at least r! dilations per channel; same-channel
program counts over {T, T†, S, Z} are non-uniform (L=4: identity 32, T 40,
S 20 of 256); OWF guessing at λ=128, q=2^40 is 2^−88 classical vs 2^−48
Grover proxy; diamond distance |sin(θ/2)| exceeds average infidelity by a
factor ≈3/θ. Pure standard library, 24 exact tests, 10 benchmark tables.
