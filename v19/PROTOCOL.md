# V19 · BEST kết hợp dự báo MOMENT

## Tiêu chí

Một chính sách duy nhất phải đạt đồng thời ba mục tiêu trong từng kịch bản. Chi phí trung bình và regret trung bình đều thấp hơn MSE gốc trên cùng mẫu. Tỷ lệ thiếu vốn trong **từng** cửa sổ trượt 30 ngày phải dưới 5%, tức tối đa một ngày thiếu. Một cửa sổ có hai ngày thiếu cũng làm kịch bản đó không đạt. Mục tiêu tổng thể yêu cầu đủ tám kịch bản. Không dùng kết quả kiểm định để chọn lại chính sách.

Với dự phòng q nguyên trong khoảng 0–65 triệu đồng và nhu cầu y, chi phí C = q + 12 max(y − q, 0). Gọi O là chi phí tối thiểu khi biết trước y trên cùng lưới. Regret R = (C − O) / max(1, O). Tính chênh lệch tuyệt đối và tỷ lệ thay đổi của trung bình so với MSE. Thiếu vốn khi y > q.

## Chính sách

- Giữ giao diện V13 với tối đa 12 đơn, 3 khoản chi báo trước. Giữ nguyên các ô thiếu. Dùng dự báo MOMENT của V18 trên lưới nguyên, cùng tín hiệu về biến động, hủy theo cụm và độ đầy đủ của chứng từ. Không dùng tên kịch bản, seed hay thông tin chốt sổ cùng ngày để quyết định.
- Kế thừa cách định giá rủi ro của BEST. Ước lượng chi phí phát sinh khi kích hoạt bảo vệ bằng chênh lệch chi phí dự báo giữa sàn tham chiếu 0,000018 và mức cơ sở tham chiếu (hệ số phạt kích hoạt 180). Lấy trung bình tối đa 28 ngày trước đó, cộng trọng số 7 ngày cho giá trị ban đầu 7,5 triệu và xác suất thiếu 0,009. Khởi tạo lại mỗi chuỗi.
- Ước lượng số ngày bảo vệ tăng thêm bằng tổng (1 − h)^j với j từ 0 đến min(29, số ngày còn lại) − 1. Đây là xấp xỉ theo xác suất thiếu h cố định. Kết hợp chi phí này với giá kích hoạt của BEST, điều chỉnh theo nhu cầu và độ rộng dự báo. Chọn mức cơ sở tối thiểu hóa chi phí kỳ vọng xấp xỉ cộng giá kích hoạt nhân xác suất thiếu.
- Sau mỗi lần thiếu, áp dụng sàn trong 29 ngày kế, kể cả qua ranh giới tái huấn luyện. Sàn là mức nguyên nhỏ nhất đáp ứng hạn mức xác suất đuôi có điều kiện, chặn tại 65 và báo cáo khi chạm trần mà chưa đáp ứng. Hạn mức phụ thuộc nhiễu, hủy cụm, nhu cầu, tin thiếu, bất định chuyển trạng thái, độ rộng dự báo và giai đoạn cuối. Thiếu lặp khởi động lại 29 ngày.

## Phát triển

570 chuỗi của bốn đợt V16, V16G, V17, V18. MSE tham chiếu được gộp theo số chuỗi 120, 120, 150, 180. Hai lưới 6.160 và 4.320 cấu hình. Kiểm tra các cấu hình được chọn bằng phát lại tuần tự. Các số liệu này đều trong mẫu.

V19 chỉ xét chính sách không thiếu lặp và tổng xác suất thiếu dự báo của mọi ngày bảo vệ trên toàn bộ tập phát triển tối đa 1,5. Đây là bộ lọc thận trọng gần tương ứng với giới hạn 1 trên 390 chuỗi của V18. Xếp theo số kịch bản đạt, sau đó tối thiểu hóa max(D) + 0,7 mean(D) + 0,3 mean(ΔC) với D = max(ΔC, 23 ΔR). Phá hòa bằng tổng xác suất nhỏ hơn. Trọng số 23 giữ từ V17.

Đối chứng gồm MSE gốc, V18, BEST và MOMENT đã khóa, HYBRID (BEST với dự báo MOMENT, giữ nguyên tham số), STRICT (giới hạn tổng xác suất 0,5), OPEN (chỉ yêu cầu không thiếu lặp), BAL (điểm kinh tế tốt nhất khi cho phép tối đa 15 lần thiếu lặp), ECON (ít thiếu lặp nhất khi giảm cả hai chỉ số trong tám kịch bản, phá hòa bằng điểm kinh tế) và FIXED (thay giá kích hoạt lịch sử bằng thành phần cố định, giữ các hệ số khác của V19).

## Kiểm định độc lập

Tạo trước đúng 200 chuỗi mô phỏng mới, seed 191001–191200, cùng dự báo MSE gốc. Khóa cấu hình trước khi chạy các chính sách và chấm trên dữ liệu này. Mỗi chuỗi có 720 ngày, chấm 240 ngày cuối. Khởi đầu với trạng thái bảo vệ trống. Cửa sổ trượt bước 1 ngày và không nối hai chuỗi. Mỗi kịch bản có 42.200 cửa sổ mỗi phương pháp.

Dùng 10.000 lượt bootstrap ghép cặp theo chuỗi, seed 191234, lấy khoảng percentile 95% cho chênh lệch tuyệt đối. Gộp tám kịch bản trong từng chuỗi trước khi lấy mẫu lại. Các khoảng riêng lẻ chưa hiệu chỉnh đa so sánh. Đếm trực tiếp từng cửa sổ để kiểm định điều kiện an toàn.
