# Giao thức V6

**Thành công** đòi hỏi regret trung bình của V6 thấp hơn MSE gốc trên toàn bộ 4.800 ngày và không có cửa sổ nào có từ 2 lần thiếu vốn trở lên. Dùng 20 chuỗi mới, seed 61001–61020, 720 ngày mỗi chuỗi, lấy 240 ngày cuối. Có 211 cửa sổ 30 ngày liên tiếp trên mỗi chuỗi. Không ghép các chuỗi. Báo cáo mọi seed, kể cả trường hợp bất lợi. Bootstrap chênh lệch theo cặp của 20 chuỗi 10.000 lần, seed 61234, phân vị 2,5% và 97,5%.

Chỉ dùng lịch thu gốc. MSE lấy từ policy.evaluate. V5 chạy lại từ cấu hình khóa của V5. Giữ lưới q nguyên từ 0 đến 65 triệu, chi phí q + 12 max(y−q,0), regret ngày bằng chi phí vượt tối ưu chia cho max(1, chi phí tối ưu). Dự báo vào cuối ngày trước. Khi y > q, bảo vệ trong 29 ngày tiếp theo. Một lần thiếu mới khởi động lại 29 ngày, không xóa khi tái huấn luyện.

## Lựa chọn trước kiểm định

25 chuỗi phát triển như V5, 6.000 ngày đánh giá. Giữ dự báo V5. Trong thời gian bảo vệ, chọn mức vốn tối thiểu hóa tổn thất chuẩn hóa kỳ vọng cộng giá phạt nhân xác suất thiếu. Giá bằng h × exp(−d × min(1, P(y ≤ 5)/0,2) + s × k/2), k từ −2 đến 2 theo năm nhóm số ngày còn lại. Chặn dưới bằng vốn cơ sở. Chỉ dùng xác suất dự báo. Nhu cầu thực tế ≤ 5 triệu chỉ dùng để phân tích sau kiểm định.

Thử 18 cấu hình cơ sở, 14 giá h, 7 hệ số d và 5 độ dốc s. Chọn theo thay đổi tổn thất kỳ vọng so với V5 trên các trạng thái được phát lại, dùng regret thực tế để phá hòa. Chỉ báo rủi ro bằng tổng xác suất dự báo thiếu trên ngày bảo vệ, quy về 2.400 ngày để so với V5. Đây không phải giới hạn số lỗi thực tế.

| Tên | Cách chọn |
|---|---|
| V6 | Cơ sở V5, d > 0, không có cửa sổ lỗi phát triển, chỉ báo ≤ 0,50 |
| STRICT | Như V6, chỉ báo ≤ 0,20 |
| FLAT | Như V6, thay điều kiện d > 0 bằng d = s = 0 |
| LEAN | Như V6, bỏ trần chỉ báo |
| JOINT | Như V6, đổi cả cơ sở |
| COST | Tối thiểu hóa tổn thất kỳ vọng trên toàn lưới không lọc rủi ro |
| NO_DISCOUNT | Tắt riêng điều chỉnh theo xác suất nhu cầu thấp của V6 |
| BASE | Vốn cơ sở V5, không bảo vệ |

Phân tích phụ so sánh phần vốn tăng thêm, số lần thiếu tiếp theo, regret trên ngày nhu cầu thấp và chi phí trung bình. Mọi phân tích phụ đều giữ nguyên tên mô hình chính. Kết quả chỉ áp dụng cho mô phỏng này.
