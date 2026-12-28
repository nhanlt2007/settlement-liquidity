# Đối soát giao dịch và tối ưu dự phòng thanh khoản

Mở [dashboard ngoại tuyến](demo/dashboard.html) trong trình duyệt. Không cần máy chủ. Các số liệu trong bản demo đến từ dữ liệu mô phỏng, không phải sao kê hoặc hợp đồng thực. Xem hai bản đề cương bên cạnh thư mục này trong tệp ZIP.

## Đọc kết quả

- Chọn kịch bản và mô hình. Kéo thanh chọn ngày để xem nhu cầu, dự báo, cận và số vốn giữ lại. Bảng đối soát luôn so sánh hai chế độ bật và tắt cổng.
- Tập kiểm định có 240 ngày, tương ứng 23.040 giao dịch tại các ngày ra quyết định cho hôm sau. Mỗi ngày xuất hiện một lần trong từng cặp kịch bản và phương pháp. 14.400 dòng quyết định là kết quả phát lại, không phải 14.400 quan sát độc lập.
- Phép so sánh chính là FULL với MSE. Trong lần chạy chuẩn, FULL có regret trung bình 1,207 so với 1,188 của MSE. Khoảng 95% của chênh lệch chứa 0. Không có bằng chứng để ưu tiên SPO+ ở đây. B2 có regret thấp nhất nhưng bỏ kiểm chứng nguồn. Kết quả đó không chứng nhận tính hợp lệ của chứng từ.
- Ví dụ về giới hạn vốn nằm ở kịch bản trễ toàn bộ. FULL có cận vượt vốn 23 ngày và thực thiếu 12 ngày. Cận vượt vốn và thiếu tiền thật là hai biến khác nhau.
- Lỗi OCR và lỗi số được tạo ở hai vị trí khác nhau, giữ cùng biên độ. Trường reason tách quote và number, với ưu tiên từ chối khi thiếu nguồn. Đây không phải phép đo độ chính xác của một mô hình OCR hay LLM.

## Chạy lại trên macOS Apple silicon

Đã kiểm tra với CPython 3.13.14. Mở Terminal tại thư mục chứa README này. Cần có uv và Python 3.13. Dùng thư mục kết quả mới cho mỗi lần chạy. Tệp launch.sh dùng chung thư viện OpenMP của PyTorch cho LightGBM trên macOS.

```sh
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r vendor/versions-macos.txt vendor/evidroute-1.7.0-*.whl
export PYTHON="$PWD/.venv/bin/python"
sh launch.sh test
sh launch.sh --out replay
"$PYTHON" checks/verify.py replay
```

Để kiểm tra bản đã đóng gói mà không cài thư viện học máy, dùng Python 3.10 trở lên và chạy `python3 checks/verify.py demo`. Tập lệnh kiểm tra dấu vân tay mã nguồn, các ngày, chi phí, nghiệm biết trước, ràng buộc, chuỗi đồ thị, số lần vi phạm và phân luồng. Không chạy với tùy chọn Python -O vì tùy chọn đó tắt assert.

Để kiểm tra độ nhạy theo khởi tạo, giữ nguyên cơ sở dữ liệu demo và chạy riêng lệnh sau sau khi đã đặt PYTHON như trên.

```sh
DYLD_LIBRARY_PATH="$("$PYTHON" -c 'import importlib.util,pathlib;print(pathlib.Path(importlib.util.find_spec("torch").origin).parent/"lib")')" "$PYTHON" checks/seeds.py > replay/seeds.csv
```

Trên hệ khác có thể thử cài `requirements.txt` nếu có các gói tương thích. Tệp wheel trong vendor dành riêng cho macOS ARM64 và đi kèm giấy phép MIT của EvidRoute. Chưa kiểm thử trên Windows hoặc Linux. Không dùng tùy chọn cho phép nhiều bản OpenMP chạy đồng thời.

## Bản đồ tệp

| Tệp | Nội dung |
| --- | --- |
| settings.json | Seed, dung sai, cửa sổ, mức phạt, ngân sách và cấu hình học |
| schema.sql, ledger.py | Lược đồ, dữ liệu mẫu, phân luồng và kịch bản trễ |
| policy.py | Dự báo, hàm SPO+, chọn nghiệm và cập nhật ACI |
| run.py, report.py, template.html | Chạy nghiên cứu, thống kê và xuất trang HTML |
| test_study.py | 11 kiểm thử, gồm đạo hàm số, chặn rò rỉ thời gian và nghiệm khi thiếu vốn |
| demo/demo.sqlite | Hợp đồng có phiên bản, sổ giao dịch, nhãn và dòng tiền |
| demo/audit.csv.gz | Nhật ký qua cổng. Nối id với ledger.id, sau đó nối ref với contracts.ref |
| demo/decisions.csv | Từng ngày, mốc cắt, dự báo, cận, quyết định, chi phí và regret |
| demo/summary.json | Cấu hình, phiên bản, SHA-256, chỉ số chung, từng kỳ và chênh lệch ghép cặp |
| demo/series.json | Chuỗi đồ thị làm tròn bốn chữ số. Dùng decisions.csv khi tính lại |
| demo/seeds.csv | Năm lần khởi tạo trên cùng dữ liệu chuẩn, không gộp vào khoảng bootstrap |

Thư mục ban đầu không phải kho Git nên trường commit để trống. Dùng SHA-256 trong meta.files để định danh mã chạy và SHA256SUMS ở gốc gói để xác minh bản phát hành. Thời gian đo có thể thay đổi theo máy. p50 và p95 của gate đo một dòng đã đọc vào bộ nhớ. Thời gian quyết định gồm dự báo, dựng cận khi có và chọn mức dự phòng.

## Hợp đồng đầu vào

Dùng cơ sở dữ liệu SQLite do người dùng kiểm soát, tạo đúng thứ tự cột trong schema.sql. Đầu vào được mở chỉ đọc. Mỗi ngày ISO YYYY-MM-DD phải liên tiếp, có bản ghi cash và ít nhất một giao dịch. Với mặc định cần ít nhất 460 ngày. Mỗi ledger.id phải có một nhãn truth. Các khóa tài liệu phải ổn định và không tái sử dụng giữa phiên bản. Câu phí chuẩn có dạng `M01 fee 125 bps`. Mức 125 bps tương ứng 1,25%. Nguồn cần chuẩn hóa trước bằng bộ chuyển đổi riêng nếu dùng PDF hoặc ảnh quét. Chỉ dùng bản sao đã loại bỏ dữ liệu định danh. Nhật ký xuất vẫn chứa mã giao dịch, mã điều khoản và chênh lệch, cần lưu trong phạm vi được phép.

```sh
sh launch.sh --db /duong/dan/da-an-danh.sqlite --out external-run
```

- ledger.paid là giá trị thanh toán của dòng đã quan sát khi chốt sổ. cash.inflow là tiền đã về thực tế. Không suy ra dòng tiền thực bằng cách loại bỏ khoản đang rà soát.
- truth.mismatch là nhãn sai lệch đã xác nhận độc lập. truth.invalid biểu thị thiếu nguồn, câu sai hoặc số không có căn cứ. Độ tin cậy thấp tự nó không phải nhãn sai. Cần đồng bộ quy ước dung sai khi so sánh với nhãn. Dữ liệu mô phỏng cố định nhãn theo dung sai gốc 1 đồng.
- Mỗi đặc trưng phải có trước quyết định, kể cả dòng tiền ngày vừa chốt. Nếu nguồn có bản ghi đến muộn, cần dựng ảnh chụp đúng thời điểm, lưu thời gian nhãn sẵn sàng và sửa lịch cập nhật trước khi chạy. Công cụ chưa tự khôi phục lịch sử sửa đổi hay kiểm chứng nguồn gốc của hợp đồng.
- B1, B2 và RAW vẫn kiểm tra đẳng thức theo mức phí ứng viên. Điểm cổng để dựng AURC là 2 lần chỉ báo bằng chứng lỗi cộng 1 trừ độ tin cậy, cộng min(20 × |chênh lệch| / doanh số, 1). Nhánh bỏ cổng chỉ dùng số hạng cuối. Chấm rủi ro trên mọi điểm đồng hạng cùng lúc. Quyết định vận hành dùng quy tắc ưu tiên ABSTAIN, REVIEW rồi AUTO.
- Phần tối ưu dùng nghiệm đỉnh chính xác trên lưới hữu hạn trong PyTorch. Không cần cvxpylayers hay PyEPO. Cách này chỉ áp dụng cho bài toán một quỹ với các mức vốn liệt kê được. Chưa có tối ưu liên kỳ hoặc cơ chế giao dịch tiền thật.

## Cơ sở phương pháp

Hàm mất mát dựa trên [Elmachtoub và Grigas](https://arxiv.org/abs/1710.08005). Bước cập nhật mức sai số tham khảo [Gibbs và Candès](https://arxiv.org/abs/2106.00170). Thuật toán dùng cửa sổ hữu hạn, chặn và đặt lại mức sai số mỗi kỳ. Mục tiêu 5% cần đánh giá thực nghiệm. Thư viện [EvidRoute](https://github.com/nhanlt2007/evidroute) kiểm tra trích dẫn và độ khớp. Quy tắc phí trong ledger.py là quy tắc mẫu tự xây dựng vì chưa có kho merchant-revenue-assurance-agent để đối chiếu.
