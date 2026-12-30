# Lộ trình ba năm · Từ kiểm toán mô phỏng đến chạy song song

**Mốc đối chứng là V24 LEAN.** Trên 400 chuỗi 251001–251400, LEAN có 0/675.200 cửa sổ vi phạm, giảm regret 2,217% và tăng chi phí 1,590% so với MSE gốc. Chỉ kịch bản sạch đạt đủ ba mục tiêu. Quyết định kết thúc ở V25 vẫn giữ nguyên.

![So sánh trên tập chung](year3_release/comparison.svg)

| Giai đoạn | Đầu ra đã có | Phần cần môi trường đối tác |
| --- | --- | --- |
| [Năm 1](../packaging/preaudit_spo/README.md) | Khóa bất biến, đối chứng tĩnh, Pareto, cổng ABSTAIN, phiếu một trang | Xác thực nguồn và chứng từ thực |
| [Năm 2](year2_real_data/README.md) | Ingest ba định dạng, kiểm tra thời điểm, sáu chính sách cuốn chiếu, thử lỗi API ngoại tuyến | Dữ liệu đã duyệt và hợp đồng API thực |
| [Năm 3](year3_release/PAPER.md) | Bản thảo, [bảng số liệu](year3_release/TABLES.md), [quy trình vận hành](year3_release/OPERATIONS.md), [demo](year3_release/DEMO.md) | Ký độc lập, lưu trữ, đánh giá tuân thủ và phê duyệt vận hành |

## Dùng thử

Sau khi [cài môi trường](year3_release/REPRODUCE.md), chạy tại thư mục gốc.

```sh
python -m roadmap.year3_release.demo --mode mock
```

Mở `reruns/ticket_mock/ticket.html`. Bản chạy nhanh in kết quả hai hồ sơ và ghi cả Markdown, HTML và JSON. Không yêu cầu mạng hoặc biến môi trường. Thêm `--paced` để trình bày trong ba phút.

## Cấu trúc

```text
packaging/preaudit_spo/
  adapter.py · lean.py · ticket.py · samples/
  archive.py · metrics.py · stress.py · NEGATIVE_ABLATION.md
roadmap/
  locks.py · run.sh · test_locks.py · test_adapter.py
  year2_real_data/
    schema.py · benchmark.py · live_contract.py · test_*.py
  year3_release/
    publication.py · demo.py · test_export.py
    PAPER.md · TABLES.md · REPRODUCE.md · OPERATIONS.md · DEMO.md
    synthetic_summary.json · comparison.svg · stress.svg
```

[Phụ lục âm V25](../packaging/preaudit_spo/NEGATIVE_ABLATION.md) ghi rõ mức tăng chi phí ròng 49.065 đồng/ngày so với LEAN. [Danh sách nghiệm thu](year3_release/REPRODUCE.md) phân biệt kiểm thử đã chạy và các bước còn mở.
