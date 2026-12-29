# V20 · Giảm dự phòng theo trạng thái rủi ro

**V20 giảm cả regret và chi phí so với HYBRID trên hai đợt mô phỏng mới. So với MSE gốc, chỉ kịch bản sạch và nhiễu nhẹ đạt đồng thời ba mục tiêu.** Chi phí gộp của V20 vẫn cao hơn MSE 0,88% ở đợt đầu và 0,41% ở đợt hai.

| Mẫu độc lập | Phương pháp | Δ regret so với MSE | Δ chi phí so với MSE | Cửa sổ lỗi | Thiếu cao nhất | Đạt cả ba |
|---|---|---:|---:|---:|---:|---:|
| Đợt 1 · 240 chuỗi | V20 | −1,33% | +0,88% | 2 / 405.120 | 6,67% | 2/8 |
| Đợt 2 · 240 chuỗi khác | V20 | −1,98% | +0,41% | 0 / 405.120 | 3,33% | 2/8 |
| Đợt 2 · cùng mẫu | V20G | −1,92% | +0,44% | 0 / 405.120 | 3,33% | 2/8 |

[Tải dashboard đợt 1](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v20/v20/results/test/comparison.html) · [Tải dashboard đợt 2](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v20/v20/results/confirm/comparison.html) · [Giao thức V20](PROTOCOL.md) · [Giao thức bổ sung V20G](CONFIRM.md)

[![Dashboard V20 với kết quả nhiễu nặng và hai cửa sổ vượt ngưỡng](../assets/dashboard-v20.png)](results/test/comparison.html)

## Cách chọn mức giảm

V20 giữ dự báo MOMENT và mức dự phòng cơ sở của HYBRID. Sau một ngày thiếu, hệ thống giảm một phần vốn bổ sung trong 29 ngày bảo vệ. Quy hoạch nguyên chọn một tỷ lệ cho mỗi trạng thái, dựa vào nhóm rủi ro, giai đoạn bảo vệ, xác suất thiếu nếu rút một triệu và mức cơ sở. Khoản dự phòng cuối cùng được làm tròn đến triệu đồng gần nhất. Mỗi lần thiếu lặp bắt đầu lại 29 ngày bảo vệ.

Trên 770 chuỗi cũ, thử 81 mức giảm (0–80%) cho từng trạng thái trong 108 trạng thái. Loại lựa chọn gây thiếu lặp. Cấu hình chính giới hạn tỷ lệ giảm ở 35%, giữ nguyên khi có dưới 250 ngày quan sát trong trạng thái và giới hạn phần tăng của tổng xác suất thiếu dự báo ở 1,5 trên toàn bộ mẫu phát triển. Đây là điều kiện chọn tham số. Việc đạt ngưỡng an toàn được kiểm tra bằng đếm trực tiếp các cửa sổ trên dữ liệu mới.

[Bảng tỷ lệ giảm](results/cuts.csv) · [Hệ số tối ưu](results/grid.csv) · [Đối chiếu tuần tự](results/replay.csv) · [Cấu hình đã khóa](results/frozen.json)

## Đợt 1 · V20

Mỗi kịch bản có 50.640 cửa sổ. Chi phí tính bằng triệu đồng/ngày, gồm vốn giữ và phạt thiếu. Các cột Δ tính theo tỷ lệ thay đổi của trung bình so với MSE gốc trên cùng mẫu. Mỗi cửa sổ 30 ngày phải có tối đa một ngày thiếu vốn.

| Kịch bản | Chi phí MSE | Chi phí V20 | Δ chi phí | Δ regret | Cửa sổ lỗi | Đạt cả ba |
|---|---:|---:|---:|---:|---:|:---:|
| Sạch | 31,621 | 31,262 | −1,14% | −7,14% | 0 | Có |
| Nhiễu nhẹ | 31,865 | 31,736 | −0,41% | −4,88% | 0 | Có |
| Chuẩn | 32,380 | 32,592 | +0,65% | −1,90% | 0 | Không |
| Nhiễu nặng | 33,801 | 34,446 | +1,91% | +3,06% | 2 | Không |
| Sốc tạm thời | 33,185 | 33,768 | +1,76% | +0,93% | 0 | Không |
| Hủy theo nhà bán | 32,704 | 33,103 | +1,22% | −0,43% | 0 | Không |
| Mất tín hiệu | 32,380 | 32,755 | +1,16% | −0,50% | 0 | Không |
| Hủy cụm và mất tin | 32,704 | 33,271 | +1,74% | +0,89% | 0 | Không |
| Gộp | 32,580 | 32,867 | +0,88% | −1,33% | 2 | 2/8 |

### Các phương pháp trên cùng mẫu

| Phương pháp | Regret | Δ regret | Chi phí | Δ chi phí | Lần thiếu lặp | Cửa sổ lỗi |
|---|---:|---:|---:|---:|---:|---:|
| MSE | 1,27902 | — | 32,580 | — | 12.032 | 142.472 |
| V19 | 1,27003 | −0,70% | 33,027 | +1,37% | 0 | 0 |
| HYBRID | 1,26725 | −0,92% | 32,925 | +1,06% | 0 | 0 |
| V20 | 1,26197 | −1,33% | 32,867 | +0,88% | 2 | 2 |
| STRICT | 1,26510 | −1,09% | 32,900 | +0,98% | 1 | 1 |
| RELAX | 1,25464 | −1,91% | 32,780 | +0,62% | 4 | 8 |
| POOL | 1,26135 | −1,38% | 32,865 | +0,88% | 2 | 6 |
| LIMIT | 1,24566 | −2,61% | 32,648 | +0,21% | 15 | 155 |
| FLAT | 1,26698 | −0,94% | 32,924 | +1,06% | 0 | 0 |
| ECON | 1,20361 | −5,90% | 32,098 | −1,48% | 125 | 1.534 |

V20 giảm dự phòng thực tế ở 21.307 trong 84.568 ngày bảo vệ. Chi phí giảm bình quân **58.168 đồng/ngày so với HYBRID**, nhưng vẫn cao hơn MSE **286.665 đồng/ngày** (khoảng 95% từ +177.264 đến +397.696 đồng/ngày). Chênh lệch regret tuyệt đối so với MSE là −0,01706 (khoảng 95% từ −0,02895 đến −0,00466).

Cả hai cửa sổ lỗi đều ở kịch bản nhiễu nặng và ngày thiếu lần hai cách lần đầu đúng 29 ngày.

| Seed | Hai ngày thiếu, tính từ 0 | Tỷ lệ giảm phần bổ sung | HYBRID | V20 | Nhu cầu thực tế |
|---|---|---:|---:|---:|---:|
| 201005 | 69 và 98 | 32% | 41 | 38 | 38,149158 |
| 201111 | 47 và 76 | 28% | 48 | 45 | 45,687325 |

STRICT và RELAX thay ngân sách rủi ro, POOL gộp các mức cơ sở, LIMIT chọn mức giảm lớn nhất an toàn trong mẫu phát triển. FLAT giảm đều 4%, chỉ thay đổi 490 quyết định sau làm tròn. ECON giảm đều 60%, giảm cả hai chỉ số kinh tế ở tám kịch bản nhưng có 1.534 cửa sổ lỗi.

[Tổng hợp](results/test/summary.csv) · [Khoảng 95%](results/test/paired.csv) · [Sự kiện](results/test/events.csv) · [Từng cửa sổ](results/test/windows.csv.gz) · [Theo nhóm rủi ro](results/test/regimes.csv) · [Manifest](results/test/manifest.json)

## Đợt 2 · Kiểm định riêng V20G

Sau khi xem đợt 1, V20G giữ nguyên phần bảo vệ của HYBRID trong 5 ngày cuối khi nhiễu cao. Các trạng thái khác giữ tỷ lệ V20. Khóa biến thể này trước khi chấm 240 chuỗi mới. Đợt 2 chạy lại V20 gốc cùng các đối chứng. Các bảng dưới dùng MSE của đợt 2.

| Kịch bản | Chi phí MSE | Chi phí V20G | Δ chi phí | Δ regret | Cửa sổ lỗi | Đạt cả ba |
|---|---:|---:|---:|---:|---:|:---:|
| Sạch | 31,670 | 31,120 | −1,73% | −7,87% | 0 | Có |
| Nhiễu nhẹ | 31,898 | 31,550 | −1,09% | −6,28% | 0 | Có |
| Chuẩn | 32,390 | 32,455 | +0,20% | −2,59% | 0 | Không |
| Nhiễu nặng | 33,752 | 34,370 | +1,83% | +3,19% | 0 | Không |
| Sốc tạm thời | 33,143 | 33,611 | +1,41% | +0,56% | 0 | Không |
| Hủy theo nhà bán | 32,724 | 32,970 | +0,75% | −0,69% | 0 | Không |
| Mất tín hiệu | 32,390 | 32,641 | +0,78% | −1,25% | 0 | Không |
| Hủy cụm và mất tin | 32,724 | 33,124 | +1,22% | +0,36% | 0 | Không |
| Gộp | 32,586 | 32,730 | +0,44% | −1,92% | 0 | 2/8 |

### Các phương pháp trên cùng mẫu

| Phương pháp | Regret | Δ regret | Chi phí | Δ chi phí | Lần thiếu lặp | Cửa sổ lỗi |
|---|---:|---:|---:|---:|---:|---:|
| MSE | 1,29596 | — | 32,586 | — | 11.894 | 140.292 |
| V19 | 1,27709 | −1,46% | 32,863 | +0,85% | 0 | 0 |
| HYBRID | 1,27554 | −1,58% | 32,775 | +0,58% | 0 | 0 |
| V20 | 1,27032 | −1,98% | 32,721 | +0,41% | 0 | 0 |
| V20G | 1,27106 | −1,92% | 32,730 | +0,44% | 0 | 0 |

V20G giảm **45.100 đồng/ngày so với HYBRID** nhưng vẫn tăng **143.911 đồng/ngày so với MSE** (khoảng 95% từ +31.262 đến +255.223 đồng/ngày). Chênh lệch regret so với MSE là −0,02490 (khoảng 95% từ −0,03643 đến −0,01327). V20 gốc cũng qua mọi cửa sổ ở đợt 2. V20G tăng chi phí thêm 9.638 đồng/ngày so với V20. Mẫu này chưa cho thấy lợi ích an toàn tăng thêm từ quy tắc cuối kỳ.

[Tổng hợp](results/confirm/summary.csv) · [Khoảng 95%](results/confirm/paired.csv) · [Sự kiện](results/confirm/events.csv) · [Từng cửa sổ](results/confirm/windows.csv.gz) · [Theo nhóm rủi ro](results/confirm/regimes.csv) · [Manifest](results/confirm/manifest.json)

## Giới hạn của việc chỉ giảm phần bổ sung

Một phép kiểm tra **sau khi biết nhu cầu thực tế** giúp xác định giới hạn của họ chính sách này. HYBRID không thiếu lặp trên cả hai mẫu. Với mức cơ sở cố định, mọi chính sách giảm phần bổ sung mà không thiếu lặp đều có cùng lịch bảo vệ. Trên mỗi ngày bảo vệ, vốn phải đủ cho nhu cầu thực. Do đó có thể tìm tỷ lệ giảm nguyên cao nhất của từng trạng thái vẫn thỏa mọi ngày trong mẫu, kể cả khi cho phép giảm tới 100%. Tỷ lệ này đồng thời cho chi phí và regret thấp nhất trong họ chính sách đang xét. Đây là giới hạn hồi cứu, không dùng để ra quyết định trước ngày thanh toán.

- [Đợt 1](results/test/bound.csv) cho thấy ngay cả khi biết trước kết quả, chi phí vẫn cao hơn MSE tối thiểu 281.038 đồng/ngày ở nhiễu nặng, 62.949 đồng ở hủy theo nhà bán và 146.161 đồng ở kịch bản kết hợp. Không thể đạt 8/8 trên mẫu này chỉ bằng một bảng giảm nguyên dùng chung cho 108 trạng thái với mức cơ sở HYBRID cố định.
- [Đợt 2](results/confirm/bound.csv) cho giới hạn chi phí thấp hơn MSE ở cả tám kịch bản. Ở nhiễu nặng, khoảng cách chỉ 6.470 đồng/ngày. Kết quả này phụ thuộc mẫu và chưa chứng minh có thể đạt được bằng thông tin sẵn có trước khi thanh toán.

## Tái lập

Từ thư mục gốc, dùng môi trường đã cài [phụ thuộc](../requirements.txt) và chọn thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v20/run.sh reruns/v20
```

Để kiểm toán lại các tệp đã công bố, chạy từ thư mục gốc với môi trường dự án.

```sh
for sample in test confirm; do
  .venv/bin/python -m v20.audit "v20/results/$sample"
  .venv/bin/python -m v20.bound "v20/results/$sample"
  .venv/bin/python -m v20.report "v20/results/$sample"
done
```

- [Khóa V20](https://github.com/nhanlt2007/settlement-liquidity/commit/aff4b715745046780047b98b267b1e20906a4bbd) trước khi chấm seed 201001–201240. [Khóa V20G](https://github.com/nhanlt2007/settlement-liquidity/commit/6590d3a7663a6c6f6dad10b1fc8a4922494c58aa) trước khi chấm seed 202001–202240. Mỗi đợt có 16.588.800 giao dịch nền mô phỏng, 720 ngày/chuỗi, 96 giao dịch/ngày, chấm 240 ngày cuối. Cửa sổ trượt bước một ngày và không nối hai chuỗi.
- Nhật ký ngày lưu mức cơ sở, mức thực chọn, số ngày bảo vệ còn lại, dự phòng trước giảm tại trạng thái hiện tại, mã trạng thái, tỷ lệ giảm và xác suất thiếu mô hình. Mã −1 áp dụng ngoài bảng giảm. [Ví dụ đợt 1](results/test/standard/daily.csv.gz) · [Ví dụ đợt 2](results/confirm/standard/daily.csv.gz)
- **Kiểm toán** 6.912.000 quyết định và 6.076.800 cửa sổ của mọi phương pháp ở hai đợt. Tạo lại từ seed 4.147.200 quyết định ngoài MSE ở đợt đầu và 1.843.200 ở đợt hai. Đối chiếu thêm MSE với hàm gốc trên 240 ngày của seed 201001 và 202001 ở cả tám kịch bản. Bước kiểm tra tổng số quyết định đã được sửa để tính theo số phương pháp của từng đợt, sau đó chạy lại.

## Giới hạn kiểm định

Mỗi đợt dùng chung chuỗi nền giữa các kịch bản. Hai cửa sổ kề nhau chồng lấn 29 ngày. Khoảng 95% dùng 10.000 lượt bootstrap ghép cặp theo chuỗi, chưa hiệu chỉnh nhiều so sánh. MSE gốc thiếu tín hiệu báo trước tối đa 12 đơn và 3 khoản chi mà HYBRID sử dụng. Hệ thống biết ngày kết thúc kỳ chấm và có giả định về nhiễu của bộ sinh. Kết quả chỉ phản ánh mô phỏng với hàm phạt đã chọn. Chưa có bằng chứng bảo đảm mức chi phí hay an toàn tương tự khi vận hành thực.
