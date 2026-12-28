# Đối soát giao dịch và dự phòng thanh khoản

## V13 — Tối đa 12 đơn báo trước

[Báo cáo V13](v13/README.md) · [Kết quả tám kịch bản](v13/results/test/overview.csv) · [Chi phí khi mất tin](v13/results/test/outages.csv) · [Dashboard ngoại tuyến](v13/results/test/comparison.html)

Trên 20 chuỗi mô phỏng mới, **V13 giảm regret so với MSE gốc ở cả 8 kịch bản và đạt 33.760/33.760 cửa sổ dưới 5%**. Kịch bản chuẩn giảm 4,66%, mức nhiễu nặng giảm 0,90%. Khoảng bootstrap 95% của chênh lệch còn chứa 0 ở bốn kịch bản. Giới hạn trước ngày thanh toán là 12 đơn và 3 khoản chi, kể cả khi tin trễ.

Ở mức chuẩn, chi phí bình quân V13 vẫn cao hơn MSE gốc. MSE_INFO được cấp thêm cùng thông tin có regret thấp hơn V13 nhưng trượt 1.420 cửa sổ. Chạy lại bằng `PYTHON="$PWD/.venv/bin/python" sh v13/run.sh reruns/v13`.

## V12 — Dự phòng khi thông tin báo trước không hoàn hảo

[Báo cáo V12](v12/README.md) · [Tổng hợp năm kịch bản](v12/results/test/overview.csv) · [Giao thức](v12/PROTOCOL.md) · [Dashboard ngoại tuyến](v12/results/test/comparison.html)

Trên 20 chuỗi mô phỏng mới, V12 giảm regret 11,01–25,78% so với MSE gốc ở bốn kịch bản có hủy đơn, điều chỉnh chi và trễ chứng từ. **16.880/16.880 cửa sổ có tỷ lệ thiếu dưới 5%.** V12 giả định có thể nhận thông tin trước cho tối đa 32 đơn và 3 khoản chi. Khi giới hạn ở 12 đơn như V11, mức giảm regret không còn ổn định. MSE_INFO nhận thêm thông tin có regret thấp hơn V12 ở mức nhiễu chuẩn nhưng trượt 1.349 cửa sổ.

Chạy lại bằng `PYTHON="$PWD/.venv/bin/python" sh v12/run.sh reruns/v12`.

## V11 — Lịch chi và đơn hàng đã chốt

[Báo cáo V11](v11/README.md) · [Dòng tiền gốc](v11/results/test/original/summary.csv) · [Lịch chi mô phỏng](v11/results/test/scheduled/summary.csv) · [Dashboard ngoại tuyến](v11/results/test/comparison.html)

Trên 20 chuỗi mô phỏng mới, V11 chỉ dùng lịch sử đạt 4.220/4.220 cửa sổ dưới 5% nhưng regret cao hơn MSE gốc 14,91%. Giữ nguyên dòng tiền và giả định biết trước giá trị gộp 24/96 đơn, BOOK giảm regret 15,76% so với MSE gốc và đạt mọi cửa sổ.

Trong kịch bản lịch chi riêng, **V11 giảm regret 11,75% và đạt 4.220/4.220 cửa sổ** khi giả định biết trước 3/4 khoản chi cùng 12/96 đơn. MSE được cấp cùng thông tin có regret thấp hơn nhưng trượt 1.237 cửa sổ. Các giả định về thời điểm biết trước cần được xác thực trên dữ liệu thật.

Chạy lại bằng `PYTHON="$PWD/.venv/bin/python" sh v11/run.sh reruns/v11`.

## V10 — Dự báo từ từng giao dịch và chi phí dự phòng

[Báo cáo V10](v10/README.md) · [Kết quả 12 phương án](v10/results/test/summary.csv) · [Từng cửa sổ](v10/results/test/windows.csv) · [Giới hạn dự báo theo mô hình](v10/results/information.csv) · [Dashboard ngoại tuyến](v10/results/test/comparison.html)

Trên 20 chuỗi mô phỏng mới, V10 giữ **4.220/4.220 cửa sổ dưới 5%**. RMSE giảm 8,82% so với MSE gốc nhưng regret là 1,6350 so với 1,4236. V9 chạy lại trên cùng mẫu đạt 1,6362. EDGE giảm regret 3,31% so với MSE và trượt 316 cửa sổ. Chưa có phương án đạt cả hai mục tiêu.

Chạy lại bằng `PYTHON="$PWD/.venv/bin/python" sh v10/run.sh reruns/v10`. Các phiên bản trước được báo cáo trên mẫu khác.

## V9 — Giới hạn regret và rủi ro thiếu vốn lặp lại

[Báo cáo V9](v9/README.md) · [Kết quả 13 phương án](v9/results/test/summary.csv) · [Cận theo mô hình](v9/results/bounds.csv) · [Dashboard ngoại tuyến](v9/results/test/comparison.html)

V9 đạt **4.220/4.220 cửa sổ dưới 5%** trên 20 chuỗi mô phỏng mới, regret 1,5673 so với MSE gốc 1,3749. BALANCED có regret thấp nhất trong nhóm đạt mọi cửa sổ, ở mức 1,5198. EDGE giảm 1,84% regret so với MSE nhưng trượt 225 cửa sổ. Chưa có phương án đạt đồng thời hai mục tiêu.

V9 tính cận regret theo xác suất một chuỗi có ít nhất một cửa sổ lỗi và kiểm tra độ nhạy của cận với mô hình dự báo. Chạy lại bằng `PYTHON="$PWD/.venv/bin/python" sh v9/run.sh reruns/v9`. Các báo cáo cũ dùng tập kiểm định khác.

## V8 — Phân vị có điều kiện và dự phòng thích ứng

[Báo cáo V8](v8/README.md) · [Đợt chính](v8/results/test/summary.csv) · [Đợt bổ sung](v8/results/second/summary.csv) · [Dashboard tải về để mở ngoại tuyến](v8/results/comparison.html)

Trên 40 chuỗi mô phỏng mới, V8 đạt 4.220/4.220 cửa sổ dưới 5% ở đợt chính và 4.217/4.220 ở đợt bổ sung. Regret cao hơn MSE gốc lần lượt 15,95% và 13,45%. Đưa trần vốn vào quy hoạch động giảm 2,06% regret so với V8 ở đợt bổ sung. **Chưa có phương án nào đạt đồng thời cả hai mục tiêu.**

Chạy lại bằng `PYTHON="$PWD/.venv/bin/python" sh v8/run.sh reruns/v8` sau khi cài môi trường. Các báo cáo cũ dùng tập kiểm định khác.

## V7 — Quy hoạch động cho dự phòng thanh khoản

[Báo cáo V7](v7/README.md) · [Kết quả 14 phương án](v7/results/test/summary.csv) · [Từng cửa sổ](v7/results/test/windows.csv) · [Dashboard ngoại tuyến](v7/results/test/comparison.html)

Trên 20 chuỗi mô phỏng mới, V7 đạt **4.220/4.220 cửa sổ dưới 5%** với tỷ lệ thiếu cao nhất 3,33%. Regret V7 là 1,5704, cao hơn MSE gốc 10,43%. Chưa có phương án đạt cả hai mục tiêu. Phân tích hậu kiểm cho thấy nếu giữ sàn cơ sở V7 thì ngay cả khi biết trước nhu cầu, regret thấp nhất để đạt mọi cửa sổ vẫn là 1,4450 so với 1,4220 của MSE.

Chạy lại bằng `PYTHON="$PWD/.venv/bin/python" sh v7/run.sh reruns/v7` sau khi cài môi trường. Các báo cáo trước dùng tập kiểm định khác.

## V6 — Điều chỉnh dự phòng sau lần thiếu vốn

[Báo cáo V6](v6/README.md) · [Đợt chính](v6/results/test/summary.csv) · [Đợt bổ sung](v6/results/safety/summary.csv) · [Dashboard tải về để mở ngoại tuyến](v6/results/comparison.html)

Trên 40 chuỗi mô phỏng mới với lịch thu gốc, V6 giảm regret so với V5 lần lượt 2,95% và 2,93% trong hai đợt. V6 đạt 4.198/4.220 cửa sổ ở đợt chính và 4.220/4.220 cửa sổ ở đợt bổ sung. **Chưa đạt đồng thời cả hai mục tiêu.** Regret vẫn cao hơn MSE gốc 11,30% và 7,88%. Các báo cáo V5 trở về trước dùng những chuỗi khác.

Chạy lại bằng `PYTHON="$PWD/.venv/bin/python" sh v6/run.sh reruns/v6` sau khi cài môi trường.

## V5 — Dự báo và dự phòng cơ sở

[Báo cáo V5](v5/README.md) · [Bảng kết quả](v5/results/test/summary.csv) · [Từng cửa sổ trượt](v5/results/test/windows.csv) · [Dashboard tải về để mở ngoại tuyến](v5/results/test/comparison.html)

Trên 10 chuỗi mô phỏng mới, V5 giảm RMSE 12,58% so với MSE gốc và giảm dự phòng cơ sở 3,00% so với V4. V5 đạt **2.110/2.110 cửa sổ trượt dưới 5%**. Regret là 1,6194, cao hơn MSE gốc 4,66%. Hai kịch bản phụ thu một phần tiền vào hôm sau đạt cả hai tiêu chí trên mẫu thử với MSE huấn luyện lại theo từng lịch. Kết quả này chưa chứng minh V5 vượt MSE trên lịch gốc.

Chạy lại bằng `PYTHON="$PWD/.venv/bin/python" sh v5/run.sh reruns/v5` sau khi cài môi trường theo hướng dẫn cuối trang. Kho chỉ dùng dữ liệu mô phỏng. Giữ dữ liệu riêng, chứng từ thật và khóa truy cập ngoài kho.

## V4 — Chi phí dự phòng sau lần thiếu vốn

[Báo cáo V4](v4/README.md) · [Bảng tổng hợp 30 chuỗi](v4/results/overview.csv) · [Dashboard tải về để mở ngoại tuyến](v4/results/comparison.html)

Qua ba đợt mô phỏng mới, V4 giảm 28,85% phần vốn tăng thêm bình quân trong ngày bảo vệ và giảm 3,47% regret so với V3. Regret vẫn cao hơn MSE gốc 16,44%. V4 đạt 6.308/6.330 cửa sổ trượt, V3 đạt 6.330/6.330. Chưa đạt đồng thời hai mục tiêu. Kết quả bên dưới dùng dữ liệu ở các lần chạy trước.

Chạy lại V4 bằng `PYTHON="$PWD/.venv/bin/python" sh v4/run.sh reruns/v4` sau khi cài môi trường. Tệp dashboard của V4 nằm trong thư mục v4/results.

## V3 — Kiểm định kết hợp V2 và ROLL

[Đọc báo cáo V3](v3/README.md) · [Tải dashboard ngoại tuyến](v3/results/test/comparison.html) · [Bảng kết quả](v3/results/test/summary.csv)

BLEND có regret thấp nhất trong các phương pháp giữ tỷ lệ thiếu vốn dưới 5% ở mọi cửa sổ trên 10 chuỗi mô phỏng mới. Regret giảm 8,20% so với ROLL cũ nhưng cao hơn MSE gốc 17,09%. Chưa phương án nào đạt đồng thời cả hai mục tiêu. Khi cùng dùng bộ bảo vệ mới, BLEND có regret thấp hơn 0,97% so với phiên bản thay V2 bằng MSE2.

Để chạy lại V3, cài môi trường theo hướng dẫn ở cuối trang rồi chạy `PYTHON="$PWD/.venv/bin/python" sh v3/run.sh reruns/v3`. Các kết quả phía dưới thuộc đợt nghiên cứu V2 trước đó, dùng các seed khác.

## V2 — Kết quả trước khi kết hợp

[So sánh các chính sách](results.html) · [Giao thức kiểm định](PROTOCOL.md) · [Dữ liệu và giả định](DATA.md) · [Kết quả ngoài mẫu](holdout.csv)

Tải dự án và mở **results.html** trực tiếp trong trình duyệt. Trang này chạy ngoại tuyến. Hai bảng chi tiết trong [confirmation](confirmation/dashboard.html) và [development](development/dashboard.html) hiển thị 11 mô hình chính, đối soát và chi phí theo ngày. Hai phương án trượt bổ sung nằm trong bảng so sánh và các tệp rolling.csv, rolling.json. Tất cả dữ liệu là mô phỏng. Không có lệnh giao dịch tiền thật.

### Kết luận V2

V2 giảm regret trung bình trên các chuỗi mô phỏng độc lập so với SPO+ và MSE ban đầu. V2 vẫn có những cửa sổ vượt ngưỡng. Nếu ưu tiên giữ tỷ lệ thiếu vốn dưới 5% ở từng cửa sổ 30 ngày, **ROLL** là phương án thử nghiệm đạt yêu cầu đó trên năm chuỗi bổ sung. Chi phí giữ vốn tăng đáng kể. Chưa có bằng chứng rằng riêng SPO+ mang lại lợi thế ổn định khi giữ nguyên mô hình và cách hiệu chuẩn.

### Năm chuỗi mới sau khi khóa cơ chế trượt

Mỗi chuỗi có 240 ngày kiểm định. Trong một cửa sổ 30 ngày, một ngày thiếu vốn tương ứng 3,33% và hai ngày tương ứng 6,67%. Bảng dùng các seed 42001–42005 trong [holdout.csv](holdout.csv). Mỗi dòng dùng cùng 1.200 ngày mô phỏng.

| Phương pháp | Regret TB | Chi phí TB | Ngày thiếu | Kỳ cố định đạt / 40 | Cửa sổ trượt đạt / 1.055 |
| --- | ---: | ---: | ---: | ---: | ---: |
| FULL, SPO+ cũ | 1,2438 | 31,132 | 45 | 30 | 768 |
| MSE cũ | 1,2626 | 31,562 | 45 | 28 | 757 |
| MSE2, cùng cấu hình V2 | 1,2265 | 30,630 | 39 | 34 | 869 |
| V2 | 1,2251 | 30,637 | 40 | 33 | 848 |
| SAFE | 1,5053 | 34,258 | 31 | 40 | 977 |
| ROLL | 1,6489 | 35,464 | 25 | 40 | 1.055 |
| ROLL_MAX | 2,9314 | 49,709 | 25 | 40 | 1.055 |

V2 giảm regret 1,51% so với FULL và 2,97% so với MSE cũ trên nhóm này. Riêng ROLL tăng regret 34,6% so với V2, nhưng giảm 43,75% so với ROLL_MAX khi hai phương án có cùng số ngày thiếu. Tỷ lệ cao nhất của ROLL là 3,33%. Cửa sổ trượt chồng lấn nên không thể xem đây là 1.055 mẫu độc lập. Nếu nhu cầu thường xuyên vượt ngân sách 65 triệu đồng, ngay cả giữ hết vốn cũng có thể vi phạm.

## Vì sao SPO+ cũ chưa vượt MSE?

1. **Hàm học và cách chấm khác nhau.** SPO+ dùng chi phí tuyệt đối trên lưới cố định. Khi vận hành, cận trên được cộng sau huấn luyện và có thể quyết định luôn mức vốn. Điểm báo cáo lại chia phần chi phí vượt tối ưu cho chi phí tối ưu có sàn 1. Trên chuỗi cũ, 11 ngày nhu cầu không quá 5 triệu đồng chiếm 44,92% tổng regret của FULL. Hệ số phạt thiếu vốn là 12, chi phí giữ vốn là 1.
2. **Dự báo điểm lệch thấp.** Trên chuỗi cũ, FULL có sai lệch trung bình −1,946 triệu đồng và RMSE 6,030. MSE lần lượt là −0,369 và 5,792. Phần bù hiệu chuẩn trung bình của FULL là 11,664 triệu đồng so với 9,820 của MSE. Đây là dấu hiệu đo được, không phải bằng chứng nhân quả độc lập.
3. **Mức sai số trung bình không giới hạn số lần thiếu từng kỳ.** ACI cập nhật khi nhu cầu vượt cận, trong khi thiếu vốn đo sau khi làm tròn và áp ngân sách. Nếu đặt lại bộ đếm sau 30 ngày, hai lần thiếu ở hai phía ranh giới vẫn có thể cùng nằm trong cửa sổ trượt.

## Phương pháp kiểm tra

- FULL là mạng cũ, MSE là mạng tương ứng học bằng sai số bình phương. B1, B2, RAW và SPO được giữ để đối chiếu. Cả 14.400 quyết định cũ khớp khi chạy lại, trừ độ trễ.
- V2 thay mạng ẩn bằng hồi quy tuyến tính có điều chuẩn với ba giá trị doanh số trễ, hai biến chu kỳ tuần và hai tỷ lệ về ngoại lệ. Các đặc trưng và trần chống ngoại lệ của nhãn học chỉ dùng tập huấn luyện. Bắt đầu từ nghiệm ridge, tinh chỉnh 40 bước với MSE có điều chuẩn cộng 0,1 lần SPO+ chia cho 10. Tính đạo hàm qua chi phí, không đưa hiệu chuẩn vào quá trình học. MSE2 giữ nghiệm ridge. Mô hình nhẹ tất định, không cần chọn seed khởi tạo.
- V2 trộn đều phân vị thực nghiệm và phân vị xấp xỉ chuẩn trên 120 sai số có dấu gần nhất. Mức ban đầu là 0,045. Khi chưa thiếu, cho phép nới theo bình phương tiến độ kỳ. Sau khi thiếu, mức hiệu dụng tối đa là 0,03. ACI2 dùng dự báo V2 và hiệu chuẩn cũ. Quy tắc pha trộn là phương pháp thực nghiệm, không có bảo đảm độ phủ phân phối tự do.
- SAFE tăng sàn dự phòng sau khi đã dùng hết số lần thiếu cho phép trong kỳ. Sàn dùng dự báo cộng trung bình sai số và 3,25 độ lệch chuẩn. HARD giữ hết ngân sách sau mốc đó. Cả hai đặt lại khi bắt đầu kỳ mới.
- ROLL và ROLL_MAX chạy lại trên chuỗi dự báo V2 được giữ nguyên. Nếu có ngày thiếu trong 29 ngày vừa qua, ROLL tăng sàn theo sai số của tối đa 120 ngày đã quan sát. Khi chưa đủ 30 sai số, dùng hai lần phần bù V2. ROLL_MAX giữ hết ngân sách. Mỗi phương án đếm lần thiếu theo quyết định của chính mình.

## Phân biệt tinh chỉnh với xác nhận

| Giai đoạn | FULL | MSE | V2 | MSE2 | Kỳ V2 đạt |
| --- | ---: | ---: | ---: | ---: | ---: |
| 240 ngày đã dùng tinh chỉnh | 1,2074 | 1,1876 | 1,1563 | 1,1737 | 8/8 |
| 240 ngày tiếp theo | 1,0500 | 1,0608 | 1,0759 | 1,0754 | 6/8 |
| Năm chuỗi 41001–41005 | 1,2682 | 1,3098 | 1,2223 | 1,2233 | 32/40 |
| Năm chuỗi 42001–42005 | 1,2438 | 1,2626 | 1,2251 | 1,2265 | 33/40 |

Các cột phương pháp là regret trung bình. Trên hai nhóm seed độc lập, V2 chỉ có regret thấp hơn MSE2 ở 3/10 chuỗi. Không nên quy toàn bộ cải thiện so với phiên bản cũ cho SPO+.

- [Giao thức](PROTOCOL.md) và cấu hình được khóa ở 5923c66. Commit f593195 chỉ sửa kiểu số khi ghi JSON. Thời gian huấn luyện mở rộng theo từng kỳ, giữ riêng 120 ngày hiệu chuẩn và 30 ngày kiểm định. Chuỗi nối tiếp giữ nguyên 720 ngày đầu của dữ liệu giao dịch, nhãn và dòng tiền. Kiểm định xác nhận từ 21/12/2025 đến 17/08/2026.
- Trên đoạn nối tiếp, tỷ lệ thiếu của V2 là 3,75% nhưng kỳ 1 và 5 cùng có 2/30 ngày thiếu. Chênh lệch regret V2 trừ FULL là +0,0259 với khoảng bootstrap ghép cặp 95% từ −0,0263 đến +0,0759. So với MSE2, chênh lệch +0,0005 có khoảng từ −0,0062 đến +0,0065. Bootstrap theo khối vòng 7 ngày, 2.000 lượt. Không dùng khoảng đó để khẳng định đạt 5% từng kỳ.
- SAFE đạt 8/8 kỳ cố định trên đoạn nối tiếp nhưng trượt 35/211 cửa sổ chồng lấn. Ở năm chuỗi 41001–41005, SAFE đạt 39/40 kỳ. Giao thức bổ sung cho ROLL được khóa tại dbc39ae, sau khi đã xem đoạn nối tiếp. Chỉ nhóm 42001–42005 là kiểm định mới cho hai chính sách trượt. Các thử nghiệm nhiễu trên hai chuỗi chính dành cho phân tích độ nhạy.
- Tất cả chính sách dùng cùng lưới dự phòng từ 0 đến 65 triệu đồng, bước 1 triệu. Chi phí một ngày bằng dự phòng cộng 12 lần phần thiếu. Mẫu số regret là chi phí nhỏ nhất khi biết trước nhu cầu trên cùng lưới, có sàn 1. Báo cáo toàn bộ ngày kể cả khi cận vượt ngân sách. Chi phí chưa tính lãi liên kỳ, độ trễ nhận nhãn và công xử lý ngoại lệ.

## Chạy lại

Kiểm tra tệp đã lưu bằng Python 3.10 trở lên. Hai lệnh đầu chỉ cần thư viện chuẩn.

```sh
python3 checks/verify.py development
python3 checks/verify.py confirmation
python3 checks/rolling.py development confirmation
python3 checks/overview.py
```

Đã chạy với Python 3.13 trên macOS Apple silicon. Cài phụ thuộc từ requirements.txt. Bản ZIP cục bộ kèm wheel EvidRoute và danh sách phiên bản macOS trong vendor. Kho Git không chứa wheel hay cơ sở dữ liệu. Có thể tạo lại từ seed.

```sh
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r requirements.txt
export PYTHON="$PWD/.venv/bin/python"
sh launch.sh test
sh launch.sh --out replay
sh launch.sh --config future.json --out replay-future
"$PYTHON" checks/verify.py replay
"$PYTHON" checks/verify.py replay-future
"$PYTHON" checks/rolling.py replay replay-future
```

Để chạy lại hai nhóm seed, dùng thư mục đầu ra mới. Trên macOS, launch.sh dùng chung OpenMP của PyTorch và LightGBM. Không bật tùy chọn cho phép nhiều bản OpenMP cùng lúc.

```sh
mkdir -p reruns
export DYLD_LIBRARY_PATH="$("$PYTHON" -c 'import importlib.util,pathlib;print(pathlib.Path(importlib.util.find_spec("torch").origin).parent/"lib")')"
"$PYTHON" checks/replicate.py reruns/replications.csv
"$PYTHON" checks/holdout.py reruns/holdout.csv
```

[Hướng dẫn dữ liệu](DATA.md) mô tả nhập SQLite chỉ đọc. Thư mục demo và tag baseline-v1 lưu lần chạy gốc. Mã trong checks/seeds.py phục vụ bản gốc. Đọc summary.json để tra commit, dấu vân tay mã, phiên bản thư viện và seed. Thời gian suy diễn thay đổi theo máy. Tệp audit.csv.gz và decisions.csv cho phép kiểm tra nguồn sai lệch và chi phí từng ngày.
