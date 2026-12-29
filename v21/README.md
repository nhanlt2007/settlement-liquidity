# Đối soát có bằng chứng và tối ưu dự phòng thanh khoản

**Báo cáo đồ án · V21 · Quy hoạch động dưới ràng buộc rủi ro**

[Tải báo cáo PDF](output/pdf/Bao-cao-V21.pdf) · [Mở mã nguồn dashboard](results/test/comparison.html) · [Tải dashboard ngoại tuyến](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v21/v21/results/test/comparison.html) · [Phụ lục công thức](METRICS.md) · [Giao thức đã khóa](PROTOCOL.md)

## Tóm tắt

V21 đạt đồng thời ba mục tiêu ở **2/8 kịch bản**. So với MSE gốc, regret gộp giảm **2,01%** và chi phí tăng **1,43%**. Có **0/506.400** cửa sổ vượt ngưỡng. MAE giảm 22,58%, từ 5,291 xuống 4,096 triệu đồng. Mức giảm MAE phản ánh khác biệt giữa hai bộ dự báo và thông tin đầu vào. Các biến thể quy hoạch động dùng chung dự báo MOMENT.

[![Dashboard V21 với dự báo, nhu cầu, dự phòng và ma trận tám kịch bản](../assets/dashboard-v21.png)](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v21/v21/results/test/comparison.html)

## 1. Câu hỏi nghiên cứu

Với tối đa 12 đơn và 3 khoản chi báo trước, liệu có thể giảm đồng thời regret chuẩn hóa và chi phí bình quân so với MSE gốc, trong khi giữ tỷ lệ thiếu vốn **dưới 5% trong từng cửa sổ 30 ngày**, ở cả tám kịch bản?

Tiêu chí phải đúng ở từng kịch bản. Một cửa sổ có hai ngày thiếu đã tương ứng 6,67% và làm kịch bản đó không đạt. Mức chi phí là vốn giữ cộng 12 lần phần thiếu, tính bằng triệu đồng quy đổi mỗi ngày.

## 2. Kiến trúc và thời điểm quan sát

```mermaid
flowchart TD
  A["Tin trước hạn · tối đa 12 đơn và 3 khoản chi"] --> B["Ghi nhận tin đến trễ là thiếu"]
  B --> C["MOMENT · dự báo điểm và phân phối nhu cầu"]
  H["Lịch sử đã chốt đến ngày trước"] --> C
  C --> D["Bellman · nhóm rủi ro và số ngày bảo vệ"]
  D --> Q["Chọn dự phòng từ 0 đến 65 triệu"]
  X["Chi đột xuất, hủy đơn, điều chỉnh cuối ngày"] --> Y["Nhu cầu thực tế"]
  Q --> Z["Đo thiếu vốn, chi phí và regret"]
  Y --> Z
  Z --> N["Thiếu thì bảo vệ 29 ngày tiếp theo"]
  N --> D
  S["Sổ SQLite và điều khoản phí"] --> E["EvidRoute · kiểm chứng chứng từ"]
  E --> R["AUTO, REVIEW hoặc ABSTAIN"]
  R --> M["Tổng hợp cho mốc MSE và đánh giá đối soát"]
  Y --> H
```

Hình 1. Vòng phản hồi chỉ có hiệu lực cho kỳ sau. Quyết định V21 dùng tín hiệu báo trước, quy mô giao dịch và thống kê lịch sử. Cổng chứng từ cung cấp đặc trưng cho mốc MSE gốc. Thử nghiệm đối soát là một nhánh riêng, chưa chứng minh tác động nhân quả của cổng lên quyết định V21.

## 3. Phương pháp và thiết kế thực nghiệm

- **Phát triển** trên 1.250 chuỗi cũ. Từ 80 cấu hình Bellman và 45 cấu hình giới hạn ngưỡng theo nhóm rủi ro, chọn V21 với β = 0,5 và λ = 4.000. Mỗi lần siết ngưỡng bảo vệ đều giải lại mức cơ sở. [Bảng tìm kiếm](results/ranking.csv) · [Các lần siết ngưỡng](results/iterations.csv) · [Cấu hình](results/frozen.json)
- **Kiểm định** trên 300 chuỗi mô phỏng mới, seed 211001–211300. Có 20.736.000 giao dịch nền, 720 ngày mỗi chuỗi, chấm 240 ngày cuối. Mỗi phương pháp có 576.000 quyết định và 506.400 cửa sổ. Mỗi kịch bản gồm 63.300 cửa sổ, trượt một ngày, không nối chuỗi.
- **Đối chứng** MSE gốc và MSE_INFO dùng mạng PyTorch, huấn luyện lại mỗi 30 ngày và hiệu chuẩn ACI trên 120 ngày gần nhất. MSE_INFO nhận thêm tin báo trước. HYBRID, V20, V20G và V21 dùng chung phân phối MOMENT. RAW là Bellman trước bước giới hạn theo nhóm, STRICT tăng phạt thiếu lặp, ECON ưu tiên chi phí và regret.
- **Dịch chuyển phân phối** theo [bộ sinh](../v13/data.py). Tỷ lệ hủy, độ lệch chuẩn điều chỉnh mỗi khoản chi theo triệu đồng và tỷ lệ trễ lần lượt là (0%, 0, 0%) ở mẫu sạch, (1%, 0,20, 5%) ở mẫu nhẹ, (3%, 0,45, 15%) ở mẫu chuẩn và (8%, 0,90, 30%) ở mẫu nặng. Sốc tạm thời có ba đợt 24 ngày. Các ca khác dùng hủy theo nhà bán, mất tin 3/5/7 ngày hoặc kết hợp hai cơ chế.

## 4. Kết quả và thảo luận

### Bảng 1. Từng kịch bản so với MSE gốc

| Kịch bản | MAE MSE | MAE V21 | Chi phí MSE | Chi phí V21 | Δ chi phí | Δ regret | Cửa sổ lỗi | Thiếu cao nhất | Đạt |
|---|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| Sạch | 5,197 | 3,853 | 31,691 | 31,514 | -0,56% | -7,88% | 0 | 3,33% | Có |
| Nhiễu nhẹ | 5,204 | 3,910 | 31,899 | 31,862 | -0,12% | -6,16% | 0 | 3,33% | Có |
| Chuẩn | 5,244 | 4,047 | 32,417 | 32,813 | +1,22% | -2,53% | 0 | 3,33% | Không |
| Nhiễu nặng | 5,390 | 4,319 | 33,797 | 34,748 | +2,81% | +3,29% | 0 | 3,33% | Không |
| Sốc tạm thời | 5,348 | 4,204 | 33,207 | 33,951 | +2,24% | +0,49% | 0 | 3,33% | Không |
| Hủy theo nhà bán | 5,350 | 4,149 | 32,709 | 33,269 | +1,71% | -1,36% | 0 | 3,33% | Không |
| Mất tín hiệu | 5,244 | 4,094 | 32,417 | 32,985 | +1,75% | -1,05% | 0 | 3,33% | Không |
| Hủy cụm và mất tin | 5,350 | 4,196 | 32,709 | 33,430 | +2,20% | +0,02% | 0 | 3,33% | Không |

### Bảng 2. Tổng hợp trên cùng 300 chuỗi

| Phương pháp | MAE | RMSE | Regret | p95 regret | Đuôi 5% | Chi phí | Thiếu theo ngày | Cửa sổ lỗi | Đạt cả ba |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MSE | 5,291 | 6,621 | 1,284 | 3,429 | 12,282 | 32,606 | 3,95% | 169.100 | Mốc |
| MSE_INFO | 5,174 | 6,587 | 1,191 | 3,200 | 11,070 | 32,254 | 4,05% | 174.297 | 0/8 |
| HYBRID | 4,096 | 5,155 | 1,267 | 3,375 | 11,476 | 32,905 | 0,77% | 30 | 2/8 |
| V20 | 4,096 | 5,155 | 1,262 | 3,333 | 11,427 | 32,846 | 0,77% | 30 | 2/8 |
| V20G | 4,096 | 5,155 | 1,263 | 3,333 | 11,432 | 32,856 | 0,77% | 30 | 2/8 |
| V21 | 4,096 | 5,155 | 1,258 | 3,333 | 11,167 | 33,071 | 0,79% | 0 | 2/8 |
| RAW | 4,096 | 5,155 | 1,267 | 3,333 | 11,280 | 33,111 | 0,72% | 0 | 2/8 |
| STRICT | 4,096 | 5,155 | 1,279 | 3,400 | 11,466 | 33,137 | 0,68% | 0 | 1/8 |
| ECON | 4,096 | 5,155 | 1,198 | 3,200 | 11,128 | 31,881 | 1,10% | 1.499 | 0/8 |

V21 giữ bình quân **31,432 triệu** ở mức cơ sở, cộng **1,479 triệu** bảo vệ và **0,160 triệu** phạt thiếu mỗi ngày. Có 4.548 ngày thiếu và 0 lần thiếu lặp. Tỷ lệ ngày đủ vốn là 99,21%. Tỷ lệ cửa sổ lỗi là 0,00%.

### Bảng 3. Chênh lệch tuyệt đối của V21 trừ MSE

| Chỉ số | Chênh lệch | Khoảng bootstrap 95% |
|---|---:|---:|
| MAE | -1,19442 | -1,21807 đến -1,17022 |
| Chi phí | 0,46571 | 0,36106 đến 0,56831 |
| Regret | -0,02580 | -0,03734 đến -0,01444 |
| Tỷ lệ thiếu theo ngày, thang 0–1 | -0,03161 | -0,03233 đến -0,03088 |

Lấy mẫu lại 10.000 lượt ghép cặp theo seed, giữ nguyên tám kịch bản của mỗi seed. Giá trị âm nghĩa là V21 thấp hơn. Các khoảng chưa hiệu chỉnh nhiều so sánh. [Bảng đầy đủ](results/test/paired.csv) · [Số liệu của từng phương pháp](results/test/summary.csv)

### Vì sao MAE giảm mà chi phí vẫn tăng?

![Hình 2. Regret và chi phí V21 thay đổi theo tám kịch bản](results/test/changes.svg)

V21 giữ thêm 0,03846 triệu đồng ở mức cơ sở so với dự phòng MSE và chi thêm 1,479 triệu cho bảo vệ. Tiền phạt thiếu giảm khoảng 1,052 triệu. Phần tiết kiệm này chưa bù đủ vốn bổ sung, nên chi phí ròng tăng **465.713 đồng/ngày**. Regret chuẩn hóa chia phần vượt tối ưu cho chi phí tối ưu từng ngày, nên thay đổi của regret và chi phí tuyệt đối có thể khác dấu.

- **Sạch và nhiễu nhẹ** đạt cả ba tiêu chí theo trung bình mẫu. Trong ca nhẹ, khoảng 95% của chênh lệch chi phí từ −0,161 đến +0,085 triệu đồng/ngày vẫn chứa 0. Bằng chứng về lợi thế chi phí ở ca này còn yếu.
- **Nhiễu nặng** bất lợi nhất, với chi phí tăng 2,81% và regret tăng 3,29%. Đây là trường hợp cần ưu tiên kiểm tra xác suất đuôi của dự báo.
- **So với V20 trên cùng mẫu**, V21 giảm số cửa sổ lỗi từ 30 về 0 và tăng chi phí khoảng 225.705 đồng/ngày. Regret giảm 0,00396, với khoảng 95% từ −0,00836 đến +0,00059. Chưa thể khẳng định V21 giảm regret ổn định so với V20.
- **ECON** giảm chi phí và regret gộp nhưng có 1.499 cửa sổ lỗi. MSE gốc có 3,95% ngày thiếu trên toàn mẫu và 169.100 cửa sổ vượt ngưỡng. Chỉ xét tỷ lệ ngày thiếu gộp sẽ bỏ sót rủi ro thiếu liên tiếp.

**Hiệu chuẩn.** Cận trên ACI của MSE và MSE_INFO lần lượt bao phủ 95,33% và 95,23% số ngày. Mức thấp nhất trong một cửa sổ là 73,33% và 66,67%. V21 dùng quy hoạch động với xác suất đuôi MOMENT. Độ bao phủ dự phòng 99,21% của V21 là tỷ lệ ngày đủ vốn.

## 5. Đối soát có bằng chứng

Dùng năm seed đầu, mỗi phép thử gồm 115.200 giao dịch của 240 lô ngay trước các ngày dự báo. Phí tính bằng VND nguyên, làm tròn gần nhất, dung sai 1 đồng. Dùng EvidRoute để kiểm tra trích dẫn và khớp số phí. Hồ sơ thiếu bằng chứng, sai bằng chứng hoặc độ tin cậy dưới 0,90 chuyển sang `ABSTAIN`. Khi bằng chứng đạt yêu cầu nhưng thanh toán lệch quá dung sai, trạng thái là `REVIEW`.

| Phép đo trên chứng từ gốc | Precision | Recall | F1 | Giải thích |
|---|---:|---:|---:|---|
| Cờ lệch ban đầu | 64,84% | 100,00% | 0,7867 | Còn gồm các cảnh báo do hồ sơ phí sai |
| REVIEW sau kiểm chứng | 100,00% | 96,38% | 0,9816 | 3.225 phát hiện đúng, 0 dương giả, 121 lệch thực không vào REVIEW |

**Có 4.196 lượt từ chối**, tương ứng 3,64% giao dịch. Trong đó 2.999 có bằng chứng không hợp lệ (71,47% số lượt từ chối). Hệ thống chặn đủ 1.128 trường hợp thiếu chứng từ. Tỷ lệ tự động là 93,56%. AURC giảm từ 0,01105 xuống 0,00188 khi bật kiểm chứng. Thời gian gọi hàm đối soát p50/p95 lần lượt là 0,001917/0,002875 ms trên máy thử.

Khi bơm lỗi OCR hoặc sai số ở mức danh định 1%, 3%, 5%, F1 của REVIEW lần lượt là 0,9769, 0,9649 và 0,9562. Hai loại lỗi tác động cùng vị trí và cùng độ lệch số. Cổng phát hiện chúng bằng kiểm tra khác nhau, do đó số liệu trùng nhau trong thí nghiệm này. Đây là lỗi cấu trúc giả lập, chưa đo độ chính xác OCR trên ảnh chứng từ.

[Ma trận nhầm lẫn và thời gian theo mức nhiễu](results/reconciliation.csv) · [Đường cong Risk-Coverage](results/risk_coverage.csv)

## 6. Đối chiếu đề cương và giới hạn

| Hạng mục | Phạm vi đã đo | Nguồn |
|---|---|---|
| Dự báo | MAE, MSE, RMSE, bias | [Tổng hợp](results/test/summary.csv) |
| Đối soát | Precision, Recall, F1 trước và sau cổng, tỷ lệ từ chối, hiệu quả từ chối, AURC, p50/p95 | [Đối soát](results/reconciliation.csv) |
| Quyết định | Chi phí tuyệt đối và từng thành phần, regret trung bình, p95, trung bình 5% tệ nhất | [Bảng 2](results/test/summary.csv) |
| Rủi ro | Tỷ lệ thiếu ngày, số lần thiếu lặp, tỷ lệ cửa sổ lỗi, cửa sổ xấu nhất và số chuỗi có lỗi | [Từng cửa sổ](results/test/windows.csv.gz) |
| Conformal | Độ bao phủ thực nghiệm mỗi cửa sổ của MSE và MSE_INFO, số cận vượt trần vốn | [Số ngày được bao phủ](results/test/covered_days.csv.gz) |
| Tái lập | Seed, commit, cấu hình, chia theo thời gian, SHA-256 và bootstrap | [Manifest](results/test/manifest.json) · [Giao thức](PROTOCOL.md) |

**Giới hạn và nguy cơ sai lệch.** V21 là quy hoạch động xấp xỉ, chưa tích hợp SPO+ hoặc ACI vào chính sách chính. Các thí nghiệm SPO+ cũ và mốc LightGBM không được chạy lại trong đợt này. Cận ACI chỉ có ở hai mốc MSE. Mô hình tối ưu biết thời điểm kết thúc kỳ chấm, phụ thuộc vào phân phối mô phỏng và dùng giả định chuyển nhóm đơn giản hóa. Trần 65 triệu có thể khiến yêu cầu vốn bất khả thi. Các cửa sổ liền nhau trùng 29 ngày. Chưa kiểm định trên dữ liệu ngân hàng, chứng từ thật hoặc thời gian xử lý đầu cuối.

## 7. Tái lập

Dùng Python 3.13 với [phụ thuộc của dự án](../requirements.txt). Từ thư mục gốc, chọn thư mục đầu ra mới và chạy

```sh
PYTHON="$PWD/.venv/bin/python" sh v21/run.sh reruns/v21
```

Lệnh chạy kiểm thử, tạo lại tập phát triển, kiểm tra cấu hình, tạo 300 chuỗi mới theo seed đã công bố, huấn luyện hai mốc MSE, chấm và kiểm toán. Mở `reruns/v21/test/comparison.html` bằng trình duyệt. Thời gian p50/p95 phụ thuộc môi trường. Báo cáo PDF là bản chụp kết quả lần chạy công bố.

Để kiểm tra riêng dữ liệu đã công bố, dùng `.venv/bin/python -B -m v21.verify v21/results/test`. Tệp [nhật ký chuẩn](results/test/standard/daily.csv.gz) lưu dự báo điểm, cận trên nếu có, dự phòng cơ sở, dự phòng cuối, số ngày bảo vệ và nhu cầu thực hiện. [Khóa chính sách trước khi chấm](https://github.com/nhanlt2007/settlement-liquidity/commit/eaee9794b189e5f20bafd16b57ffb34998af699b).

**Kiểm tra chéo.** 145 kiểm thử đạt. Đã tính lại 5.184.000 quyết định và 4.557.600 cửa sổ của chín phương pháp, tái tạo 4.032.000 quyết định ngoài hai mạng MSE từ seed. Đã so lại dự báo điểm, cận trên, dự phòng và nhu cầu của MSE gốc với hàm `policy.evaluate` cho seed 211001 ở cả tám kịch bản. Lần chạy lại bước tối ưu trên cùng dữ liệu phát triển tạo ra tệp cấu hình và bốn bảng tìm kiếm trùng khớp từng byte.
