# V14 · Giao thức kiểm định từ ECON

Giữ [thông tin và tám kịch bản V13](../v13/PROTOCOL.md). Mỗi ngày chỉ nhận tối đa 12/96 đơn gộp và 3/4 khoản chi, không thay thế tin trễ. Dùng lịch sử đã chốt để ước lượng hủy và điều chỉnh. Không dùng mã kịch bản, seed, số thực nhận hoặc kết quả cuối ngày để chọn dự phòng ngày đó. Khoản chi thứ tư không được báo trước.

## Quy tắc chọn trước kiểm định

Trên 25 chuỗi phát triển, dùng lưới vốn nguyên 0–65 triệu đồng. Với nhu cầu y và dự phòng q, chi phí C = q + 12 max(y − q, 0). Oracle O là chi phí nhỏ nhất trên cùng lưới. Regret ngày là (C − O) / max(1, O). Chi phí tuyệt đối báo cáo theo triệu đồng quy đổi mỗi ngày, bao gồm cả phạt thiếu. Hai chỉ số đều lấy trung bình ngày.

Kế thừa mô hình phân phối và giá trị tiếp diễn Bellman của ECON. Tối thiểu hóa (1 − α) E[regret] + α E[C]/20 + w × phạt tiếp diễn. Số 20 quy đổi thang đo. Xấp xỉ E[C] bằng tích phân hình thang của xác suất vượt mức. Chấm điểm bằng chi phí thực hiện chính xác. Sau ngày thiếu, lấy mức cao hơn giữa dự phòng cơ sở và mức bảo vệ trong 29 ngày. Nếu thiếu tiếp, khởi động lại 29 ngày và vẫn tính đủ cửa sổ lỗi.

- Lưới [giá phạt](results/search.csv) có 5.040 cấu hình. Lưới [ngưỡng xác suất](results/tail.csv) có 3.136 cấu hình. Lưới thứ hai chọn mức vốn nhỏ nhất có xác suất thiếu dự báo dưới hoặc bằng ngưỡng, chặn ở 65.
- Chỉ xét cấu hình không lỗi cửa sổ trên tập phát triển. Tổng xác suất thiếu dự báo trong các ngày bảo vệ chia số chuỗi tối đa 0,008 ở từng kịch bản. Đây là tiêu chí sàng lọc của V13, không bảo đảm xác suất thực tế.
- Gọi ΔC và ΔR là chênh lệch chi phí và regret so với MSE trong từng kịch bản. Tối thiểu hóa ΔC chuẩn + trung bình ΔC + lớn nhất ΔC + 3 × trung bình ΔR. Đặt riêng trọng số cho kịch bản chính. SAFE và LEAN dùng giới hạn 0,003 và 0,012. So sánh thêm V13, ECON, MSE gốc và MSE_INFO.
- [Cấu hình chính V14](results/frozen.json) dùng hiệu chỉnh đầy đủ, α = 1, w = 0,45 và ngưỡng bảo vệ 0,0002. Không chọn lại sau kiểm định.

## Kiểm định

50 seed mới 141001–141050, 720 ngày mỗi chuỗi, chấm 240 ngày cuối. Khâu tạo dữ liệu và hai mốc MSE chạy riêng song song với phát triển. Không xem kết quả kiểm định trước khi khóa. Mọi phương án cùng seed và kịch bản dùng cùng đường nhu cầu. Đối chiếu chính ở standard. Chỉ tính đạt trọn vẹn khi **trong từng kịch bản**, regret và chi phí trung bình đều thấp hơn MSE gốc và tất cả 10.550 cửa sổ trượt 30 ngày đều dưới 5% ngày thiếu. Dịch từng ngày, không nối chuỗi, không đặt lại ở ngày huấn luyện lại. Bootstrap 10.000 lần theo cặp chuỗi, seed 141234, khoảng 95% cho chênh lệch từng chỉ số, không hiệu chỉnh đa kiểm định.
