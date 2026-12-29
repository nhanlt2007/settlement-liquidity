# V18 · Sàn dự phòng theo rủi ro

**V18 giữ tỷ lệ thiếu vốn dưới 5% trong toàn bộ 303.840 cửa sổ của 8 kịch bản.** Mỗi cửa sổ có tối đa 1 ngày thiếu trên 30 ngày (3,33%). Trên cùng 180 chuỗi mô phỏng mới, MSE gốc có 104.231 cửa sổ lỗi và V17 có 226.

**Mục tiêu kinh tế đạt ở 2/8 kịch bản** theo trung bình mẫu. Gộp tám kịch bản, regret giảm 0,47% và chi phí tăng 1,12% so với MSE. Chưa có phương án thử nghiệm nào đạt cả ba mục tiêu trên đủ tám kịch bản.

[Tải dashboard ngoại tuyến](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v18/v18/results/test/comparison.html) · [Bảng kết quả](results/test/summary.csv) · [Giao thức](PROTOCOL.md) · [Cấu hình đã khóa](results/frozen.json)

[![Dashboard V18 hiển thị từng kịch bản và kết quả kiểm tra khi hạ sàn dự phòng](../assets/dashboard-v18.png)](results/test/comparison.html)

## V18 so với MSE gốc

Mỗi kịch bản có 37.980 cửa sổ. Đơn vị chi phí là triệu đồng/ngày. Cột Δ tính theo tỷ lệ thay đổi của trung bình so với MSE gốc trên đúng các chuỗi đó. Một kịch bản đạt khi cả hai chỉ số giảm và mọi cửa sổ đều đạt ngưỡng an toàn.

| Kịch bản | Chi phí MSE | Chi phí V18 | Δ chi phí | Δ regret | Cửa sổ lỗi | Đạt cả ba |
|---|---:|---:|---:|---:|---:|:---:|
| Sạch | 31,798 | 31,487 | −0,98% | −6,19% | 0 | Có |
| Nhiễu nhẹ | 32,054 | 31,926 | −0,40% | −4,37% | 0 | Có |
| Chuẩn | 32,557 | 32,924 | +1,13% | −0,58% | 0 | Không |
| Nhiễu nặng | 33,921 | 34,786 | +2,55% | +3,93% | 0 | Không |
| Sốc tạm thời | 33,358 | 33,996 | +1,91% | +1,39% | 0 | Không |
| Hủy theo nhà bán | 32,904 | 33,386 | +1,47% | +0,79% | 0 | Không |
| Mất tín hiệu | 32,557 | 33,007 | +1,38% | +0,39% | 0 | Không |
| Hủy cụm và mất tin | 32,904 | 33,482 | +1,76% | +1,53% | 0 | Không |
| Gộp | 32,757 | 33,124 | +1,12% | −0,47% | 0 | 2/8 |

Khoảng 95% của chênh lệch regret gộp là **−0,02055 đến +0,00828**, nên chưa thể kết luận mức giảm regret ổn định. Chi phí tăng **367.410 đồng/ngày**, với khoảng 95% từ +236.876 đến +497.922 đồng/ngày. Trong hai kịch bản đạt theo trung bình mẫu, chỉ kịch bản sạch có khoảng 95% của cả hai chênh lệch nằm hoàn toàn dưới 0. [Chi tiết bootstrap ghép cặp](results/test/paired.csv)

## So sánh trên cùng mẫu kiểm định

| Phương pháp | Regret | Δ regret | Chi phí | Δ chi phí | Lần thiếu lặp | Cửa sổ lỗi |
|---|---:|---:|---:|---:|---:|---:|
| MSE | 1,28830 | — | 32,757 | — | 8.752 | 104.231 |
| V17 | 1,24179 | −3,61% | 32,738 | −0,06% | 12 | 226 |
| V18 | 1,28220 | −0,47% | 33,124 | +1,12% | 0 | 0 |
| STRICT | 1,31061 | +1,73% | 33,276 | +1,58% | 0 | 0 |
| BEST | 1,27298 | −1,19% | 33,021 | +0,81% | 0 | 0 |
| BAL | 1,24969 | −3,00% | 32,670 | −0,27% | 18 | 304 |
| ECON | 1,23526 | −4,12% | 32,400 | −1,09% | 25 | 355 |
| FLAT | 1,28849 | +0,01% | 33,179 | +1,29% | 0 | 0 |
| MOMENT | 1,27875 | −0,74% | 33,085 | +1,00% | 0 | 0 |

- **BEST** dùng cùng điều kiện không thiếu lặp trên tập phát triển, bỏ giới hạn phụ về tổng xác suất thiếu dự báo. BEST giảm thêm 102.783 đồng/ngày so với V18 và cũng qua mọi cửa sổ trên tập mới. Chi phí vẫn cao hơn MSE. V18 là phương án chính được khóa từ trước.
- **ECON** giảm cả chi phí và regret ở đủ tám kịch bản, song 25 lần thiếu vốn lặp lại tạo ra 355 cửa sổ lỗi. **BAL** cũng giảm hai chỉ số gộp và còn 304 cửa sổ lỗi. **STRICT** đặt giới hạn dự báo chặt hơn V18 và có chi phí cao nhất.
- Trên cùng mức cơ sở, điều chỉnh sàn theo rủi ro giúp V18 giảm **55.061 đồng/ngày** so với sàn cố định **FLAT**. Khi giữ tham số và thay dự báo hỗn hợp bằng dự báo V16 (**MOMENT**), chi phí giảm **39.352 đồng/ngày** so với V18. Cả hai đối chứng đều qua mọi cửa sổ. Lợi ích của dự báo hỗn hợp chưa được xác nhận trên mẫu này.

## Chi phí phát sinh ở đâu?

V18 có 2.387 ngày thiếu vốn, nhưng không lần nào thiếu tiếp trong 29 ngày tiếp theo. Trên 57.266 ngày bảo vệ, không có lần nào xác suất mô hình vượt hạn mức do trần 65 triệu. So với MSE, mức dự phòng cơ sở tăng bình quân 214.928 đồng/ngày, phần bảo vệ tăng 1.323.171 đồng/ngày và phạt thiếu giảm 1.170.689 đồng/ngày. Các khoản này được tính trên toàn kỳ.

**Thử hạ riêng sàn dự phòng sau khi chấm.** Khi giữ nguyên mức cơ sở và giảm sàn 1 triệu, ba kịch bản bắt đầu có lần thiếu lặp gồm nhiễu nhẹ, chuẩn và sốc. Với năm kịch bản còn lại, giảm 2 triệu đều gây thiếu lặp. Riêng ở kịch bản nặng, giảm 1 triệu vẫn để lại chênh lệch chi phí +688.666 đồng/ngày so với MSE.

Khi chưa có lần thiếu lặp, việc giữ nguyên mức cơ sở cho cùng lịch kích hoạt bảo vệ. Vì vậy có thể xác định chính xác lần đầu mỗi chuỗi bị lỗi khi giảm đều sàn. Khi đã có lỗi, lịch bảo vệ có thể đổi. [Bảng độ nhạy](results/test/sensitivity.csv) dừng ở mức cắt đầu tiên gây lỗi và bỏ trống chi phí, regret tại mức đó. Đây là phân tích hậu kiểm. Không dùng mức cắt này để chọn lại mô hình.

## Cách chạy lại và kiểm toán

Từ thư mục gốc, dùng môi trường có [các phụ thuộc của dự án](../requirements.txt) và chọn thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v18/run.sh reruns/v18
```

Để chỉ kiểm tra lại nhật ký hiện có, dùng `python3 -m v18.audit v18/results/test`. Sau đó chạy `python3 -m v18.sensitivity v18/results/test` và `python3 -m v18.report v18/results/test` để dựng lại phân tích và dashboard.

- **Phát triển** trên 390 chuỗi cũ. Trong 10.464 cấu hình, 2.250 không có lần thiếu lặp và 1.853 đạt thêm điều kiện tổng xác suất dự báo tối đa 1. [Lưới đầu](results/grid.csv) · [Lưới tiếp theo](results/refine.csv) · [Commit khóa cấu hình](https://github.com/nhanlt2007/settlement-liquidity/commit/ec85e543dbbc9eb42446cbbac80073ef1eaf26ae)
- **Kiểm định mới** với seed 181001–181180, 720 ngày mỗi chuỗi và 96 giao dịch/ngày, tổng cộng 12.441.600 giao dịch mô phỏng trước khi áp kịch bản. Chấm 240 ngày cuối, cửa sổ 30 ngày trượt từng ngày. [Manifest](results/test/manifest.json) · [Nhật ký mẫu](results/test/standard/daily.csv.gz) · [Từng cửa sổ](results/test/windows.csv.gz) · [Sự kiện](results/test/events.csv)
- **Đối chiếu** 3.110.400 quyết định và 2.734.560 cửa sổ của chín phương pháp. Tạo lại 2.764.800 quyết định ngoài MSE từ seed. Đối chiếu thêm MSE với hàm gốc ở seed 181001 trên cả tám kịch bản. Nhật ký lưu trạng thái trước quyết định, sàn, hạn mức và xác suất thiếu dự báo. Ba trường cuối chỉ có ý nghĩa trong ngày bảo vệ của các biến thể V18.

## Giới hạn

Các kịch bản dùng chung chuỗi nền. Khoảng 95% dùng 10.000 lượt lấy mẫu lại theo cặp chuỗi, chưa hiệu chỉnh nhiều so sánh. Các cửa sổ liền nhau chồng lấn 29 ngày. V18 dùng tối đa 12 đơn và 3 khoản chi báo trước, MSE gốc thiếu các tín hiệu bổ sung này. Mô hình biết thời điểm kết thúc kỳ chấm và dùng giả định về nhiễu, hủy đơn và phân bố nhà bán của bộ sinh. Không có dữ liệu giao dịch thực trong phép kiểm định này. Kết quả an toàn quan sát được chưa bảo đảm cho chuỗi tương lai hoặc vận hành ngân hàng.
