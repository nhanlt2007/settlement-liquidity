# V18 · Kiểm định sàn dự phòng theo rủi ro

## Tiêu chí chính

Chấm **một chính sách V18** trên từng kịch bản. Yêu cầu đồng thời cả chi phí trung bình và regret trung bình thấp hơn MSE gốc, mọi cửa sổ có tỷ lệ thiếu vốn dưới 5%. Cửa sổ dài 30 ngày, bước 1 ngày, chỉ được thiếu tối đa 1 ngày. Một cửa sổ lỗi cũng làm kịch bản đó không đạt. Kết luận chung cần đủ 8/8. Không chọn lại cấu hình sau khi mở kết quả kiểm định.

Với nhu cầu y và dự phòng q nguyên từ 0 đến 65 triệu đồng, chi phí C = q + 12 max(0, y − q). Chi phí O là giá trị nhỏ nhất trên cùng lưới khi biết trước y. Regret R = (C − O) / max(1, O). Thiếu vốn khi y > q. Báo cả mức chênh và tỷ lệ thay đổi của trung bình.

## Chính sách và nguồn thông tin

Kế thừa giao diện V13, tối đa 12 đơn và 3 khoản chi trước lúc quyết định, giữ nguyên tin thiếu. Trạng thái thị trường và tần suất hủy chỉ dùng lịch sử đã chốt và độ đầy đủ của thông báo hiện tại. Tên kịch bản, seed, mã nhà bán tương lai và kết quả quyết toán cùng ngày không đi vào chính sách.

- Tách đuôi xác suất P(y > q) khi có sốc và khi bình thường, sau đó lấy trung bình theo xác suất chuyển trạng thái của bộ lọc V16. Khi nhận diện hủy theo cụm, tích phân theo 0–8 nhà bán bị hủy với trọng số nhị thức. Mô hình dùng giả định của bộ sinh về nhiễu, xác suất hủy và cách phân bổ nhà bán. Các phân phối có điều kiện vẫn là xấp xỉ.
- Tìm mức cơ sở bằng chi phí kỳ vọng xấp xỉ cộng giá kích hoạt bảo vệ nhân với xác suất thiếu vốn. Giá thay đổi theo độ rộng phân phối, nhu cầu và số ngày còn lại.
- Nếu thiếu vốn, 29 ngày tiếp theo giữ ít nhất mức sàn. Chọn q nhỏ nhất có xác suất đuôi dưới hoặc bằng hạn mức, chặn ở 65 và ghi nhận nếu không đáp ứng được. Hạn mức điều chỉnh theo nhiễu, cụm hủy, nhu cầu, bất định chuyển trạng thái và tỷ lệ tin thiếu. Một số cấu hình siết thêm 5 ngày cuối. Thiếu lặp khởi động lại đủ 29 ngày.

## Phát triển và khóa tham số

Dùng 390 chuỗi cũ của V16, V16G, V17. Mốc MSE từ báo cáo ba đợt, lấy trung bình theo số chuỗi 120, 120, 150. Hai lưới gồm 4.704 và 5.760 cấu hình. Đối chiếu biến thể được chọn bằng phát lại tuần tự trên cả tám kịch bản. Mọi chỉ số phát triển là trong mẫu.

V18 yêu cầu không có lần thiếu lặp và tổng xác suất thiếu dự báo trên mọi ngày bảo vệ của toàn bộ mẫu phát triển tối đa 1. Đây là tiêu chí thận trọng bổ sung để tránh chọn cấu hình có rủi ro dự kiến cao do may mắn trong mẫu. Ưu tiên số kịch bản đạt, rồi tối thiểu hóa max(D) + 0,7 mean(D) + 0,3 mean(ΔC) với D = max(ΔC, 23 ΔR), sau đó ưu tiên tổng xác suất nhỏ hơn. Hệ số 23 quy đổi thang đo theo V17.

Đối chứng gồm MSE gốc, V17 đã khóa, STRICT (giới hạn tổng xác suất 0,25), BEST (bỏ giới hạn tổng xác suất, vẫn không thiếu lặp), BAL (điểm kinh tế tốt nhất khi cho phép tối đa 10 lần thiếu lặp trên tập phát triển), ECON (ít lần thiếu lặp nhất trong nhóm giảm cả hai chỉ số ở tám kịch bản, phá hòa bằng điểm kinh tế), FLAT (cố định hạn mức sàn của V18), MOMENT (thay phân phối hỗn hợp bằng dự báo V16, giữ các tham số V18).

## Mẫu kiểm định

Tạo trước 180 chuỗi mô phỏng mới, seed 181001–181180 và mốc MSE theo quy trình cũ. Khóa cấu hình trước khi chạy chính sách và chấm điểm trên mẫu này. Mỗi chuỗi có 720 ngày, chấm 240 ngày cuối. Bắt đầu chấm với trạng thái trống, duy trì liên tục qua các kỳ tái huấn luyện, không nối hai chuỗi. Mỗi kịch bản có 37.980 cửa sổ trên mỗi phương pháp.

Khoảng percentile 95% cho chênh lệch tuyệt đối dùng 10.000 lần bootstrap ghép cặp theo chuỗi (seed 181234). Khi gộp, lấy trung bình các kịch bản trong cùng chuỗi trước. Khoảng riêng lẻ chưa hiệu chỉnh đa so sánh. Đếm trực tiếp mọi cửa sổ vì các cửa sổ chồng lấn.
