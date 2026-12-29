# Kiểm định bổ sung V22G

Đợt đầu V22 có 5 cửa sổ lỗi cùng xuất phát từ một cặp thiếu vốn cách nhau 25 ngày. Hiệu chỉnh toàn phần cũng dự báo 505,04 lần vượt tại ngưỡng gốc 0,1%, trong khi ghi nhận 421 lần. Sau khi xem kết quả này, xây V22G như thí nghiệm riêng. Giữ nguyên mọi kết quả V22. Đã tạo dữ liệu và huấn luyện hai mốc MSE trước khi khóa. Không chọn lại chính sách theo kết quả đợt hai.

- Mẫu mới gồm 320 chuỗi, seed 222001–222320, tách khỏi đợt đầu và dữ liệu phát triển. Giữ tám kịch bản, điều kiện thắng, chỉ số và bootstrap của [giao thức chính](PROTOCOL.md). So sánh V22G với MSE, MSE_INFO, V21 và V22. Tính lại hai điểm đánh giá xác suất trên chín ngưỡng cố định. Phần đối soát chứng từ dùng chung phép đo độc lập của đợt đầu.
- Giữ 65% hệ số hiệu chỉnh log cho nhóm hủy cụm và 25% cho các nhóm khác. Dùng bảng thống kê đã học của V22, giải lại Bellman với β = 0,38 và λ = 25.000. Đây là xấp xỉ chuyển giao vì phân phối sau khi giảm hệ số khác phân phối dùng để lập bảng.
- Với nhóm chuyển trạng thái hoặc mất tin theo phân nhóm Bellman, đặt trần xác suất 0,000002 khi còn 1–10 ngày bảo vệ và 0,000004 khi còn 11–29 ngày. Các nhóm khác lần lượt dùng 0,000004 và 0,000009. Không thay đổi trần vốn, quy tắc đánh dấu thiếu, chi phí hoặc định nghĩa regret.
