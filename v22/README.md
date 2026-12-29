# V22 · Xác suất đuôi và chi phí bảo vệ thanh khoản

**Chưa đạt mục tiêu 8/8.** V22 giảm chi phí bảo vệ bình quân so với V21 ở cả hai đợt. Tổng chi phí vẫn cao hơn MSE gốc. Năm cửa sổ lỗi của đợt đầu đến từ một cặp ngày thiếu vốn. Trên đợt xác nhận, cả V22 và biến thể thận trọng hơn V22G đều qua mọi cửa sổ.

[Báo cáo PDF](output/pdf/Bao-cao-V22.pdf) · [Dashboard đợt đầu](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v22/v22/results/test/comparison.html) · [Dashboard xác nhận](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v22/v22/results/confirm/comparison.html) · [Giao thức V22](PROTOCOL.md) · [Giao thức V22G](CONFIRM.md)

![Dashboard V22G so sánh 5 phương pháp trên 8 kịch bản](../assets/dashboard-v22g.png)

## 1. Câu hỏi nghiên cứu và tiêu chí đạt

Khi chỉ nhận tối đa 12 đơn và 3 khoản chi báo trước, hiệu chỉnh xác suất thiếu vốn theo nhóm có giúp giảm dự phòng mà vẫn tránh hai lần thiếu trong 30 ngày không?

So sánh các phương pháp trên cùng dòng tiền mô phỏng. Mỗi kịch bản phải có **chi phí và regret trung bình cùng thấp hơn MSE**, đồng thời có dưới 5% ngày thiếu vốn trong **tất cả** cửa sổ. Mỗi cửa sổ 30 ngày chỉ được thiếu tối đa một ngày. Không nối chuỗi và không xóa lịch sử thiếu khi huấn luyện lại. Chi phí, MAE và RMSE dùng đơn vị triệu đồng.

| Đợt | Chính sách | MAE | Chi phí/ngày | Δ chi phí | Δ regret | Lỗi / 540.160 cửa sổ | Đạt cả ba |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | MSE | 5,267 | 32,620 | 0,00% | 0,00% | 182.136 | Mốc |
| 1 | MSE_INFO | 5,175 | 32,313 | -0,94% | -6,70% | 185.396 | 0/8 |
| 1 | V21 | 4,100 | 33,040 | +1,29% | -1,96% | 0 | 2/8 |
| 1 | V22 | 4,100 | 32,995 | +1,15% | -1,23% | 5 | 1/8 |
| 2 | MSE | 5,299 | 32,656 | 0,00% | 0,00% | 188.108 | Mốc |
| 2 | MSE_INFO | 5,169 | 32,213 | -1,36% | -7,52% | 184.616 | 0/8 |
| 2 | V21 | 4,109 | 33,027 | +1,14% | -2,38% | 0 | 2/8 |
| 2 | V22 | 4,109 | 32,983 | +1,00% | -1,64% | 0 | 2/8 |
| 2 | V22G | 4,109 | 33,135 | +1,47% | -1,48% | 0 | 2/8 |

Dữ liệu gồm 640 chuỗi mới, 44.236.800 giao dịch nền, 720 ngày mỗi chuỗi. Chấm 240 ngày cuối, mỗi ngày dịch cửa sổ một lần. Mỗi đợt có 320 chuỗi, 76.800 ngày và 67.520 cửa sổ **mỗi kịch bản**. Dùng 1.250 chuỗi cũ để khớp mô hình và thêm 300 chuỗi cũ của V21 để chọn cấu hình trên tập phát triển. Đợt một có 11 phương pháp, đợt hai có 5. MSE_INFO bổ sung tín hiệu báo trước cho mạng MSE. Cả hai mạng dùng hiệu chuẩn conformal thích nghi (ACI).

## 2. Kết quả theo kịch bản

| Kịch bản | V22 đợt 1 Δ chi phí | Δ regret | Lỗi | V22 đợt 2 Δ chi phí | Δ regret | Lỗi | V22G đợt 2 Δ chi phí | Δ regret | Lỗi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sạch | -1,01% | -7,01% | 0 | -1,38% | -7,91% | 0 | -0,86% | -7,94% | 0 |
| Nhiễu nhẹ | -0,52% | -5,56% | 5 | -0,61% | -6,01% | 0 | -0,06% | -5,75% | 0 |
| Chuẩn | +0,73% | -2,16% | 0 | +0,58% | -2,39% | 0 | +1,06% | -2,32% | 0 |
| Nhiễu nặng | +2,88% | +3,78% | 0 | +2,70% | +3,90% | 0 | +3,01% | +3,97% | 0 |
| Sốc tạm thời | +1,87% | +0,50% | 0 | +1,86% | +0,68% | 0 | +2,42% | +1,22% | 0 |
| Hủy theo nhà bán | +1,70% | +0,40% | 0 | +1,57% | -0,45% | 0 | +1,99% | -0,30% | 0 |
| Mất tín hiệu | +1,18% | -0,92% | 0 | +1,04% | -0,97% | 0 | +1,54% | -0,79% | 0 |
| Hủy cụm và mất tin | +2,18% | +1,86% | 0 | +2,06% | +0,90% | 0 | +2,46% | +0,99% | 0 |

![Thay đổi chi phí và regret của V22G trong đợt xác nhận](results/confirm/changes.svg)

**Đợt 1, seed 221001–221320.** Ở chuỗi 221051, nhiễu nhẹ, ngày 192 cần 38,786 triệu nhưng chỉ giữ 38 triệu. Ngày 217 còn 5 ngày bảo vệ, mức cơ sở 29 triệu được nâng lên 37 triệu, nhu cầu 37,629 triệu. Hai ngày này cùng xuất hiện trong các cửa sổ bắt đầu từ 188 đến 192. Cả năm có 2/30 ngày thiếu (6,67%). Mở [dashboard đợt 1](results/test/comparison.html), chọn V22, nhiễu nhẹ và “Tìm cửa sổ lỗi đầu tiên”. [Nhật ký ngày](results/test/mild/daily.csv.gz) · [Đếm từng cửa sổ](results/test/windows.csv.gz)

**Đợt 2, seed 222001–222320.** V22G được xây sau khi thấy lỗi đợt 1. Không gộp hai mẫu để tuyên bố an toàn. Cả V22 và V22G đạt tối đa 1/30 ngày thiếu (3,33%) ở cả tám kịch bản. V22G tốn thêm 152.507 đồng/ngày so với V22 trên cùng đợt, khoảng 95% từ 128.704 đến 176.376 đồng. Chưa có bằng chứng mức tăng chi phí giúp tránh thêm cửa sổ lỗi trên đợt này. [Kết quả đầy đủ](results/confirm/summary.csv) · [Khoảng ghép cặp](results/confirm/paired.csv)

**Độ bất định.** So với MSE, chênh lệch regret của V22G là −0,01913, khoảng 95% từ −0,03132 đến −0,00729. Chi phí tăng 479.312 đồng/ngày, khoảng từ 373.771 đến 582.355 đồng. Ở nhiễu nhẹ, chênh lệch chi phí −0,019 triệu có khoảng từ −0,145 đến +0,106, nên lợi thế nhỏ này còn chưa chắc chắn. Bootstrap ghép cặp 10.000 lượt theo chuỗi, giữ chung cả tám kịch bản, chưa hiệu chỉnh nhiều so sánh.

## 3. Phương pháp

```mermaid
flowchart LR
 A["Tin trước hạn và lịch sử đã chốt"] --> B["MOMENT · xác suất vượt 66 mức vốn"]
 B --> C["Hiệu chỉnh đuôi theo 6 nhóm"]
 C --> D["Bellman · mức cơ sở và bảo vệ"]
 D --> E["Giữ 0 đến 65 triệu"]
 F["Hủy đơn, điều chỉnh, khoản chi cuối ngày"] --> G["Chốt nhu cầu và đo chi phí"]
 E --> G
 G --> H["Cập nhật thời hạn cho ngày sau"]
 H --> D
```

Gọi $p$ là xác suất dự báo nhu cầu vượt mức vốn đang xét và $b_g$ là hệ số khớp theo nhóm rủi ro. Với $0<p<0.05$ dùng

$$
p'=0.05(p/0.05)^{1-b_g}.
$$

Giữ nguyên 0 và các giá trị từ 0,05 trở lên. Sáu nhóm gồm thông tin ổn định, nhiễu cao, hủy cụm, chuyển trạng thái, trễ và mất tin. Hệ số lớn nhất ở nhóm hủy cụm (0,09697). Tại ngưỡng 0,1% của mẫu phát triển, riêng kịch bản hủy theo nhà bán ghi nhận 339 lượt vượt so với kỳ vọng 205,52. V22G giữ 65% hệ số ở nhóm hủy cụm và 25% ở nhóm khác để giảm tình trạng dự báo quá cao.

Chọn mức dự phòng nguyên $q$ trước khi biết nhu cầu $y$. Đặt $C(q,y)=q+12\max(y-q,0)$, $O(y)=\min_{q\in\{0,\ldots,65\}}C(q,y)$ và $R=(C-O)/\max(1,O)$. Lấy trung bình regret từng ngày. Với thời gian bảo vệ còn lại $n$, nếu thiếu thì đặt lại 29 vào ngày sau, nếu đủ thì giảm một, tối thiểu 0. Xem [truy hồi Bellman và công thức chỉ số kế thừa](../v21/METRICS.md). Trong V22, dự báo điểm tính từ đường xác suất tương ứng của từng biến thể.

Đã thử [180 cấu hình](results/ranking.csv) và giải lại quy hoạch động sau khi giảm trần ở nhóm gặp thiếu lặp. V22 chọn cấu hình 97, β = 0,25, λ = 25.000, trần ban đầu 0,00002. V22G dùng β = 0,38, λ = 25.000 và trần chặt hơn khi còn 1–10 ngày bảo vệ. Hệ số phạt thiếu lặp chỉ dùng trong tối ưu. [Bảng khớp](results/calibration.csv) · [Cấu hình đã khóa](results/frozen.json) · [Mã V22G](guard.py)

## 4. Hiệu chỉnh có cải thiện dự báo đuôi không?

Dùng cùng mức vốn do MOMENT gốc chọn tại từng ngưỡng để đánh giá cùng một biến cố $z=\mathbf{1}\{y>q\}$. Điểm Brier và log loss càng nhỏ càng tốt. Dùng trung bình đều trên chín ngưỡng, không cộng số lượt vượt giữa các ngưỡng.

$$
B=\frac1N\sum_i(p_i-z_i)^2,\qquad
L=-\frac1N\sum_i[z_i\log p_i+(1-z_i)\log(1-p_i)].
$$

| Mẫu | Ngưỡng gốc | Số lần vượt | Kỳ vọng gốc | Sau hiệu chỉnh |
|---|---:|---:|---:|---:|
| V22 · hủy theo nhà bán | 0,1% | 72 | 52,53 | 79,44 |
| V22 · gộp | 0,1% | 421 | 415,73 | 505,04 |
| V22G · gộp | 0,1% | 479 | 416,04 | 456,98 |
| V22G · gộp | 0,01% | 31 | 38,48 | 44,78 |

Ở đợt 1, Brier gần như giữ nguyên và log loss tăng 0,02131%. Ở đợt 2, Brier giảm 0,00274% và log loss giảm 0,04456% so với MOMENT. **Các khoảng bootstrap 95% của chênh lệch điểm gộp đều chứa 0.** Chưa xác nhận được cải thiện ổn định ở phần đuôi. [Điểm đợt 1](results/test/scores.csv) · [Điểm đợt 2](results/confirm/scores.csv) · [Từng ngưỡng V22](results/test/tails.csv) · [Từng ngưỡng V22G](results/confirm/tails.csv)

## 5. Chi phí bảo vệ giảm ở đâu?

| Đợt | Mô hình | Số ngày bảo vệ | Bổ sung mỗi ngày bảo vệ | Bổ sung trên mọi ngày | Chi phí tổng/ngày |
|---|---|---:|---:|---:|---:|
| 1 | V21 | 108.210 | 7,846 | 1,382 | 33,040 |
| 1 | V22 | 102.271 | 7,962 | 1,325 | 32,995 |
| 2 | V21 | 112.688 | 7,847 | 1,439 | 33,027 |
| 2 | V22 | 106.993 | 7,950 | 1,384 | 32,983 |
| 2 | V22G | 104.857 | 8,383 | 1,431 | 33,135 |

V22 giảm phần bổ sung trên mọi ngày lần lượt 4,09% và 3,81% so với V21 do ít ngày cần bảo vệ hơn. Chi phí tổng giảm khoảng 44 nghìn đồng/ngày ở mỗi đợt, còn regret cao hơn V21 ở cả hai đợt. Trong đợt xác nhận, V22G tốn 31,560 triệu cơ sở, 1,431 triệu bổ sung và 0,144 triệu phạt mỗi ngày. Chi phí tăng nhiều nhất ở nhiễu nặng, khoảng 1,018 triệu đồng/ngày so với MSE.

**Đối chứng đợt 1.** TAIL chỉ thay xác suất trong bảng V21, không lỗi cửa sổ nhưng chi phí tăng 1,51% so với MSE. CONTROL dùng bảng V22 trên dự báo gốc, vẫn có 5 cửa sổ lỗi. ECON và OPEN giảm cả hai trung bình gộp nhưng lần lượt có 1.629 và 1.194 cửa sổ lỗi. SAFE và LEAN thử các giới hạn rủi ro khác. [Toàn bộ 11 phương pháp](results/test/summary.csv)

## 6. Kiểm toán và giới hạn

- Đối soát độc lập trên 115.200 giao dịch mỗi phép thử của năm seed đầu đợt 1. F1 cờ ban đầu 0,7905 và F1 REVIEW 0,9808. Precision REVIEW 100%, Recall 96,23%, ABSTAIN 3,64%. Chặn 1.187/1.187 chứng từ thiếu. AURC 0,00183. Độ trễ p50/p95 của hàm đối soát là 0,002334/0,002711 ms. [Chứng từ và nhiễu OCR](results/reconciliation.csv) · [Đường cong rủi ro](results/risk_coverage.csv)
- Báo cáo MAE, MSE, RMSE, bias, p95 regret, trung bình 5% regret cao nhất, thiếu theo ngày, cửa sổ lỗi và số chuỗi có lỗi trong từng bảng tổng hợp. Chỉ hai mốc mạng MSE có cận ACI. [Độ bao phủ theo cửa sổ đợt 1](results/test/covered_days.csv.gz) · [Đợt 2](results/confirm/covered_days.csv.gz)
- 151 kiểm thử đạt. Kiểm toán 9.830.400 quyết định và 8.642.560 cửa sổ. Tái tạo 7.372.800 quyết định ngoài hai mạng MSE từ seed. Kiểm tra MSE với hàm gốc trên 240 ngày của seed đầu mỗi đợt ở tám kịch bản. [Khóa V22](https://github.com/nhanlt2007/settlement-liquidity/commit/de3ce27b9c321c74b923ba02fed51266cf7dd77f) · [Khóa V22G](https://github.com/nhanlt2007/settlement-liquidity/commit/ccb8aa28e02f516de7756db0752d0e1bb81ced1e)
- Dữ liệu mô phỏng có cấu trúc. Mỗi cửa sổ kề nhau trùng 29 ngày. Hiện tượng hiếm chỉ có vài quan sát ở ngưỡng sâu. V22G dùng lại thống kê Bellman của V22 sau khi giảm hệ số hiệu chỉnh, nên đây là xấp xỉ. Các kết quả chưa bảo đảm an toàn ngoài mẫu hay trong vận hành thực.

## 7. Tái lập

Dùng Python 3.13 với [môi trường dự án](../requirements.txt) và một thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v22/run.sh reruns/v22
```

Lệnh tạo lại hai mẫu, kiểm tra bảng đã khóa, xuất báo cáo CSV và hai dashboard HTML tự chứa. Để chỉ kiểm tra số liệu đã công bố, chạy `.venv/bin/python -B -m v22.verify v22/results/confirm` và thay `confirm` bằng `test` cho đợt đầu. Bản PDF được tạo riêng bằng [print_report.py](print_report.py) với ReportLab và phông Arial, Arial Bold, Georgia Bold trong thư mục `REPORT_FONTS`.
