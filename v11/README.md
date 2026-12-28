# V11 — Lịch chi và đơn hàng đã chốt

**V11 đạt cả hai tiêu chí khi có thêm thông tin giả định biết từ hôm trước. Với lịch sử giao dịch gốc, regret vẫn cao hơn MSE 14,91%.** Kết quả trên 20 chuỗi mô phỏng mới cho thấy chỉ biết lịch chi vẫn chưa đủ trong các cấu hình đã thử.

[Dashboard ngoại tuyến](results/test/comparison.html) · [Giao thức](PROTOCOL.md) · [Cấu hình khóa](results/frozen.json) · [Kết quả gốc](results/test/original/summary.csv) · [Kết quả lịch chi](results/test/scheduled/summary.csv)

## Giữ nguyên dòng tiền gốc

| Phương án | RMSE | Dự phòng cơ sở | Vốn thực giữ | Regret | Cửa sổ lỗi | Tỷ lệ cao nhất |
|---|---:|---:|---:|---:|---:|---:|
| MSE gốc | 6,555 | 30,816 | 30,816 | 1,3741 | 1.417 | 16,67% |
| V10 chạy lại | 5,965 | 32,115 | 34,129 | 1,5749 | 0 | 3,33% |
| V11 chỉ dùng lịch sử (HISTORY) | 5,965 | 32,617 | 34,193 | 1,5789 | 0 | 3,33% |
| V11 biết trước 24 đơn (BOOK) | 4,662 | 28,935 | 31,219 | 1,1576 | 0 | 3,33% |
| MSE_INFO biết trước 24 đơn | 5,102 | 28,348 | 28,348 | 0,9982 | 1.232 | 16,67% |
| POINT_ACI biết trước 24 đơn | 4,662 | 27,536 | 27,536 | 0,8978 | 1.038 | 13,33% |

RMSE và dự phòng tính bằng triệu đồng. Mỗi phương án có 4.800 ngày và 4.220 cửa sổ. HISTORY tiết kiệm 0,438 triệu dự phòng tăng thêm mỗi ngày so với V10, song mức cơ sở tăng 0,502 triệu. Chênh lệch regret so với MSE là +0,2049, khoảng 95% từ +0,1650 đến +0,2445.

BOOK giữ nguyên dòng tiền và **giả định có cam kết giá trị gộp từ ngày trước cho 24/96 đơn**. Khi đó regret giảm 15,76% so với MSE gốc, thấp hơn trên 19/20 chuỗi. Chênh lệch trung bình −0,2165, khoảng 95% từ −0,2900 đến −0,1497. BOOK có 63 ngày thiếu, mỗi cửa sổ tối đa một ngày. Dữ liệu gốc không ghi nhận các cam kết này. Không thể suy ra mức giảm này nếu chỉ có lịch sử.

[Chênh lệch theo cặp](results/test/original/paired.csv) · [Từng cửa sổ](results/test/original/windows.csv) · [Nhật ký](results/test/original/daily.csv.gz)

## Lịch chi mô phỏng riêng

Mỗi ngày có bốn khoản chi độc lập được sinh trước giao dịch. Tổng chi giữ phân phối gốc nhưng khác giá trị thực hiện. Các khoản thu giữ nguyên. Tất cả phương án trong bảng dùng cùng dòng tiền mới. MSE được huấn luyện lại với thuật toán gốc. S là số khoản chi biết trước, K là số đơn đã chốt giá trị gộp.

| Phương án | RMSE | Cơ sở | Vốn thực giữ | Regret | Cửa sổ lỗi | Tỷ lệ cao nhất |
|---|---:|---:|---:|---:|---:|---:|
| MSE | 6,579 | 30,858 | 30,858 | 1,3757 | 1.314 | 16,67% |
| S0_K0 | 5,984 | 32,359 | 34,612 | 1,6028 | 0 | 3,33% |
| S3_K0 | 5,650 | 31,413 | 33,530 | 1,5108 | 0 | 3,33% |
| S4_K0 | 5,510 | 30,358 | 32,846 | 1,4339 | 0 | 3,33% |
| S0_K12 | 5,282 | 30,652 | 32,555 | 1,3030 | 0 | 3,33% |
| **V11 đã khóa, S3_K12** | **4,881** | **29,466** | **31,347** | **1,2141** | **0** | **3,33%** |
| MSE_INFO, S3_K12 | 5,355 | 28,626 | 28,626 | 1,0434 | 1.237 | 16,67% |
| POINT_ACI, S3_K12 | 4,881 | 27,774 | 27,774 | 0,9643 | 1.360 | 13,33% |

**S3_K12 giảm regret 11,75% so với MSE của cùng kịch bản**, thắng 17/20 chuỗi. Chênh lệch −0,1616, khoảng 95% từ −0,2193 đến −0,1023. Có 56/4.800 ngày thiếu, không có hai ngày thiếu trong một cửa sổ. Chi phí trung bình 31,584 so với 31,969 triệu của MSE. Phân vị 95% của regret giảm từ 3,8622 xuống 3,2025.

MSE_INFO nhận cùng tổng chi đã biết, tổng giá trị và trung bình log đơn đã chốt. Mô hình có regret thấp hơn V11 nhưng trượt 1.237 cửa sổ. POINT_ACI dùng cùng dự báo điểm với V11 và quy tắc hiệu chuẩn gốc. Chênh lệch so với MSE gốc phản ánh cả việc có thêm thông tin và cách ra quyết định. Kết quả chưa chứng minh V11 giảm regret so với MSE khi cả hai được cấp cùng thông tin.

[So sánh theo cặp](results/test/scheduled/paired.csv) · [Từng chuỗi](results/test/scheduled/by_seed.csv) · [Từng cửa sổ](results/test/scheduled/windows.csv) · [Nhật ký](results/test/scheduled/daily.csv.gz)

## Cần biết trước bao nhiêu đơn?

| Số khoản chi được biết trước | K nhỏ nhất đạt trên lưới thử | Tất cả K đạt cả hai tiêu chí |
|---:|---:|---|
| 0/4 | 12 | 12, 16, 24, 32, 48 |
| 2/4 | 8 | 8, 12, 16, 24, 32, 48 |
| 3/4 | 8 | 8, 12, 16, 24, 32 |
| 4/4 | 4 | 4, 6, 8, 12, 24, 32, 48 |

Đây là [kết quả thăm dò](results/test/scheduled/threshold.csv) trên lưới hữu hạn. Không suy ra ngưỡng tối thiểu phổ quát hoặc bảo đảm đơn điệu. S3_K48 trượt 16 cửa sổ, S4_K16 trượt 3 cửa sổ. Mỗi tổ hợp dùng chính sách được chọn riêng trên tập phát triển. S4_K48 có regret thấp nhất trong nhóm đạt trên mẫu, 0,6382, và đòi hỏi biết toàn bộ khoản chi cùng một nửa số đơn. Giữ S3_K12 làm phương án chính như đã khóa.

## Cách chọn và giới hạn

- Khóa chính sách ở commit `7e5fdeb` trước khi kiểm định seed 111001–111020. Mỗi chuỗi có 720 ngày, 96 giao dịch/ngày. Chấm 240 ngày cuối, cửa sổ 30 ngày trượt một ngày, không nối các chuỗi. Phải có tối đa một ngày thiếu mỗi cửa sổ và regret trung bình thấp hơn MSE. Regret là phần chi phí vượt mức tối ưu biết trước chia cho giá trị lớn hơn giữa 1 và chi phí tối ưu đó.
- Trên 25 chuỗi phát triển, thử [1.400 tổ hợp](results/search.csv) cho lịch chi và [35 cấu hình](results/original.csv) cho lịch gốc. [Bảng lựa chọn](results/frontier.csv) dùng ngưỡng thiếu lặp ước tính và kết quả phát triển. S3_K12 là mức K nhỏ nhất tại S=3 vượt mốc tiết kiệm 10% khi phát triển. BOOK lấy chính sách S0_K24 đã khóa.
- Bộ lọc Kalman V10 được cập nhật bằng trung bình log các đơn đã chốt. Ước lượng thực thu từ giá trị gộp bằng tỷ lệ học trên 360 ngày đầu của các chuỗi phát triển. Chỉ tính phân phối cho số đơn còn lại, tránh cộng hai lần. Mức cơ sở tối thiểu hóa regret kỳ vọng cộng chi phí bảo vệ sau lần thiếu, nội suy giá trị tiếp diễn V9 theo trạng thái khối lượng ước tính khi thiếu. Trong 29 ngày sau mỗi lần thiếu, thêm phạt xác suất thiếu lặp. Đây là xấp xỉ một bước với giá trị tiếp diễn cũ.
- Sổ gốc không có dấu thời gian đặt hàng sớm. Mô phỏng giả định giá trị gộp của K vị trí đầu trong lô đã chốt từ hôm trước. Dùng cách này trên dữ liệu thật khi chưa xác minh thời điểm sẽ làm rò rỉ tương lai. Trước khi triển khai cần xác thực chứng từ đặt hàng, lịch chi đã duyệt, thời gian khả dụng, tỷ lệ hủy và thay đổi số tiền.
- Khoảng 95% dùng bootstrap 10.000 lần theo cặp chuỗi, chưa hiệu chỉnh nhiều so sánh. Các cửa sổ chồng lấn. Chỉ có 20 chuỗi từ cùng bộ sinh. V11 dùng tham số gộp nhiều chuỗi, MSE học riêng từng chuỗi. Mô hình xấp xỉ độ phân tán của khoản thu chưa biết và bỏ qua nhiễu phí trên đơn đã chốt. Chưa kiểm định dữ liệu thật, trễ thanh toán hoặc thay đổi chế độ. Nghiên cứu này không tách riêng đóng góp của SPO+ và không bảo đảm các cửa sổ tương lai sẽ đạt.

## Tái lập

Từ thư mục gốc sau khi cài [phụ thuộc](../requirements.txt), chọn thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v11/run.sh reruns/v11
```

Có thể kiểm toán chi phí và cửa sổ rồi dựng dashboard trực tiếp từ nhật ký bằng Python và NumPy.

```sh
python3 -m v11.audit v11/results/test
python3 -m v11.report v11/results/test
```

Chạy `python3 -m v11.recheck v11/results/test` với môi trường dự án để sinh lại dòng tiền và so từng quyết định của 42 chính sách V11. Lệnh này không huấn luyện lại các đối chứng. [Manifest gốc](results/test/original/manifest.json) và [manifest lịch chi](results/test/scheduled/manifest.json) ghi commit, tham số, seed và SHA-256.
