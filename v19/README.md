# V19 · BEST kết hợp dự báo MOMENT

**V19 giữ tỷ lệ thiếu vốn dưới 5% trong cả 337.600 cửa sổ của tám kịch bản.** Trên đúng 200 chuỗi mô phỏng mới, tỷ lệ thiếu cao nhất là 3,33%. Chỉ kịch bản sạch và nhiễu nhẹ đồng thời giảm cả regret và chi phí so với MSE gốc.

**HYBRID đạt kết quả kinh tế tốt nhất trong các phương án qua mọi cửa sổ.** Ghép BEST với dự báo MOMENT và giữ nguyên tham số giúp giảm regret 1,24% so với MSE, nhưng chi phí còn cao hơn 0,84%. V19 đã tối ưu lại có regret giảm 0,81% và chi phí tăng 1,24%. Chưa có cấu hình kiểm định nào đạt đủ ba tiêu chí ở cả 8/8 kịch bản.

[Tải dashboard ngoại tuyến](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v19/v19/results/test/comparison.html) · [Số liệu](results/test/summary.csv) · [Giao thức](PROTOCOL.md) · [Cấu hình đã khóa](results/frozen.json)

[![Dashboard V19 với 11 phương pháp, 8 kịch bản và phân tích giảm dự phòng bổ sung](../assets/dashboard-v19.png)](results/test/comparison.html)

## V19 so với MSE gốc

Mỗi kịch bản có 42.200 cửa sổ. Chi phí tính bằng triệu đồng/ngày, gồm vốn giữ và phạt thiếu. Các cột Δ là tỷ lệ thay đổi của trung bình so với MSE trên cùng chuỗi. Một kịch bản đạt khi cả hai cột Δ âm và mọi cửa sổ có tối đa một ngày thiếu vốn.

| Kịch bản | Chi phí MSE | Chi phí V19 | Δ chi phí | Δ regret | Cửa sổ lỗi | Đạt cả ba |
|---|---:|---:|---:|---:|---:|:---:|
| Sạch | 31,686 | 31,355 | −1,05% | −6,84% | 0 | Có |
| Nhiễu nhẹ | 31,923 | 31,762 | −0,50% | −5,31% | 0 | Có |
| Chuẩn | 32,378 | 32,778 | +1,23% | −0,61% | 0 | Không |
| Nhiễu nặng | 33,659 | 34,493 | +2,48% | +3,27% | 0 | Không |
| Sốc tạm thời | 33,170 | 33,883 | +2,15% | +2,10% | 0 | Không |
| Hủy theo nhà bán | 32,672 | 33,183 | +1,56% | −0,19% | 0 | Không |
| Mất tín hiệu | 32,378 | 32,940 | +1,73% | +0,76% | 0 | Không |
| Hủy cụm và mất tin | 32,672 | 33,370 | +2,14% | +1,17% | 0 | Không |
| Gộp | 32,567 | 32,970 | +1,24% | −0,81% | 0 | 2/8 |

Chênh lệch regret gộp là −0,01056 với khoảng 95% từ −0,02516 đến +0,00426. Khoảng này chứa 0 nên chưa đủ bằng chứng kết luận regret giảm ổn định. Chênh lệch chi phí là **+403.064 đồng/ngày**, khoảng 95% từ +283.443 đến +524.021 đồng/ngày. Ở kịch bản sạch và nhiễu nhẹ, khoảng 95% riêng lẻ của cả hai chênh lệch đều nằm dưới 0. [Bootstrap ghép cặp](results/test/paired.csv)

## So sánh trên cùng mẫu kiểm định

| Phương pháp | Regret | Δ regret | Chi phí | Δ chi phí | Lần thiếu lặp | Cửa sổ lỗi |
|---|---:|---:|---:|---:|---:|---:|
| MSE | 1,29691 | — | 32,567 | — | 9.892 | 115.559 |
| V18 | 1,29315 | −0,29% | 32,995 | +1,31% | 0 | 0 |
| BEST | 1,28490 | −0,93% | 32,885 | +0,97% | 0 | 0 |
| MOMENT | 1,28963 | −0,56% | 32,959 | +1,20% | 0 | 0 |
| HYBRID | 1,28088 | −1,24% | 32,840 | +0,84% | 0 | 0 |
| V19 | 1,28635 | −0,81% | 32,970 | +1,24% | 0 | 0 |
| STRICT | 1,30769 | +0,83% | 33,046 | +1,47% | 0 | 0 |
| OPEN | 1,28358 | −1,03% | 32,866 | +0,92% | 0 | 0 |
| BAL | 1,26284 | −2,63% | 32,608 | +0,13% | 10 | 166 |
| ECON | 1,23387 | −4,86% | 32,194 | −1,15% | 28 | 384 |
| FIXED | 1,28560 | −0,87% | 32,957 | +1,20% | 0 | 0 |

## Vì sao chi phí vẫn cao?

V19 dùng phân phối dự báo MOMENT và kế thừa cách chọn mức cơ sở từ BEST. Mỗi ngày, chính sách ước lượng chi phí khi một lần thiếu vốn kích hoạt bảo vệ trong tối đa 29 ngày tiếp theo. Ước lượng dùng tối đa 28 ngày trước đó. Sàn dự phòng sau lần thiếu phụ thuộc vào xác suất đuôi, biến động, tín hiệu hủy cụm và độ đầy đủ của chứng từ.

- **So với MSE**, mức cơ sở của V19 giảm bình quân 29.859 đồng/ngày và phạt thiếu giảm 1.086.311 đồng/ngày. Phần bảo vệ bổ sung tăng 1.519.234 đồng/ngày, vượt tổng hai khoản giảm. V19 có 2.992 ngày thiếu vốn và 72.077 ngày được bảo vệ. Không có lần thiếu lặp, cũng không có lần chạm trần 65 triệu mà vẫn vượt hạn mức dự báo.
- **So với HYBRID**, V19 tăng chi phí 130.236 đồng/ngày, với khoảng 95% từ +110.678 đến +150.502 đồng/ngày. V19 có thêm 2.206 ngày bảo vệ. Trong đối chứng FIXED, thay giá kích hoạt dựa trên lịch sử bằng thành phần cố định giúp giảm 13.018 đồng/ngày, nhưng khoảng 95% của chênh lệch này chứa 0. Chưa thấy lợi ích rõ ràng từ cách ước lượng giá kích hoạt mới.
- **ECON** giảm cả hai chỉ số kinh tế ở 7/8 kịch bản. Trong kịch bản kết hợp, chi phí vẫn tăng 0,10%. Có 384 cửa sổ lỗi, tỷ lệ thiếu cao nhất 10%. Chỉ riêng kịch bản nhiễu nặng có 182 cửa sổ lỗi. BAL cho phép ít lần thiếu lặp hơn khi chọn trên tập phát triển. STRICT và OPEN lần lượt siết và bỏ giới hạn phụ về tổng xác suất thiếu dự báo.

## Có thể giảm đều phần bảo vệ bao nhiêu?

Giữ nguyên mức cơ sở, giảm phần bổ sung theo bước 1%, làm tròn đến triệu đồng gần nhất và dừng tại tỷ lệ đầu tiên có lần thiếu lặp. Trước lần thiếu lặp đầu tiên, lịch kích hoạt không đổi nên có thể kiểm tra chính xác điều kiện an toàn từ nhật ký gốc. Không tính chi phí sau khi lịch bảo vệ có thể thay đổi.

| Phương pháp | Mức giảm lớn nhất qua mọi cửa sổ trên mẫu | Chi phí còn cao hơn MSE mỗi ngày | Lỗi đầu tiên |
|---|---:|---:|---|
| V19 | 16% | 181.225 đồng | Giảm 17% ở kịch bản nhiễu nặng |
| HYBRID | 8% | 136.002 đồng | Giảm 9% ở hai kịch bản có hủy theo cụm |

Đây là [phân tích sau kiểm định](results/test/sensitivity.csv) trên các tỷ lệ nguyên. Những mức giảm này chưa được xác nhận trên mẫu mới. Kết quả chính giữ nguyên tham số đã khóa. Bước tiếp theo đáng kiểm tra là định giá phần bảo vệ riêng cho các ngày có rủi ro hủy cụm và sốc, với HYBRID làm đối chứng.

## Tái lập và kiểm toán

Từ thư mục gốc, dùng môi trường có [các phụ thuộc](../requirements.txt) và chọn thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v19/run.sh reruns/v19
```

Để kiểm toán lại nhật ký đã công bố, chạy `python3 -m v19.audit v19/results/test`. Dùng `python3 -m v19.sensitivity v19/results/test` rồi `python3 -m v19.report v19/results/test` để dựng lại bảng độ nhạy và dashboard.

- **Phát triển** trên 570 chuỗi cũ. Trong 10.480 cấu hình có 2.236 cấu hình không thiếu lặp, 1.887 cấu hình đạt thêm giới hạn tổng xác suất thiếu dự báo tối đa 1,5. [Lưới đầu](results/grid.csv) · [Lưới tiếp theo](results/refine.csv) · [Commit khóa mô hình](https://github.com/nhanlt2007/settlement-liquidity/commit/0f98a975b4f4bb92e60872d7fd57a79fea0c2a30)
- **Kiểm định mới** trên seed 191001–191200. Mỗi chuỗi dài 720 ngày với 96 giao dịch/ngày, tổng cộng 13.824.000 giao dịch mô phỏng trước khi áp kịch bản. Chấm 240 ngày cuối, cửa sổ 30 ngày trượt từng ngày. [Manifest](results/test/manifest.json) · [Nhật ký mẫu](results/test/standard/daily.csv.gz) · [Từng cửa sổ](results/test/windows.csv.gz) · [Sự kiện](results/test/events.csv)
- **Đối chiếu** 4.224.000 quyết định và 3.713.600 cửa sổ của 11 phương pháp. Tạo lại 3.840.000 quyết định ngoài MSE từ seed. Đối chiếu thêm MSE với hàm gốc trên 240 ngày của seed 191001 ở cả tám kịch bản. Nhật ký ghi trạng thái trước quyết định. Ba cột cuối là sàn, hạn mức và xác suất thiếu dự báo, chỉ áp dụng vào ngày bảo vệ của các chính sách ngoài MSE.

## Giới hạn

Các kịch bản dùng chung chuỗi nền. Mỗi cặp cửa sổ liền nhau chồng lấn 29 ngày. Khoảng 95% dùng 10.000 lượt bootstrap ghép cặp theo chuỗi, chưa hiệu chỉnh đa so sánh. MSE gốc thiếu tín hiệu 12 đơn và 3 khoản chi báo trước mà các chính sách mới sử dụng. Mô hình biết thời điểm kết thúc kỳ chấm và dùng một số giả định về nhiễu của bộ sinh. Toàn bộ kết quả là mô phỏng. Chưa thể suy ra chi phí thực tế hoặc bảo đảm tỷ lệ thiếu vốn cho chuỗi tương lai.
