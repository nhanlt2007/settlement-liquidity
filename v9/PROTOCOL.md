# Giao thức V9 trước kiểm định

**Tiêu chí chính** là V9 có regret bình quân nhỏ hơn MSE gốc trên cùng 4.800 ngày và tất cả 4.220 cửa sổ 30 ngày có tối đa một ngày thiếu vốn. Thiếu khi y > q. Mỗi cửa sổ trượt một ngày. Mỗi chuỗi có 211 cửa sổ đầy đủ, kể cả qua lúc huấn luyện lại. Không ghép các chuỗi.

Giữ lịch thu, mã MSE của policy.evaluate và lưới vốn nguyên từ 0 đến 65 triệu đồng. Chi phí q + 12 max(y−q,0), regret ngày bằng chi phí vượt tối ưu chia cho max(1, chi phí tối ưu). Ra quyết định trước một ngày. Dùng 20 chuỗi mới 91001–91020, mỗi chuỗi 720 ngày, 96 giao dịch mỗi ngày, chấm 240 ngày cuối. Không chọn lại phương án sau kiểm định. Bootstrap chênh lệch V9 trừ từng phương án theo 20 cặp chuỗi, 10.000 lần với seed 91234. Đo thêm Brier score và tổng xác suất thiếu lặp lại trong những ngày đã thiếu ít nhất một lần trong 29 ngày trước.

## Mô hình và giới hạn

Mỗi chuỗi bắt đầu kiểm định ở d = 0. Nếu thiếu, ngày sau d = 29, nếu đủ thì d giảm về 0. Một chuỗi có cửa sổ lỗi khi và chỉ khi có lần thiếu lúc d > 0. Dùng phân phối dự báo V5, mô hình chuyển quy mô và phụ thuộc Gaussian V7. Xấp xỉ bằng 49 mức quy mô, phân phối ban đầu dừng, 7 pha tuần và 30 trạng thái d. Chia mỗi khoảng nhu cầu một triệu thành 12 ô có điểm cắt tại 1/12, tách khối tại 0 và gán phần trên 65 về 66. Tính chi phí kỳ vọng cho từng hành động. Khi phát lại trên sổ mô phỏng, dùng dự báo liên tục tại ngày hiện tại, nhãn thực của bộ sinh và chi phí gốc, không làm tròn nhu cầu theo mô hình.

Gọi R là tổng regret 240 ngày, F là biến cố có ít nhất một cửa sổ lỗi. Tính J(λ) = min E[R + λ 1(F)] bằng quy hoạch động. Sau lần lỗi đầu tiên, riêng bài toán tính cận cho phép tối thiểu hóa regret từng ngày mà không phạt thêm. Với P(F) ≤ b, cận dưới của regret trung bình là max trên λ đã thử của (J(λ) − λ b)/240. Cận trên là regret kỳ vọng nhỏ nhất trong chính sách đã thử đáp ứng b theo mô hình. Khi đánh giá chính sách và chạy ngoài mẫu, luôn khởi động lại bảo vệ sau mỗi lần thiếu, kể cả sau lỗi đầu tiên. Cũng giải bài toán phạt mọi lần thiếu lặp lại. Chỉ J của bài toán phạt lần đầu dùng cho cận dưới xác suất.

Các cận chỉ đúng trong mô hình rời rạc đã giả định. Chúng không phải cận phổ quát cho bộ sinh, MSE hay mọi mô hình sử dụng dữ liệu quá khứ. Đo độ nhạy theo số nút, độ phân tán và tương quan. So sánh với MSE phát triển là mốc định hướng. Không dùng nhãn kiểm định để chọn ngưỡng.

## Chọn chính sách

Thử 49 giá phạt cho mỗi mục tiêu. Các chỉ số mô hình được tính theo phân phối chuyển trạng thái, kết quả phát triển dùng lại 25 chuỗi, mỗi chuỗi 240 ngày. Chọn V9 theo regret kỳ vọng thấp nhất trong nhóm không lỗi phát triển và có xác suất lỗi mỗi chuỗi tối đa 1 − 0,95^(1/20). Đây là lựa chọn thiết kế để nhắm tới xác suất 95% không lỗi trên 20 chuỗi độc lập theo mô hình. Tiêu chí thực nghiệm vẫn yêu cầu từng cửa sổ dưới 5%.

CAUTIOUS và BALANCED dùng trần xác suất lỗi mỗi chuỗi lần lượt 0,001 và 0,025. LEAN chỉ yêu cầu không lỗi phát triển. COMPROMISE chỉ áp trần 0,15. EDGE chọn rủi ro mô hình thấp nhất trong nhóm vượt MSE phát triển. COST tối thiểu hóa regret kỳ vọng không lọc rủi ro. ALTERNATE thay mục tiêu phạt với cùng giá V9. BASE_DP ghép cơ sở V9 và bảo vệ V8. GUARD_DP ghép cơ sở V8 và bảo vệ V9. Mức bảo vệ khi ghép không dưới mức cơ sở. Chạy lại MSE, V7 và V8 trên cùng dữ liệu.
