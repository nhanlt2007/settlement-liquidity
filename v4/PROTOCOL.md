# Kiểm định V4

Khóa trước khi chạy 10 chuỗi 46001–46010. Đây là dữ liệu mô phỏng mới trên cùng bộ sinh, không phải dữ liệu quyết toán thật. 25 chuỗi cũ chỉ dùng phát triển, gồm 41001–41005, 42001–42005, 43001–43005 và 44001–44010. Dùng 360 ngày đầu mỗi chuỗi phát triển để ước lượng quan hệ tiền vào và tiền ra, dùng 240 ngày cuối để chọn chính sách. Không cập nhật chính sách theo kết quả xác nhận.

## Tiêu chí

Đối chứng chính là MSE gốc giữ nguyên. Phương pháp chính V4 chỉ đạt đồng thời khi regret trung bình thấp hơn MSE và mọi cửa sổ 30 ngày có tối đa một ngày thiếu vốn. Mỗi chuỗi có 240 quyết định, 211 cửa sổ hoàn chỉnh. Không ghép các chuỗi, không bỏ ngày hay khởi động lại bộ đếm khi đổi kỳ. Giữ lưới 0–65 triệu đồng, chi phí dự phòng 1, phạt thiếu 12 và sàn mẫu số 1. Báo cáo tất cả các ứng viên đã chốt, cả khi thất bại.

## Cách chọn mức vốn

Dự báo phân phối tiền thu trên thang log từ bốn ngày trước và chu kỳ tuần, dự báo tiền chi theo chu kỳ tuần. Giả định hai phần dư độc lập, lần lượt theo phân phối chuẩn trên thang log và thang gốc. Kết hợp trung tâm với dự báo điểm V2. Mỗi ngày tính xấp xỉ chi phí kỳ vọng đã chuẩn hóa cho 66 mức dự phòng, cộng hệ số phạt nhân xác suất thiếu. Hệ số này dùng để chọn quyết định, không cộng vào chi phí báo cáo. Tính tích phân theo Gauss–Hermite và chia nhỏ mỗi khoảng một triệu đồng tại điểm gãy của chi phí tối ưu.

Sau khi thiếu, số ngày còn bảo vệ là 29. Giảm một đơn vị qua mỗi ngày không thiếu. Nếu thiếu lần nữa, vẫn ghi nhận mọi cửa sổ vi phạm và đặt lại 29. Chia 29 ngày thành 5 nhóm theo số ngày còn lại gồm 1–6, 7–12, 13–18, 19–24 và 25–29. Các hướng thử gồm hệ số cố định, giảm dần, tăng dần và quy hoạch động xấp xỉ trên trạng thái này. Quy hoạch động coi dự báo ngày tiếp theo là một mẫu độc lập từ tập phát triển.

## Các phương án đã chốt

- V4 tối thiểu hóa regret phát triển với 0 cửa sổ lỗi và tổng xác suất thiếu lần hai ước tính không quá 0,20 trên 2.400 ngày quy đổi. Đây là mức sàng lọc mô hình, không phải bảo đảm.
- ADAPT chọn hệ số thay đổi theo thời gian có regret thấp nhất khi không có cửa sổ lỗi trên tập phát triển. DP dùng quy hoạch động với cùng điều kiện.
- LOW tối thiểu hóa số cửa sổ lỗi trong các cấu hình có regret phát triển thấp hơn MSE. MIN chỉ tối thiểu hóa regret. Mọi ứng viên chính dùng trọng số V2 dương.
- GUARD_ONLY giữ nguyên mức cơ sở V3, thay bộ đệm sau lần thiếu. BASE_ONLY thay mức cơ sở và giữ bộ đệm V3. Cả hai luôn giữ ít nhất mức cơ sở. MATCHED thay riêng dự báo V2 của V4 bằng dự báo điểm MSE2.
- MSE, MSE2, V2 và V3 là đối chứng gốc. V3 là BLEND. Tất cả chấm theo diễn biến riêng. Chi phí phần đệm là mức vốn chọn trừ mức cơ sở của cùng phương án. Báo cáo thêm mức dự phòng trên chính những ngày V3 đang bảo vệ, giữ cố định trạng thái V3 để tách tác động lựa chọn ngày.

Chênh lệch regret có khoảng bootstrap phân vị 95% ghép cặp theo 10 chuỗi, lấy mẫu lại 10.000 lần với seed 904. Không dùng 2.110 cửa sổ chồng lấn làm mẫu độc lập. Chỉ đánh giá kịch bản chuẩn.
