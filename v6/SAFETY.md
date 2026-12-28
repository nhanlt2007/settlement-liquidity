# Kiểm định bổ sung về xác suất thiếu lặp lại

Đợt chính ghi nhận hai lần thiếu lặp lại ở V6, tạo 22 cửa sổ lỗi. V5 có một lần, tạo bốn cửa sổ lỗi. Phương án sau được thiết kế sau khi thấy kết quả đó. Giữ nguyên đợt chính và khóa trước khi chạy 20 chuỗi mới 62001–62020.

Chỉ thay quyết định trong 29 ngày sau mỗi lần thiếu. CAP chọn mức nhỏ nhất trên lưới không dưới mức V6 với xác suất thiếu theo mô hình ≤ 0,00005, dùng 65 nếu không có nghiệm. RELAX thay mức bằng 0,0002. HARD luôn giữ 65 trong giai đoạn này. Trần xác suất mô hình không bảo đảm xác suất thật, kể cả khi dự báo trung bình tốt. HARD cũng có thể thiếu nếu y vượt 65. Giữ nguyên MSE gốc, V5 và V6 để đối chiếu.

Cùng tiêu chí của đợt chính, kiểm tra CAP so với MSE và đếm từng cửa sổ trượt. Bootstrap theo chuỗi 10.000 lần với seed 62234. Báo cáo riêng từng đợt, không chọn lại phương án theo kết quả kiểm định.
