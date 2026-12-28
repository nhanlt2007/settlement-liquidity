# V12 — Giao thức trước kiểm định

## Thông tin và dòng tiền

Dùng lịch chi mô phỏng V11. Mỗi ngày có 96 giao dịch và bốn khoản chi. Giả định tối đa ba khoản chi và giá trị gộp của 12, 24 hoặc 32 đơn đầu được thông báo từ hôm trước. Vị trí cố định, không xếp theo số tiền. Tin trễ được che hoàn toàn trước quyết định. Có thể quan sát tỷ lệ trễ trên 32 vị trí, kể cả khi chỉ dùng giá trị của 12 hoặc 24 đơn. Cuối ngày biết toàn bộ sổ trước đảo giao dịch, tỷ lệ hủy và trung bình bình phương điều chỉnh chi. Không có bằng chứng thời gian đặt hàng thật.

Mô phỏng hủy bằng giao dịch đảo đúng số tiền thực thu với xác suất độc lập trên mỗi đơn trong 32 đơn đầu. Mỗi khoản trong ba khoản chi có thể báo trước được điều chỉnh bằng nhiễu Gaussian độc lập trung bình 0. Điều chỉnh áp dụng cả khi thông báo trễ. Mỗi thông báo trễ độc lập. Mọi chính sách và đối chứng cùng kịch bản dùng chung dòng tiền sau điều chỉnh. Giữ các biến ngẫu nhiên nền giống nhau giữa các mức nhiễu.

| Kịch bản | Xác suất hủy | Độ lệch chuẩn thay đổi mỗi khoản chi, triệu đồng | Xác suất trễ |
|---|---:|---:|---:|
| clean | 0% | 0 | 0% |
| mild | 1% | 0,20 | 5% |
| standard | 3% | 0,45 | 15% |
| severe | 8% | 0,90 | 30% |
| shift | Như standard, tăng lên 12% | Tăng lên 1,20 | Tăng lên 45% |

Ba đợt tăng trong shift mỗi đợt 24 ngày, bắt đầu từ chỉ số 500, 580 và 660 tính từ 0. Chính sách không nhận mã kịch bản, thời gian sốc hay tham số thật. Dùng cùng dạng kịch bản để phát triển và kiểm định, khác seed.

## Lựa chọn và đối chứng

Trên 25 chuỗi phát triển của V11, thử 3 mức số đơn × 8 trọng số chi phí sau thiếu vốn × 6 mức giới hạn xác suất thiếu dự báo khi đang bảo vệ. Mỗi mức số đơn dùng một cấu hình chung cho năm kịch bản. Chỉ chọn ứng viên có 0 cửa sổ lỗi và tổng xác suất thiếu dự báo trong ngày bảo vệ chia số chuỗi không quá 0,0005 ở từng kịch bản. Tối thiểu hóa trung bình regret năm kịch bản cộng 0,25 lần regret cao nhất. Đây là chỉ báo theo mô hình. Giới hạn vốn vẫn là 65 triệu.

V12 chính dùng tối đa 32 đơn. K12 và K24 đo ảnh hưởng của số đơn. V11 dùng trọng số đã khóa S3_K12 và tính lại theo số tin thực nhận, không ước lượng hủy hay điều chỉnh. STATIC giữ cấu hình V12 nhưng bỏ ước lượng hủy và điều chỉnh. NO_TAIL bỏ sàn bảo vệ xác suất bổ sung. POINT_ACI dùng cùng dự báo điểm với V12 và quy tắc hiệu chuẩn gốc. MSE gốc giữ mạng, đặc trưng sổ trước đảo, lịch huấn luyện và ACI, học lại theo nhu cầu đã điều chỉnh ở từng kịch bản. MSE_INFO bổ sung tóm tắt giá trị, số tin, tình trạng trễ và ước lượng rủi ro như V12.

## Kiểm định

20 chuỗi mô phỏng mới 121001–121020. Mỗi chuỗi 720 ngày, đánh giá 240 ngày cuối. Giá trị dự phòng nguyên từ 0 đến 65 triệu, chi phí bằng dự phòng cộng 12 lần phần thiếu. Regret bằng chi phí trừ chi phí tối ưu biết trước chia cho giá trị lớn hơn giữa 1 và chi phí tối ưu. Đánh giá chính là V12 so với MSE trong standard. Đánh giá độ bền đòi hỏi đạt riêng từng kịch bản có nhiễu gồm mild, standard, severe và shift. Báo cáo clean riêng.

Đạt khi regret trung bình thấp hơn MSE và từng cửa sổ trượt đủ 30 ngày có tối đa một ngày thiếu vốn. Cửa sổ dịch một ngày, không nối các chuỗi, không đặt lại khi huấn luyện lại. Bootstrap theo cặp chuỗi 10.000 lần với seed 121234. Không chọn lại chính sách sau khi mở tập kiểm định. Báo cáo cả các trường hợp không đạt.
