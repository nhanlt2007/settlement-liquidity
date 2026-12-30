# Xác nhận chứng từ và chi phí bảo vệ thanh khoản trong kiểm định cuốn chiếu

*Bản thảo báo cáo kỹ thuật · Hệ thống chạy song song · Dữ liệu mô phỏng*

## Tóm tắt

Trong 400 chuỗi với tối đa 12 đơn và ba khoản chi báo trước, V24 LEAN không có cửa sổ vi phạm trong 675.200 lần kiểm tra. So với MSE, regret giảm 2,217% còn chi phí tăng 1,590%. V25 tận dụng tín hiệu xác nhận mô phỏng nhưng phần bảo vệ tăng nhiều hơn phần tiết kiệm. Chúng tôi giữ LEAN làm đối chứng đại diện. Trong thử nghiệm trễ tăng thêm một giờ trên tám chuỗi, chi phí LEAN tăng 6,36%. Các phép đo này chưa xác nhận hiệu quả trên dữ liệu ngân hàng.

## 1. Câu hỏi nghiên cứu

1. Khi buộc mọi cửa sổ 30 ngày có dưới 5% ngày thiếu, lợi ích theo regret có đi kèm giảm chi phí tuyệt đối?
2. Dự phòng cố định và các đối chứng dựa trên lịch sử đạt mức bảo vệ nào ở cùng thước đo?
3. Tín hiệu đến trễ ảnh hưởng thế nào đến chi phí khi giữ nguyên chính sách?

## 2. Thiết kế và nguồn bằng chứng

[Study V23](../../v23/README.md) kết hợp dự báo đuôi với điều khiển hữu hạn. [Study V24](../../v24/README.md) khảo sát đủ 66 mức vốn. [Study V25](../../v25/README.md) bổ sung đồng hồ xác nhận mô phỏng và đóng nghiên cứu bằng tiêu chí dừng. Các tập gốc có 400 seed riêng mỗi phiên bản. So sánh ngang chỉ dùng nhóm 251001–251400 của V25. Bốn hàng chính là số liệu lưu trữ. Hai quy tắc tĩnh là đối chứng bổ sung sau nghiên cứu.

Năm 1 kiểm tra bất biến bằng thẻ, cây tệp Git và mã SHA-256, tách bằng chứng vào khỏi hành động điều vốn. Năm 2 sử dụng cùng bộ điều khiển trên hợp đồng dữ liệu thời gian thực, thử bằng chuỗi tổng hợp. Năm 3 đóng gói quy trình tái lập và mẫu kiểm toán. Đây là ba giai đoạn triển khai phần mềm. Thời gian quan sát chưa đạt ba năm vận hành thực.

## 3. Phương pháp và định nghĩa

Với nhu cầu thực $y_t$ và vốn $q_t$ tính bằng triệu đồng, chi phí và regret chuẩn hóa được tính theo

$$
C_t(q)=q+12\max(y_t-q,0),\quad
O_t=\min_{q\in\{0,\ldots,65\}} C_t(q),\quad
R_t=\frac{C_t(q_t)-O_t}{\max(1,O_t)}.
$$

Trung bình regret lấy sau chuẩn hóa theo từng ngày. Mẫu số nhỏ làm một số ngày có trọng số tương đối lớn. Do đó mức giảm regret có thể đi kèm tăng chi phí. MAE dùng sai lệch tuyệt đối giữa dự báo điểm và nhu cầu, không dùng mức vốn.

Một ngày thiếu khi $y_t>q_t$. Gọi $M_{i,t}$ là số ngày thiếu trong 30 ngày liên tiếp ở chuỗi $i$. Tỷ lệ vi phạm đuôi bằng tỷ lệ cửa sổ có $M_{i,t}\ge2$. Mỗi chuỗi đóng góp 211 cửa sổ. Tiêu chí an toàn dùng giá trị lớn nhất của $M_{i,t}/30$ nhỏ hơn 0,05. Một kịch bản đạt đủ ba mục tiêu khi đồng thời an toàn, chi phí và regret đều thấp hơn nghiêm ngặt so với MSE cùng mẫu. Ngưỡng này không đổi sau khi phân tích.

## 4. Kết quả lịch sử và năm 1

![Đối chứng](comparison.svg)

Trong mẫu gốc V23 có 54 cửa sổ lỗi. Ở mẫu chung V25, V23, V24 LEAN và V25 đều không có lỗi cửa sổ. Bảy kịch bản của LEAN đắt hơn MSE, kể cả nhiễu nhẹ (+0,040%). Chỉ kịch bản sạch đạt cả ba tiêu chí. Khi xét 12 phương pháp đã khóa, LEAN là điểm duy nhất trên biên Pareto không có lỗi cửa sổ. Fixed35 và StaticVaR95 lần lượt có 90.739 và 193.440 cửa sổ lỗi.

[Phụ lục ablation](../../packaging/preaudit_spo/NEGATIVE_ABLATION.md) và [bảng định lượng](TABLES.md) cho thấy các tín hiệu có thể đem lại lợi ích cục bộ trong V25. So với LEAN, chi phí bảo vệ tăng 102.961 đồng/ngày, mức tăng ròng 49.065 đồng/ngày. Hai điều kiện dừng cùng kích hoạt.

## 5. Đổi điều kiện và đối chứng năm 2

![Thay đổi điều kiện](stress.svg)

Tám chuỗi shift từ 251001 đến 251008 là tập con đã quan sát. Sau khi đối chiếu đủ 1.920 hành động LEAN, chúng tôi kiểm tra đảo ba đợt sốc, tăng độ trễ 60 phút và tăng dần nhu cầu. Mỗi điều kiện có 0/1.688 cửa sổ lỗi với LEAN. Độ trễ làm tỷ lệ ô trống tăng từ 24,15% lên 59,63%, MAE tăng từ 4,247 lên 4,611 và chi phí tăng từ 34,310 lên 36,493 triệu đồng/ngày.

Trong điều kiện gốc, điểm dự báo cộng phân vị sai số giảm chi phí xuống 30,934 triệu/ngày nhưng có 825/1.688 cửa sổ lỗi. CVaR95 có 467 cửa sổ lỗi. Đổi thứ tự khối giữ phân phối nhu cầu biên và khoảng cách Wasserstein gần như nguyên vẹn trong khi chi phí LEAN tăng 1,74%. Giám sát trôi phân phối biên đơn thuần có thể bỏ sót thay đổi trình tự.

## 6. Giới hạn và kết luận

Cửa sổ liền kề trùng 29 ngày. Tám kịch bản dùng chung hạt giống. Các bảng mô tả không giả định hàng trăm nghìn quan sát độc lập. Khoảng 95% của phép tắt tín hiệu kế thừa bootstrap ghép cặp theo seed, chưa điều chỉnh đa so sánh. Đối chứng tĩnh và kiểm tra bổ sung được xác định sau khi có kết quả cũ. Thời điểm mô phỏng, lịch thứ Hai, chi phí phạt tuyến tính và trần vốn có thể khác vận hành. Trôi nhu cầu làm tăng cả mẫu số regret nên cần đọc chi phí tuyệt đối song song. Chưa có kiểm thử chất lượng OCR, vòng đời hạn mức, quyền dữ liệu hay độ bền kết nối trên ngân hàng thực.

Kết quả ủng hộ việc dùng LEAN để đối chứng trong môi trường mô phỏng. Chưa có bằng chứng đạt đồng thời cả ba mục tiêu trên tám kịch bản. Duy trì trạng thái chạy song song và quyết định dừng tại V25.

[Phụ bảng](TABLES.md) · [Tái lập](REPRODUCE.md) · [Quy trình kiểm soát](OPERATIONS.md)
