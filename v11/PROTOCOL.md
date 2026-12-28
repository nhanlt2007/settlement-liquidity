# Giao thức kiểm định V11

## Hai kịch bản

- **Gốc** giữ nguyên ledger, ngày thanh toán, dòng tiền và MSE. HISTORY chỉ nhận lịch sử. Chạy lại V10. Đối chứng bổ sung BOOK giữ nguyên mọi dòng tiền nhưng giả định đã nhận cam kết giá trị gộp của 24 đơn đầu tiên từ hôm trước. So riêng với MSE_INFO và POINT_ACI cùng thông tin.
- **Lịch chi giả lập** tạo bốn khoản chi độc lập trước khi sinh sổ giao dịch. Mỗi khoản có trung bình bằng một phần tư chu kỳ chi gốc và độ lệch chuẩn 1,15 triệu. Tổng có cùng phân phối với chi gốc, khác giá trị thực hiện. Giữ nguyên toàn bộ khoản thu. Mọi phương án ở đây dùng chung nhu cầu và huấn luyện lại MSE. Chỉ so sánh trong cùng kịch bản.

S là số khoản chi được công bố từ ngày trước trong bốn khoản. K là số đơn hàng đầu tiên trong 96 đơn có giá trị gộp đã chốt. Giả định thêm này được mô phỏng bằng cách gán thời điểm biết trước cho các vị trí cố định trong lô. Sổ gốc không có bằng chứng rằng thông tin này có sẵn. Không chọn đơn theo giá trị hay kết quả. Không dùng số tiền thực thu của đơn đã chốt, phí thực tế, nhãn lỗi, chi còn lại hoặc trạng thái ẩn. Tại mỗi ngày t, lịch sử dừng ở ngày t−1.

## Lựa chọn trước kiểm định

Dùng 25 chuỗi phát triển của V10. Kế thừa bộ lọc SIZE và ước lượng tỷ lệ thực thu từ 360 ngày đầu. Dùng 240 ngày cuối để quét S thuộc {0, 2, 3, 4}, K thuộc {0, 2, 4, 6, 8, 12, 16, 24, 32, 48}. Mỗi tổ hợp và HISTORY có 5 mức phạt thiếu lặp × 7 trọng số cho chi phí bảo vệ kỳ tới. Chọn regret phát triển thấp nhất khi không trượt cửa sổ và tổng xác suất thiếu ước tính trong thời gian bảo vệ chia số chuỗi không quá 0,003. Khi hòa dùng regret kỳ vọng thấp hơn. Chỉ báo dựa trên mô hình, không phải bảo đảm xác suất.

Cấu hình chính **V11 = S3_K12** là K nhỏ nhất ở S=3 có regret phát triển thấp hơn MSE của lịch chi mới ít nhất 10%. Giá phạt 1.800 và trọng số 0,65. HISTORY có giá phạt 1.800, trọng số 1,25. BOOK dùng chính sách S0_K24. K=24 là mức nhỏ nhất ở S=0 trên lưới phát triển lịch chi mới qua mốc 90% regret MSE phát triển gốc. Mốc 10% dùng để chọn cấu hình có dư địa, không phải tiêu chí đạt khi kiểm định. MSE_INFO thêm tổng giá trị và trung bình log đơn đã chốt, cùng tổng chi đã biết nếu có. POINT_ACI dùng dự báo điểm của phương án tương ứng và hiệu chuẩn ACI gốc.

## Đánh giá

Chạy trên 20 chuỗi mới 111001–111020, 720 ngày mỗi chuỗi, chấm 240 ngày cuối. MSE gốc đối chiếu trực tiếp với policy.evaluate. Cùng khung huấn luyện mở rộng, hiệu chuẩn 120 ngày và cập nhật mô hình mỗi 30 ngày cho các đối chứng MSE. Chấm từng cửa sổ 30 ngày liên tiếp, bước một ngày, không đặt lại trạng thái khi sang tháng, không nối hai chuỗi. So sánh HISTORY với MSE gốc và S3_K12 với MSE huấn luyện lại trên lịch chi mới. Báo cáo riêng BOOK, MSE_INFO, POINT_ACI và các tổ hợp còn lại, không chọn lại phương án chính.

Cần đồng thời giảm regret chuẩn hóa trung bình và có dưới 5% ngày thiếu trong từng cửa sổ, tức tối đa một lần. Chi phí bằng dự phòng cộng 12 lần phần thiếu, lưới nguyên 0–65 triệu. Regret bằng chi phí trừ tối ưu biết trước, chia cho giá trị lớn hơn giữa 1 và chi phí tối ưu. Mức K nhỏ nhất thực nghiệm ở mỗi S chỉ mô tả lưới đã thử. Khoảng 95% dùng 10.000 mẫu bootstrap theo cặp chuỗi với seed 111234. Báo cáo cả trường hợp không đạt.
