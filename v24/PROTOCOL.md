# V24 · Giao thức khóa trước khi chấm trên dữ liệu mới

## Tiêu chí chính

Từng kịch bản phải có chi phí và regret chuẩn hóa trung bình thấp hơn nghiêm ngặt so với MSE gốc trên cùng ngày, đồng thời dưới 5% ngày thiếu vốn trong từng cửa sổ trượt 30 ngày. Tối đa một ngày thiếu mỗi cửa sổ, bước trượt 1, không nối chuỗi. Thành công chung đòi hỏi 8/8 kịch bản. Không chọn lại chính sách dựa trên mẫu kiểm định.

Giữ công thức V23. Vốn q nguyên từ 0 đến 65 triệu đồng. Nhu cầu y không bị chặn trên. Chi phí C = q + 12 max(y − q, 0). Chi phí biết trước O là giá trị nhỏ nhất trên cùng lưới. R = (C − O)/max(1,O). Tính R từng ngày trước khi lấy trung bình. Mỗi lần thiếu y > q kích hoạt 29 ngày bảo vệ tiếp theo, kể cả thiếu lặp. Bắt đầu kỳ chấm với 0 ngày bảo vệ. Không đặt lại ở kỳ tái huấn luyện.

## Phân tách dữ liệu

- Khớp bảng trên 400 chuỗi cũ 231001–231400. Chọn cấu hình trên toàn bộ 600 chuỗi cũ bao gồm tập khớp cùng 232001–232200. Tập phát triển có chồng lấn nội bộ.
- Mẫu kiểm định mới gồm 400 chuỗi 241001–241400, mỗi chuỗi 720 ngày, 96 giao dịch/ngày và chấm 240 ngày cuối. Tạo dữ liệu đầu vào, hai mốc MSE và bảng đối soát riêng trước lúc khóa. Chỉ chấm chính sách V24 sau khi khóa. Tám kịch bản clean, mild, standard, severe, shift, merchant, outage, joint theo V13. Chính sách dùng tối đa 12 đơn và 3 khoản chi báo trước, không nhận seed hay tên kịch bản.
- Giữ phân phối hỗn hợp V23. Dùng quy ước trung điểm cho xác suất trong các khoảng nguyên và đại diện 66 cho phần trên 65 khi tính kỳ vọng. Đánh giá kết quả theo nhu cầu thực. Hai mốc MSE dùng ACI. Chấm xác suất theo chín ngưỡng cố định của MOMENT như V23. Bảng đối soát riêng dùng năm seed đầu với lỗi OCR hoặc sinh số 1%, 3%, 5%.

## Tối ưu và đối chứng

Ước lượng chuyển nhóm của 24 nhóm từ toàn bộ cặp ngày liên tiếp trong từng chuỗi khớp. Trong mỗi nhóm, chọn ngẫu nhiên tối đa 1.600 phân phối với seed 240421. Tính đường chi phí nhỏ nhất theo giá thiếu trên 122 nút từ 0 đến 10⁷, lấy trung bình sau khi tối thiểu hóa riêng từng ngày. Nội suy tuyến tính khi tính giá trị tiếp diễn. Giải lùi 240 bước cho 30 trạng thái bảo vệ. Lúc ra quyết định xét trực tiếp cả 66 mức q trong từng trạng thái. Giá trị cuối kỳ bằng 0. Phạt thiếu lặp chỉ dùng khi chọn hành động.

Thử 7 trọng số β và 16 mức phạt λ. Loại cấu hình thiếu lặp trên tập phát triển hoặc tổng xác suất thiếu dự báo trong các ngày bảo vệ vượt 0,55 (V24), 0,2 (SAFE), 3 (LEAN). Xếp hạng theo số kịch bản đạt, sau đó tối thiểu hóa chênh lệch tương đối tệ nhất cộng 3 lần trung bình chênh lệch chi phí và 0,35 lần trung bình chênh lệch regret. Hòa thì chọn mã nhỏ nhất. OPEN chỉ tối thiểu hóa chênh lệch tệ nhất rồi trung bình chênh lệch chi phí. [Cấu hình đã khóa](results/frozen.json) chọn V24 mã 57, β = 0,24 và λ = 340.000.

LADDER dùng cùng giá trị tiếp diễn và cùng hành động cơ sở như V24. Khi cần bảo vệ, chỉ cho chọn 17 phân vị cũ nâng tối thiểu lên mức cơ sở. So sánh thêm MSE, MSE_INFO, V22, V22G, V23 và V23G. Báo cáo bootstrap ghép cặp 10.000 lượt theo chuỗi, giữ chung tám kịch bản, seed 241234, khoảng phân vị 95% chưa điều chỉnh đa so sánh. Phân tích cận hồi cứu dùng y sau khi chốt, tách khỏi phương pháp vận hành.
