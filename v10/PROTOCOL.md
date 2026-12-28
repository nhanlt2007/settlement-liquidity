# Giao thức V10

## Quyết định trước kiểm định

Giữ nguyên bộ sinh, lịch thanh toán, cách tính chi phí và MSE trong policy.py. Dùng 25 chuỗi phát triển của V9. Mỗi chuỗi dùng 360 ngày đầu để khớp mô hình chung và 240 ngày cuối để lựa chọn. Bộ lọc nhận ngày t sau khi dự báo ngày t. Trạng thái ẩn thật, seed, nhãn lỗi và số liệu giao dịch ngày t không đi vào dự báo ngày t. Phí và thực thu của ngày đã đóng được giả định quan sát được. Mốc MSE phát triển lấy từ tệp đã khóa của V9.

Xếp hạng mô hình dự báo mới theo RPS trung bình trên 66 ngưỡng từ 0 đến 65 triệu. Mỗi ngày cộng bình phương sai số giữa xác suất thiếu và chỉ báo thiếu ở từng ngưỡng. Đối chứng gồm LEGACY của V9 và NET chỉ dùng tổng thu. Chọn trong SIZE (lọc trạng thái từ trung bình log giá trị đơn), MIX (thêm hỗn hợp ba Gaussian cho chênh lệch log thực thu) và bốn mức ridge (thêm chín đặc trưng trễ một ngày). Tên RIDGE là 100 lần hệ số phạt. So sánh cùng giá phạt và cùng giá trị tiếp diễn V9 ở V9, NET, SIZE, MIX, MICRO (ridge tốt nhất) và MATCHED (dự báo đã chọn). Có thể trùng phương án.

Giữ mô hình chuyển trạng thái V9 và quét 26 mức phạt cho hai cách phạt thiếu lặp. Phát lại từng chuỗi, tính regret kỳ vọng từ phân phối dự báo ở hành động đã chọn và cộng xác suất thiếu trong các ngày bảo vệ rồi chia 25. Đại lượng sau là chỉ báo số lần thiếu lặp trên mỗi chuỗi, phụ thuộc mô hình và lịch sử đã quan sát.

- V10 tối thiểu hóa regret kỳ vọng trong nhóm không trượt cửa sổ phát triển và chỉ báo tối đa 0,005. Nếu hòa, dùng regret thực nghiệm phát triển.
- BALANCED dùng ngưỡng 0,025. LEAN chỉ yêu cầu không trượt. COST bỏ cả hai điều kiện.
- EDGE tối thiểu hóa chỉ báo trong nhóm regret phát triển thấp hơn MSE gốc.

## Tiêu chí

Kiểm định một lần trên 20 chuỗi mô phỏng mới 101001–101020. Đánh giá chính V10 so với MSE trên cùng 4.800 ngày. Phải đồng thời có regret chuẩn hóa trung bình thấp hơn MSE và ít hơn 5% ngày thiếu vốn trong **từng** cửa sổ đủ 30 ngày. Mỗi chuỗi có 211 cửa sổ, trượt một ngày, tối đa một lần thiếu mỗi cửa sổ. Không nối các chuỗi. Không đặt lại trạng thái khi chuyển tháng. Giá trị dự phòng là số nguyên 0–65 triệu. Chi phí bằng dự phòng cộng 12 lần phần thiếu. Trừ chi phí tối thiểu khi biết nhu cầu rồi chia cho giá trị lớn hơn giữa 1 và chi phí tối thiểu này.

Báo cáo RMSE, độ lệch chuẩn sai số, RPS, regret và chênh lệch theo cặp chuỗi với 10.000 mẫu bootstrap, seed 101234. Các phương án khác là phân tích phụ, không chọn lại V10 trên kiểm định. Không giả định các cửa sổ độc lập. MSE chỉ có dự báo điểm. Xác suất thiếu lưu cạnh hành động MSE dùng phân phối V9 để chẩn đoán.
