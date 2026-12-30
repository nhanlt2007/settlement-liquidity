# Phản biện và bàn giao · V24 LEAN trong SHADOW

[Kịch bản trình chiếu](DEMO.md) · [Kiểm tra trước phiên](PREFLIGHT.md)

Các liên kết bằng chứng dưới đây trỏ đến tệp giữ nguyên từ [commit 7741b9b](https://github.com/nhanlt2007/settlement-liquidity/tree/7741b9bff82879dd35fb09777e6504d1c062dd45). Dùng dấu phẩy thập phân khi nói. Với bảng chung, Δ luôn so với MSE gốc. Khi đổi mốc so sánh, nêu tên mốc trước khi đọc số.

## Quyết định nghiên cứu

### 1. Tại sao giữ LEAN nếu chỉ đạt 1/8?

**Vì LEAN đáp ứng tiêu chí an toàn và có chi phí cùng regret thấp nhất trong nhóm không lỗi cửa sổ trên mẫu chung.** Mỗi cửa sổ 30 ngày chỉ được thiếu vốn tối đa một ngày để giữ dưới 5%. LEAN đạt 8/8 về an toàn, với 0/675.200 cửa sổ lỗi. Muốn đạt cả ba, chi phí và regret còn phải cùng thấp hơn MSE trong từng kịch bản. Chỉ kịch bản sạch đạt. Ngay cả ở nhiễu nhẹ, chi phí vẫn tăng 0,040%.

*Chỉ trên màn hình* — [Bảng chung và phân rã theo kịch bản](TABLES.md), [định nghĩa cửa sổ](PAPER.md).

### 2. Vì sao không chọn MSE gốc khi chi phí thấp hơn?

MSE gốc tốn 32,6372 triệu đồng/ngày, LEAN tốn 33,1561 triệu. **MSE có 232.717/675.200 cửa sổ lỗi** và không đạt an toàn ở kịch bản nào. Nếu hội đồng ưu tiên chi phí, cần thừa nhận lợi thế đó của MSE. Với ràng buộc an toàn đã khóa, LEAN là mốc đối chứng phù hợp hơn.

*Bằng chứng* — [TABLES.md, mục 2](TABLES.md).

### 3. Vì sao không dùng Fixed35 hoặc Static VaR95 để dễ vận hành?

Fixed35 giữ 35 triệu đồng mỗi ngày. Static VaR95 dùng phân vị 95% từ tập V24 riêng rồi cố định ở 33 triệu. **Cả hai đều có 0/8 kịch bản an toàn.** Fixed35 có 90.739 cửa sổ lỗi, Static VaR95 có 193.440 trên cùng mẫu số 675.200. Phân vị nhu cầu gộp không kiểm soát tình trạng các ngày thiếu dồn vào cùng cửa sổ. Đây là hai đối chứng mô tả bổ sung sau nghiên cứu.

*Bằng chứng* — [Bảng đối chứng tĩnh](TABLES.md), [cách chọn mốc](../../packaging/preaudit_spo/README.md).

### 4. Tại sao regret giảm 2,22% nhưng chi phí lại tăng 1,59%?

Regret đo phần chi vượt mức tối ưu nếu biết trước nhu cầu, chia cho chi phí tối ưu có chặn dưới, rồi mới lấy trung bình ngày. Vì thế cùng một khoản chi thêm có trọng số tương đối lớn hơn vào ngày có mức tối ưu thấp. Chi phí tuyệt đối lấy trung bình trực tiếp. **Giảm regret không đồng nghĩa với tiết kiệm tiền.** Hai mức trên được làm tròn từ −2,217% và +1,590% so với MSE trên cùng mẫu.

*Bằng chứng* — [Công thức trong bản thảo, mục 3](PAPER.md), [bảng chung](TABLES.md).

### 5. Vì sao LEAN từng đạt 2/8, giờ lại báo 1/8? Có chọn mẫu có lợi không?

**Hai hàng dùng hai tập khác nhau.** Mẫu gốc V24 dùng seed 241001–241400 và cho LEAN 2/8. Khi đối chiếu các phương pháp, chúng tôi dùng chung 400 chuỗi 251001–251400 của V25 và báo 1/8. Các cửa sổ kề nhau trùng 29 ngày, các kịch bản chia sẻ seed. Không coi 675.200 cửa sổ là các quan sát độc lập hay suy ra rủi ro ngoài mẫu bằng không.

*Bằng chứng* — [Hai bảng đầu](TABLES.md), [giới hạn suy luận](PAPER.md).

### 6. V25 cũng an toàn 8/8. Điều gì thực sự kích hoạt kill-switch?

V25 chỉ đạt **1/8** mục tiêu tổng hợp, dưới hoặc bằng ngưỡng dừng 3/8. Khi nhiễu nặng, chi phí tăng **3,18% so với MSE**, vượt ngưỡng 1%. Cả hai cờ dừng đều bật. So với LEAN, V25 giảm chi cơ sở 42.698 và giảm phạt 11.198 đồng/ngày nhưng tốn thêm 102.961 đồng/ngày để bảo vệ sau thiếu vốn. Kết quả ròng **+49.065 đồng/ngày** giải thích bất lợi kinh tế. Hai cờ đã khóa quyết định việc dừng.

*Bằng chứng* — [Giao thức](../../v25/PROTOCOL.md), [cờ dừng](../../v25/results/test/gates.json), [phân rã chi phí](../../packaging/preaudit_spo/NEGATIVE_ABLATION.md).

### 7. Nếu tín hiệu xác nhận có ích, sao không giữ V25?

Phép tắt từng nhóm hỏi tín hiệu có giúp ích **bên trong V25** hay không. Bật giờ xác nhận đơn giảm 15.306 đồng/ngày, bật nhóm xác nhận chi giảm 15.583 đồng/ngày. Khoảng 95% của nhóm độ tin cậy chứa 0. Các tác động đi qua cùng cổng nên không cộng dồn. So sánh cả chính sách trên cùng mẫu vẫn nghiêng về LEAN. Đồng hồ xác nhận là mô phỏng.

*Bằng chứng* — [Bảng tắt tín hiệu](TABLES.md), [phụ lục âm](../../packaging/preaudit_spo/NEGATIVE_ABLATION.md).

## Độ bền và phạm vi áp dụng

### 8. Vì sao trễ 60 phút làm chi phí tăng 6,36% và regret tăng 18,52%?

**Mốc so sánh là chính LEAN ở điều kiện shift gốc.** Dời giờ nhận làm những tin đến sau hạn bị che. Trên tám chuỗi 251001–251008, tỷ lệ ô trống tăng từ 24,15% lên 59,63%, MAE tăng từ 4,247 lên 4,611 triệu đồng. Cùng dòng tiền và trọng số, LEAN quyết định với ít thông tin hơn. Chi phí tăng từ 34,3098 lên 36,4926 triệu đồng/ngày, regret từ 1,0779 lên 1,2776. Cả hai điều kiện đều có 0/1.688 cửa sổ lỗi. Bảng không tách riêng đóng góp của từng loại chi phí trong phép thử trễ. Không ngoại suy các tỷ lệ tăng này cho ngân hàng.

*Bằng chứng* — [Tỷ lệ trên hình gốc](stress.svg), [số tuyệt đối](TABLES.md), [thiết kế thử trễ](../../packaging/preaudit_spo/README.md), [phạm vi mẫu](PAPER.md).

### 9. Làm sao biết mô hình không nhìn thấy tương lai?

Giờ xác nhận chỉ cho biết nguồn đã xác nhận. **Tin còn phải đến hệ thống trước hoặc đúng giờ quyết định.** Bộ đánh giá che thông báo muộn, dùng thông tin chốt sổ tới hôm trước và cập nhật sau quyết định. Kiểm thử thay đổi kết quả cuối ngày và phần tương lai rồi so lại các quyết định đã có. Quy trình cũng phát lại khớp 1.920 hành động LEAN. Các phép kiểm tra này chưa xác minh đồng hồ hay chất lượng dữ liệu của đối tác.

*Bằng chứng* — [Hợp đồng dữ liệu](../year2_real_data/README.md), [kiểm thử nhân quả](../year2_real_data/test_schema.py), [biên bản tái lập](REPRODUCE.md).

### 10. Hồ sơ bẩn có nhiều lỗi, vì sao phiếu chỉ ghi TERMS? Có thể phát lệnh nhầm không?

Cổng kiểm tra điều khoản trước giờ xác nhận và dừng tại lỗi đầu tiên. Mẫu bẩn có phí 150 thay vì 125 điểm cơ bản và thiếu giờ xác nhận. **ABSTAIN trả risk rỗng và bỏ qua LEAN.** Mẫu sạch được tính dự phòng ở SHADOW. Cả hai có `execution: false`. Chương trình demo không có đường thực thi giao dịch. Khi kiểm tra riêng lỗi thời gian, dùng kiểm thử biên timestamp.

*Bằng chứng* — [Mẫu bẩn](../../packaging/preaudit_spo/samples/dirty.json), [thứ tự kiểm tra](../../packaging/preaudit_spo/adapter.py), [kiểm thử cổng](../test_adapter.py).

### 11. Bốn giới hạn còn mở là gì? Mã băm chứng minh được đến đâu?

- **Dữ liệu.** Chưa kiểm định bằng chứng từ, hạn mức và timestamp ngân hàng thật.
- **API.** Đã thử lỗi bằng transport giả lập. Chưa xác nhận dịch vụ đối tác thật.
- **Chữ ký và KMS.** Có chuỗi SHA-256. Muốn phát hiện việc viết lại cả chuỗi cần mốc cuối độc lập. Chưa có chữ ký KMS hoặc kho bất biến vận hành.
- **Cảnh báo.** Các ngưỡng ngân sách chỉ phục vụ diễn tập, chưa được chủ ngân sách duyệt hay triển khai thành dịch vụ giám sát.

*Bằng chứng* — [Các mục chờ nghiệm thu](REPRODUCE.md), [phạm vi tích hợp](../year2_real_data/README.md), [dấu vết và ngưỡng đề xuất](OPERATIONS.md).

### 12. Điều kiện nào cho phép rời SHADOW?

**Bản bàn giao hiện tại không có thao tác bật giao dịch.** Trước khi xem xét thay đổi phạm vi, đơn vị phải duyệt quyền và lưu trữ dữ liệu, xác minh API và đồng hồ, đánh giá độc lập trên tập giữ kín được phép, duyệt ngân sách và cảnh báo, kiểm tra ký và lưu bằng chứng, thử tải, diễn tập ngắt và khôi phục. Cần phê duyệt vận hành riêng cùng phân tách nhiệm vụ. Khôi phục sau sự cố chỉ đưa hệ thống về SHADOW. Quyết định dừng V25 vẫn giữ nguyên.

*Bằng chứng* — [Quy trình vận hành và trách nhiệm phê duyệt](OPERATIONS.md).
