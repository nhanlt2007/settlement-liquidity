# V12 — Dự phòng khi thông tin báo trước không hoàn hảo

**V12 giảm regret so với MSE gốc ở cả bốn kịch bản có nhiễu, từ 11,01% đến 25,78%.** Cả 16.880 cửa sổ 30 ngày của bốn kịch bản đều có tối đa một ngày thiếu vốn, tương đương 3,33%. Kết quả dựa trên mô phỏng có thông báo trước tối đa 32 đơn hàng và 3 khoản chi. V11 chính dùng 12 đơn. Việc có thêm thông tin đóng góp đáng kể vào mức giảm.

[Dashboard ngoại tuyến](results/test/comparison.html) · [Giao thức đã khóa](PROTOCOL.md) · [Tổng hợp](results/test/overview.csv) · [Thông tin thực nhận](results/test/information.csv) · [Cấu hình](results/frozen.json)

## Kiểm định trên 20 chuỗi mới

Đã khóa chính sách ở commit `daaa062` trước khi mở tập kiểm định 121001–121020. Mỗi chuỗi mô phỏng có 720 ngày và 96 giao dịch mỗi ngày. Chấm 240 ngày cuối, tổng cộng 4.800 ngày và 4.220 cửa sổ mỗi kịch bản. Các kịch bản dùng chung chuỗi nền. MSE gốc giữ nguyên kiến trúc, đặc trưng và cách hiệu chuẩn, huấn luyện lại trên đúng dòng tiền sau điều chỉnh ở từng kịch bản.

| Kịch bản | Regret MSE | Regret V12 | Mức giảm | Ngày thiếu V12 | Cửa sổ lỗi MSE | Cửa sổ lỗi V12 |
|---|---:|---:|---:|---:|---:|---:|
| [Đầy đủ](results/test/clean/summary.csv) | 1,2047 | 0,8655 | 28,16% | 31 | 1.463 | 0 |
| [Nhẹ](results/test/mild/summary.csv) | 1,1787 | 0,8749 | 25,78% | 36 | 1.533 | 0 |
| [Chuẩn](results/test/standard/summary.csv) | 1,1294 | 0,8867 | **21,49%** | 31 | 1.428 | 0 |
| [Nặng](results/test/severe/summary.csv) | 1,0509 | 0,9330 | 11,22% | 32 | 1.399 | 0 |
| [Ba đợt sốc](results/test/shift/summary.csv) | 1,1021 | 0,9807 | 11,01% | 41 | 1.534 | 0 |

Mỗi ngày thiếu khi nhu cầu vượt dự phòng. Kiểm tra riêng từng cửa sổ 30 ngày, bước một ngày, kể cả qua ngày huấn luyện lại. Không ghép cuối chuỗi này với đầu chuỗi khác. Cùng tính chi phí bằng dự phòng cộng 12 lần phần thiếu. Mẫu số của regret là chi phí tối ưu khi biết trước nhu cầu, tối thiểu bằng 1. Dự phòng nguyên từ 0 đến 65 triệu đồng. Regret thấp hơn không luôn đồng nghĩa chi phí tuyệt đối thấp hơn. Trong ba đợt sốc tính trên cả kịch bản, chi phí bình quân V12 là 33,257 triệu đồng so với 33,052 của MSE.

### Kịch bản chuẩn

Giả định mỗi đơn trong 32 đơn đầu có 3% khả năng hủy, điều chỉnh chi có độ lệch chuẩn 0,45 triệu đồng mỗi khoản và 15% thông báo đến trễ. Trung bình V12 nhận kịp 27,15 giá trị đơn và 2,56 khoản chi mỗi ngày. Regret thấp hơn MSE trên 19/20 chuỗi. Chênh lệch V12 trừ MSE là −0,2427, khoảng 95% từ −0,3489 đến −0,1499. Phân vị 95% của regret giảm từ 2,7789 xuống 2,2857. Chi phí trung bình giảm từ 32,188 xuống 30,796 triệu đồng.

| Phương án | Regret | Vốn thực giữ, triệu đồng | Cửa sổ lỗi |
|---|---:|---:|---:|
| MSE gốc | 1,1294 | 31,139 | 1.428 |
| V11, tối đa 12 đơn, xử lý tin trễ bằng cách giảm số tin | 1,0591 | 32,164 | 0 |
| V12 giới hạn 12 đơn (K12) | 1,1313 | 33,084 | 0 |
| V12 giới hạn 24 đơn (K24) | 0,9773 | 31,584 | 0 |
| **V12, tối đa 32 đơn** | **0,8867** | **30,675** | **0** |
| STATIC bỏ ước lượng hủy và thay đổi chi | 0,8660 | 30,302 | 0 |
| NO_TAIL bỏ sàn xác suất bổ sung | 0,8693 | 30,492 | 0 |
| MSE_INFO nhận thêm tóm tắt thông báo và độ tin cậy | 0,8254 | 28,666 | 1.349 |
| POINT_ACI dùng dự báo điểm V12 và hiệu chuẩn gốc | 0,7077 | 27,460 | 1.063 |

[Chênh lệch theo cặp](results/test/standard/paired.csv) · [Từng chuỗi](results/test/standard/by_seed.csv) · [Từng cửa sổ](results/test/standard/windows.csv) · [Nhật ký quyết định](results/test/standard/daily.csv.gz)

## Tác động của thông tin và chính sách

- **Số thông báo.** K24 đạt cả hai tiêu chí trong cả bốn kịch bản có nhiễu. K12 đạt an toàn nhưng có regret cao hơn MSE ở mức chuẩn, nặng và ba đợt sốc. Khi giới hạn ở 12 đơn, chưa thấy V12 cải thiện regret so với V11. V11 cũng đạt cả hai mục tiêu trong lần kiểm định này.
- **So sánh khi có thêm thông tin.** MSE_INFO nhận tổng giá trị đơn, trung bình log đơn, số đơn, tổng chi và số khoản chi nhận kịp, tỷ lệ tin trễ cùng hai ước lượng rủi ro. Trong kịch bản chuẩn, regret V12 cao hơn MSE_INFO 0,0613 với khoảng 95% từ 0,0133 đến 0,1079. V12 đáp ứng ràng buộc từng cửa sổ, MSE_INFO trượt từ 1.274 đến 1.771 cửa sổ ở bốn mức nhiễu.
- **Chi phí bảo vệ.** STATIC và NO_TAIL đều có regret thấp hơn V12 trong kịch bản chuẩn. Tuy nhiên STATIC trượt 15 cửa sổ ở mức nặng và 19 khi có sốc. NO_TAIL trượt 29 cửa sổ ở mức nhẹ. Không loại các lần thiếu khỏi dữ liệu đánh giá.
- **Thay đổi phân phối.** Khi có sốc, ước lượng tỷ lệ hủy trung bình là 6,95% so với 5,67% thực hiện. Regret V12 thấp hơn MSE trên 15/20 chuỗi, khoảng 95% của chênh lệch từ −0,2206 đến −0,0418. [Nhật ký thông báo](results/test/messages.csv.gz) tách ước lượng trước quyết định và số liệu sau khi đóng ngày.

## Mô hình

Tại ngày t, bộ lọc dùng lịch sử đến t−1 cùng các thông báo đến đúng hạn. Đơn trễ được chuyển sang phần cần dự báo. V12 dùng tỷ lệ hủy và trung bình bình phương điều chỉnh chi trong 42 ngày trước. Khi tỷ lệ trễ hiện tại hoặc tỷ lệ hủy gần đây tăng mạnh, mô hình kết hợp 80% ước lượng 5 ngày và 20% ước lượng 42 ngày. V12 điều chỉnh cả kỳ vọng thực thu lẫn phương sai còn lại. Không cung cấp nhãn kịch bản hay lịch sốc cho mô hình.

Dùng giá trị tiếp diễn V9 và lớp dự phòng V11, thêm sàn khi đã thiếu trong 29 ngày gần nhất. Sàn chọn mức vốn nhỏ nhất có xác suất thiếu dự báo tối đa 0,00001, chịu trần 65 triệu đồng. Đây là ngưỡng theo mô hình. Mức 5% do người dùng đặt được đánh giá riêng bằng số ngày thiếu thực tế trong từng cửa sổ. [Quá trình lựa chọn](results/search.csv) thử 144 cấu hình trên 25 chuỗi phát triển và năm kịch bản. V12 dùng một trọng số 0,75 cho cả năm mức nhiễu.

## Tái lập và giới hạn

Từ thư mục gốc, cài [phụ thuộc](../requirements.txt) và dùng một thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v12/run.sh reruns/v12
```

Kiểm toán nhật ký rồi tạo lại dashboard bằng Python và NumPy.

```sh
python3 -m v12.audit v12/results/test
python3 -m v12.report v12/results/test
```

Lệnh `python3 -m v12.recheck v12/results/test` dùng môi trường dự án để sinh lại dòng tiền và đối chiếu 144.000 quyết định của sáu chính sách, không huấn luyện lại các đối chứng. [Manifest](results/test/standard/manifest.json) ghi seed, cấu hình, commit và SHA-256. Các khoảng 95% dùng 10.000 lần bootstrap theo cặp chuỗi, chưa hiệu chỉnh nhiều so sánh.

Đây là mô phỏng. Cùng bộ sinh và dạng nhiễu đã được dùng khi phát triển. Các cửa sổ chồng lấn và các kịch bản dùng chung chuỗi nền. Hủy đơn được mô hình hóa bằng đảo khoản thực thu lúc đóng ngày. Giả định cuối ngày quan sát đầy đủ cả sổ trước đảo và các điều chỉnh. V12 dùng mô hình gộp, MSE học riêng từng chuỗi. Thông tin đặt trước phải có dấu thời gian thực tế nếu triển khai. Chưa kiểm định lỗi tương quan theo nhà bán, trì hoãn kéo dài nhiều ngày, thiếu thanh khoản vượt trần hoặc dữ liệu ngân hàng thật. Kết quả không bảo đảm cho cửa sổ tương lai.
