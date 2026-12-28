# V7 · Quy hoạch động cho dự phòng thanh khoản

**V7 đạt 4.220/4.220 cửa sổ dưới 5%, nhưng regret cao hơn MSE gốc 10,43%.** Trong 14 phương án kiểm định, chưa có phương án đạt cả hai mục tiêu. Hai phương án có regret thấp hơn MSE là NEAR và COST đều có cửa sổ vượt ngưỡng.

[Dashboard ngoại tuyến](results/test/comparison.html) · [Bảng tổng hợp](results/test/summary.csv) · [Từng cửa sổ](results/test/windows.csv) · [Giao thức](PROTOCOL.md) · [Cấu hình đã khóa](results/frozen.json)

## Kết quả trên dữ liệu mới

20 chuỗi mô phỏng độc lập, seed 71001–71020. Mỗi chuỗi có 720 ngày, 96 giao dịch mỗi ngày, kiểm định 240 ngày cuối. Các phương án dùng cùng lịch thu gốc và cùng 4.800 ngày kiểm định. Cửa sổ 30 ngày dịch từng ngày, gồm cả các cửa sổ bắc qua lần huấn luyện lại. Tối đa một ngày thiếu vốn trong mỗi cửa sổ mới đạt yêu cầu. Không ghép các chuỗi.

Cột cơ sở là mức sẽ giữ ở trạng thái không bảo vệ, lấy trung bình trên mọi ngày. Thực giữ đã bao gồm điều chỉnh sau lần thiếu vốn. Đơn vị là triệu đồng. Regret đã chuẩn hóa, càng nhỏ càng tốt.

| Phương án | Cơ sở | Thực giữ | Regret | Ngày thiếu | Cửa sổ lỗi | Tỷ lệ cao nhất |
|---|---:|---:|---:|---:|---:|---:|
| MSE gốc | 30,17 | 30,17 | 1,4220 | 183 | 1.322 | 13,33% |
| V5 | 31,02 | 32,92 | 1,5661 | 49 | 17 | 6,67% |
| V6 | 31,02 | 32,66 | 1,5376 | 50 | 20 | 6,67% |
| **V7** | **31,64** | **33,04** | **1,5704** | **41** | **0** | **3,33%** |
| STRICT | 32,01 | 33,49 | 1,6144 | 38 | 0 | 3,33% |
| BALANCED | 31,32 | 32,63 | 1,5294 | 45 | 17 | 6,67% |
| LEAN | 30,78 | 32,17 | 1,4850 | 58 | 40 | 6,67% |
| NEAR | 30,05 | 31,26 | 1,3941 | 80 | 142 | 6,67% |
| COST | 28,50 | 29,49 | 1,2416 | 164 | 1.037 | 20,00% |
| HARD | 34,64 | 36,65 | 1,9591 | 18 | 0 | 3,33% |
| MYOPIC | 24,66 | 35,46 | 1,8258 | 142 | 0 | 3,33% |
| PAD | 31,84 | 33,12 | 1,5742 | 36 | 0 | 3,33% |
| BASE_DP | 31,64 | 32,84 | 1,5506 | 43 | 20 | 6,67% |
| GUARD_DP | 31,02 | 32,93 | 1,5654 | 48 | 0 | 3,33% |

## Tại sao giảm vốn bảo vệ vẫn chưa giảm tổng regret?

- V7 giảm **15,15%** phần vốn tăng thêm bình quân so với V6, từ 1,649 xuống 1,400 triệu đồng/ngày. Tuy nhiên, mức cơ sở tăng 0,629 triệu đồng/ngày. Vốn thực giữ tăng 0,379 triệu đồng/ngày và regret tăng 2,13%. Số ngày có lần thiếu trong 29 ngày trước giảm từ 1.351 xuống 1.017.
- V7 có 41 ngày thiếu, tương đương 0,85% toàn kỳ. Không có lần thiếu nào lặp lại trong 29 ngày sau lần trước. MSE có tỷ lệ thiếu bình quân 3,81% nhưng 1.322 cửa sổ lỗi. Tỷ lệ toàn kỳ không thay thế được kiểm định theo cửa sổ.
- V7 có regret thấp hơn MSE trên 2/20 chuỗi. Chênh lệch V7 trừ MSE là +0,1484, khoảng bootstrap 95% [0,0870, 0,2022]. Chênh lệch so với V6 là +0,0327 [0,0139, 0,0504].
- Khi bỏ phần giá trị tương lai, MYOPIC giữ ít vốn ban đầu nên thường xuyên phải tăng vốn sau khi thiếu. V7 giảm 13,99% regret so với MYOPIC. GUARD_DP giữ cơ sở V6 và dùng bảo vệ V7, có regret thấp nhất trong các phương án không có cửa sổ lỗi. Khoảng 95% cho V7 trừ GUARD_DP là [−0,0195, 0,0260]. Đây là so sánh phụ.
- NEAR giảm 1,96% regret so với MSE và có 12 lần thiếu lặp lại làm 142 cửa sổ vượt ngưỡng. COST giảm 12,69% regret nhưng có 1.037 cửa sổ lỗi.

[Từng chuỗi](results/test/by_seed.csv) · [Khoảng tin cậy](results/test/paired.csv) · [Trạng thái bảo vệ](results/test/states.csv) · [Ngày thiếu vốn](results/test/events.csv)

## Kiểm tra giới hạn khi giữ mức cơ sở

Phân tích sau kiểm định dùng nhu cầu thực tế để tính hai cận. Các quyết định V7 không được tiếp cận các nhãn tương lai này. Với mỗi ngày, giả sử không được hạ vốn dưới mức cơ sở đã tính cho ngày ấy.

| Mức cơ sở | Được tăng vốn bất kỳ ngày nào | Chỉ tăng khi đang bảo vệ |
|---|---:|---:|
| V6 | 1,3978 | 1,4069 |
| V7 | **1,4450** | **1,4530** |
| BALANCED | 1,4090 | 1,4185 |
| NEAR | 1,2679 | 1,2838 |

Cột đầu giả sử biết toàn bộ chuỗi. Để không thiếu, chọn số nguyên nhỏ nhất đủ vốn và không dưới cơ sở. Nếu thiếu, mức rẻ nhất là số nguyên lớn nhất nhỏ hơn nhu cầu, miễn vẫn đạt sàn cơ sở. Dùng quy hoạch động để chọn các ngày được phép thiếu sao cho cách nhau ít nhất 30 ngày và tổng tiết kiệm regret lớn nhất. Cột thứ hai cố định mức cơ sở ngoài ngày bảo vệ, tăng vừa đủ khi đang bảo vệ. Nhu cầu trong mẫu đều nằm trong ngân sách.

**Ngay cả khi biết trước toàn bộ nhu cầu, nếu giữ sàn V7 thì không thể vượt MSE 1,4220 trên mẫu này và đạt mọi cửa sổ.** Kết luận chỉ áp dụng cho sàn V7 đã tính và các chuỗi đã xét. Giảm sàn tạo thêm dư địa, nhưng cận hậu kiểm chưa chứng minh có thể đạt được bằng thông tin có ở ngày trước.

[Mã tính cận](bounds.py) · [Bảng cận hậu kiểm](results/test/hindsight.csv)

## Cách tính quyết định

V7 dùng phân phối dự báo V5, thông tin đến cuối ngày trước và 66 mức vốn nguyên từ 0 đến 65. Chi phí là q + 12 max(y−q,0). Regret ngày bằng chi phí vượt tối ưu chia cho max(1, chi phí tối ưu). MSE chạy nguyên bản qua policy.evaluate. Chi phí báo cáo không cộng phần phạt dùng trong quy hoạch động.

[Mô hình](dp.py) lưu số ngày bảo vệ còn lại d từ 0 đến 29. Khi y > q, d trở về 29. Nếu đủ vốn, d giảm một ngày đến 0. Với mỗi ngày và mỗi mức quy mô giao dịch, thuật toán tính ngược từ cuối kỳ. Khoản dự phòng cơ sở khi d = 0 phản ánh cả chi phí có thể phát sinh trong 29 ngày tới. Mô hình dùng phân phối đồng thời của biến cố thiếu và quy mô lô tiếp theo để tính giá trị tương lai.

Cấu hình [khóa trước khi chạy](https://github.com/nhanlt2007/settlement-liquidity/commit/c6d09a797b53f3d766c0e2f71f4cfb328d0f3e68) sau [114 lượt thử](results/search.csv) trên 25 chuỗi phát triển. V7 dùng giá phạt 550 cho một lần thiếu lặp lại, kỳ hạn 240 ngày. PAD tính thêm 35 ngày sau kỳ bằng mô hình, không dùng nhãn tương lai. HARD bắt buộc giữ 65 trong những ngày bảo vệ và giải lại cả mức cơ sở. Các điều kiện chọn từng phương án có trong [giao thức](PROTOCOL.md).

## Tái lập

Cài [phụ thuộc](../requirements.txt) và chạy lệnh sau từ thư mục gốc với thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v7/run.sh reruns/v7
```

Có thể kiểm tra [nhật ký 67.200 quyết định](results/test/daily.csv.gz) và dựng dashboard từ kết quả lưu sẵn bằng Python và NumPy.

```sh
python3 -m v7.audit v7/results/test
python3 -m v7.report v7/results/test
```

Mở comparison.html bằng trình duyệt. [Manifest](results/test/manifest.json) lưu cấu hình, commit và SHA-256. Cột q0 đến q29 ghi quyết định tại từng trạng thái. Cột protected đếm các ngày có lần thiếu trong 29 ngày trước, kể cả đối với MSE.

## Giới hạn

Mẫu kiểm định gồm 20 chuỗi mô phỏng từ cùng một bộ sinh. Dùng 10.000 lần bootstrap theo cặp chuỗi, chưa điều chỉnh nhiều so sánh. Các cửa sổ chồng lấn. Ước lượng chuyển trạng thái dùng 25 nút quy mô và giả định phụ thuộc Gaussian. V7 kế thừa dự báo học từ nhiều chuỗi phát triển, MSE học riêng từng chuỗi. V7 chưa được kiểm định trên dữ liệu thanh toán thực, lỗi chứng từ hay dịch chuyển phân phối. Kết quả không bảo đảm mọi cửa sổ tương lai đều an toàn, đặc biệt khi nhu cầu vượt 65 triệu đồng.
