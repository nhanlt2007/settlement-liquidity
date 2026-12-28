# V8 · Phân vị có điều kiện và dự phòng thích ứng

**Chưa đạt đồng thời hai mục tiêu.** V8 giữ tỷ lệ thiếu vốn dưới 5% ở cả 4.220 cửa sổ của đợt chính và 4.217/4.220 cửa sổ của đợt bổ sung. Regret cao hơn MSE gốc 15,95% và 13,45% trên hai đợt tương ứng. Dữ liệu là mô phỏng, dùng lịch thu gốc trong cả hai đợt.

[Dashboard ngoại tuyến](results/comparison.html) · [Giao thức chính](PROTOCOL.md) · [Giao thức bổ sung](SECOND.md) · [Kết quả chính](results/test/summary.csv) · [Kết quả bổ sung](results/second/summary.csv)

## Đợt chính

[Khóa mô hình trước kiểm định](https://github.com/nhanlt2007/settlement-liquidity/commit/71f77d88f80d85b4f542faacc7a83b1b9abe3ad3) sau [24.024 cấu hình](results/search.csv) trên 25 chuỗi phát triển. Kiểm định 17 phương án trên 20 chuỗi mới, seed 81001–81020. Bảng chọn các phương án tiêu biểu. Vốn cơ sở và thực giữ tính bình quân trên mọi ngày, đơn vị triệu đồng.

| Phương án | Cơ sở | Thực giữ | Regret | Ngày thiếu | Cửa sổ lỗi | Cao nhất |
|---|---:|---:|---:|---:|---:|---:|
| MSE gốc | 30,51 | 30,51 | 1,2902 | 181 | 1.389 | 16,67% |
| V7 | 31,98 | 33,96 | 1,5030 | 60 | 0 | 3,33% |
| **V8** | **31,61** | **33,76** | **1,4959** | **59** | **0** | **3,33%** |
| RAW | 31,57 | 33,78 | 1,4977 | 60 | 0 | 3,33% |
| GLOBAL | 31,66 | 33,72 | 1,4959 | 58 | 0 | 3,33% |
| NO_CAP | 32,09 | 33,96 | 1,5090 | 55 | 0 | 3,33% |
| NO_FLOOR | 31,50 | 33,77 | 1,4900 | 64 | 0 | 3,33% |
| LOW_BASE | 30,65 | 33,81 | 1,5139 | 71 | 0 | 3,33% |
| BALANCED | 31,51 | 33,29 | 1,4524 | 61 | 40 | 6,67% |
| NEAR | 30,23 | 31,71 | 1,3115 | 94 | 138 | 6,67% |
| COST | 28,50 | 30,02 | 1,1800 | 182 | 1.041 | 16,67% |

V8 giảm 0,47% regret so với V7, thấp hơn trên 14/20 chuỗi. Khoảng bootstrap 95% cho chênh lệch V8 trừ V7 là [−0,0172, 0,0040], còn chứa 0. So với MSE, chênh lệch là +0,2058 [0,1598, 0,2500]. COST giảm được 8,54% regret so với MSE nhưng có 1.041 cửa sổ lỗi.

### Hiệu chuẩn có giúp ích không?

V8 dự báo phân phối nhu cầu trước một ngày. Với mỗi dự báo, hệ thống tìm trong 120 ngày trước các ngày có chênh lệch chi trừ thu **dự báo** thuộc cùng khoảng dưới 12, từ 12 đến dưới 22, hoặc từ 22 triệu đồng. Sai số chuẩn hóa của nhóm được kết hợp với phân phối chuẩn tắc để hạn chế dao động khi nhóm ít mẫu. Từ phân phối đã hiệu chuẩn, V8 lấy phân vị làm sàn và trần cho mức cơ sở do V7 đề xuất. Khi đã thiếu vốn trong 29 ngày trước, V8 áp dụng mức bảo vệ của quy hoạch động cùng sàn phân vị. [Mã phương pháp](model.py) và [cấu hình](results/frozen.json) ghi đầy đủ cách tính.

- Ở phân vị 95%, độ phủ gốc là 95,69%, sau hiệu chuẩn theo nhóm là 95,77%. Tổn thất phân vị tăng từ 0,5814 lên 0,5831. Độ phủ cao hơn chưa cho thấy mô hình chính xác hơn. Độ phủ của phân vị và tỷ lệ thiếu sau quyết định là hai phép đo khác nhau.
- Trần hạ vốn cơ sở ở 2.204 ngày, sàn nâng vốn ở 234 ngày. So với V7, V8 giảm cơ sở 0,365 triệu đồng/ngày nhưng phần tăng khi bảo vệ bình quân trên toàn bộ ngày tăng 0,169 triệu đồng. LOW_BASE hạ cơ sở mạnh hơn và phải bảo vệ trong 1.910 ngày, so với 1.547 của V8.
- NO_FLOOR bỏ sàn cơ sở có regret thấp nhất trong các phương án đạt mọi cửa sổ ở đợt này. Khoảng 95% cho V8 trừ NO_FLOOR là [−0,0005, 0,0127]. Đây là kết quả thăm dò.
- [Cận hậu kiểm](results/test/hindsight.csv) khi buộc giữ ít nhất mức cơ sở V8 là 1,3149, vẫn cao hơn MSE 1,2902. Cận này dùng toàn bộ nhu cầu thực để tìm chi phí thấp nhất khi các lần thiếu cách nhau ít nhất 30 ngày. Nó chỉ áp dụng cho sàn và mẫu cụ thể này.

[Phân vị theo nhóm](results/test/quantiles.csv) · [Số lần điều chỉnh](results/test/adjustments.csv) · [So sánh theo cặp](results/test/paired.csv) · [Từng cửa sổ](results/test/windows.csv)

## Đợt bổ sung độc lập

Sau khi quan sát NO_FLOOR, thử bỏ sàn cơ sở và đưa trần vào từng bước tối thiểu hóa Bellman. [252 cấu hình](results/integrated.csv) dùng các chuỗi phát triển cũ. [Khóa mô hình trước đợt bổ sung](https://github.com/nhanlt2007/settlement-liquidity/commit/10b0347608d1d626e3e639eb0a96c5976c205f48) rồi chạy 10 phương án trên 20 chuỗi mới, seed 82001–82020. Phương án chính của đợt này là INTEGRATED. Giữ riêng kết quả hai đợt.

| Phương án | Cơ sở | Thực giữ | Regret | Ngày thiếu | Cửa sổ lỗi | Cao nhất |
|---|---:|---:|---:|---:|---:|---:|
| MSE gốc | 30,01 | 30,01 | 1,4029 | 190 | 1.289 | 16,67% |
| V7 | 31,36 | 33,03 | 1,5748 | 56 | 3 | 6,67% |
| V8 | 30,98 | 33,02 | 1,5916 | 56 | 3 | 6,67% |
| NO_FLOOR | 30,85 | 32,98 | 1,5740 | 64 | 3 | 6,67% |
| **INTEGRATED** | **30,60** | **32,90** | **1,5588** | **70** | **3** | **6,67%** |
| POST | 30,60 | 32,90 | 1,5603 | 70 | 3 | 6,67% |
| CAUTIOUS | 30,66 | 33,36 | 1,6154 | 68 | 3 | 6,67% |
| TRADE | 30,58 | 32,78 | 1,5493 | 71 | 3 | 6,67% |
| EDGE | 29,62 | 31,07 | 1,3869 | 103 | 206 | 10,00% |

INTEGRATED giảm 2,06% regret so với V8 nhưng vẫn cao hơn MSE 11,11%. So với POST có cùng bộ tham số và chỉ áp trần sau khi giải, mức giảm do đưa trần vào Bellman là 0,096%. Không thể quy toàn bộ 2,06% cho riêng thay đổi này. EDGE giảm 1,14% so với MSE với 206 cửa sổ lỗi.

**Ba cửa sổ lỗi** của V8 và INTEGRATED đều nằm trong chuỗi 82004. Ngày mô phỏng 30/11/2025 cần 42,270 triệu đồng, thực giữ 36 triệu. Ngày 18/12/2025 cần 42,841 triệu, thực giữ 41 triệu. Hai ngày này cách nhau 18 ngày. Chúng cùng xuất hiện trong ba cửa sổ đầy đủ bắt đầu từ 19, 20 và 21/11 ở cuối chuỗi.

[Nhật ký thiếu vốn](results/second/events.csv) · [Cửa sổ](results/second/windows.csv) · [So sánh theo cặp](results/second/paired.csv) · [Cận hậu kiểm](results/second/hindsight.csv)

## Tái lập

Mỗi chuỗi có 720 ngày, 96 giao dịch mỗi ngày. Chỉ chấm 240 ngày cuối. Dùng cửa sổ 30 ngày trượt một ngày, qua cả ranh giới lần huấn luyện lại. Mức vốn q nguyên từ 0 đến 65 triệu đồng. Thiếu khi y > q. Chi phí q + 12 max(0, y−q). Regret chuẩn hóa bằng phần chi phí vượt tối ưu chia cho max(1, chi phí tối ưu). MSE từ policy.evaluate được chạy lại trên cùng nhãn cho từng đợt.

Cài [phụ thuộc](../requirements.txt) rồi chạy từ thư mục gốc với một thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v8/run.sh reruns/v8
```

Để kiểm tra kết quả đã lưu và tạo lại dashboard, chỉ cần Python và NumPy.

```sh
python3 -m v8.audit v8/results/test
python3 -m v8.audit v8/results/second
python3 -m v8.report v8/results
```

Mở results/comparison.html trong thư mục v8 bằng trình duyệt. Mỗi thư mục kiểm định có manifest ghi phiên bản và SHA-256, daily.csv.gz ghi mức vốn ở 30 trạng thái, forecast.csv.gz lưu dự báo phân vị và các cận V8. [Đợt chính](results/test/manifest.json) và [đợt bổ sung](results/second/manifest.json) dùng seed riêng.

## Giới hạn

Đây là dữ liệu mô phỏng cùng một bộ sinh, chưa có kiểm định trên sổ thực, lỗi chứng từ hoặc cú sốc dòng tiền. Các cửa sổ chồng lấn. Khoảng 95% dùng 10.000 mẫu bootstrap theo cặp 20 chuỗi từng đợt và chưa điều chỉnh cho nhiều so sánh. Chọn cấu hình trên cùng 25 chuỗi phát triển qua nhiều phiên bản có nguy cơ quá khớp. V8 thừa hưởng mô hình huấn luyện trên nhiều chuỗi, MSE học từng chuỗi. Hiệu chuẩn và xác suất thiếu phụ thuộc giả định phân phối, không bảo đảm mọi cửa sổ tương lai đạt dưới 5%.
