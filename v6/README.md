# V6 · Giảm dự phòng sau lần thiếu vốn

V6 giảm regret so với V5 ở cả hai đợt mô phỏng. **Chưa đạt mục tiêu kép** trên lịch thu gốc. V6 còn 22 cửa sổ lỗi trong đợt chính và regret cao hơn MSE ở cả hai đợt. Không có phương án được kiểm định nào đồng thời vượt MSE và đạt mọi cửa sổ trong cùng đợt.

[Dashboard ngoại tuyến](results/comparison.html) · [Đợt chính](results/test/summary.csv) · [Đợt bổ sung](results/safety/summary.csv) · [Cấu hình](results/frozen.json) · [8.820 lượt thử](results/search.csv)

## Đợt chính

[Giao thức](PROTOCOL.md) và mô hình được [khóa trước kiểm định](https://github.com/nhanlt2007/settlement-liquidity/commit/8997605b38dbf5739dc66b584b918a943eb47c50). Có 20 chuỗi mô phỏng mới với seed 61001–61020, 4.800 ngày kiểm định, 4.220 cửa sổ trượt 30 ngày. Cả MSE và V5 đều được chạy lại trên cùng dữ liệu. Các mức vốn tính bằng triệu đồng, bình quân trên tất cả các ngày. Cột tăng thêm đo chênh lệch giữa mức thực giữ và mức cơ sở.

| Phương án | Thực giữ | Tăng thêm | Regret | Ngày thiếu | Cửa sổ lỗi | Cao nhất |
|---|---:|---:|---:|---:|---:|---:|
| MSE gốc | 30,69 | 0 | 1,2879 | 185 | 1.428 | 16,67% |
| V5 | 33,58 | 2,34 | 1,4770 | 58 | 4 | 6,67% |
| **V6** | **33,23** | **2,00** | **1,4335** | **59** | **22** | **6,67%** |
| STRICT | 33,62 | 2,38 | 1,4712 | 58 | 4 | 6,67% |
| FLAT | 33,20 | 1,96 | 1,4392 | 59 | 22 | 6,67% |
| NO_DISCOUNT | 33,32 | 2,08 | 1,4522 | 59 | 22 | 6,67% |
| LEAN | 32,65 | 1,41 | 1,3722 | 66 | 118 | 10,00% |
| JOINT | 33,43 | 1,73 | 1,4574 | 55 | 22 | 6,67% |
| COST | 30,97 | 1,21 | 1,1730 | 174 | 1.302 | 16,67% |
| BASE | 31,24 | 0 | 1,2665 | 89 | 453 | 10,00% |

### Phần cải thiện đến từ đâu?

V6 giữ nguyên dự báo và mức cơ sở V5. Sau một ngày thiếu, hệ thống nâng vốn trong 29 ngày. Nếu dự báo cho thấy xác suất nhu cầu không quá 5 triệu đồng cao, V6 giảm giá phạt rủi ro trong bước chọn mức vốn. Hệ số giảm tăng dần và đạt mức tối đa khi xác suất này từ 20% trở lên. Mô hình chỉ quan sát lô đã chốt đến cuối ngày trước.

- Phần tăng thêm giảm **14,65%** so với V5. Trên riêng 228 ngày nhu cầu thực không quá 5 triệu đồng, tổng phần tăng thêm giảm **25,40%**. Nhóm này đóng góp 56,36% mức giảm regret. Đây là phân tích sau kiểm định.
- Regret giảm **2,95%** so với V5, thấp hơn trên 19/20 chuỗi. Khoảng bootstrap 95% cho V6 trừ V5 là [−0,0599, −0,0289]. So với MSE gốc, regret cao hơn 11,30%, khoảng chênh lệch [0,1063, 0,1857].
- Khi tắt riêng phần điều chỉnh theo nhu cầu thấp, NO_DISCOUNT có cùng 22 cửa sổ lỗi và regret 1,4522. Riêng phần điều chỉnh này giảm 1,29% regret so với NO_DISCOUNT. V6 cũng giảm giá phạt chung so với V5, nên không thể quy toàn bộ mức giảm 2,95% cho phần điều chỉnh.

### Vì sao có 22 cửa sổ lỗi?

Chỉ hai lần thiếu lặp lại trong 29 ngày sau lần trước gây ra các cửa sổ lỗi. Tỷ lệ thiếu bình quân 1,23% che khuất các cụm này.

| Chuỗi | Hai ngày thiếu năm 2025 | Nhu cầu lần sau | Vốn lần sau | Cửa sổ lỗi |
|---|---|---:|---:|---:|
| 61007 | 05/07 và 31/07 | 42,359 | 40 | 4 |
| 61013 | 30/05 và 11/06 | 27,098 | 26 | 18 |

[Từng lần thiếu](results/test/events.csv) · [Cửa sổ trượt](results/test/windows.csv) · [Kết quả từng chuỗi](results/test/by_seed.csv) · [Chênh lệch theo cặp](results/test/paired.csv)

## Đợt bổ sung độc lập

Sau khi thấy hai lần thiếu lặp lại, nhóm phương án bổ sung được [khóa riêng](https://github.com/nhanlt2007/settlement-liquidity/commit/25c519fd1070092b66b609e4122f42a82774950e) theo [giao thức bổ sung](SAFETY.md). Seed 62001–62020 tạo 20 chuỗi mới. CAP yêu cầu xác suất thiếu dự báo trong ngày bảo vệ tối đa 0,005%, RELAX dùng 0,02%, HARD giữ hết 65 triệu đồng trong các ngày này. Cả ba giữ mức cơ sở của V6.

| Phương án | Thực giữ | Regret | Ngày thiếu | Cửa sổ lỗi / 4.220 | Cao nhất |
|---|---:|---:|---:|---:|---:|
| MSE gốc | 30,92 | 1,4356 | 196 | 1.389 | 16,67% |
| V5 | 33,80 | 1,5955 | 65 | 0 | 3,33% |
| V6 | 33,42 | 1,5488 | 65 | 0 | 3,33% |
| CAP | 34,51 | 1,6837 | 65 | 0 | 3,33% |
| RELAX | 33,91 | 1,6302 | 65 | 0 | 3,33% |
| HARD | 43,49 | 2,5255 | 65 | 0 | 3,33% |

CAP giữ thêm 1,09 triệu đồng/ngày so với V6 mà không giảm thêm số ngày thiếu trên mẫu này. V6 giảm 2,93% regret so với V5, vẫn cao hơn MSE 7,88%. Đợt này không xóa 22 cửa sổ lỗi ở đợt chính.

[Từng lần thiếu](results/safety/events.csv) · [Cửa sổ trượt](results/safety/windows.csv) · [Chênh lệch theo cặp](results/safety/paired.csv)

## Giới hạn của việc chỉ sửa phần bảo vệ

[Phép tính hậu kiểm](results/hindsight.csv) giữ nguyên mức cơ sở khi không bảo vệ, giả sử biết chính xác nhu cầu trong 29 ngày sau lần thiếu và chỉ được tăng vốn. Để tránh lần thiếu thứ hai, mức rẻ nhất trong giai đoạn này là giá trị lớn hơn giữa mức cơ sở và nhu cầu làm tròn lên. Mọi nhu cầu trên hai mẫu đều nằm trong ngân sách. Đây là cận dưới cho nhóm quy tắc đó và không thể dùng trực tiếp khi ra quyết định.

Ngay cả khi biết trước như vậy, regret thấp nhất ở đợt chính là 1,2597. Muốn ngang MSE, V6 phải loại bỏ 83,80% khoảng cách từ 1,4335 đến cận này. Ở đợt bổ sung, tỷ lệ tương ứng là 60,79%. Điều này giúp định lượng dư địa cải thiện nếu giữ nguyên dự báo và cơ sở.

## Tái lập và giới hạn thực nghiệm

Từ thư mục gốc sau khi cài [phụ thuộc](../requirements.txt), chạy với thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v6/run.sh reruns/v6
```

Để chỉ kiểm tra nhật ký và dựng lại dashboard, cần Python và NumPy.

```sh
python3 -m v6.audit v6/results/test
python3 -m v6.audit v6/results/safety
python3 -m v6.report v6/results
```

Mỗi chuỗi có 720 ngày, 96 giao dịch mỗi ngày, kiểm định 240 ngày cuối. 211 cửa sổ mỗi chuỗi chồng lấn. Các [khoảng 95%](results/test/paired.csv) lấy mẫu lại theo chuỗi 10.000 lần, chưa hiệu chỉnh nhiều so sánh. Trong tệp CSV, protected đếm ngày có lần thiếu trong 29 ngày trước, kể cả với đối chứng không tăng vốn. low_regret và low_extra là đóng góp của ngày nhu cầu thấp vào bình quân toàn bộ ngày.

Hai đợt đều là dữ liệu mô phỏng với cùng bộ sinh. V6 thừa hưởng mô hình phân phối học từ 25 chuỗi phát triển của V5, MSE học riêng từng chuỗi. Chưa đánh giá trên dữ liệu ngân hàng thật, lỗi OCR hay thay đổi chế độ thanh toán. Xác suất dự báo phụ thuộc mô hình. Chưa có bảo đảm cho mọi chuỗi tương lai.
