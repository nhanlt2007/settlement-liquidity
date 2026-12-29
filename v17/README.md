# V17 · Chi phí bảo vệ sau một lần thiếu vốn

**Kết quả trên 150 chuỗi mô phỏng mới** — V17 đạt đồng thời ba tiêu chí ở **1/8 kịch bản** theo trung bình mẫu. So với MSE gốc, regret chung giảm **3,62%**, chi phí tăng **0,22%**. Trong **253.200 cửa sổ**, còn **48** cửa sổ có 2 ngày thiếu vốn trên 30 ngày (6,67%).

[Tải dashboard ngoại tuyến](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v17/v17/results/test/comparison.html) · [Bảng số liệu](results/test/summary.csv) · [Giao thức](PROTOCOL.md) · [Tham số đã khóa](results/frozen.json)

[![Dashboard V17 ở kịch bản chuẩn, hiển thị đối chiếu 9 phương pháp trên 8 kịch bản](../assets/dashboard-v17.png)](results/test/comparison.html)

## Kết quả theo kịch bản

Mỗi dòng có 31.650 cửa sổ. Chi phí gồm vốn giữ và phạt thiếu, tính bằng triệu đồng/ngày. Các cột Δ so với MSE gốc trên cùng chuỗi. Một kịch bản đạt khi cả hai cột Δ âm và số cửa sổ lỗi bằng 0.

| Kịch bản | Chi phí MSE | Chi phí V17 | Δ chi phí | Δ regret | Cửa sổ lỗi | Thiếu tối đa | Đạt cả ba |
|---|---:|---:|---:|---:|---:|---:|:---:|
| Sạch | 31,767 | 31,187 | −1,83% | −9,24% | 8 | 6,67% | Không |
| Nhiễu nhẹ | 31,997 | 31,611 | −1,21% | −7,50% | 8 | 6,67% | Không |
| Chuẩn | 32,474 | 32,455 | −0,06% | −4,07% | 0 | 3,33% | Có |
| Nhiễu nặng | 33,743 | 34,340 | +1,77% | +1,13% | 14 | 6,67% | Không |
| Sốc tạm thời | 33,270 | 33,578 | +0,93% | −1,89% | 0 | 3,33% | Không |
| Hủy theo nhà bán | 32,817 | 33,062 | +0,75% | −2,30% | 9 | 6,67% | Không |
| Mất tín hiệu | 32,474 | 32,520 | +0,14% | −3,37% | 0 | 3,33% | Không |
| Hủy cụm và mất tin | 32,817 | 33,187 | +1,13% | −1,03% | 9 | 6,67% | Không |

Ở kịch bản chuẩn, chi phí giảm khoảng **19.361 đồng/ngày**. Khoảng 95% của chênh lệch từ −175.304 đến +136.473 đồng/ngày, nên chưa đủ bằng chứng để kết luận mức giảm này ổn định. Trên cả tám kịch bản, chênh lệch chi phí là **+72.586 đồng/ngày** (khoảng 95% từ −60.744 đến +201.356), chênh lệch regret là **−0,04549** (từ −0,06001 đến −0,03061). [Khoảng 95% ghép cặp](results/test/paired.csv)

Ba chuỗi nền có lần thiếu vốn lặp lại. Seed 171037 ảnh hưởng cả kịch bản sạch và nhẹ. Seed 171048 ảnh hưởng kịch bản nặng. Seed 171074 ảnh hưởng cả hủy theo nhà bán và kịch bản kết hợp. Tổng cộng có năm lần thiếu lặp nếu đếm riêng từng kịch bản. Không lần nào do chạm trần 65 triệu. [Nhật ký sự kiện](results/test/events.csv) · [Số ngày thiếu từng cửa sổ](results/test/windows.csv.gz)

## Chi phí tăng ở đâu?

So với MSE, V17 giảm dự phòng cơ sở bình quân 0,297 triệu và giảm phạt thiếu 1,053 triệu mỗi ngày. Bảo vệ sau lần thiếu làm tăng 1,423 triệu mỗi ngày tính trên toàn kỳ. Phần này lớn hơn tổng mức giảm ở hai khoản trước.

V17 chọn dự phòng cơ sở theo V15, dùng dự báo V16, hiệu chuẩn rủi ro theo năm nhóm và chia ngân sách 0,006 thành 87 đơn vị cho 29 ngày bảo vệ. Quy hoạch động xấp xỉ chọn hạn mức từng ngày. Sàn bổ sung dùng xác suất đuôi gốc tối đa 0,0001 trong 24 ngày đầu và 0,000005 trong 5 ngày cuối.

**Sàn an toàn quyết định kết quả.** Trên 61.508 ngày bảo vệ, dùng riêng mức lớn hơn giữa cơ sở và sàn cho đúng cùng quyết định với V17. Sàn làm tăng dự phòng ở 55.827 ngày so với phương án chỉ dùng cơ sở và quy hoạch động tại cùng trạng thái. Bỏ hiệu chuẩn nhóm (RAW) cũng cho cùng chỉ số. Chưa có bằng chứng quy hoạch động hay hiệu chuẩn nhóm tạo ra mức giảm regret. [Phân rã theo ngày bảo vệ](results/test/attribution.csv)

| Phương pháp | Δ regret | Δ chi phí | Cửa sổ lỗi | Thay đổi |
|---|---:|---:|---:|---|
| MSE | — | — | 87.964 | Mốc dự báo và hiệu chuẩn gốc |
| V16 | −3,21% | −0,36% | 142 | Bảo vệ theo ba giai đoạn |
| V16G | −2,99% | −0,27% | 95 | Thêm sàn khi hủy theo cụm |
| **V17** | **−3,62%** | **+0,22%** | **48** | Cấu hình chính đã khóa |
| STRICT | −2,12% | +0,99% | 14 | Giới hạn ngân sách chặt hơn |
| RELAX | −2,55% | −0,24% | 204 | Nới tiêu chí chọn trên tập phát triển |
| ECON | −6,40% | −1,54% | 632 | Chỉ tối ưu điểm kinh tế |
| RAW | −3,62% | +0,22% | 48 | Bỏ hệ số hiệu chuẩn nhóm |
| NO_CAP | −5,53% | −0,74% | 229 | Bỏ sàn bổ sung và giới hạn chi cuối kỳ |

ECON giảm cả hai chỉ số kinh tế ở đủ tám kịch bản nhưng đều có cửa sổ lỗi. STRICT còn 14 cửa sổ lỗi trong kịch bản nặng. Để thử tiếp, có thể dùng mô hình dự báo riêng cho các cú sốc hủy đơn theo cụm và đánh giá lại trên mẫu độc lập. Hạ sàn đồng loạt chưa giải quyết được nguy cơ thiếu lặp.

## Tái lập

Cài [phụ thuộc](../requirements.txt) trong môi trường dự án. Chạy từ thư mục gốc, dùng thư mục kết quả mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v17/run.sh reruns/v17
```

Để kiểm toán lại nhật ký đã công bố, chạy `python3 -m v17.audit v17/results/test`. Tạo dashboard từ kết quả kiểm toán bằng `python3 -m v17.report v17/results/test`. Tải tệp HTML và mở trực tiếp bằng trình duyệt. Trên bản đồ, mỗi hàng là một chuỗi và mỗi cột là vị trí bắt đầu một cửa sổ 30 ngày.

- Dùng hai đợt V16 gồm 240 chuỗi cũ để phát triển. Qua bốn lưới có 3.576/15.552 cấu hình đủ điều kiện. Khóa chính sách tại [8ec7677](https://github.com/nhanlt2007/settlement-liquidity/commit/8ec7677e8d9fc56f399a9c9637084fa624a8202d) trước khi chấm mẫu mới. [Manifest và mã băm](results/test/manifest.json)
- Mẫu kiểm định gồm seed 171001–171150, tổng cộng 10.368.000 giao dịch nền mô phỏng. Chấm 240 ngày cuối của mỗi chuỗi 720 ngày, cửa sổ 30 ngày trượt từng ngày. Giữ trạng thái qua các lần tái huấn luyện, tách riêng từng chuỗi.
- Kiểm toán 2.592.000 quyết định và 2.278.800 cửa sổ của chín phương pháp. Tạo lại 2.304.000 quyết định ngoài MSE từ seed. Đối chiếu thêm MSE với hàm gốc trên 240 ngày của seed 171001 ở kịch bản chuẩn, hủy theo nhà bán và sốc.
- [Nhật ký ngày mẫu](results/test/standard/daily.csv.gz) lưu mức cơ sở, dự phòng thực chọn, số ngày bảo vệ còn lại và ngân sách trước quyết định. Cột risk chỉ ghi rủi ro đã điều chỉnh khi đang bảo vệ ở các biến thể V17. Các cột ngân sách bằng 0 ở MSE, V16 và V16G.

## Giới hạn

Các kịch bản dùng chung chuỗi nền. Cửa sổ chồng lấn và không độc lập. Khoảng 95% dùng 10.000 lượt bootstrap theo chuỗi ghép cặp, chưa hiệu chỉnh nhiều so sánh. MSE gốc không có cùng tín hiệu báo trước nên chênh lệch phản ánh cả thông tin đầu vào lẫn chính sách. Mô hình dùng tối đa 12 đơn và 3 khoản chi, biết ngày kết thúc kỳ chấm và dùng giả định về nhiễu của bộ sinh. Dữ liệu mô phỏng và hàm phạt giả định chưa cho phép suy ra mức tiết kiệm hay bảo đảm an toàn trong vận hành thực.
