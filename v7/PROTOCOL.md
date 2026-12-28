# Giao thức V7 trước kiểm định

**Hai tiêu chí đồng thời** là regret bình quân của V7 nhỏ hơn MSE gốc trên cùng 4.800 ngày và không có cửa sổ trượt 30 ngày nào thiếu vốn từ hai ngày trở lên. Báo cáo mọi phương án. Giữ lịch thu gốc, seed mô phỏng mới 71001–71020, mỗi chuỗi 720 ngày, 96 giao dịch mỗi ngày. Kiểm định 240 ngày cuối. Mỗi chuỗi có 211 cửa sổ chồng lấn. Trạng thái chỉ khởi tạo lại khi bắt đầu chuỗi. Không ghép các chuỗi.

Ra quyết định trước một ngày. Vốn q nguyên từ 0 đến 65 triệu đồng. Thiếu khi y > q. Chi phí q + 12 max(0, y−q). Regret ngày là chênh lệch so với chi phí tối ưu trên cùng lưới khi biết y, chia cho giá trị lớn hơn giữa 1 và chi phí tối ưu ấy. Dùng MSE nguyên bản từ policy.evaluate. Chạy lại V5 và V6 cùng dữ liệu. Bootstrap chênh lệch trung bình V7 trừ từng phương án theo cặp 20 chuỗi, 10.000 lần với seed 71234, báo cáo phân vị 2,5% và 97,5%.

## Quy hoạch động

Dùng dự báo V5. Ước lượng quan hệ giữa biến động dòng tiền và trạng thái quy mô ngày kế tiếp trên 360 ngày đầu của 25 chuỗi phát triển. Trạng thái gồm ngày, quy mô log đã loại mùa vụ theo tuần và số ngày bảo vệ còn lại d từ 0 đến 29. Khi thiếu, ngày sau có d = 29. Khi đủ, d giảm một đơn vị đến 0. Quy hoạch động trên 25 nút quy mô, dùng phân phối dự báo liên tục khi quyết định. Tích phân số dùng 64 nút Gauss–Hermite cho biến động ngày kế tiếp.

Tại mỗi trạng thái, chọn q tối thiểu hóa tổng của tổn thất chuẩn hóa kỳ vọng, giá phạt khi thiếu lặp lại và giá trị kỳ vọng ngày kế tiếp. Dùng phân phối đồng thời của sự kiện thiếu hôm nay và quy mô ngày sau. Tổn thất được trừ hằng số theo q = 0 để tính nhanh. Giá phạt chỉ áp dụng khi d > 0, bằng λ × (d/15)^s. Phần phạt chỉ dùng để chọn quyết định, không tính vào regret báo cáo.

## Lựa chọn trên 6.000 ngày phát triển

Thử 19 giá λ, 3 số mũ s và 2 kỳ hạn (240 ngày hoặc cộng 35 ngày dự báo sau kỳ để đo ảnh hưởng của điểm kết thúc). Không dùng quan sát tương lai. Chỉ báo rủi ro là tổng xác suất thiếu dự báo khi d > 0 quy về 4.800 ngày. Xếp hạng theo tổn thất kỳ vọng so với q = 0, phá hòa bằng regret phát triển. Chỉ báo và mô hình chuyển trạng thái không bảo đảm an toàn ngoài mẫu.

- V7 dùng phương án không có cửa sổ lỗi trên tập phát triển và chỉ báo ≤ 0,30. STRICT và BALANCED lần lượt dùng 0,08 và 1. LEAN chỉ lọc cửa sổ lỗi. COST bỏ cả hai điều kiện.
- NEAR chọn chỉ báo thấp nhất trong các phương án có regret phát triển thấp hơn MSE. HARD giải lại quy hoạch động với q = 65 khi d > 0. Ngay cả HARD có thể thiếu nếu nhu cầu vượt ngân sách.
- MYOPIC bỏ toàn bộ giá trị tương lai của V7. PAD giữ giá phạt V7 và kéo dài kỳ hạn tính toán 35 ngày. BASE_DP ghép cơ sở V7 với bảo vệ V6. GUARD_DP ghép cơ sở V6 với bảo vệ V7. Khi ghép, mức bảo vệ ít nhất bằng cơ sở. Không chọn lại mô hình chính sau kiểm định.
