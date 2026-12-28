# V5 · Dự báo nhu cầu và giảm dự phòng cơ sở

**Trên lịch thu gốc, V5 đạt 2.110/2.110 cửa sổ dưới 5% nhưng regret cao hơn MSE gốc 4,66%.** Không có phương án nào trong 11 phương án được kiểm định trên lịch này đạt đồng thời hai mục tiêu.

[Bảng tổng hợp](results/test/summary.csv) · [Dashboard ngoại tuyến](results/test/comparison.html) · [Từng cửa sổ](results/test/windows.csv) · [Giao thức đã khóa](PROTOCOL.md) · [Khoảng tin cậy](results/test/paired.csv)

## Kiểm định chính

Mỗi phương án dùng cùng 10 chuỗi mô phỏng mới, seed 51001–51010. Mỗi chuỗi có 720 ngày, 96 giao dịch mỗi ngày, kiểm định 240 ngày cuối. Cửa sổ 30 ngày dịch một ngày mỗi lần, kể cả qua ngày huấn luyện lại. Một ngày thiếu là 3,33%, hai ngày là 6,67%. Đơn vị của RMSE, dự phòng và chi phí là triệu đồng. Regret đã chuẩn hóa, càng thấp càng tốt.

| Phương án | RMSE | Cơ sở | Thực giữ | Regret | Ngày thiếu | Cửa sổ lỗi | Tỷ lệ cao nhất |
|---|---:|---:|---:|---:|---:|---:|---:|
| MSE gốc | 6,754 | 30,77 | 30,77 | 1,5473 | 102 | 767 | 16,67% |
| V4 | 5,977 | 31,99 | 33,12 | 1,6125 | 20 | 0 | 3,33% |
| **V5** | **5,904** | **31,03** | **32,91** | **1,6194** | **25** | **0** | **3,33%** |
| V5 với bảo vệ V4 | 5,904 | 31,03 | 32,73 | 1,6054 | 25 | 0 | 3,33% |
| LEAN | 5,904 | 31,03 | 32,33 | 1,5507 | 27 | 22 | 6,67% |
| COST | 5,903 | 29,56 | 31,63 | 1,4688 | 54 | 129 | 10,00% |
| V5 bỏ bảo vệ | 5,904 | 31,03 | 31,03 | 1,4221 | 34 | 117 | 13,33% |
| Dự báo V5 với ACI gốc | 5,904 | 29,30 | 29,30 | 1,3388 | 95 | 634 | 16,67% |

Cơ sở là mức sẽ giữ nếu không có lần thiếu gần đây, tính trên mọi ngày. MSE dùng mức đã hiệu chuẩn. Với V4, điểm so sánh RMSE là phần dương của chi dự kiến trừ thu kỳ vọng. V5 tính kỳ vọng của phần dương sau bù trừ. V4 trong bảng được chạy lại trên cùng chuỗi mới nên số liệu khác báo cáo cũ.

## Điều gì làm tăng regret?

- RMSE V5 giảm 12,58% so với MSE. Dự phòng cơ sở giảm 3,00% so với V4. Vốn thực giữ chỉ giảm 0,21 triệu đồng/ngày vì phần tăng sau khi thiếu vốn bình quân trên toàn bộ ngày tăng từ 1,13 lên 1,88 triệu đồng.
- Khi bỏ bảo vệ, regret giảm 0,1973 nhưng có 117 cửa sổ lỗi. Trong 2.400 ngày có 154 ngày nhu cầu không quá 5 triệu đồng. Nhóm này chiếm 52,10% tổng regret V5. Vốn giữ dư bị phạt mạnh khi mẫu số là chi phí tối ưu rất nhỏ.
- V5 có chi phí trung bình 33,178 so với 33,316 ở V4 và 31,949 ở MSE. Regret chuẩn hóa theo từng ngày nên thứ hạng theo chi phí trung bình có thể khác. Phương án ghép với bảo vệ V4 có regret thấp nhất trong nhóm đạt mọi cửa sổ trên lịch gốc. Đây là so sánh phụ.
- V5 chỉ có regret thấp hơn MSE trên 1/10 chuỗi. Khoảng bootstrap 95% của chênh lệch V5 trừ MSE là [0,0054, 0,1470]. Với V4, khoảng này là [−0,0328, 0,0652].

## Nếu một phần tiền của lô hôm qua được thu hôm nay

Chuyển một phần doanh thu từng lô sang ngày tiếp theo khiến khoản thu đó được biết trước khi quyết định. Dòng tiền cuối chuỗi còn khoản phải thu. So sánh dùng cùng lịch cho cả hai mô hình và huấn luyện lại MSE. Khác biệt về mục tiêu và dữ liệu sẵn có khiến các kết quả này chỉ áp dụng cho từng lịch.

| Tỷ lệ thu hôm sau | Regret MSE | Regret V5 | Thay đổi | Khoảng 95% cho V5 − MSE | Cửa sổ lỗi V5 |
|---|---:|---:|---:|---:|---:|
| 50% | 0,7731 | 0,7467 | −3,42% | [−0,1004, 0,0281] | 0/2.110 |
| 75% | 0,5744 | 0,5132 | −10,66% | [−0,1238, −0,0118] | 0/2.110 |

Cả hai lịch phụ đều đạt hai tiêu chí trên mẫu kiểm định. Khoảng 95% ở lịch 50% vẫn chứa 0. Khi bổ sung khoản thu đã biết và bốn độ trễ quy mô cho MSE_INFO, regret của đối chứng lần lượt là 0,7765 và 0,5932. Dù regret V5 giảm, chi phí bình quân của V5 vẫn cao hơn MSE ở cả hai lịch phụ.

## Phương pháp và giới hạn

[5.040 cấu hình](results/search.csv) gồm 1.680 cấu hình cho mỗi lịch. Cấu hình được [khóa trước kiểm định](https://github.com/nhanlt2007/settlement-liquidity/commit/be6fdd60c63179d73c3c186783ba201d70b804a3). V5 trên lịch gốc trộn đều bộ lọc Kalman và hồi quy AR(4) có chu kỳ tuần, chỉ dùng lô đóng đến ngày trước. Mô hình xét 66 mức vốn, tối thiểu hóa tổn thất chuẩn hóa kỳ vọng cộng phần phạt xác suất thiếu. Tăng hệ số phạt trong 29 ngày sau mỗi lần thiếu. MSE gốc được đối chiếu từng dự báo và quyết định với policy.evaluate.

V5 sử dụng 25 chuỗi phát triển chung để ước lượng phân phối, còn MSE gốc học riêng từng chuỗi. Đây là so sánh hai hệ thống có lượng dữ liệu học khác nhau. V5 không sử dụng SPO+ hay ACI trong chính sách chính. Mức giảm không thể quy cho riêng một thuật toán. Mô phỏng giả định chu kỳ tuần ổn định, dữ liệu lô đầy đủ và lịch thanh toán xác định. Các seed cùng bộ sinh, 10 chuỗi là mẫu nhỏ và cửa sổ chồng lấn. Khoảng bootstrap lấy mẫu lại theo chuỗi, chưa điều chỉnh cho nhiều so sánh. Chưa kiểm định V5 trên sổ giao dịch thật, lỗi OCR hay cú sốc thanh toán. Trần 65 triệu đồng có thể khiến nhu cầu không được đáp ứng.

## Tái lập

Từ thư mục gốc sau khi cài [phụ thuộc](../requirements.txt), dùng thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v5/run.sh reruns/v5
```

Để chỉ kiểm tra lại [nhật ký quyết định](results/test/daily.csv.gz) và tạo dashboard, chạy hai lệnh sau. Mở tệp comparison.html bằng trình duyệt.

```sh
python3 -m v5.audit v5/results/test
python3 -m v5.report v5/results/test
```

[Thông tin lần chạy](results/test/manifest.json) ghi seed, ngân sách, phiên bản mã và SHA-256. [Bảng từng chuỗi](results/test/by_seed.csv) hỗ trợ đối chiếu độc lập. Cột guard_delta là chênh lệch regret giữa mức thực giữ và mức cơ sở trên cùng các ngày.
