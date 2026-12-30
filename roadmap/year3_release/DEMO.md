# Kịch bản 180 giây

Từ thư mục gốc, chạy `python -m roadmap.year3_release.demo --paced`. Bỏ cờ để chạy nhanh cùng logic. Cả hai mặc định dùng mock.

| Mốc | Thao tác và lời dẫn |
| --- | --- |
| 00:00 | Mở [hồ sơ bẩn](../../packaging/preaudit_spo/samples/dirty.json). Phí 150 điểm cơ bản lệch hợp đồng 125, thiếu một giờ xác nhận |
| 00:30 | Dừng tại ABSTAIN với lý do đầu tiên TERMS. Mở JSON để chỉ ra risk rỗng và execution luôn false |
| 01:00 | So sánh [hồ sơ sạch](../../packaging/preaudit_spo/samples/clean.json). Tổng hai đơn 1,2 triệu đồng, trừ phí 15 nghìn đồng, còn 1,185 triệu đồng |
| 01:45 | Giải thích việc dùng 480 ngày lịch sử và tối đa 12 đơn cùng 3 khoản chi. LEAN chọn 35 triệu đồng, ước lượng xác suất thiếu trong ngày 0,6634% |
| 02:20 | Mở `reruns/ticket_mock/ticket.html`, đối chiếu CLI, Markdown và JSON. Chỉ mã cuối chuỗi để lưu riêng. In A4 một trang |
| 03:00 | Kết thúc bằng trạng thái khóa lệnh và kết quả lịch sử 1/8. Không suy ra an toàn cho ngân hàng từ xác suất một ngày |

Phiếu chỉ hoàn tất khi đủ hai sự kiện. Nếu thuyết trình lần đầu, chạy nhanh trước để có bản xem trước cho mốc 00:30. Các lần chạy tạo cùng nội dung trong cùng môi trường. Thời gian chờ khi trình bày không đi vào mô hình.
