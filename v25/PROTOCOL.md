# V25 · Giao thức khóa trước kiểm định cuối

## Phạm vi

Giữ nguyên dòng tiền, tám kịch bản và cách tính nhãn V13. Dùng mốc study-v23 (dd6a846) và study-v24 (ccc2b89). Mẫu phát triển chỉ có 400 chuỗi V24, gồm 241001–241240 để khớp xác suất và 241241–241400 để chọn cấu hình. Kiểm định riêng 400 chuỗi 251001–251400 với 720 ngày, 96 giao dịch/ngày, chấm 240 ngày cuối. Tạo trước dữ liệu, hai mạng MSE và bảng đối soát năm seed đầu. Chính sách chỉ được chấm sau khi khóa.

## Tín hiệu và chính sách

V24 chỉ có các khoản tiền báo trước, thiếu trường thời gian xác nhận thực. Mô phỏng đồng hồ xác nhận riêng, giữ nguyên mọi mục tiêu và mặt nạ số tiền. Hàng đợi sinh thời gian chờ mũ với trung bình 100 + 210 × tỷ lệ ô trống cùng nhóm trong ngày, từ lúc phát hành trước quyết định 240 phút. Ba dòng RNG tách riêng giờ đơn, giờ chi và trạng thái chi, dùng [250610, seed, 0 hoặc 1 hoặc 2]. Không ghi giờ tương lai. Khoản chi nhận tin có xác suất 0,93 mang trạng thái xác nhận. Chỉ thấy 12 ô đơn và 3 ô chi. Độ sớm bằng số phút trước quyết định chia 120, chặn trong [0,1]. Ô trống, trễ hoặc chưa xác nhận có điểm 0. Điểm tin cậy dựa trên tỷ lệ hủy và bình phương sai số điều chỉnh của 60 ngày đã chốt. Không dùng nhãn cùng ngày để dựng tín hiệu.

Giữ nguyên dự báo điểm V23 và bảng giá LEAN của V24. Khớp hồi quy logistic có offset là logit xác suất gốc ở bảy ngưỡng 0,03 đến 0,0001, cộng phạt 500 lần tổng bình phương hệ số. Hiệu chỉnh log odds trong [−0,5,0,5]. Tín hiệu quyết định là trung bình nhân của độ tin cậy, độ sớm đơn và điểm xác nhận chi. Thử 216 cấu hình, giữ ứng viên không thiếu lặp, trung bình thay đổi regret âm và tổng xác suất thiếu dự báo trong ngày bảo vệ tối đa 0,32 trên tập chọn. Ngân sách và điều kiện regret được điều chỉnh trên tập chọn sau lần quét đầu. Xếp theo số kịch bản đạt rồi tối thiểu hóa chênh lệch tương đối tệ nhất cộng 3 lần thay đổi chi phí và 0,35 lần thay đổi regret trung bình theo kịch bản. Hòa thì lấy mã nhỏ nhất.

Khóa mã 198. Từ vốn cơ sở LEAN, thử giảm một triệu khi điểm từ 0,88. Chỉ nâng nếu rủi ro dự báo vượt 4%. Trong 29 ngày bảo vệ, nếu xác suất tại cơ sở vượt 0,000050 (đủ điểm) hoặc 0,000006 (còn lại), chọn mức thấp nhất đáp ứng trong 17 mức bảo vệ của V24 LADDER. Nếu không đủ, giữ mức cao nhất khả dụng, ghi số lần vượt ngưỡng dự báo. Giữ trần 65 triệu. Mỗi lần thiếu thực tế kích hoạt lại 29 ngày, trạng thái ban đầu trống.

NO_REL, NO_ORDER và NO_OUTLAY thay riêng một nhóm bằng trung bình tập khớp ở cả hồi quy và cổng quyết định. Không huấn luyện lại, không bỏ các số tiền gốc. STRICT, BALANCED, FLEX, OPEN dùng cổng 0,64 và ngưỡng bảo vệ khi đủ điểm lần lượt 0,000002 / 0,000013 / 0,00005 / 0,001. Thêm MSE gốc, MSE_INFO, V23 và V24_LEAN. Cấu hình trong [frozen.json](results/frozen.json).

## Tiêu chí và quy tắc dừng

C = q + 12 max(y − q, 0). O là chi phí nhỏ nhất khi biết y trên lưới nguyên 0–65. R = (C − O)/max(1,O). So sánh trung bình ngày, trên cùng y. Mỗi kịch bản phải có C và R thấp hơn nghiêm ngặt so với MSE gốc, đồng thời tối đa một ngày thiếu y > q trong mỗi cửa sổ 30 ngày. Trượt một ngày, không nối chuỗi. Dùng 10.000 lượt bootstrap theo seed ghép cặp, RNG 251234, khoảng phân vị 95% chưa điều chỉnh nhiều so sánh.

Đạt toàn bộ khi chính sách khóa đạt 8/8. Dừng dự án ở V25. Nếu đạt tối đa 3/8 hoặc chi phí nhiễu nặng tăng từ 1% trở lên, nêu rõ lý do dừng. Luôn công bố Pareto thực nghiệm ba chiều gồm regret, chi phí và Tail Violation (tỷ lệ cửa sổ có từ hai ngày thiếu). Báo cáo thêm tỷ lệ ngày thiếu cao nhất trong một cửa sổ. Không thay phương pháp chính bằng điểm Pareto sau khi xem mẫu.
