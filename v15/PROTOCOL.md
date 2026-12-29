# V15 · Kiểm định từ SAFE

## Dữ liệu và tiêu chí

Giữ [tám kịch bản V13](../v13/PROTOCOL.md), chi phí, oracle và [cách chấm V14](../v14/PROTOCOL.md). Không thay đổi đơn vị hay mốc MSE. Chỉ lấy tối đa 12 vị trí đầu trong 96 đơn và 3 khoản chi đầu trong 4 khoản. Không thay đơn bị trễ. Các đặc trưng về hủy, điều chỉnh và doanh thu thực nhận chỉ cập nhật sau khi chốt ngày. Không chọn chính sách theo kịch bản. Giới hạn vốn nguyên 0–65 triệu đồng.

Dùng 25 chuỗi phát triển cũ và 50 chuỗi kiểm định V14 đã công bố để phát triển V15. Đọc mốc MSE lịch sử từ các bảng đã kiểm tra. Tạo riêng 100 chuỗi mới 151001–151100 và hai mốc MSE song song với phát triển, không đọc kết quả mới để chọn chính sách. Chỉ chấm V15 sau khi khóa. Mỗi chuỗi có 720 ngày, chấm 240 ngày cuối. Mọi phương án trên cùng chuỗi và kịch bản dùng chung nhu cầu. Đối chứng gồm SAFE, V14, MSE và MSE_INFO.

V15 phải đạt cả ba tiêu chí **riêng trong từng kịch bản** để được tính là đạt toàn bộ.

1. Regret chuẩn hóa trung bình thấp hơn MSE gốc.
2. Chi phí bình quân thấp hơn MSE gốc. Chi phí bằng dự phòng cộng 12 lần phần thiếu. Regret ngày bằng chênh lệch chi phí với nghiệm tối ưu biết trước chia cho số lớn hơn giữa 1 và chi phí tối ưu.
3. Mọi cửa sổ trượt 30 ngày có tối đa một ngày thiếu. Dịch từng ngày, không nối chuỗi hoặc đặt lại sau huấn luyện. Tính cả ngày thiếu khi đang được bảo vệ. Mỗi kịch bản có 21.100 cửa sổ.

Khoảng 95% lấy 10.000 mẫu bootstrap theo cặp chuỗi với seed 151234. Khi gộp, lấy trung bình tám kịch bản cho từng chuỗi trước khi lấy mẫu. Các ước lượng điểm quyết định đạt hay không. Báo cáo riêng độ bất định, không hiệu chỉnh đa kiểm định.

## Phát triển

Kế thừa cách ước lượng phân phối của SAFE. Dùng lịch sử dài khi ổn định, phản ứng nhanh khi đồng thời thay đổi tỷ lệ trễ và phương sai điều chỉnh. Bổ sung hiệp phương sai khi các đơn có thể bị hủy cùng nhà bán. Các ước lượng chỉ dùng lịch sử đã chốt và tình trạng nhận tin đầu ngày.

Dự phòng cơ sở tối thiểu hóa tổng của (1 − α) lần regret kỳ vọng, α lần chi phí kỳ vọng chia 20 và xác suất thiếu nhân B × h × (1 + s × (1 − h)) / 20. h là số ngày kiểm định còn lại sau ngày quyết định, chặn ở 29 rồi chia 29. Đây là xấp xỉ giá của việc kích hoạt bảo vệ, phụ thuộc mốc kết thúc đã biết. Trong 29 ngày sau mỗi lần thiếu, lấy mức lớn hơn giữa cơ sở và phân vị bảo vệ, chặn ở 65. Ngưỡng có thể cố định hoặc nội suy theo thang log từ cường độ điều chỉnh và dấu hiệu hủy theo nhóm.

So sánh 2.520 cấu hình [ngưỡng cố định](results/search.csv) và 2.240 cấu hình [thay đổi theo biến động](results/adaptive.csv). Loại cấu hình có cửa sổ lỗi trên tập phát triển. Mỗi kịch bản tính tổng xác suất thiếu dự báo trong ngày bảo vệ chia số chuỗi. Kế thừa giới hạn 0,003 của SAFE cho V15. Đây là chỉ báo lựa chọn, không phải bảo đảm rủi ro. TIGHT, FLEX, EDGE có giới hạn 0,0005, 0,008 và 0,02. Không đổi phương án chính sau khi kiểm định.

Gọi ΔC, ΔR là chênh lệch chi phí và regret so với MSE. Đặt D = max(ΔC, 23 × ΔR) cho từng kịch bản. Hệ số 23 quy đổi hai thang đo khi xếp hạng. Tối thiểu hóa max(D) + 0,7 × trung bình(D) + 0,3 × trung bình(ΔC) trên tám kịch bản. [Cấu hình khóa](results/frozen.json) của V15 dùng α = 0,95, B = 165, s = 0,55, ngưỡng cố định 0,00008.
