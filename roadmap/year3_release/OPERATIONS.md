# Hồ sơ vận hành và rà soát kiểm toán

**Trạng thái SHADOW.** Không có luồng thực thi giao dịch. Đây là thiết kế kiểm soát nội bộ để thử nghiệm. Chưa được thẩm định tuân thủ, phê duyệt vận hành hay kết nối tài khoản thật.

## Ba giai đoạn kiểm soát

| Giai đoạn | Chủ trì | Công việc và bằng chứng để qua cổng |
| --- | --- | --- |
| Năm 1 | Kỹ thuật và kiểm toán nội bộ | Khóa thẻ và mã nguồn, chạy mock, lưu bảng chênh lệch, thử từ chối chứng từ và ghi nhận sai lệch. Mọi sai khác checksum đều dừng |
| Năm 2 | Quản trị dữ liệu và đối soát | Duyệt phạm vi dữ liệu, quyền truy cập, lưu trữ, hợp đồng API và đồng hồ nguồn. Chạy song song tách mạng thực thi. Rà soát thủ công mẫu ABSTAIN, nhật ký đến muộn và sự kiện vượt hạn mức |
| Năm 3 | Quản trị rủi ro và vận hành độc lập | So khớp báo cáo, đánh giá lại trên tập giữ kín đã được phép, diễn tập sự cố và thu hồi quyền. Chỉ xem xét bước triển khai khác sau phê duyệt riêng |

Bằng chứng đi kèm gồm [bảng mô phỏng](TABLES.md), [lược đồ](../year2_real_data/README.md) và [phiếu mẫu](DEMO.md). Phần còn chờ gồm căn cứ xử lý dữ liệu và thời hạn lưu theo địa bàn, hợp đồng nhà cung cấp, phân tách nhiệm vụ, rà soát chuyển dữ liệu, thử tải, khôi phục sau sự cố và biên bản phê duyệt của đơn vị. Chủ sở hữu cần ký xác nhận cho từng mục trước khi mở phạm vi. Không đính kèm hợp đồng hoặc biên bản chứa thông tin cá nhân vào Git.

## Điểm kiểm tra trong ngày

1. Trước phiên, xác minh thẻ, cấu hình, danh sách nguồn được phép và hạn mức biết trước. Dừng khi đồng hồ sai hoặc dữ liệu không có bằng chứng.
2. Khi nhận tin, kiểm tra số tiền, trạng thái và thời gian. ABSTAIN chuyển hàng đợi rà soát, ghi mã lý do và tránh ghi nội dung gốc. Đếm riêng các ngày bị từ chối, không xóa các ngày rủi ro khỏi mẫu để cải thiện tỷ lệ.
3. Sau chốt, đối soát độc lập số tiền thật, kiểm tra thiếu vốn và cập nhật cửa sổ. Ghi cả số thiếu, mẫu số và số lần hạn mức cắt vốn. Tính riêng chi phí vốn, tiền phạt và phần bảo vệ. Chưa chốt thì không cập nhật.
4. Hàng tuần, đối chiếu chủ sở hữu cảnh báo và kết quả xử lý. Hàng tháng, đóng băng bản báo cáo theo mốc dữ liệu, tái lập tầng chính sách và đối chiếu mã băm.

## Ngưỡng đề xuất cho diễn tập

Các mức dưới đây là giả định để diễn tập. Cần chủ ngân sách phê duyệt trước khi dùng. Chưa có dịch vụ cảnh báo nền trong repo.

| Điều kiện | Phản ứng |
| --- | --- |
| Chi phí thực của 30 ngày đã chốt vượt 102% ngân sách được cấp cùng kỳ | Cảnh báo người phụ trách và phân rã nguyên nhân trong ngày |
| Vượt 105%, thiếu ngân sách được duyệt hoặc ngân sách không dương | Dừng phát khuyến nghị, chuyển đối soát thủ công |
| Có ngày thiếu thứ hai trong bất kỳ 30 ngày liên tiếp | Khóa ngay luồng khuyến nghị, lưu bằng chứng và báo quản trị rủi ro |
| Mất toàn vẹn dữ liệu, lộ thông tin, hết quyền, sai hash hoặc ghi nhận phát lệnh | Ngắt tích hợp, thu hồi quyền liên quan, mở sự cố kiểm toán |
| Lỗi timeout, sai điều khoản hoặc thiếu timestamp riêng lẻ | ABSTAIN từng hồ sơ, ghi lý do. Không thay bằng số 0 hay tái sử dụng dự phòng cũ |

## Ngắt và khôi phục

Dừng bộ lập lịch và kênh khuyến nghị, cô lập adapter, khóa quyền ghi tại hạ tầng. Xác nhận không còn đầu ra thực thi, chuyển nghiệp vụ sang quy trình đã được duyệt. Lưu dấu thời gian, phạm vi ảnh hưởng, mức vốn, chủ sự cố và mã băm. Chạy lại phiên lỗi trong môi trường tách biệt. Cần người vận hành và kiểm soát viên độc lập cùng xác nhận nguyên nhân, đối chiếu thất thoát, kiểm tra replay và ký quyết định khôi phục SHADOW. Không tự động bật lại. Quy tắc dừng nghiên cứu V25 vẫn có hiệu lực độc lập với ngưỡng budget này.

## Dấu vết và xác minh

Demo băm SHA-256 trên JSON UTF-8 sắp khóa, phân cách gọn, không chứa trường hash của chính sự kiện. Sự kiện đầu có mã trước gồm 64 số 0. Mỗi sự kiện sau nối với hash trước. Phiếu có mã cuối, mã băm của mẫu, trạng thái, chế độ, mốc thời gian, tên mô hình và kết quả. Khi kiểm tra phải lấy mã cuối từ nguồn độc lập. Hash lưu chung tệp không ngăn việc viết lại cả chuỗi.

Khi tích hợp thực tế, lưu mã cuối cùng commit, phiên bản cấu hình và định danh lần chạy trong kho chỉ ghi nối, có phân quyền tách biệt. Dùng dịch vụ ký được phê duyệt, lưu chữ ký và định danh khóa riêng với biên nhận, phân công người kiểm lại. Không đưa khóa vào ứng dụng hoặc Git. Thử phục hồi và xác minh định kỳ. Chữ ký, kho bất biến và hệ thống cảnh báo là hạng mục hạ tầng còn mở.
