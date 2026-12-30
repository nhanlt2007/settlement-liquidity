# Ba phút bảo vệ quyết định giữ V24 LEAN

[Kiểm tra trước khi chiếu](PREFLIGHT.md) · [Câu hỏi phản biện](DEFENSE_QA.md) · [Bản số liệu 7741b9b](https://github.com/nhanlt2007/settlement-liquidity/tree/7741b9bff82879dd35fb09777e6504d1c062dd45/roadmap/year3_release)

**Chuẩn bị.** Dùng bản sao cục bộ. Đặt terminal cạnh cửa sổ trình chiếu. Mở sẵn hai hồ sơ mẫu, [TABLES.md](TABLES.md) tại bảng đối chứng chung, [OPERATIONS.md](OPERATIONS.md) tại phần ngắt và khôi phục, cùng `reruns/ticket_mock/ticket.html` từ lần chạy thử. Chờ đến khi chương trình in phiếu mới rồi tải lại trang.

Từ thư mục gốc, chạy lệnh sau. Bắt đầu tính giờ khi terminal hiện `00:00`.

```sh
python -m roadmap.year3_release.demo --mode mock --paced
```

| Thời gian | Màn hình và thao tác | Lời dẫn |
| --- | --- | --- |
| 00:00–00:30 | Terminal và [dirty.json](../../packaging/preaudit_spo/samples/dirty.json). Trỏ vào `fee_bps` và `confirmed_at`. | “Đây là hồ sơ mô phỏng. Phí ghi 150 điểm cơ bản, hợp đồng quy định 125. Một đơn có trạng thái đã xác nhận nhưng thiếu giờ. Hệ thống có nên tính vốn cho hồ sơ này không?” |
| 00:30–01:00 | Chỉ dòng `ABSTAIN` trên terminal. Để nguyên hồ sơ lỗi. | “Cổng dừng ngay tại sai lệch phí. Phiếu sẽ ghi TERMS, lý do đầu tiên. LEAN chưa được gọi cho hồ sơ này. Không có đề xuất vốn và không phát lệnh.” |
| 01:00–01:45 | Mở [clean.json](../../packaging/preaudit_spo/samples/clean.json), so giờ xác nhận với `asof` rồi chỉ `settled_vnd`. | “Đây là hồ sơ mẫu riêng. Hai đơn cộng lại 1,2 triệu đồng. Sau phí 15 nghìn, số ròng 1,185 triệu khớp sổ. Cổng cho phép tính rủi ro. LEAN dùng lịch sử đã chốt và các khoản báo trước.” |
| 01:45–02:20 | Chỉ `SHADOW · VERIFIED` rồi chuyển sang [TABLES.md, mục 2](TABLES.md). Đọc hàng `V24_LEAN` và hai cột kết quả. | “Trên 400 chuỗi chung, LEAN đạt an toàn 8/8 với 0/675.200 cửa sổ lỗi. So với MSE, regret giảm 2,22% và chi phí tăng 1,59%. Chỉ kịch bản sạch đạt cả ba tiêu chí. Chúng tôi giữ LEAN làm đối chứng vì đây là điểm duy nhất trên biên Pareto đã khóa đáp ứng tiêu chí an toàn.” |
| 02:20–03:00 | Khi terminal in phiếu, tải lại `ticket.html`. Chỉ hai trạng thái, mức vốn và mã cuối trùng terminal. Chuyển sang [OPERATIONS.md](OPERATIONS.md). | “Hồ sơ sạch có mức dự phòng tham khảo 35 triệu đồng, xác suất thiếu trong ngày ước tính 0,6634%. V25 tốn thêm 49.065 đồng/ngày so với LEAN. V25 chỉ đạt 1/8 và chi phí nhiễu nặng tăng 3,18% so với MSE. Cả hai điều kiện dừng đều kích hoạt.” |
| 03:00 | Dừng ở dòng kết thúc trên terminal. | **“Giữ V24 LEAN để đối chứng. Dừng nghiên cứu ở V25. SHADOW vẫn khóa thực thi.”** |

**Nếu được hỏi về bằng chứng**, mở `reruns/ticket_mock/ticket.json` sau khi chương trình in phiếu. Hồ sơ bẩn có `risk: null`. Cả hai sự kiện có `execution: false`. Mã băm giúp kiểm tra nội dung khi có mốc đối chiếu độc lập. Chưa có chữ ký KMS.

**Nếu demo lỗi**, dừng trình diễn trực tiếp. Chỉ dùng [bảng đã khóa](TABLES.md) và nói rõ đó là kết quả lưu trữ. Không chuyển sang remote hoặc dùng phiếu cũ làm kết quả của phiên này.

Nguồn đối chiếu gồm [nhịp chạy](demo.py), [phiếu và lời dẫn gốc](https://github.com/nhanlt2007/settlement-liquidity/blob/7741b9bff82879dd35fb09777e6504d1c062dd45/roadmap/year3_release/DEMO.md), [phân rã chi phí](../../packaging/preaudit_spo/NEGATIVE_ABLATION.md) và [quyết định dừng](../../v25/results/test/gates.json).
