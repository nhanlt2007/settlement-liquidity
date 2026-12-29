# V22 · Giao thức khóa trước khi chấm chính sách

## Mục tiêu chính

Một chính sách V22 dùng chung cho tám kịch bản V13, chỉ nhận tối đa 12 đơn hàng và 3 khoản chi báo trước, cùng thông tin đã chốt đúng thời điểm. Không thay thế tin trễ, không biết seed hay tên kịch bản. Giữ nguyên định nghĩa chi phí, regret và cả hai mốc MSE của V21.

- Mỗi chuỗi chấm 240 ngày cuối trong 720 ngày. Mỗi ngày chọn q nguyên từ 0 đến 65 triệu đồng trước khi biết nhu cầu y. C = q + 12 max(y − q, 0). O là chi phí thấp nhất khi biết trước y trên đúng lưới đó. R = (C − O) / max(1, O). Dùng trung bình các giá trị ngày.
- Mỗi kịch bản phải có cả hai trung bình C và R thấp hơn nghiêm ngặt so với MSE gốc, đồng thời tối đa một ngày thiếu (y > q) trong từng cửa sổ 30 ngày. Trượt một ngày, 211 cửa sổ mỗi chuỗi, không nối hai chuỗi. Bắt đầu với trạng thái trống. Mọi lần thiếu đều đặt lại 29 ngày bảo vệ tiếp theo, kể cả khi vừa thiếu lặp. Không đặt lại trạng thái ở mốc tái huấn luyện.
- Chỉ đạt mục tiêu chung khi đạt đồng thời cả ba điều kiện trên cả 8/8 kịch bản. Mức giảm phần bảo vệ so với V21 là tiêu chí phân tích bổ sung. Không thay chính sách bằng phương pháp đối chứng sau khi xem kết quả.

## Tách dữ liệu

Dùng 1.250 chuỗi phát triển của V21 để ước lượng hiệu chỉnh và ma trận chuyển trạng thái. Thêm 300 chuỗi kiểm định cũ của V21 để sàng lọc chính sách trên tổng cộng 1.550 chuỗi phát triển. Đã khởi chạy sinh dữ liệu và tính hai mốc MSE trước khi khóa. Không sử dụng chuỗi mới để xây chính sách. Kiểm định độc lập trên 320 seed 221001–221320, cùng tám kịch bản và cùng dòng tiền cho mọi phương pháp. Đo đối soát riêng trên năm seed đầu như V21.

## Hiệu chỉnh đuôi

Tại mỗi ngưỡng trong 0,02, 0,01, 0,005, 0,002, 0,001, 0,0003, 0,0001, 0,00003 và 0,00001, dùng MOMENT gốc để chọn mức vốn nguyên nhỏ nhất có xác suất thiếu dự báo không vượt ngưỡng, chặn tại 65. Giữ đúng mức này để chấm hai dự báo xác suất trên **cùng biến cố**. Dùng sáu chế độ, ưu tiên hủy cụm, mất tin, chuyển trạng thái, nhiễu cao, trễ rồi bình thường.

Trên tập khớp, với mỗi nhóm và ngưỡng τ, đếm số lần vượt vốn H và tổng xác suất dự báo E. Khớp log tỷ số (H + 25)/(E + 25) theo log(0,05/τ), hồi quy qua gốc với trọng số min(E, 1500), phạt bình phương hệ số 2000. Chặn hệ số trong [−0,06, 0,18]. Phép biến đổi liên tục và đơn điệu, giữ nguyên xác suất từ 0,05 trở lên. Xem fit.py và model.py.

Đánh giá bằng Brier và log loss trên biến cố vượt từng mức vốn cố định, trung bình đều chín ngưỡng rồi trung bình các ngày. Xác suất được chặn cách 0 và 1 một lượng 1e−15 khi lấy log. Báo cáo thêm số lần vượt thực tế và kỳ vọng theo từng ngưỡng, MAE, RMSE, bias, chi phí và regret đuôi, độ bao phủ dự phòng và ACI riêng hai mốc MSE. Bootstrap ghép cặp 10.000 lượt theo chuỗi, giữ nguyên tám kịch bản của mỗi seed, RNG 221234. Khoảng phân vị 95% chưa hiệu chỉnh nhiều so sánh.

## Tối ưu trên tập phát triển

Dùng lại quy hoạch động V21 với 24 nhóm, 30 trạng thái và 240 bước, 16 ngưỡng cơ sở và 17 ngưỡng bảo vệ. Ước lượng lại bảng chi phí và chuyển nhóm sau khi hiệu chỉnh. Thử 180 cấu hình từ 5 giá trị β, 2 mức phạt lặp, 9 trần xác suất bảo vệ và 2 cách siết 10 ngày cuối. Khi xảy ra thiếu lặp trên tập phát triển, giảm chỉ số trần cho nhóm và giai đoạn đó về mức cao nhất đủ vốn trên các ngày lỗi, rồi giải lại toàn bộ chính sách tối đa ba lần.

Bắt buộc không thiếu lặp trên tập phát triển. Giới hạn tổng xác suất thiếu đã hiệu chỉnh ở ngày bảo vệ là 5,5 cho V22, 2 cho SAFE và 16 cho LEAN. Giới hạn phần bảo vệ bổ sung bình quân trên toàn bộ ngày ở 1,43 triệu đồng cho V22 và LEAN. Chọn nhiều kịch bản đạt nhất rồi tối thiểu hóa tổng của chênh lệch tương đối tệ nhất, 3 lần trung bình chênh lệch tương đối chi phí và 0,35 lần trung bình chênh lệch tương đối regret. Hòa thì chọn mã nhỏ nhất. Các giới hạn này chỉ áp dụng trên tập phát triển.

OPEN chọn chênh lệch tệ nhất nhỏ nhất trước bước siết theo lỗi, bỏ điều kiện an toàn. TAIL thay xác suất trong chính sách V21. CONTROL áp dụng bảng V22 cho xác suất gốc. Thêm V20, V21, ECON, MSE và MSE_INFO để so sánh. Chính sách đã chọn lưu trong results/frozen.json.
