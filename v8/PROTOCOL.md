# Giao thức V8 trước kiểm định

Thành công cần đồng thời hai điều kiện. Regret bình quân V8 thấp hơn MSE gốc trên cùng 4.800 ngày và không cửa sổ 30 ngày nào có từ hai ngày thiếu vốn trở lên. Giữ lịch thu gốc, cùng lưới vốn nguyên 0–65 triệu đồng, cùng chi phí q + 12 max(0, y−q) và regret ngày bằng phần chi phí vượt tối ưu chia cho max(1, chi phí tối ưu). Dùng MSE nguyên bản từ policy.evaluate.

Dùng 20 chuỗi mới 81001–81020, 720 ngày mỗi chuỗi, kiểm định 240 ngày cuối. Chỉ lấy cửa sổ đầy đủ, trượt một ngày, 211 cửa sổ mỗi chuỗi. Không ghép các chuỗi. Không xóa trạng thái bảo vệ khi huấn luyện lại. Bootstrap chênh lệch trung bình V8 trừ từng phương án theo cặp chuỗi 10.000 lần, seed 81234, phân vị 2,5% và 97,5%.

## Phân vị và hiệu chuẩn

Dùng dự báo của V5 và bảng quyết định 30 trạng thái của V7. Không thay đổi nhãn, thứ tự giao dịch hay thời điểm quyết định. Dự báo chênh lệch chi trừ thu trước khi chặn tại 0. Sau khi đóng ngày, biến đổi chênh lệch thực qua hàm phân phối dự báo rồi qua hàm phân vị chuẩn. Biến đổi này giữ được thông tin khi thu lớn hơn chi.

Chia ba nhóm theo dự báo chênh lệch dưới 12, từ 12 đến dưới 22 và từ 22 triệu đồng trở lên. Với ngày t, chỉ dùng điểm sai số trong [t−120,t) của cùng nhóm. Ước lượng trung bình và mômen bậc hai có trọng số tương đương 180 quan sát chuẩn tắc. Nếu nhóm trống, dùng phân phối gốc. Từ phân phối hiệu chuẩn, lấy số nguyên nhỏ nhất có xác suất thiếu không vượt ngưỡng, dùng 65 nếu không đạt. Đánh giá phân vị 50%, 90%, 95%, 99% bằng độ phủ và tổn thất phân vị trên lưới.

Điều chỉnh ngưỡng xác suất theo hệ số exp(tilt × clip((19 − dự báo trung bình)/7, −1, 1)). Giới hạn quyết định cơ sở của quy hoạch động giữa hai phân vị. Ngày bảo vệ giữ ít nhất mức cơ sở, phân vị bảo vệ và mức bảo vệ của quy hoạch động. Đây là bước điều chỉnh sau khi giải Bellman. Không khẳng định nghiệm tối ưu toàn cục cho mô hình đã hiệu chuẩn.

## Chọn trước trên 25 chuỗi phát triển

Lưới gồm 13 giá phạt, 8 cặp ngưỡng cơ sở, 11 ngưỡng bảo vệ, 7 hệ số và 3 cách hiệu chuẩn. Chỉ chọn mô hình chính trong nhóm hiệu chuẩn theo trạng thái có cả cận dưới và trên tác động riêng trên 1% số ngày. Loại cấu hình có cửa sổ lỗi hoặc có cận hậu kiểm với sàn cơ sở không thấp hơn MSE phát triển. Hậu kiểm này chỉ phục vụ chọn cấu hình trên dữ liệu phát triển. Chỉ báo rủi ro cộng xác suất thiếu lớn hơn giữa dự báo gốc và hiệu chuẩn trong ngày bảo vệ, quy về 4.800 ngày. Xếp hạng theo tổn thất chuẩn hóa kỳ vọng so với q = 0 của mô hình gốc, phá hòa bằng regret phát triển.

- V8 dùng trần chỉ báo 0,30. STRICT dùng 0,10. BALANCED dùng 1. LOW_BASE thêm điều kiện cơ sở trung bình ≤ 30,5 với trần 0,30. LEAN bỏ trần.
- COST, NEAR và MARGIN vẫn yêu cầu hai cận tác động trên 1% nhưng bỏ lọc cửa sổ, cận hậu kiểm và trần rủi ro. COST ưu tiên tổn thất kỳ vọng. NEAR chọn chỉ báo thấp nhất trong nhóm vượt MSE phát triển. MARGIN tối thiểu hóa phần dương của chênh lệch regret so với MSE cộng 0,001 lần số cửa sổ lỗi phát triển.
- V7 là quy hoạch động gốc cùng giá phạt 550. RAW bỏ hiệu chuẩn, GLOBAL gộp mọi trạng thái, FLAT bỏ hệ số điều chỉnh ngưỡng. NO_CAP và NO_FLOOR lần lượt bỏ cận trên hoặc cận dưới cơ sở. Q_ONLY dùng phân vị 98% và 99,98% khi bảo vệ, không dùng quy hoạch động. Đối chiếu cả V6.

Công bố toàn bộ kết quả, không đổi tên mô hình chính theo kết quả ngoài mẫu. Các chỉ báo rủi ro không bảo đảm an toàn trên dữ liệu tương lai.
