# Tái lập và nghiệm thu

Dùng clone đầy đủ có lịch sử và các thẻ study-v23, study-v24, study-v25. Tệp ZIP hay clone nông thiếu thẻ sẽ dừng ở kiểm tra bất biến. Chạy từ thư mục gốc. Môi trường kiểm thử là CPython 3.13.14 với các phiên bản cố định trong hai tệp requirements.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r roadmap/year2_real_data/requirements.txt
PYTHON="$PWD/.venv/bin/python" sh roadmap/run.sh
```

Cài gói cần kho phụ thuộc hoặc bộ wheel cục bộ. Sau bước đó lệnh chạy toàn bộ dùng mock, không yêu cầu khóa dịch vụ. Lệnh kiểm tra cả đầu và cuối, chạy unittest, tái tính hai mốc tĩnh, phát lại stress, đối chiếu bốn tệp công bố rồi xuất phiếu chạy thử. Không chạy lại quy trình huấn luyện cũ. Không dùng dữ liệu trong thư mục đầu vào cá nhân.

## Danh sách kiểm tra

- [x] Thẻ V23 `dd6a846`, V24 `ccc2b89`, V25 `d743a6d`. Kiểm tra cây Git và 179 mã SHA-256 từ manifest V25.
- [x] Giữ riêng nhóm hiệu chuẩn VaR 241001–241400, nhóm đối chiếu 251001–251400 và nhóm thử sức chịu đựng 251001–251008 thuộc nhóm đối chiếu.
- [x] 194/194 kiểm thử ngoại tuyến đạt, không bỏ qua kiểm thử nào trong discovery. 170 cũ và 24 mới. Cụ thể có 3 kiểm thử khóa và ignore, 5 cổng, 3 công thức và Pareto, 4 hợp đồng remote giả lập, 6 dữ liệu và tính nhân quả, 3 xuất bản và giải trình.
- [x] Khớp 1.920 quyết định và nhãn lịch sử. Hai nhánh đánh giá lag cùng tập tiền và cùng hạn mức. Không nối cửa sổ giữa hai seed.
- [x] Tái tạo các bảng, hai SVG và bản tổng hợp mô phỏng. Đối chiếu nội dung CLI, HTML, Markdown và JSON. Kiểm tra bản in A4 một trang và chiều rộng 390 px bằng Chromium ngoại tuyến.
- [ ] API bên ngoài qua job opt-in và dữ liệu đối tác được phê duyệt. Chưa có kết quả thực tế.
- [ ] Chứng thực chữ ký độc lập, quản lý khóa, phê duyệt tuân thủ, kiểm thử tải và khôi phục hạ tầng.

## Chạy riêng từng phần

| Lệnh sau khi kích hoạt môi trường | Công dụng |
| --- | --- |
| `python -m roadmap.locks` | Kiểm tra thẻ, thư mục và phụ thuộc |
| `python -m unittest discover -s roadmap -t . -v` | Chỉ chạy kiểm thử mới |
| `python -m roadmap.year3_release.publication --check` | Đọc snapshot mô phỏng và CSV khóa, tái tạo TABLES.md và hai hình |
| `python -m roadmap.year3_release.publication --recompute --check` | Tính lại cả snapshot từ nhật ký và bộ sinh, không cần chạy mô hình MSE |
| `python -m roadmap.year3_release.demo` | In phiếu và ghi ba định dạng |
| `python -m roadmap.year3_release.demo --paced` | Kịch bản có nhịp trình bày ba phút |

Bản chuẩn nằm trong thư mục này. Mọi đầu ra mới nằm dưới `reruns/`. `--check` so sánh từng byte và dừng khi khác. Sai khác ở chữ số cuối có thể phát sinh do thư viện toán hoặc phần cứng. Phải điều tra và ghi nhận trước khi chấp nhận, không tự thay snapshot.

## Bản đồ nguồn

[CSV V23](../../v23/results/test/summary.csv) và [CSV V24](../../v24/results/test/summary.csv) cung cấp các hàng theo tập gốc. [Bảng V25](../../v25/results/test/summary.csv), [Pareto](../../v25/results/test/pareto.csv), [ablation](../../v25/results/test/ablation.csv) và [gates](../../v25/results/test/gates.json) cung cấp các hàng lịch sử còn lại. [Snapshot](synthetic_summary.json) chỉ chứa số liệu gộp mô phỏng phục vụ [bản thảo](PAPER.md). Không sử dụng tệp benchmark cục bộ trong quy trình công bố.
