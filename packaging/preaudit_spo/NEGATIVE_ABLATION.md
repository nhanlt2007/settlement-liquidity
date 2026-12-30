# Phụ lục âm · Giới hạn của tín hiệu xác nhận V25

**Kết luận dừng được giữ nguyên.** Ba nhóm tín hiệu mô phỏng của V25 chỉ xuất hiện ở phần đối chứng lịch sử. Chính sách của demo và benchmark năm 2 dùng LEAN khóa. Thời điểm nhận ở năm 2 chỉ quyết định khoản nào có thể nhìn thấy.

Trên 400 chuỗi 251001–251400, V25 có 0/675.200 cửa sổ lỗi nhưng chỉ kịch bản sạch đạt đồng thời cả ba tiêu chí. So với MSE gốc, chi phí trung bình tăng 1,74%, riêng nhiễu nặng tăng 3,18%. Cả hai [điều kiện dừng](../../v25/results/test/gates.json) cùng kích hoạt, gồm số kịch bản đạt tối đa 3/8 và mức tăng chi phí nhiễu nặng từ 1%.

## Vì sao chi phí tăng

So với V24 LEAN, mỗi ngày V25 giảm chi cơ sở 42.698 đồng và giảm phạt thiếu vốn 11.198 đồng. Chi phí bảo vệ sau thiếu vốn tăng **102.961 đồng/ngày**. Tổng thay đổi **+49.065 đồng/ngày**, khoảng bootstrap ghép cặp 95% từ +33.961 đến +63.938. Regret tăng 0,01531. LEAN tốt hơn trên cả hai trục kinh tế ở cùng mức lỗi cửa sổ.

## Cách đọc phép tắt tín hiệu

[Xem bảng bật trừ tắt](../../roadmap/year3_release/TABLES.md#3-tắt-từng-tín-hiệu-v25) và [CSV gốc](../../v25/results/test/ablation.csv). Mỗi lần thay đúng một nhóm bằng trung bình tập khớp ở cả hồi quy và cổng, giữ nguyên chính sách và dòng tiền. Giờ xác nhận đơn và trạng thái cùng giờ xác nhận chi giúp tiết kiệm lần lượt 15.306 và 15.583 đồng/ngày trong V25. Khoảng 95% cho độ tin cậy chứa 0. Ba hiệu ứng cùng đi qua một cổng nên không cộng dồn.

Đồng hồ xác nhận lấy từ mô phỏng theo [giao thức V25](../../v25/PROTOCOL.md). Chưa có bằng chứng rằng những chênh lệch trên áp dụng cho giao dịch ngân hàng thật. Không dùng lại tập này để chọn ngưỡng, học trọng số hoặc tuyên bố cải thiện ngoài mẫu.
