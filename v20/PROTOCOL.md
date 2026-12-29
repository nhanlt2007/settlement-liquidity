# V20 · Tỷ lệ giảm dự phòng theo trạng thái rủi ro

## Mục tiêu và kiểm định

Một chính sách V20, không nhận tên kịch bản hay seed, phải đạt đồng thời ba tiêu chí ở từng kịch bản. Chi phí và regret trung bình đều thấp hơn MSE gốc trên cùng chuỗi. Mỗi cửa sổ trượt 30 ngày có tỷ lệ thiếu vốn dưới 5%, tức tối đa một ngày thiếu. Một cửa sổ có hai lần thiếu cũng làm kịch bản đó không đạt. Mục tiêu tổng thể yêu cầu đủ 8/8 kịch bản.

Chọn q nguyên trong khoảng 0–65 triệu đồng trước khi biết nhu cầu y. Chi phí C = q + 12 max(y − q, 0). Gọi O là chi phí nhỏ nhất khi biết y trên cùng lưới. Regret R = (C − O) / max(1, O). Thiếu vốn khi y > q. Chấm 240 ngày cuối trong 720 ngày, bước trượt một ngày. Bắt đầu chấm với trạng thái trống và giữ liên tục qua các mốc tái huấn luyện. Không nối hai chuỗi.

## Quyết định

Giữ dự báo MOMENT, mức cơ sở b và mức bảo vệ g ≥ b của HYBRID từ V19. Dùng tối đa 12 đơn và 3 khoản chi báo trước, không lấy đơn bù khi thiếu. Khi đã thiếu trong 29 ngày trước đó, chọn b + round((1 − d/100) × (g − b)), làm tròn đến triệu gần nhất, 0,5 làm tròn lên. Mỗi lần thiếu lặp bắt đầu lại 29 ngày bảo vệ. Trên các ngày khác chọn b.

Bảng tỷ lệ giảm d chia theo 108 trạng thái có thể quan sát trước quyết định, dùng chung cho cả tám kịch bản.

- Sáu nhóm ưu tiên lần lượt là mất toàn bộ tin, hủy theo cụm, xác suất sốc trên 0,1, chỉ số nhiễu trên 0,5, tỷ lệ tin thiếu từ 33% và nhóm còn lại.
- Hai giai đoạn gồm 24 ngày đầu và 5 ngày cuối sau lần thiếu.
- Ba khoảng xác suất dự báo thiếu khi giữ max(0, g − 1), với hai mốc 0,000025 và 0,000060.
- Ba khoảng mức cơ sở với mốc 28 và 35 triệu. Giá trị đúng tại các mốc xác suất hoặc mức cơ sở thuộc khoảng thấp hơn.

## Phát triển và quy hoạch nguyên

Dùng 770 chuỗi cũ từ V16, V16G, V17, V18, V19. Gộp mốc MSE theo số chuỗi từng đợt. Ở mỗi trạng thái thử mức giảm nguyên 0–80%. HYBRID không thiếu lặp trên mẫu phát triển. Do mức cơ sở cố định, mọi phương án không thiếu lặp có cùng lịch bảo vệ. Chi phí và regret tiết kiệm tại các ngày bảo vệ cộng được chính xác theo trạng thái. Loại mọi mức giảm gây thiếu lặp trước khi tối ưu. Phát lại toàn bộ quyết định theo thời gian để kiểm tra giả định và số liệu.

Quy hoạch nguyên chọn một mức giảm cho mỗi trạng thái. Hàm mục tiêu là giá trị lớn nhất trong 16 chênh lệch gồm ΔC và 23 ΔR của tám kịch bản, cộng trung bình của 16 chênh lệch. Hệ số 23 quy đổi thang đo như các phiên bản trước. V20 giới hạn mức giảm 35%, không giảm ở nhóm dưới 250 ngày bảo vệ, giới hạn tổng phần tăng xác suất thiếu dự báo trên toàn bộ ngày bảo vệ ở mức 1,5. Đây là ngân sách rủi ro mô hình bổ sung so với HYBRID, không phải giới hạn tần suất thiếu vốn thực tế.

Đối chứng gồm MSE gốc, V19 đã khóa, HYBRID, STRICT (ngân sách 0,5), RELAX (5), POOL (gộp ba khoảng cơ sở), LIMIT (mức giảm lớn nhất không thiếu lặp ở mỗi trạng thái trên mẫu phát triển, tối đa 80%, nhóm trống giữ nguyên), FLAT (mức giảm đồng loạt lớn nhất không thiếu lặp) và ECON (giảm đồng loạt 60% để đo đánh đổi). Giữ nguyên phương án chính sau khi chấm.

## Kiểm định độc lập

Tạo trước 240 chuỗi mô phỏng mới, seed 201001–201240, và dự báo MSE gốc. Khóa chính sách trước khi chạy các phương án và chấm mẫu mới. Mỗi kịch bản có 50.640 cửa sổ trên mỗi phương pháp. Đếm trực tiếp từng cửa sổ. Dùng 10.000 lượt bootstrap ghép cặp theo chuỗi, seed 201234, để tính khoảng percentile 95% cho chênh lệch tuyệt đối. Khi gộp, lấy trung bình các kịch bản cùng chuỗi trước. Các khoảng riêng lẻ chưa hiệu chỉnh nhiều so sánh.
