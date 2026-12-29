# V23 · Hủy theo cụm và chi phí dự phòng thanh khoản

**Kết luận trên 600 chuỗi mô phỏng mới.** Chỉ kịch bản sạch và nhiễu nhẹ đạt đồng thời cả ba tiêu chí. Trên 400 chuỗi đầu, V23 có 54 cửa sổ vượt ngưỡng. Trên 200 chuỗi tiếp theo, V23 và V23G đều giữ mức thiếu cao nhất ở 3,33% mỗi cửa sổ. Cả hai vẫn tốn hơn MSE gốc trong sáu kịch bản.

[PDF 5 trang](output/pdf/Bao-cao-V23.pdf) · [Tải dashboard đợt 1](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v23/v23/results/test/comparison.html) · [Tải dashboard đợt 2](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v23/v23/results/confirm/comparison.html) · [Giao thức đợt 1](PROTOCOL.md) · [Giao thức đợt 2](CONFIRM.md)

![Dashboard ngoại tuyến V23](../assets/dashboard-v23.png)

Lưu tệp HTML và mở trên trình duyệt. Chọn chỉ số rồi chọn ô phương pháp và kịch bản. Đồ thị ngày minh họa seed đầu. Bản đồ cửa sổ hiển thị toàn bộ chuỗi, có nút chuyển tới lỗi đầu tiên.

## 1. Thiết kế nghiên cứu

Mỗi chuỗi có 720 ngày với 96 giao dịch/ngày. Tổng cộng 41.472.000 giao dịch mô phỏng trước khi áp dụng kịch bản. Dùng 480 ngày đầu làm lịch sử, chấm 240 ngày cuối. Khi tin đến muộn, ô tương ứng vẫn trống. Thông tin đầu vào không chứa nhãn kịch bản, seed hay danh tính nhà bán của đơn báo trước.

```mermaid
flowchart LR
  A[Chứng từ và sổ cái] --> B{Đủ bằng chứng?}
  B -->|Thiếu| C[ABSTAIN hoặc REVIEW]
  B -->|Đủ| D[Lịch sử đã chốt]
  D --> E[Phân phối nhu cầu]
  F[Tối đa 12 đơn và 3 khoản chi] --> E
  G[Trễ tin và lịch sử hủy cụm] --> E
  E --> H[Chọn vốn bằng Bellman]
  H --> I[Chốt nhu cầu và tính chi phí]
  I --> J[Kiểm tra 30 ngày]
  I -->|Trạng thái ngày sau| H
```

- **MSE gốc** là mạng dự báo điểm tối thiểu hóa sai số bình phương, huấn luyện lại mỗi 30 ngày trên lịch sử mở rộng, hiệu chuẩn ACI trên 120 ngày. **MSE_INFO** có thêm tín hiệu báo trước. Chỉ hai mốc này có cận ACI. Các mô hình V23 dùng lịch sử quy mô giao dịch đã chốt và tin báo trước. Thử nghiệm lỗi chứng từ được chấm riêng.
- **V23** thay phép hiệu chỉnh đuôi V22 bằng phân phối hỗn hợp. Mô hình ước lượng xác suất sốc chi từ độ trễ tin và sai số đã chốt. Khi phát hiện hủy cụm, xét từ 0 đến 8 nhà bán hủy. Bảng Bellman chọn giữa 16 cách định giá lần thiếu đầu và 17 ngưỡng bảo vệ. Khớp bảng trên 320 chuỗi V22 và chọn trong [360 cấu hình](results/ranking.csv) trên tổng cộng 640 chuỗi cũ, gồm cả tập khớp.
- **V23G** giữ dự báo V23, dùng giá trị tiếp diễn để đánh giá trực tiếp 66 mức vốn cơ sở mỗi ngày, ngưỡng bảo vệ cố định 0,000004. Ý tưởng xuất phát từ phân tích đợt 1. Chọn trong [96 cấu hình](results/direct_rank.csv) trên dữ liệu V22, chỉ đánh giá độc lập V23G ở đợt 2. V23 và V23G có cùng MAE khi chấm cùng mẫu.

## 2. Công thức và tiêu chí

Đặt $y_t$ là nhu cầu thực tế, $q_t$ là dự phòng nguyên từ 0 tới 65, đơn vị triệu đồng. Dự báo điểm $\hat y_t$ khác quyết định $q_t$. Mỗi kịch bản lấy trung bình trên tất cả ngày và chuỗi. Các thay đổi tương đối bằng tỷ số hai trung bình trừ một.

$$
C_t(q)=q+12\max(y_t-q,0),\qquad O_t=\min_{a\in\{0,\ldots,65\}}C_t(a)
$$

$$
R_t=\frac{C_t(q_t)-O_t}{\max(1,O_t)},\qquad
\mathrm{MAE}=\frac{1}{N}\sum_t |\hat y_t-y_t|
$$

$$
V_{s}=\frac{1}{30}\sum_{t=s}^{s+29}\mathbf{1}\{y_t>q_t\}<0.05,\qquad s=0,\ldots,210
$$

Từng kịch bản phải đồng thời giảm chi phí trung bình, giảm regret chuẩn hóa trung bình và có tối đa một ngày thiếu trong **mọi** cửa sổ 30 ngày. Mỗi lần thiếu kích hoạt lại 29 ngày bảo vệ. Trượt một ngày, không nối các chuỗi. Một ngày thiếu tương ứng 3,33%, hai ngày là 6,67%. Tỷ lệ thiếu bình quân không thay thế được kiểm tra này.

## 3. Hai đợt kiểm định độc lập

| Mẫu | Chính sách | MAE | Regret | Chi phí/ngày | Δ regret | Δ chi phí | Cửa sổ lỗi |
|---|---|---:|---:|---:|---:|---:|---:|
| 400 | MSE | 5,324 | 1,2885 | 32,695 | — | — | 236.038 |
| 400 | V22 | 4,113 | 1,2720 | 33,021 | −1,27% | +1,00% | 54 |
| 400 | **V23** | 4,113 | 1,2755 | 33,171 | −1,01% | +1,46% | 54 |
| 400 | OPEN | 4,113 | 1,2142 | 32,020 | −5,77% | −2,06% | 2.488 |
| 200 | MSE | 5,281 | 1,2649 | 32,585 | — | — | 116.186 |
| 200 | V22 | 4,110 | 1,2435 | 32,927 | −1,69% | +1,05% | 41 |
| 200 | V23 | 4,109 | 1,2444 | 33,048 | −1,63% | +1,42% | 0 |
| 200 | **V23G** | 4,109 | 1,2534 | 33,104 | −0,91% | +1,59% | 0 |

Các cột Δ dùng MSE cùng đợt. [Tổng hợp 10 phương pháp đợt 1](results/test/summary.csv) · [11 phương pháp đợt 2](results/confirm/summary.csv)

| Kịch bản | V23 đợt 1 Δ regret | Δ chi phí | Lỗi / 84.400 | V23G đợt 2 Δ regret | Δ chi phí | Lỗi / 42.200 |
|---|---:|---:|---:|---:|---:|---:|
| Sạch | −6,99% | −0,82% | 0 | −7,41% | −0,76% | 0 |
| Nhiễu nhẹ | −5,24% | −0,16% | 0 | −5,46% | −0,26% | 0 |
| Chuẩn | −2,06% | +1,05% | 18 | −2,69% | +0,90% | 0 |
| Nhiễu nặng | +3,33% | +2,96% | 0 | +4,61% | +3,56% | 0 |
| Sốc tạm thời | +1,02% | +2,18% | 18 | +0,66% | +2,04% | 0 |
| Hủy cụm | +1,01% | +2,16% | 0 | +1,88% | +2,60% | 0 |
| Mất tin | −0,65% | +1,52% | 18 | −1,41% | +1,35% | 0 |
| Kết hợp | +2,20% | +2,58% | 0 | +3,30% | +3,11% | 0 |

![Biến động regret và chi phí V23](results/test/changes.svg)

**Nguồn gốc 54 cửa sổ lỗi.** Seed 231293 thiếu ở ngày 81 và 93, tính ngày đầu là 0. Lần hai còn 18 ngày bảo vệ, dự phòng 33 triệu và nhu cầu 33,03418 triệu. Có 18 cửa sổ bắt đầu từ ngày 64 tới 81 chứa cả hai lần thiếu. Cùng tình huống xuất hiện trong ba kịch bản chuẩn, sốc và mất tin. [Nhật ký chuẩn](results/test/standard/daily.csv.gz) · [Cửa sổ đợt 1](results/test/windows.csv.gz) · [Cửa sổ đợt 2](results/confirm/windows.csv.gz)

![Biến động regret và chi phí V23G](results/confirm/changes.svg)

**Độ bất định.** Bootstrap ghép cặp 10.000 lượt theo chuỗi, giữ chung tám kịch bản, seed 231234. Đợt 1, V23 trừ MSE có chênh lệch regret −0,0130 với khoảng 95% [−0,0230, −0,0030]. Chênh lệch chi phí +0,476 triệu/ngày [0,391, 0,561]. Đợt 2, V23G trừ MSE có chênh lệch regret −0,0115 [−0,0253, 0,0020] và chi phí +0,519 [0,385, 0,649]. Khoảng regret đợt hai và khoảng chi phí kịch bản nhẹ ở cả hai đợt chứa 0. Chưa điều chỉnh nhiều so sánh. [Ghép cặp đợt 1](results/test/paired.csv) · [Đợt 2](results/confirm/paired.csv)

## 4. Vì sao dự báo tốt hơn mà chi phí vẫn tăng?

**Dự báo đuôi.** Dùng cùng mức vốn do MOMENT chọn ở chín ngưỡng. Tại 0,1% trong kịch bản hủy cụm, tổng xác suất dự báo tăng từ 65,71 lên 88,65 lần so với 102 lần vượt quan sát. Tính gộp, Brier giảm 0,0053%, log loss giảm 0,0937%. Cả hai điểm xấu đi nhẹ ở kịch bản sốc. [Điểm xác suất](results/test/scores.csv) · [Số lần vượt](results/test/tails.csv)

**Chi phí.** Đợt 1, V23 giảm MAE 22,75% so với MSE nhưng phải chi bình quân 31,534 triệu cơ sở, 1,495 triệu bảo vệ bổ sung và 0,143 triệu phạt thiếu mỗi ngày. Riêng khoản bảo vệ cao hơn V22 khoảng 95 nghìn đồng/ngày. OPEN bỏ ràng buộc khi chọn cấu hình, giảm cả hai chỉ số ở tám kịch bản nhưng vi phạm ở cả tám. Đợt 2, V23G giảm số ngày bảo vệ từ 61.875 xuống 60.377 so với V23 nhưng tăng tổng chi phí bình quân 55.592 đồng/ngày. Cùng đạt an toàn trên mẫu này, V23 có cả chi phí và regret thấp hơn V23G.

**Cận hồi cứu.** Giữ vốn cơ sở V23 và buộc mọi ngày bảo vệ đều đủ vốn. Khi đó thời điểm bắt đầu và kết thúc bảo vệ đã cố định theo lần thiếu ở ngày tự do. Chọn mức rẻ nhất đủ vốn trong 17 mức bảo vệ sau khi biết nhu cầu vẫn tốn 33,867 triệu/ngày ở kịch bản nặng, cao hơn MSE 0,081%. Mở rộng ra toàn lưới nguyên làm cận giảm xuống 33,240 triệu/ngày. Cận này dùng thông tin tương lai, chỉ áp dụng cho cơ sở cố định trên mẫu đầu. [Kết quả hồi cứu](results/test/diagnostic.csv) · [Cách tính](diagnostic.py)

## 5. Đối soát, kiểm toán và giới hạn

- Tách riêng 115.200 giao dịch mỗi phép thử trên năm seed đầu. Khi chưa bơm lỗi, precision/recall/F1 của cờ ban đầu là 65,01% / 100% / 78,79%. Với REVIEW là 100% / 96,24% / 98,09%. ABSTAIN 3,55%, chặn đủ 1.126 chứng từ thiếu. AURC 0,00182. Độ trễ p50/p95 của hàm đối soát là 0,002334 / 0,002834 ms. Các độ trễ phụ thuộc máy. [OCR và lỗi sinh số](results/reconciliation.csv) · [Risk–Coverage](results/risk_coverage.csv)
- Hai bảng tổng hợp chứa MAE, MSE, RMSE, bias, p95 và trung bình 5% regret cao nhất, tỷ lệ thiếu theo ngày, độ bao phủ vốn và độ bao phủ ACI nếu có. [Công thức](../v21/METRICS.md) dùng cùng quy ước, với cỡ mẫu ở đây là 96.000 hoặc 48.000 ngày mỗi kịch bản.
- 157 kiểm thử đạt. Đối chiếu 11.904.000 quyết định và 10.465.600 cửa sổ. Tái tạo từ seed 9.600.000 quyết định ngoài hai mạng MSE. So khớp với hàm MSE gốc trên seed đầu mỗi đợt, đủ 240 ngày và tám kịch bản. [Khóa V23](results/test/manifest.json) · [Khóa V23G](results/confirm/manifest.json)
- Các cửa sổ liền nhau trùng 29 ngày. Dữ liệu mô phỏng có quy tắc đã biết, thông báo trễ và điều chỉnh khoản chi được giả lập. Kết quả chưa xác nhận an toàn vận hành hay hiệu quả trên giao dịch thực. Kiểm định đối soát riêng chưa đo tác động đầu cuối của lỗi OCR lên dự phòng.
- Hướng tiếp theo là cho phép chọn vốn bảo vệ trên toàn lưới, tối ưu đồng thời với cơ sở và ràng buộc xác suất thiếu lặp, rồi kiểm định độc lập. Cần đo riêng khả năng dự báo khoản chi trong giai đoạn sốc.

## 6. Tái lập

Từ thư mục gốc, sử dụng Python 3.13 với [các phụ thuộc](../requirements.txt) và một thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v23/run.sh reruns/v23
```

Lệnh tạo lại hai mẫu, đối chiếu cấu hình đã khóa, xuất CSV, SVG và hai dashboard ngoại tuyến. Bản PDF tạo riêng bằng [print_report.py](print_report.py) với ReportLab và phông Arial, Arial Bold, Georgia Bold trong thư mục REPORT_FONTS.
