# V16 · Kiểm định chi phí bảo vệ sau lần thiếu vốn

## Mục tiêu đã khóa

Giữ [tám kịch bản V13](../v13/PROTOCOL.md), mốc MSE gốc và [cách chấm V15](../v15/PROTOCOL.md). Mỗi ngày chỉ biết tối đa 12 vị trí đơn hàng và 3 khoản chi báo trước, không thay thế tin trễ. Mã kịch bản, seed, kết quả hủy và điều chỉnh ngày hiện tại không được dùng để chọn mức vốn. Chi phí tính bằng triệu đồng quy đổi mỗi ngày, bằng dự phòng nguyên 0–65 cộng 12 lần phần thiếu. Regret là chênh lệch chi phí so với phương án biết trước tối ưu trên cùng lưới chia cho số lớn hơn giữa 1 và chi phí tối ưu.

Chỉ kết luận V16 đạt toàn bộ khi trong **từng** kịch bản có regret trung bình và chi phí trung bình đều thấp hơn MSE gốc, đồng thời mọi cửa sổ trượt 30 ngày đều có tối đa 1 ngày thiếu. Cửa sổ dịch từng ngày qua cả ngày huấn luyện lại, không nối chuỗi. Thiếu ở ngày đang bảo vệ vẫn bị tính và khởi động lại 29 ngày bảo vệ.

175 chuỗi phát triển gồm 75 chuỗi phát triển V15 và 100 chuỗi kiểm định V15 đã công bố. Dữ liệu mới gồm 120 chuỗi độc lập 161001–161120. Mỗi chuỗi 720 ngày, chấm 240 ngày cuối. Mỗi kịch bản có 28.800 ngày và 25.320 cửa sổ. Dữ liệu và hai mốc MSE được tạo song song với phát triển, chỉ đọc kết quả mới sau khi khóa. Mọi phương án cùng kịch bản và seed dùng chung dòng tiền. Bootstrap 10.000 lần theo cặp chuỗi, seed 161234, khoảng 95% từng chỉ số, không hiệu chỉnh nhiều so sánh. Tổng hợp lấy trung bình tám kịch bản trong từng chuỗi trước khi lấy mẫu.

## Chính sách

Bộ lọc cập nhật khả năng xảy ra đợt nhiễu cao từ mức trễ hiện tại và điều chỉnh đã chốt. Mất toàn bộ thông báo được coi là thiếu thông tin. Bộ lọc dùng các mức nhiễu danh định của bộ mô phỏng để tính tỷ số hợp lý, không được biết lịch sốc. Dự phòng cơ sở dùng mục tiêu chi phí và regret của V15 với trọng số α, giá bảo vệ B, độ dốc cuối kỳ 0,55.

Khi đã thiếu vốn, chọn mức nhỏ nhất có xác suất thiếu ước tính không vượt ngưỡng, chặn tại 65 và không thấp hơn cơ sở. Ngưỡng bằng tail nhân exp(tilt × L + stress × S − pad × U + decay × P). L là (20 − nhu cầu dự báo) / 12 chặn trong [−1, 1]. S đo biến động điều chỉnh chi và mức độ hủy theo nhóm. U đo bất định về chế độ nhiễu và mất tin. P bằng −1, 0 và 1 khi còn tương ứng 20–29, 10–19 và 1–9 ngày bảo vệ. Chi tiết trong [mã chính sách](model.py).

## Lựa chọn và đối chứng

Thử [15.680 cấu hình](results/screen.csv) và [12.960 cấu hình tinh chỉnh](results/refine.csv). Trong sàng lọc, nếu chưa có lần thiếu lặp lại thì lịch kích hoạt bảo vệ chỉ phụ thuộc quyết định cơ sở và chuỗi nhu cầu. Dừng xét khi gặp lần thiếu lặp lại đầu tiên. CSV mỗi kịch bản chỉ ghi cấu hình qua bước này. [Kiểm tra lại](verify_search.py) bằng mô phỏng đầy đủ cho bốn cấu hình được chọn.

Chỉ xét cấu hình không lỗi trong tám kịch bản phát triển. Dùng điểm V15 với D = max(Δchi phí, 23 × Δregret) so với MSE gốc, tối thiểu hóa max(D) + 0,7 × trung bình(D) + 0,3 × trung bình(Δchi phí). Ở từng kịch bản, tổng xác suất thiếu dự báo trong ngày bảo vệ chia số chuỗi phải không vượt 0,005 cho V16. Đây là chỉ báo sàng lọc, không bảo đảm tỷ lệ vi phạm thực tế. CAUTIOUS, BALANCED, ECON dùng 0,002, 0,008, 0,025. ECON ở đây là biến thể của V16. FLAT giữ dự báo và cơ sở V16 nhưng cố định ngưỡng để đo đóng góp của bảo vệ thích ứng. So sánh thêm V15, FLEX của V15, MSE và MSE_INFO.

[Cấu hình chính](results/frozen.json) có α = 1, B = 155, tail = 0,00011, stress = 0,35, pad = 0, tilt = 0,45, decay = −0,1. Không chọn lại theo kiểm định.
