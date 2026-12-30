# Năm 1 · Kiểm toán trước khi tính dự phòng

**Trạng thái hiện tại là chạy song song, không có quyền phát lệnh.** Cổng kiểm tra bằng chứng xử lý hai chứng từ mẫu. Bộ đánh giá đọc dữ liệu khóa độc lập với demo. Trạng thái SHADOW chỉ biểu thị một phép tính tham khảo.

## Chạy tại thư mục gốc

Cần bản sao Git có đủ thẻ và môi trường theo [hướng dẫn tái lập](../../roadmap/year3_release/REPRODUCE.md). Mã nằm tại đây và được nạp qua `roadmap.preaudit_spo` để tránh xung đột với thư viện Python `packaging`.

```sh
python -m roadmap.year3_release.demo --mode mock
```

Mở `reruns/ticket_mock/ticket.html` hoặc đọc `ticket.md` và `ticket.json` cùng thư mục. Các lần chạy ghi lại phiếu mẫu. Muốn lưu bằng chứng cần chuyển bản sao sang kho lưu vết riêng. [Kịch bản thuyết trình](../../roadmap/year3_release/DEMO.md) có các mốc từng phút.

```text
Chứng từ mẫu ──► Mock hoặc Remote ──► DocExtractor ───► kiểm tra chứng từ gốc
                                            │
      Thiếu trường, giờ trễ, lệch phí ◄─────┤
                   │                        │ hợp lệ + lịch sử đã chốt
                   ▼                        ▼
              ABSTAIN               V24 LEAN → SHADOW
                   └───────────┬────────────┘
                      Phiếu + chuỗi SHA-256
```

[Adapter](adapter.py) đối chiếu điều khoản mẫu 125 điểm cơ bản, phí làm tròn nửa lên, số tiền ròng 1.185.000 đồng, mã bằng chứng và hạn mức 65 triệu. Xác nhận phải có trạng thái hợp lệ, xảy ra trong 24 giờ trước hoặc đúng thời điểm quyết định. Demo yêu cầu mỗi nhóm có ít nhất một thông báo, tối đa 12 đơn và 3 khoản chi. Không tự điền giá trị thiếu. Nếu phản hồi khác chứng từ, kết nối lỗi, mô hình lỗi hoặc vượt hạn mức thì trả ABSTAIN. Chỉ ghi lý do đầu tiên.

[LEAN](lean.py) dùng trực tiếp dự báo V23 và quy hoạch động V24 với beta 0,36 và phạt 180.000. Demo dùng 480 ngày lịch sử mô phỏng đã chốt của seed 251001, kịch bản standard. Dòng hiện tại chứa các khoản báo trước từ chứng từ. Ngày đầu chưa có thời gian bảo vệ còn lại. Xác suất thiếu là ước lượng của mô hình tại mức vốn đề xuất cho **một ngày**.

## Kiểm tra trên hồ sơ đã khóa

| Lệnh | Đầu ra trong `reruns/audit/` |
| --- | --- |
| `python -m roadmap.preaudit_spo.archive` | `comparison.json` gồm số liệu gộp, từng kịch bản, biên Pareto |
| `python -m roadmap.preaudit_spo.stress` | `stress.json` gồm từng seed, từng biến thể và độ nhạy |
| `python -m roadmap.year3_release.publication --recompute --check` | Xuất lại [bảng và hình](../../roadmap/year3_release/TABLES.md) tại `reruns/publication/` và kiểm tra bản công bố |

Bốn hàng MSE, V23, V24 LEAN và V25 lấy từ [tổng hợp khóa](../../v25/results/test/summary.csv) rồi đối chiếu [bảng chung](../../v25/results/test/comparison.csv). Không tái huấn luyện. Hai mốc tĩnh chấm trên nhãn y lưu theo phương pháp MSE. Mốc 35 triệu là đối chứng mô tả do nhóm triển khai chọn. Mốc VaR 95% tính trên tập V24 riêng rồi giữ nguyên ở tất cả ngày. Không dùng các mốc này để chọn lại thuật toán.

**V24 LEAN đạt 0/675.200 cửa sổ vi phạm nhưng chỉ 1/8 mục tiêu tổng hợp.** Chỉ kịch bản sạch giảm cả chi phí và regret. Ở bảy kịch bản còn lại chi phí cao hơn MSE. Phân tích [kết quả âm V25](NEGATIVE_ABLATION.md) giữ nguyên quyết định dừng.

## Đổi điều kiện, giữ nguyên chính sách

Dùng tám seed 251001–251008 thuộc shift. Tái tạo đầu vào bằng bộ sinh V13 và đối chiếu đúng cả nhãn lẫn 1.920 hành động LEAN gốc trước khi thử biến thể. Giữ 480 ngày đầu. Mỗi điều kiện chấm 240 ngày sau, tổng 1.688 cửa sổ.

* Đảo vị trí ba khối 80 ngày, giữ trình tự trong khối. Phép đổi thứ tự cũng làm thay đổi sự khớp với chu kỳ tuần.
* Dời thời điểm nhận tin thêm 60 phút. Đồng hồ mẫu nhận tin trước giờ chốt 90 hoặc 30 phút tùy vị trí chẵn hoặc lẻ. Thông báo muộn bị che. Các mốc thời gian này chỉ phục vụ kiểm thử.
* Cộng vào **nhu cầu đã chặn dưới tại 0** một lượng tăng tuyến tính từ 0 đến 4 triệu. Đây là cú sốc nhãn ngoài mô hình. Không sửa số tiền báo trước.

## Phạm vi chưa kiểm chứng

Chưa có ảnh OCR thật, hợp đồng thật, hạn mức ngân hàng, đồng hồ xác nhận thực tế hay số liệu độ trễ API thật. `mock` đọc JSON cấu trúc sẵn. Giao diện `LLMClient` cho phép thay bộ trích xuất. `remote` giới hạn ở hai mẫu công khai đã ghim mã băm, chỉ đọc cấu hình khi chọn chế độ đó. Xem [hợp đồng tích hợp](../../roadmap/year2_real_data/README.md). Không gắn adapter này vào hệ thống chuyển tiền.
