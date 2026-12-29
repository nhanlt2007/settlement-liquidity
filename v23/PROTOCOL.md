# V23 · Giao thức khóa trước khi chấm chính sách

## Câu hỏi và quy tắc thắng

Thay hiệu chỉnh đuôi V22 bằng phân phối hỗn hợp và tối ưu hành động theo giá của lần thiếu đầu tiên có giúp đồng thời giảm chi phí và regret so với MSE gốc trong cả tám kịch bản V13?

Giữ [quy ước chỉ số](../v21/METRICS.md). Nhu cầu y và mức dự phòng nguyên q từ 0 đến 65 tính bằng triệu đồng, chỉ q chịu giới hạn lưới. Chi phí C = q + 12 max(y − q, 0). O là chi phí tối ưu nếu biết y trên cùng lưới. Regret ngày R = (C − O) / max(1, O). Một kịch bản đạt khi cả hai trung bình ngày thấp hơn nghiêm ngặt so với MSE và không có cửa sổ 30 ngày nào chứa hai ngày thiếu trở lên. Thiếu khi y > q. Bước trượt một ngày, 211 cửa sổ mỗi chuỗi, không nối chuỗi hoặc đặt lại ở kỳ tái huấn luyện. Mỗi lần thiếu kích hoạt lại 29 ngày bảo vệ. Trạng thái đầu kỳ trống. Chỉ công nhận mục tiêu chung nếu chính sách V23 đạt 8/8.

## Dữ liệu và thiết kế

- Dùng 320 chuỗi cũ 221001–221320 để khớp bảng quy hoạch động. Chọn cấu hình trên cả 640 chuỗi cũ gồm cả tập khớp và 222001–222320. Đây là tập phát triển có chồng lấn nội bộ.
- Kiểm định độc lập trên 400 chuỗi mô phỏng mới 231001–231400. Đã tạo đầu vào, huấn luyện hai mốc MSE và chạy đối soát riêng trước khi khóa. Chấm V23 sau khi khóa. Mỗi chuỗi có 720 ngày, chấm 240 ngày cuối. Dùng lại tám kịch bản clean, mild, standard, severe, shift, merchant, outage, joint. Mỗi ngày chỉ có tối đa 12 đơn và 3 khoản chi báo trước, cùng lịch sử đã chốt. Không cung cấp seed, nhãn kịch bản hoặc nhóm nhà bán cho chính sách.
- Các tham số phân phối dựa trên thiết kế mô phỏng đã biết. Ước lượng chế độ từ 360 ngày trước, dùng tỷ số phương sai tỷ lệ hủy so với mô hình độc lập để nhận diện cụm. Khi hủy theo cụm, tích phân theo số nhà bán hủy H phân phối nhị thức (8, r), lấy H/8 làm xác suất hủy điều kiện. Tách đơn lớn nhất, xấp xỉ các đơn còn lại bằng hai mômen. Trong chế độ thường, cập nhật xác suất sốc từ số tin bị trễ và sai số khoản chi đã chốt trong quá khứ. Khi không nhận tin, bỏ qua bằng chứng trễ của ngày đó. Tích phân Gauss–Hermite 10 nút.
- So sánh MOMENT và dự báo hỗn hợp trên cùng biến cố tại chín mức vốn xác định bởi MOMENT như [giao thức V22](../v22/PROTOCOL.md). Đánh giá Brier, log loss, số lần vượt kỳ vọng và thực tế. Báo cáo MAE, RMSE, bias, đuôi chi phí và regret, độ bao phủ vốn. Cận ACI chỉ có ở MSE và MSE_INFO. Bootstrap ghép cặp 10.000 lượt theo seed, giữ tám kịch bản cùng nhau, RNG 231234, khoảng phân vị 95% chưa điều chỉnh đa so sánh.
- Đối soát tách riêng trên 5 chuỗi đầu với lỗi OCR hoặc sinh số 1%, 3%, 5%. Không diễn giải thành kiểm định thanh khoản dưới lỗi OCR.

## Chọn chính sách

Từ xác suất vượt p(q), lấy 16 hành động cơ sở bằng cách tối thiểu hóa chi phí kỳ vọng cộng giá × p(q) trên lưới, rồi chặn bằng mức bảo vệ thấp nhất. Xấp xỉ khối lượng mỗi khoảng bằng trung điểm, đuôi trên 65 đặt tại 66. Dùng lại 17 ngưỡng bảo vệ và Bellman 240 bước, 24 nhóm, 30 trạng thái của V21. Hàm mục tiêu giai đoạn là (1 − β) E[C] + 23β E[R] cộng phạt kỳ vọng thiếu lặp. Quét 360 cấu hình trong search.py. Nếu thiếu lặp, siết trần từng nhóm theo số ngày bảo vệ còn lại (1–10, 11–20, 21–29), giải lại tối đa ba lần.

Yêu cầu không thiếu lặp trên tập phát triển và tổng xác suất thiếu dự báo trên ngày bảo vệ tối đa 1,05 cho V23, 0,45 cho SAFE và 4 cho LEAN. Chọn nhiều kịch bản đạt nhất, sau đó tối thiểu hóa chênh lệch tương đối tệ nhất cộng 3 lần trung bình chênh lệch chi phí và 0,35 lần trung bình chênh lệch regret. Hòa thì chọn mã nhỏ nhất. OPEN chỉ tối thiểu hóa chênh lệch tệ nhất trước khi siết trần. MIX giữ bảng V22 và thay đầu vào bằng dự báo hỗn hợp. Đối chứng thêm MSE, MSE_INFO, V21, V22 và V22G. Khóa trong [frozen.json](results/frozen.json). Không thay chính sách chính sau khi xem kiểm định.
