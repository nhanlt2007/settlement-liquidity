# V23G · Kiểm định bổ sung độc lập

Sau đợt 231001–231400, V23 thiếu lặp trên cùng một seed ở ba kịch bản. Với cơ sở V23 cố định, cận dưới hồi cứu trên 17 mức bảo vệ vẫn cao hơn MSE trong kịch bản nặng. Vì thế đợt hai thay cả cách chọn vốn cơ sở và quy tắc bảo vệ. Giữ nguyên kết quả và kết luận đợt đầu.

## Quy tắc mới

Giữ phân phối hỗn hợp. Dùng bảng chuyển nhóm và chi phí V23 để tính ngược giá của lần thiếu đầu tiên. Gọi g là nhóm hiện tại, n là số ngày còn cần bảo vệ. Với F bằng kỳ vọng giá trị ngày sau theo chuyển nhóm, giá bằng F(g,29) − F(g,0). Bảng này dùng 16 hành động cơ sở xấp xỉ của V23, một ngưỡng bảo vệ cố định và phạt thiếu lặp 25.000. Bước cải thiện sau đó xét toàn bộ 66 mức q cho từng ngày tự do.

$$
q^* = \arg\min_{q\in\{0,\ldots,65\}}\left((1-\beta)\mathbb E_t C(q)+23\beta\mathbb E_t R(q)+s\,[F_t(g,29)-F_t(g,0)]p_t(q)\right).
$$

Chọn mức nhỏ hơn nếu hòa rồi chặn ở mức bảo vệ. Khi còn ngày bảo vệ, chọn q nhỏ nhất có xác suất thiếu dự báo không quá τ, chặn tại 65. Giá trị cuối kỳ bằng 0. Đây là một bước cải thiện gần đúng dùng thông tin của ngày hiện tại.

## Lựa chọn và kiểm định

Khảo sát 96 cấu hình trên 640 chuỗi phát triển của V22. Loại ứng viên có thiếu lặp, tổng xác suất thiếu trong ngày bảo vệ trên 0,5 hoặc trung bình thay đổi regret theo kịch bản không âm. Xếp hạng như [V23](PROTOCOL.md). Chọn mã 58, β = 0,22, τ = 0,000004, s = 1. Khóa [direct.json](results/direct.json) trước khi chấm.

Dùng 200 chuỗi mới 232001–232200, ghép cặp cả 11 chính sách. Dữ liệu và hai mốc MSE được chuẩn bị riêng. V23G là chính sách chính của đợt này. Áp dụng đúng tiêu chí thắng và bootstrap V23, không gộp hai đợt để chọn phương pháp. Mỗi phương pháp có 337.600 cửa sổ. So sánh với MSE, V23 và các đối chứng trên cùng 200 chuỗi. Đánh giá xác suất theo chín ngưỡng và đối soát chi tiết thuộc đợt đầu.
