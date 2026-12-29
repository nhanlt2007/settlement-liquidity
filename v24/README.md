# V24 · Tối ưu dự phòng trên toàn bộ 66 mức vốn

**V24 đạt ngưỡng an toàn trong cả 675.200 cửa sổ trên 400 chuỗi mô phỏng mới.** Regret trung bình giảm 1,07% và chi phí tăng 1,72% so với MSE gốc. Chỉ kịch bản sạch đạt đồng thời cả ba tiêu chí. Việc mở rộng tập lựa chọn từ 17 mức bảo vệ lên 66 mức vốn không làm thay đổi quyết định nào trên mẫu này.

[Báo cáo PDF 5 trang](output/pdf/Bao-cao-V24.pdf) · [Tải dashboard ngoại tuyến](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v24/v24/results/test/comparison.html) · [Kết quả đầy đủ](results/test/summary.csv) · [Giao thức](PROTOCOL.md) · [Cấu hình đã khóa](results/frozen.json)

![Dashboard V24 trên mẫu nhiễu nặng](../assets/dashboard-v24.png)

Lưu HTML và mở bằng trình duyệt. Chọn một ô trong ma trận để xem chi phí, regret, MAE và các cửa sổ của phương pháp đó. Đồ thị theo ngày minh họa chuỗi 241001. Bản đồ cửa sổ bao gồm toàn bộ 400 chuỗi.

## 1. Kết quả theo kịch bản

Mỗi kịch bản có 96.000 ngày kiểm định và 84.400 cửa sổ 30 ngày. Đơn vị chi phí và MAE là triệu đồng. Δ bằng trung bình của V24 chia trung bình MSE cùng mẫu rồi trừ một. Số âm biểu thị mức giảm. Ngưỡng an toàn yêu cầu tối đa một ngày thiếu trong mỗi cửa sổ.

| Kịch bản | MAE V24 | Chi phí MSE | Chi phí V24 | Δ chi phí | Δ regret | Cửa sổ lỗi | Đạt cả ba |
|---|---:|---:|---:|---:|---:|---:|---|
| Sạch | 3,864 | 31,535 | 31,395 | −0,44% | −7,32% | 0 | Có |
| Nhiễu nhẹ | 3,924 | 31,765 | 31,799 | +0,11% | −5,64% | 0 | Không |
| Chuẩn | 4,067 | 32,248 | 32,668 | +1,30% | −2,04% | 0 | Không |
| Nhiễu nặng | 4,347 | 33,686 | 34,753 | +3,17% | +3,95% | 0 | Không |
| Sốc tạm thời | 4,234 | 33,056 | 33,821 | +2,32% | +1,24% | 0 | Không |
| Hủy cụm | 4,171 | 32,676 | 33,479 | +2,46% | +0,71% | 0 | Không |
| Mất tin | 4,111 | 32,248 | 32,826 | +1,79% | −0,55% | 0 | Không |
| Hủy cụm và mất tin | 4,214 | 32,676 | 33,614 | +2,87% | +1,83% | 0 | Không |

![Thay đổi so với MSE trên tám kịch bản](results/test/changes.svg)

V24 giảm regret ở 4/8 kịch bản và giảm chi phí ở 1/8. Chi phí trong kịch bản nhiễu nhẹ cao hơn MSE khoảng 34.662 đồng/ngày. Khoảng bootstrap 95% của chênh lệch là [−71.433, +139.307] đồng/ngày, chứa 0. Kịch bản này vẫn trượt tiêu chí giảm nghiêm ngặt trên mẫu.

## 2. So sánh các phương pháp trên cùng dữ liệu

| Phương pháp | MAE | Regret | Chi phí/ngày | Δ regret | Δ chi phí | Cửa sổ lỗi |
|---|---:|---:|---:|---:|---:|---:|
| MSE gốc | 5,299 | 1,3272 | 32,486 | — | — | 230.980 |
| MSE_INFO | 5,178 | 1,2317 | 32,078 | −7,20% | −1,26% | 229.942 |
| V22 | 4,116 | 1,3080 | 32,896 | −1,45% | +1,26% | 0 |
| V22G | 4,117 | 1,3085 | 33,051 | −1,41% | +1,74% | 0 |
| V23 | 4,117 | 1,3098 | 33,027 | −1,31% | +1,66% | 0 |
| V23G | 4,117 | 1,3198 | 33,077 | −0,56% | +1,82% | 0 |
| LADDER | 4,117 | 1,3131 | 33,044 | −1,07% | +1,72% | 0 |
| **V24** | **4,117** | **1,3131** | **33,044** | **−1,07%** | **+1,72%** | **0** |
| SAFE | 4,117 | 1,3431 | 33,106 | +1,20% | +1,91% | 0 |
| LEAN | 4,117 | 1,2977 | 32,995 | −2,22% | +1,57% | 0 |
| OPEN | 4,117 | 1,1526 | 31,407 | −13,16% | −3,32% | 8.607 |

- **V24 so với MSE.** Chênh lệch regret −0,01415 với khoảng 95% [−0,02561, −0,00312]. Chi phí tăng 0,55815 triệu đồng/ngày [0,46657, 0,64710]. V24 thiếu vốn 5.276/768.000 ngày, tương ứng 0,687%. Mức cao nhất trong từng cửa sổ là 1/30, tương ứng 3,33%.
- **V24 so với V23.** Vốn bảo vệ bổ sung giảm từ 1,480 xuống 1,376 triệu/ngày. Vốn cơ sở tăng từ 31,401 lên 31,536 triệu/ngày. Sau khi cộng phạt thiếu, chi phí tăng khoảng 17.612 đồng/ngày, khoảng 95% [−4.656, +38.758]. V24 giảm cả hai chỉ số so với V23G.
- **Các đối chứng.** V22 có chi phí gộp thấp nhất và LEAN có regret gộp thấp nhất trong nhóm không có cửa sổ lỗi trên mẫu này. Cả hai đạt đủ ba mục tiêu ở kịch bản sạch và nhiễu nhẹ. OPEN giảm cả hai trung bình trong tám kịch bản nhưng có lỗi ở cả tám. Giữ nguyên V24 là cấu hình chính đã khóa.

[Chênh lệch ghép cặp](results/test/paired.csv) · [Cửa sổ trượt](results/test/windows.csv.gz) · [Số ngày được cận ACI bao phủ](results/test/covered_days.csv.gz)

## 3. Mô hình và thiết kế thí nghiệm

```mermaid
flowchart LR
 A[Lịch sử đã chốt] --> D[Phân phối hỗn hợp V23]
 B[Tối đa 12 đơn và 3 khoản chi báo trước] --> D
 D --> E[Xác suất thiếu ở từng mức vốn]
 F[Bảng Bellman theo ngày và trạng thái] --> G[Giá của một lần thiếu]
 E --> H[So sánh 66 mức vốn]
 G --> H
 H --> I[Chốt nhu cầu và chi phí]
 I --> J[Kiểm tra từng cửa sổ 30 ngày]
 I -->|Cập nhật ngày bảo vệ| G
```

- Khớp bảng trên 400 chuỗi V23 đã công bố. Chọn trên 600 chuỗi cũ, gồm cả tập khớp. [112 cấu hình](results/ranking.csv) gồm 7 trọng số regret và 16 mức phạt thiếu lặp. [Kết quả phát triển theo kịch bản](results/search.csv).
- [Khóa chính sách tại 9c10796](https://github.com/nhanlt2007/settlement-liquidity/commit/9c10796a3b9de9dc05c71cfbcf076cee1968f5cb). Kiểm định riêng trên seed 241001–241400 với 27.648.000 giao dịch mô phỏng trước khi áp dụng tám kịch bản. Mỗi chuỗi 720 ngày, 96 giao dịch mỗi ngày, chấm 240 ngày cuối. Không nối chuỗi khi tính cửa sổ.
- MSE gốc là mạng học bằng sai số bình phương, huấn luyện lại mỗi 30 ngày với lịch sử mở rộng, hiệu chuẩn thích nghi ACI trên 120 ngày. MSE_INFO nhận thêm thông báo sớm. Chỉ hai mốc này có cận ACI. V24 giữ dự báo hỗn hợp của V23 để cô lập thay đổi trong quyết định. Các tham số mô phỏng được mô tả trong [giao thức V23](../v23/PROTOCOL.md).

### Công thức

Với nhu cầu $y_t$, dự báo điểm $\hat y_t$, dự phòng $q_t$ và lưới $Q=\{0,\ldots,65\}$, chi phí và regret từng ngày là

$$
C_t(q)=q+12\max(0,y_t-q),\quad O_t=\min_{a\in Q}C_t(a),\quad R_t(q)=\frac{C_t(q)-O_t}{\max(1,O_t)}.
$$

$$
\mathrm{MAE}=\frac{1}{N}\sum_t |\hat y_t-y_t|,\qquad
\frac{1}{30}\sum_{t=s}^{s+29}\mathbf{1}\{y_t>q_t\}<0.05\quad \forall s\in\{0,\dots,210\}.
$$

Gọi $n$ là số ngày bảo vệ còn lại, $g$ là nhóm dự báo và $F_t(g,n)$ là kỳ vọng giá trị tối ưu ngày sau theo ma trận chuyển nhóm. Nếu đủ vốn, $n$ giảm một đơn vị, tối thiểu 0. Nếu thiếu, $n$ trở về 29. Với $p_t(q)=P(y_t>q\mid\mathcal I_t)$, đặt

$$
d_t(g,n)=F_t(g,29)-F_t(g,\max(0,n-1))+\lambda\mathbf{1}\{n>0\}.
$$

$$
q_t=\arg\min_{q\in Q}\left[(1-\beta)\mathbb E_t C_t(q)+23\beta\mathbb E_t R_t(q)+d_t(g,n)p_t(q)\right].
$$

V24 có $\beta=0.24$ và $\lambda=340000$. Hệ số phạt nội bộ chỉ dùng để chọn hành động. Chi phí báo cáo luôn theo công thức $C_t$. Bảng giải lùi 240 bước với 24 nhóm, 30 trạng thái, tối đa 1.600 phân phối mỗi nhóm. Nội suy trên 122 nút giá để xấp xỉ giá trị tương lai. Mỗi quyết định thực tế so sánh đủ 66 mức, chọn mức thấp hơn nếu hòa.

## 4. Vì sao 66 mức vốn cho kết quả giống LADDER?

LADDER giữ nguyên dự báo, vốn cơ sở và giá thiếu của V24. Trong ngày bảo vệ, LADDER chỉ xét 17 ngưỡng xác suất cũ và nâng mức vốn tương ứng lên ít nhất bằng vốn cơ sở. Mỗi ngưỡng chuyển thành một mức vốn khác nhau theo ngày. Một số ngưỡng có thể dẫn tới cùng một mức vốn nguyên.

Tính lại riêng 50.688.000 giá trị mục tiêu cho 768.000 quyết định V24 cho thấy mọi nghiệm đều là cực tiểu duy nhất. Trong 121.804 ngày bảo vệ, cả 121.804 nghiệm đều thuộc tập mức vốn sinh bởi 17 ngưỡng cũ, ngay cả trước khi nâng lên sàn cơ sở. Tổng cộng có 49 mức vốn khác nhau được dùng trên những ngày đó. Độ chi tiết của lưới bảo vệ chưa phải yếu tố giới hạn trên mẫu này.

[Đối chiếu quyết định](results/test/matched.csv) · [Tần suất từng mức vốn](results/test/histogram.csv) · [Tính lại độc lập](results/test/repriced.csv)

### Ngân sách để hòa chi phí với MSE

Giữ cố định quyết định cơ sở $b_t$ và giả sử không thiếu lặp. Các ngày bảo vệ $H$ được xác định hoàn toàn bởi lần thiếu ở ngày tự do. Trừ vốn cơ sở và phạt ở ngày tự do khỏi tổng chi phí MSE thu được ngân sách $B$ dành cho phần bảo vệ. Với từng ngày bảo vệ, tập hợp lệ hồi cứu là $A_t=\{q\in Q:q\ge\max(b_t,\lceil y_t\rceil)\}$. Mọi cách phân bổ đủ vốn trên các ngày đó và có tổng vốn bổ sung không quá $B$ đều thỏa với mọi $\mu\ge0$

$$
\sum_{t\in H}p_t(q_t)\ge
\sum_{t\in H}\min_{a\in A_t}\left[p_t(a)+\mu(a-b_t)\right]-\mu B.
$$

Dùng tìm kiếm nhị phân để lấy cận dưới lớn nhất trong các hệ số đã thử. Trong kịch bản nặng, để hòa chi phí với MSE, ngân sách bảo vệ chỉ còn 0,427 triệu đồng/ngày so với mức đã chi 1,493 triệu. Cận dưới của tổng xác suất thiếu dự báo trên các ngày bảo vệ là 19,634 so với tổng hiện tại 0,047. Đây là chỉ số theo mô hình, không phải số ngày thiếu thực tế. Phân tích dùng nhu cầu đã biết, không dùng để ra quyết định và không loại trừ khả năng cải thiện dự báo hay thay đổi vốn cơ sở.

[Cận theo từng kịch bản](results/test/bound.csv) · [Mã tính cận](bound.py)

## 5. Kiểm toán và giới hạn

- **Dự báo.** V24 có MAE 4,117, RMSE 5,173, bias −0,008 triệu đồng. MAE giảm 22,31% so với MSE gốc. Regret p95 bằng 3,5 và trung bình 5% cao nhất bằng 11,962. Tại ngưỡng 0,1% của MOMENT, quan sát 609 lần vượt so với dự báo 520,41 của MOMENT và 567,32 của phân phối V23 dùng trong V24. [Điểm xác suất](results/test/scores.csv) · [Chín ngưỡng](results/test/tails.csv).
- **Đối soát riêng.** Trên 115.200 giao dịch mỗi phép thử của năm seed đầu, precision/recall/F1 của cờ ban đầu ở mức nền là 64,19% / 100% / 78,19%. Với REVIEW là 100% / 95,93% / 97,92%. ABSTAIN 3,53%, chặn đủ 1.139 chứng từ thiếu. AURC 0,00177, p50/p95 của hàm đối soát là 0,003625 / 0,004625 ms, phụ thuộc máy. [OCR và lỗi sinh số](results/reconciliation.csv) · [Risk–Coverage](results/risk_coverage.csv).
- **Độ bất định.** Bootstrap ghép cặp 10.000 lượt theo seed, giữ chung cả tám kịch bản, RNG 241234. Khoảng phân vị 95% chưa hiệu chỉnh nhiều so sánh. Hai cửa sổ kề nhau trùng 29 ngày. Các kịch bản dùng chung dữ liệu gốc.
- **Kiểm tra.** 161 kiểm thử đạt. Kiểm toán 8.448.000 quyết định và 7.427.200 cửa sổ. Tái tạo 6.912.000 quyết định ngoài hai mốc mạng từ seed. Đối chiếu MSE gốc trên 240 ngày của seed đầu ở cả tám kịch bản. [Nhật ký và dấu kiểm tra tệp](results/test/manifest.json).
- **Giới hạn.** Dữ liệu và thời điểm báo trước được mô phỏng. Kiểm định chứng từ riêng chưa đo tác động đầu cuối của lỗi OCR lên thanh khoản. Không có cửa sổ lỗi trên mẫu này chưa bảo đảm an toàn vận hành. Hướng tiếp theo là kiểm tra giá trị của thông tin bổ sung về dòng tiền, có dấu thời gian xác nhận, và so sánh trên cùng giới hạn 12 đơn cùng 3 khoản chi.

## 6. Tái lập

Dùng Python 3.13 với [môi trường dự án](../requirements.txt). Chạy từ thư mục gốc với một thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v24/run.sh reruns/v24
```

Lệnh tạo dữ liệu, đối chiếu cấu hình đã khóa, chạy kiểm định và xuất CSV, SVG cùng dashboard HTML. Để kiểm tra số liệu từ nhật ký công bố, dùng `.venv/bin/python -B -m v24.verify v24/results/test`. PDF tạo riêng bằng [print_report.py](print_report.py) với ReportLab và phông Arial, Arial Bold, Georgia Bold trong thư mục REPORT_FONTS.
