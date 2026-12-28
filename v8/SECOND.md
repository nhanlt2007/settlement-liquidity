# Kiểm định bổ sung sau V8

Đợt đầu có 4.220 cửa sổ đạt ở cả V8 và NO_FLOOR. Regret NO_FLOOR thấp hơn V8 khoảng 0,0059. Đây là động cơ thử bỏ sàn và đưa trần vào bước tối ưu. Lưu nguyên đợt đầu. Khóa phương án mới trước khi kiểm định trên seed 82001–82020, tách hẳn các seed cũ. Giữ nguyên lịch thu, chi phí, MSE gốc và tiêu chí kép. Dùng bootstrap 10.000 lần theo cặp chuỗi như đợt đầu, seed 82234, so INTEGRATED với từng đối chứng.

Khi chưa bảo vệ, loại mức vốn vượt phân vị trần khỏi phép tối thiểu hóa ở từng bước Bellman. Các ngày tương lai dùng phân phối gốc vì chưa có lịch sử hiệu chuẩn của ngày đó. Ở ngày ra quyết định, dùng hiệu chuẩn theo trạng thái trên 120 ngày vừa qua. Không đặt sàn phân vị. Ngày bảo vệ vẫn có đủ 66 mức vốn. POST chỉ áp trần khi ra quyết định, dùng giá trị tương lai không ràng buộc. UNCAL tắt hiệu chuẩn hiện tại.

Chọn trên 25 chuỗi phát triển với 14 giá phạt, 6 trần và 3 hệ số, tổng 252 cấu hình. Yêu cầu không lỗi cửa sổ và cận hậu kiểm thấp hơn MSE phát triển ít nhất 0,02. Xếp hạng theo tổn thất kỳ vọng tương đối. Trần chỉ báo dùng xác suất thiếu của mô hình gốc trong ngày bảo vệ, quy về 4.800 ngày. INTEGRATED dùng trần 0,5, CAUTIOUS dùng 0,2 và TRADE dùng 1,5. EDGE chọn chỉ báo thấp nhất trong các cấu hình có regret phát triển thấp hơn MSE, không lọc cận và số cửa sổ lỗi.

Kiểm định thêm V7, V8 và NO_FLOOR. Không gộp đợt phụ vào đợt chính để chọn lại mô hình.
