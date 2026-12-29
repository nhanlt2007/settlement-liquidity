# V21 · Giao thức trước khi chấm chính sách

## Tiêu chuẩn chính

Chấm đúng một chính sách V21 trên 300 chuỗi mới từ seed 211001 đến 211300. Đã bắt đầu sinh dữ liệu và tính mốc MSE trước khi khóa, chỉ dùng 1.250 chuỗi cũ để tối ưu. Mỗi chuỗi có 720 ngày mô phỏng, 96 giao dịch/ngày. Chấm 240 ngày cuối. Dùng tám kịch bản V13 theo đúng thứ tự clean, mild, standard, severe, shift, merchant, outage, joint. Không lấy bù tin thiếu trong tối đa 12 đơn và 3 khoản chi. Giữ nguyên mốc MSE gốc, thêm MSE_INFO với đặc trưng V13, HYBRID, V20 và V20G. RAW, STRICT và ECON là đối chứng nội bộ. Không đổi chính sách chính sau khi chấm.

Trong mỗi kịch bản phải giảm nghiêm ngặt cả chi phí trung bình và regret trung bình so với MSE trên cùng 72.000 ngày. Đồng thời **từng** cửa sổ 30 ngày, trượt một ngày, phải có tỷ lệ thiếu vốn dưới 5%. Tối đa một lần thiếu trong 30 ngày. Xét 211 cửa sổ mỗi chuỗi, không nối chuỗi, không đặt lại lịch sử thiếu vốn ở ranh giới tái huấn luyện. Khởi tạo lịch sử trống. Chỉ công nhận mục tiêu chung khi đạt 8/8.

Với q nguyên từ 0 đến 65 triệu đồng, y là nhu cầu thực tế, thiếu khi y > q. Chi phí C = q + 12 max(y − q, 0). Lấy O là min chi phí nếu biết y trên đúng lưới này. Tính R = (C − O) / max(1, O) từng ngày rồi lấy trung bình. Chênh lệch tương đối là tỷ số hai trung bình trừ một. Bootstrap 10.000 lượt ghép cặp theo seed, giữ chung tám kịch bản của cùng seed, RNG 211234. Báo cáo khoảng phân vị 2,5–97,5%, không dùng để thay đổi tiêu chí đạt.

## Khóa mô hình

- Gom 770 seed phát triển V20 và hai đợt V20 mỗi đợt 240 seed. Xác suất đuôi MOMENT theo lưới 0–65. Nhóm ngày theo sáu trạng thái V20 và bốn khoảng dự báo điểm với mốc 10, 16, 22. Ước lượng chuyển trạng thái giữa hai ngày kề trong cùng chuỗi. Dùng mô hình Markov gộp, giả định trạng thái ngày sau độc lập với biến cố thiếu khi biết nhóm hiện tại.
- Quy hoạch động 240 ngày, giá trị cuối bằng 0, 30 mức thời gian bảo vệ còn lại. Sau mỗi lần thiếu, kể cả thiếu lặp, trạng thái ngày sau là 29. Nếu đủ vốn thì giảm một, tối thiểu 0. Chọn một trong 16 ngưỡng cơ sở hoặc 17 ngưỡng bảo vệ. Giá trị một bước gồm (1 − β) E[C] + 23 β E[R] và phạt λ nhân xác suất thiếu lặp. Hệ số 23 cân bằng thang đo. Chỉ tính C và R gốc khi báo cáo.
- Thử 80 cặp β, λ. RAW ưu tiên không thiếu lặp rồi tối đa số kịch bản đạt, tối thiểu chênh lệch tương đối bất lợi nhất, trung bình và mã cấu hình. STRICT thêm điều kiện λ ≥ 400.000. ECON tối thiểu hóa trung bình của giá trị lớn hơn giữa hai chênh lệch tương đối mỗi kịch bản, bỏ điều kiện thiếu lặp.
- Thử thêm 45 cấu hình với trần xác suất theo nhóm và thời hạn còn 1–10, 11–20 hoặc 21–29 ngày. Khi thiếu lặp trên tập phát triển, siết ngưỡng ô tương ứng về mức lớn nhất vẫn đủ cho các ngày lỗi đã thấy, giải lại cả bảng tối đa năm lần. Chỉ xét cấu hình không thiếu lặp có tổng xác suất thiếu trên ngày bảo vệ ≤ 4,5. Dùng thứ tự xếp hạng như RAW. V21 được chọn là cấu hình 37, β = 0,5, λ = 4.000. Các ngưỡng là tham số mô hình, không bảo đảm kết quả mẫu mới.
- Báo cáo MAE, MSE, RMSE, bias theo dự báo điểm, mức bao phủ dự phòng, tỷ lệ thiếu ngày và cửa sổ, p95 và trung bình 5% regret cao nhất. Đo độ bao phủ cận ACI riêng cho hai mốc MSE. Đo đối soát độc lập trên năm seed đầu, 240 lô trước các ngày dự báo, với bảy mức kiểm tra chứng từ. Không gộp các ca OCR và lỗi số vào tám kịch bản thanh khoản.
