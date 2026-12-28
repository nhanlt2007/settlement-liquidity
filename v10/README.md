# V10 — Dự báo từ từng giao dịch và chi phí dự phòng

**V10 giữ dưới 5% ở cả 4.220 cửa sổ, nhưng regret cao hơn MSE gốc 14,85%.** Không phương án nào trong 12 dòng đối chiếu đạt đồng thời hai mục tiêu. NET có regret thấp nhất trong nhóm đạt mọi cửa sổ, vẫn cao hơn MSE 14,29%. EDGE giảm regret 3,31% và trượt 316 cửa sổ.

[Dashboard ngoại tuyến](results/test/comparison.html) · [Kết quả đầy đủ](results/test/summary.csv) · [Từng chuỗi](results/test/by_seed.csv) · [Từng cửa sổ](results/test/windows.csv) · [Khoảng 95%](results/test/paired.csv)

## Kiểm định trên cùng bộ dữ liệu

Đã khóa [mô hình](results/frozen.json) ở commit `bbe2ed9` trước khi chạy 20 chuỗi mô phỏng mới, seed 101001–101020. Mỗi chuỗi có 720 ngày và 69.120 giao dịch. Chấm 240 ngày cuối, tổng cộng 4.800 quyết định cho mỗi phương án. Mỗi cửa sổ 30 ngày được phép thiếu tối đa một ngày. Regret chuẩn hóa càng thấp càng tốt. Cột RMSE và vốn giữ bình quân tính bằng triệu đồng.

| Phương án | RMSE | Vốn giữ | Regret | Ngày thiếu | Cửa sổ trượt ngưỡng | Tỷ lệ cao nhất |
|---|---:|---:|---:|---:|---:|---:|
| MSE gốc | 6,5553 | 30,584 | 1,4236 | 195 | 1.492 | 16,67% |
| V9 chạy lại | 5,9775 | 33,938 | 1,6362 | 50 | 0 | 3,33% |
| **V10 đã khóa** | **5,9772** | **33,843** | **1,6350** | **51** | **0** | **3,33%** |
| NET | 6,0166 | 33,841 | 1,6270 | 46 | 0 | 3,33% |
| MATCHED | 5,9772 | 33,867 | 1,6297 | 48 | 0 | 3,33% |
| BALANCED | 5,9772 | 33,491 | 1,5916 | 62 | 1 | 6,67% |
| LEAN | 5,9772 | 33,036 | 1,5442 | 66 | 1 | 6,67% |
| EDGE | 5,9772 | 31,141 | 1,3764 | 107 | 316 | 10,00% |

BALANCED và LEAN đều trượt cửa sổ 23/07–21/08/2025 của chuỗi 101006. MSE thiếu 4,06% số ngày trên toàn bộ mẫu nhưng trượt 1.492 cửa sổ. V10 thiếu 1,06% số ngày, không có hai lần thiếu trong cùng một cửa sổ.

## Vì sao dự báo tốt hơn vẫn tốn vốn?

- **So với MSE**, RMSE giảm 8,82% trong khi V10 giữ thêm 3,260 triệu mỗi ngày, gồm 1,408 triệu ở mức cơ sở và 1,852 triệu bảo vệ. Chênh lệch regret là +0,2114, khoảng bootstrap 95% từ +0,1554 đến +0,2714. Ngay cả khi biết trước nhu cầu và chỉ được tăng vốn từ mức cơ sở V10, regret tối thiểu để đạt mọi cửa sổ trên mẫu này là 1,4600. Muốn vượt MSE phải cho phép giảm cả mức cơ sở ở một số ngày. Phép [hậu kiểm](../v7/bounds.py) chỉ áp dụng cho sàn đã ghi nhận.
- **So với V9**, RMSE từ 5,97754 xuống 5,97717, RPS từ 3,37867 xuống 3,37822. Khoảng 95% của cả hai chênh lệch đều chứa 0. Khi giữ nguyên cách phạt V9 và chỉ thay dự báo, MATCHED đạt regret 1,6297. Khi thay cả cách phạt, V10 đạt 1,6350. Chênh lệch V10 trừ V9 là −0,00124, khoảng 95% từ −0,01481 đến +0,02238. Chưa đủ bằng chứng về cải thiện ổn định.
- **Chi phí sau lần thiếu vốn** giải thích vì sao V10 giảm regret trên 19/20 chuỗi mà mức giảm trung bình chỉ 0,08%. Ở chuỗi 101009 ngày 01/10/2025, nhu cầu là 30,429 triệu. V10 giữ 30 triệu, V9 giữ 31 triệu. V10 kích hoạt 29 ngày bảo vệ. Ngày 14/10 và 23/10, nhu cầu bằng 0 nhưng V10 giữ thêm 10 triệu mỗi ngày so với V9. Khi mẫu số chuẩn hóa chỉ bằng 1, mỗi ngày này làm chênh lệch regret tăng 10 đơn vị. Cả chuỗi có chênh lệch trung bình +0,2106.

## Tín hiệu trong từng giao dịch

Mỗi ngày có 96 giao dịch. Bộ lọc Kalman ước lượng trạng thái khối lượng từ trung bình log giá trị đơn sau khi loại chu kỳ tuần. Phương sai quan sát được ước lượng từ phương sai log giá trị đơn trong ngày chia cho 96. Biến động tổng thực thu gồm hai phần, trung bình log đơn và phần chênh lệch giữa log tổng thực thu với trung bình này. MIX dùng hỗn hợp ba Gaussian cho phần chênh lệch. MICRO thêm hồi quy ridge từ chín đặc trưng ngày trước, gồm phân vị, độ phân tán, tỷ trọng của 10 giao dịch lớn và tỷ lệ thực thu. Trạng thái được cập nhật sau dự báo mỗi ngày.

Trong [8 dự báo phát triển](results/forecast.csv), RIDGE1000 có RPS thấp nhất trong nhóm mới, 3,32478. V9 đạt 3,32459. Theo [giao thức](PROTOCOL.md), V9 là đối chứng riêng. Hệ số phạt ridge được chọn là 10, mạnh nhất trong bốn mức thử. Mô hình mới chỉ điều chỉnh nhẹ dự báo sau khi đã lọc trạng thái.

[52 chính sách](results/frontier.csv) dùng cùng mô hình chuyển trạng thái và cách tính giá trị tiếp diễn như V9. V10 chọn mức phạt 1.500 cho lần thiếu lặp đầu tiên trong bài toán quy hoạch động. Khi phát lại, mọi lần thiếu đều khởi động lại 29 ngày bảo vệ. Chỉ báo số lần thiếu lặp ước tính là 0,00444 trên mỗi chuỗi phát triển. Chỉ báo phụ thuộc mô hình và lịch sử, không bảo đảm tỷ lệ vi phạm ở chuỗi mới. MICRO và MATCHED cho cùng một chính sách. EDGE ưu tiên giảm nguy cơ lặp trong nhóm có regret phát triển thấp hơn MSE. COST bỏ phạt thiếu lặp.

## Còn bao nhiêu dư địa cải thiện dự báo?

Trong [bộ sinh](../ledger.py), sau khi trừ chu kỳ tuần, log giá trị mỗi đơn bằng trạng thái chung cộng nhiễu Gaussian độc lập. Nếu bỏ qua làm tròn đến đồng, trung bình log đơn đã chứa toàn bộ thông tin trong các giá trị đơn về trạng thái chung khi biết tham số. Độ phân tán quanh trung bình, phí và lỗi thanh toán không dự báo được cú sốc độc lập của ngày mai. Mô hình vẫn phải dự báo cả chi ra và thu vào.

[Thí nghiệm bổ sung](results/information.csv) ước tính sai số tốt nhất theo mô hình sinh liên tục. Dùng 1.048.576 cặp ngày cho mỗi tình huống, cùng lịch và thông tin quan sát, lấy hai nhu cầu độc lập có điều kiện. Trung bình một nửa bình phương chênh lệch hai nhu cầu ước lượng phương sai có điều kiện trung bình. Lấy căn bậc hai để ra RMSE tối ưu theo mô hình. Với RPS, áp dụng phép tính này cho chỉ báo vượt từng ngưỡng rồi cộng lại. Sai số chuẩn Monte Carlo của RMSE khoảng 0,003–0,0044 triệu.

| Thông tin giả định có trước quyết định | RMSE ước tính, triệu đồng | RPS |
|---|---:|---:|
| Lịch sử giao dịch | 5,9121 | 3,3340 |
| Biết chính xác trạng thái ẩn hôm qua | 5,5139 | 3,1070 |
| Biết chính xác khoản chi hôm nay | 5,4603 | 3,0720 |
| Biết cả hai thông tin trên | 5,0262 | 2,8250 |
| Biết chính xác trạng thái ẩn hôm nay, vẫn phải dự báo khoản chi | 4,2422 | 2,3854 |

Đây là phân tích riêng sau khi khóa chính sách. Mô phỏng dùng tham số thật của bộ sinh, trạng thái dừng và bỏ qua làm tròn đến đồng. Chỉ dòng đầu mô tả tập thông tin hiện có. Không có trạng thái thật hay khoản chi tương lai nào được đưa vào V10. Kết quả là mốc kỳ vọng, nên một mẫu hữu hạn có thể có RMSE thấp hơn. Thử nghiệm này không đặt cận cho regret. Giảm 10% độ phân tán đồng thời ở hai thành phần trong [phân tích V9](../v9/README.md) cũng khác với giảm 10% RMSE nhu cầu ròng.

## Tái lập và giới hạn

Chạy từ thư mục gốc sau khi cài [phụ thuộc](../requirements.txt), dùng thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v10/run.sh reruns/v10
```

Để kiểm tra chi phí, regret và cửa sổ từ [nhật ký](results/test/daily.csv.gz) và tạo lại [dashboard ngoại tuyến](results/test/comparison.html), chỉ cần Python và NumPy.

```sh
python3 -m v10.audit v10/results/test
python3 -m v10.report v10/results/test
```

[Manifest](results/test/manifest.json) ghi mã nguồn, SHA-256 và seed. RPS tính khi phát lại dự báo. Nhật ký chỉ lưu điểm RPS mỗi ngày và xác suất tại mức dự phòng đã chọn. Cần chạy đầy đủ để tái tính đường xác suất. Khoảng 95% dùng 10.000 mẫu bootstrap theo cặp chuỗi, chưa hiệu chỉnh nhiều so sánh. RMSE tổng hợp tính trên tất cả ngày. Chênh lệch RMSE theo cặp lấy trung bình chênh lệch RMSE từng chuỗi.

Các cửa sổ chồng lấn. Chỉ có 20 chuỗi kiểm định từ cùng một bộ sinh, cùng lịch thu trong ngày. V10 dùng mô hình gộp từ nhiều chuỗi, MSE học riêng từng chuỗi. Đây là nhánh dự báo và quy hoạch động, không phải phép thử riêng hiệu quả SPO+. Chưa đánh giá trên dữ liệu thật, trễ chứng từ, thay đổi hợp đồng đột ngột hoặc cú sốc thanh toán. Kết quả mô phỏng không bảo đảm an toàn trong vận hành thực tế.
