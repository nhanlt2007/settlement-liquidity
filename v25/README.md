# V25 · Xác nhận sớm và chi phí dự phòng thanh khoản

**Dự án dừng tại V25.** Trên 400 chuỗi mô phỏng mới, V25 giữ dưới 5% ngày thiếu vốn trong toàn bộ 675.200 cửa sổ. Chỉ kịch bản sạch đạt đủ ba tiêu chí. So với MSE gốc, regret giảm 1,02% và chi phí tăng 1,74%. Riêng kịch bản nhiễu nặng, chi phí tăng 3,18%.

[Báo cáo PDF 5 trang](output/pdf/Bao-cao-V25.pdf) · [Dashboard HTML ngoại tuyến](results/test/comparison.html) · [Bảng đối chứng CSV](results/test/comparison.csv) · [Điều kiện dừng](results/test/gates.json) · [Giao thức khóa](PROTOCOL.md)

Tải tệp HTML về và mở trong trình duyệt. Bảng chung so sánh bốn phương pháp. Chọn một ô trong ma trận để xem chi phí, ablation, bản đồ cửa sổ và các chỉ số của kịch bản. Đồ thị ngày minh họa seed 251001. Biên Pareto cho phép chuyển giữa mẫu gộp và từng kịch bản.

## 1. Kết quả trên cùng tập kiểm định

| Phương pháp | MAE | Regret | Δ regret | Δ chi phí | Chi phí/ngày | Cửa sổ vi phạm | Đạt cả ba |
|---|---:|---:|---:|---:|---:|---:|---:|
| MSE gốc | 5,288 | 1,2784 | 0,00% | 0,00% | 32,637 | 232.717 / 675.200 | 0/8 |
| V23 | 4,103 | 1,2635 | −1,16% | +1,72% | 33,198 | 0 / 675.200 | 1/8 |
| V24 LEAN | 4,103 | 1,2501 | −2,22% | +1,59% | 33,156 | 0 / 675.200 | 1/8 |
| **V25** | **4,103** | **1,2654** | **−1,02%** | **+1,74%** | **33,205** | **0 / 675.200** | **1/8** |

MAE và chi phí tính bằng triệu đồng. Mỗi Δ là tỷ số hai trung bình trên cùng dữ liệu trừ một. MSE gốc có 0/8 theo định nghĩa so sánh nghiêm ngặt với chính nó. Trong 12 phương pháp, V24 LEAN có regret và chi phí thấp nhất trong nhóm không có cửa sổ vi phạm. [Tất cả phương pháp](results/test/all_methods.csv) · [Chi tiết theo kịch bản](results/test/summary.csv).

| Kịch bản | MAE V25 | Regret V25 | Δ regret | Δ chi phí | Chi phí/ngày | Cửa sổ lỗi | Đạt cả ba |
|---|---:|---:|---:|---:|---:|---:|---|
| Sạch | 3,854 | 1,2413 | −7,61% | −0,79% | 31,480 | 0 / 84.400 | Có |
| Nhiễu nhẹ | 3,916 | 1,2427 | −5,55% | +0,11% | 31,987 | 0 / 84.400 | Không |
| Chuẩn | 4,050 | 1,2431 | −1,85% | +1,39% | 32,863 | 0 / 84.400 | Không |
| Nhiễu nặng | 4,335 | 1,2201 | +3,89% | +3,18% | 34,857 | 0 / 84.400 | Không |
| Sốc tạm thời | 4,222 | 1,2431 | +1,12% | +2,47% | 34,067 | 0 / 84.400 | Không |
| Hủy cụm | 4,154 | 1,3305 | +1,13% | +2,61% | 33,639 | 0 / 84.400 | Không |
| Mất tin | 4,094 | 1,2584 | −0,64% | +1,80% | 32,997 | 0 / 84.400 | Không |
| Kết hợp | 4,198 | 1,3439 | +2,15% | +2,96% | 33,751 | 0 / 84.400 | Không |

![Thay đổi regret và chi phí của V25 so với MSE](results/test/changes.svg)

V25 thiếu 5.496/768.000 ngày theo kịch bản, tương ứng 0,716%. Cửa sổ xấu nhất có 1/30 ngày thiếu, tương ứng 3,33%. Chênh lệch regret gộp so với MSE là −0,01303 với khoảng 95% [−0,02352, −0,00268]. Chênh lệch chi phí là +0,568 triệu đồng/ngày [0,476, 0,660]. Kịch bản nhẹ tốn hơn khoảng 36.454 đồng/ngày với khoảng [−73.508, +148.182]. Giữ nguyên kết luận theo dấu của trung bình mẫu. [Bootstrap ghép cặp](results/test/paired.csv) · [Cửa sổ trượt](results/test/windows.csv.gz).

## 2. Dữ liệu và quy tắc quyết định

```mermaid
flowchart LR
 A[60 ngày đã chốt] --> D[Độ tin cậy]
 B[Tối đa 12 đơn] --> E[Độ sớm xác nhận]
 C[Tối đa 3 khoản chi] --> F[Độ sớm và trạng thái chi]
 D --> G[Hiệu chỉnh xác suất và tính điểm]
 E --> G
 F --> G
 H[Phân phối V23 và vốn cơ sở LEAN] --> I[Thử giảm vốn nếu đủ điểm]
 G --> I
 I --> J[Kiểm tra ngưỡng và 17 mức bảo vệ]
 J --> K[Chốt nhu cầu rồi cập nhật 29 ngày bảo vệ]
```

- Dữ liệu V24 thiếu dấu thời gian xác nhận thực. V25 mô phỏng thêm đồng hồ riêng theo mức độ thiếu tin hiện tại. Tín hiệu không sử dụng giá trị thanh toán, hủy hoặc điều chỉnh cuối ngày hiện tại. Giữ nguyên nhãn, dòng tiền và số tiền báo trước của V13. Không cấp nhãn kịch bản hay seed cho hàm chọn vốn.
- Độ tin cậy là $r_t=\exp(-4\bar c_t-0.6\bar v_t)$, trong đó hai trung bình dùng tỷ lệ hủy và bình phương điều chỉnh chi của 60 ngày đã chốt. Điểm đơn $o_t$ và chi $u_t$ lấy trung bình độ sớm trên lần lượt 12 và 3 ô. Mỗi ô được tối đa một điểm nếu xác nhận trước ít nhất 120 phút. Ô trễ, trống hay chưa xác nhận nhận 0 điểm.
- Hiệu chỉnh log odds xác suất thiếu của V23 bằng hồi quy logistic có phạt, dùng ba tín hiệu chuẩn hóa và bảy ngưỡng trên tập khớp. Giữ nguyên dự báo điểm cho MAE. Gọi $z_t$ là vector tín hiệu chuẩn hóa và $p_t(q)$ là xác suất gốc tại mức vốn $q$. Với hệ số đã khóa trong [frozen.json](results/frozen.json), mô hình tính

$$
\operatorname{logit}\tilde p_t(q)=\operatorname{logit}p_t(q)+\operatorname{clip}(w_0+w^\top z_t,-0.5,0.5).
$$

- Nếu $\sqrt[3]{r_t o_t u_t}\ge 0.88$, thử giảm vốn cơ sở LEAN một triệu đồng. Chỉ nâng ứng viên khi xác suất vượt 4%. Trong 29 ngày bảo vệ sau mỗi lần thiếu, chỉ nâng tiếp khi xác suất tại cơ sở vượt 0,005% nếu đủ điểm hoặc 0,0006% nếu chưa đủ. Dùng 17 ngưỡng phân vị của LADDER V24 trên phân phối gốc, chọn mức thấp nhất đủ an toàn theo xác suất hiệu chỉnh. Trần 65 triệu. Đây là 17 lựa chọn cho phần bảo vệ, còn vốn cơ sở kế thừa trực tiếp LEAN.
- [Nhật ký tín hiệu](results/test/signals.csv) ghi nhận 67.291 ngày đủ điểm, 51.027 ngày tự do giảm vốn và 14.289 ngày tự do nâng vốn so với cơ sở LEAN. Trong kịch bản nặng, không ngày nào đạt 0,88. Không ngày bảo vệ nào vượt ngưỡng dự báo sau khi chọn vốn.

Với $Q=\{0,\ldots,65\}$, nhu cầu thực tế $y_t$ và vốn $q_t$ tính bằng triệu đồng, chỉ số ngày là

$$
C_t(q)=q+12\max(y_t-q,0),\quad O_t=\min_{a\in Q}C_t(a),\quad R_t=\frac{C_t(q_t)-O_t}{\max(1,O_t)}.
$$

$$
\mathrm{MAE}=\frac{1}{N}\sum_t |\hat y_t-y_t|,\quad V_s=\frac{1}{30}\sum_{t=s}^{s+29}\mathbf{1}\{y_t>q_t\}.
$$

Một kịch bản đạt khi cả trung bình chi phí và regret thấp hơn MSE gốc, đồng thời $V_s<0.05$ ở mọi cửa sổ. Mỗi chuỗi chấm 240 ngày cuối, trượt một ngày từ 0 đến 210, không nối hai chuỗi. Một lần thiếu lặp đặt lại 29 ngày bảo vệ. Không cộng dồn các cửa sổ để thay thế tiêu chí từng cửa sổ.

## 3. Ablation và nguyên nhân tăng chi phí

Các lần tắt thay riêng một nhóm bằng trung bình tập khớp ở cả hồi quy và điểm quyết định. Giữ nguyên số tiền báo trước, hai nhóm còn lại, ngưỡng và tham số. Δ là chi phí khi bật trừ khi tắt. Giá trị âm thể hiện tiết kiệm trong phép so sánh này.

| Nhóm bị tắt | Chi phí khi tắt (triệu/ngày) | Δ khi bật (đồng/ngày) | Khoảng 95% (đồng/ngày) | Cửa sổ lỗi khi tắt |
|---|---:|---:|---:|---:|
| Độ tin cậy | 33,21304 | −7.849 | [−17.763, +2.375] | 0 / 675.200 |
| Giờ xác nhận đơn | 33,22049 | −15.306 | [−25.996, −4.134] | 0 / 675.200 |
| Giờ và trạng thái chi | 33,22077 | −15.583 | [−26.255, −4.483] | 0 / 675.200 |

Hai nhóm xác nhận cho mức giảm gần nhau, còn khoảng của độ tin cậy chứa 0. Không cộng ba hiệu ứng vì cùng đi qua một cổng. [Kết quả gộp và từng kịch bản](results/test/ablation.csv).

So với V24 LEAN, chi phí vốn cơ sở giảm 42.698 đồng/ngày và phạt thiếu giảm 11.198 đồng/ngày. Phần bảo vệ tăng 102.961 đồng/ngày. Chênh lệch ròng **+49.065 đồng/ngày** [33.961, 63.938]. V25 có 138.832 ngày bảo vệ, nhiều hơn LEAN 4.901 ngày. Regret tăng 0,01531 [0,01294, 0,01780]. LEAN vẫn tốt hơn trên cả hai tiêu chí kinh tế.

## 4. Biên Pareto thực nghiệm và điều kiện dừng

Cả ba trục cần giảm. Một điểm bị loại nếu có phương pháp khác không cao hơn trên cả ba trục và thấp hơn trên ít nhất một trục. Tail Violation là số cửa sổ có từ hai ngày thiếu chia cho tổng số cửa sổ. Chỉ số này tách biệt với tỷ lệ thiếu lớn nhất trong một cửa sổ.

| Phương pháp trên biên gộp | Regret | Chi phí/ngày | Tail Violation | Cửa sổ lỗi | Tỷ lệ thiếu cao nhất |
|---|---:|---:|---:|---:|---:|
| MSE_INFO | 1,1887 | 32,319 | 34,01674% | 229.681 | 30,00% |
| OPEN | 1,2272 | 32,686 | 0,14129% | 954 | 10,00% |
| FLEX | 1,2597 | 33,082 | 0,00281% | 19 | 6,67% |
| V24 LEAN | 1,2501 | 33,156 | 0,00000% | 0 | 3,33% |

V25 nằm ngoài biên vì V24 LEAN có cùng tỷ lệ lỗi 0 và cả chi phí lẫn regret đều thấp hơn. Chỉ V24 LEAN trên biên gộp không có cửa sổ lỗi. Biên phản ánh 12 phương pháp đã chấm. [CSV đầy đủ](results/test/pareto.csv) · [Biểu đồ trong PDF, trang 5](output/pdf/Bao-cao-V25.pdf).

**Dừng tại V25.** Cả hai điều kiện đều kích hoạt. Số kịch bản đạt là 1/8, dưới mức yêu cầu vượt 3/8. Chi phí ở nhiễu nặng tăng 3,18%, vượt ngưỡng 1% đã quy định trong giao thức. Không chọn lại cấu hình sau khi xem kiểm định. Không có phương pháp nào đạt 8/8 trên mẫu này.

## 5. Limitations & Audit Notes

- **Phạm vi.** 400 chuỗi mới, 720 ngày và 96 giao dịch mỗi ngày, tương ứng 27.648.000 giao dịch mô phỏng trước khi áp dụng tám kịch bản. Đồng hồ xác nhận được tạo riêng bằng ba dòng số ngẫu nhiên và chỉ phụ thuộc vào dữ liệu sẵn có trước quyết định. Tín hiệu giờ không chứa thông tin thực về khoản chi tương lai ngoài cơ chế mô phỏng. Mức tiết kiệm khi bật tín hiệu không chứng minh quan hệ nhân quả trong vận hành.
- **Khớp quá mức.** Khớp hồi quy trên seed 241001–241240. Chọn từ [216 ứng viên](results/ranking.csv) trên 241241–241400. Đã điều chỉnh ngân sách xác suất và tiêu chí regret trên tập chọn. Mã 198 đạt 2/8 ở tập chọn và 1/8 trên tập mới. Không dùng nhãn kiểm định để điều chỉnh mô hình. [Thiết kế phát triển](results/search.csv).
- **Dự báo.** Brier giảm 0,00431% và log loss giảm 0,03084% so với xác suất LEAN trên chín ngưỡng cùng biến cố. Khoảng 95% của cả hai chênh lệch đều chứa 0. Ở ngưỡng 0,1%, quan sát 526 lần vượt, LEAN dự báo 524,31 và V25 dự báo 556,24. [Điểm số](results/test/scores.csv) · [Chi tiết](results/test/tails.csv). V25 có RMSE 5,156, bias −0,040 triệu đồng, p95 regret 3,333 và trung bình 5% regret cao nhất 11,295. Chỉ hai mạng MSE có cận ACI.
- **Phụ thuộc.** Hai cửa sổ kề nhau trùng 29 ngày. Khoảng phân vị 95% dùng bootstrap ghép cặp 10.000 lượt theo chuỗi, giữ đủ tám kịch bản, seed 251234. Chưa điều chỉnh nhiều phép so sánh. Không có cửa sổ lỗi trên mẫu này chưa bảo đảm an toàn ngoài mẫu.
- **Đối soát riêng.** 115.200 giao dịch mỗi phép thử của 5 seed đầu. Ở mức nền, precision/recall/F1 ban đầu là 65,15% / 100% / 78,90%. Với REVIEW là 100% / 96,24% / 98,08%. ABSTAIN 3,57%, chặn 1.154/1.154 chứng từ thiếu. AURC 0,00184, p50/p95 của hàm đối soát là 0,00175 / 0,00225 ms, phụ thuộc máy. Chưa kiểm định tác động đầu cuối của OCR lên thanh khoản. [Bảng đối soát](results/reconciliation.csv) · [Risk–Coverage](results/risk_coverage.csv).
- **Kiểm toán.** 170/170 kiểm thử đạt, gồm 9 kiểm thử mới cho tính nhân quả, độ ổn định khi nối chuỗi, giới hạn đầu vào và tính tương thích mốc cũ. Đối chiếu 9.216.000 quyết định, 8.102.400 cửa sổ. Tái tạo 7.680.000 quyết định ngoài hai mốc mạng từ seed. Đối chiếu mạng MSE với hàm gốc trên seed đầu, đủ 240 ngày và tám kịch bản. [Nhật ký, seed và mã băm](results/test/manifest.json).

## 6. Tái lập

Mốc gốc `study-v23` tại `dd6a846`, `study-v24` tại `ccc2b89`. Khóa chính sách V25 ở commit `ca47fc76ad498e7824e6c1ffd9ebb4850c8cf0c1` trước khi chấm seed **251001–251400**. Dùng bản hoàn chỉnh `study-v25`, Python 3.13 và [môi trường dự án](../requirements.txt). Chạy từ gốc repo với thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v25/run.sh reruns/v25
```

Lệnh chạy kiểm thử, tạo lại dữ liệu, so khớp cấu hình, kiểm định, xuất CSV, SVG và HTML. PDF in riêng từ các CSV công bố bằng [print_report.py](print_report.py) với ReportLab và ba phông Arial, Arial Bold, Georgia Bold trong thư mục REPORT_FONTS.
