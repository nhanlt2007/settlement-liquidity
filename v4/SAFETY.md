# Kiểm tra độ nhạy cuối cùng

Ở đợt hai, V4 thiếu 0,04738 triệu đồng vào ngày 11/09/2025, cách ngày 29/08/2025 đúng 13 ngày ở seed 47002. Cả 17 cửa sổ chứa cặp ngày này đều tính là không đạt. Giữ nguyên tất cả kết quả trước.

Đánh giá riêng trên toàn bộ seed 48001–48010. Không chọn lại tham số. V4_PLUS cộng một bước lưới 1 triệu đồng vào mức bảo vệ V4, giữ mức cơ sở và trần vốn cũ. Cách này tác động vào độ an toàn khi đã có một lần thiếu trong 29 ngày trước. Đây là một giả thuyết sau khi đã xem đợt hai nên chỉ đánh giá trên bộ thứ ba. Chạy cùng phép thử cho DP, CAP, MIN và CAP_LOW để so sánh. Mỗi chính sách có bộ đếm riêng. V4_PLUS là đối tượng đánh giá chính của đợt ba. Báo cáo cả ba đợt độc lập, không chọn kết quả đẹp nhất làm kết quả chung. Giữ điều kiện đồng thời regret thấp hơn MSE gốc và không có cửa sổ trượt nào thiếu từ hai ngày trở lên. Đây là đợt cuối, dù đạt hay không.
