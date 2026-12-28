# V4 — Giảm dự phòng sau lần thiếu vốn

**V4 giảm 28,85% phần vốn tăng thêm trong những ngày đang bảo vệ so với V3. V4 chưa đạt đồng thời hai tiêu chí.** Regret trung bình cao hơn MSE gốc 16,44% và có 22 cửa sổ trượt không đạt trong 6.330 cửa sổ của ba đợt thử. Nếu ngưỡng rủi ro là điều kiện bắt buộc trong thử nghiệm này, nên giữ V3 làm mốc đối chiếu. V3 vẫn có regret cao hơn MSE.

[Tải và mở dashboard ngoại tuyến](results/comparison.html) · [Bảng tổng hợp](results/overview.csv) · [Giao thức chính](PROTOCOL.md) · [Đợt bổ sung](SECOND.md) · [Kiểm tra an toàn](SAFETY.md)

## Đối chiếu trên cùng dữ liệu mô phỏng

Ba đợt dùng 30 chuỗi mới từ cùng bộ sinh. Mỗi chuỗi có 720 ngày, 96 giao dịch/ngày. Kiểm định 240 ngày cuối và dịch cửa sổ 30 ngày mỗi lần một ngày. Mỗi phương pháp giữ nguyên qua ba đợt có 7.200 quyết định, 6.330 cửa sổ. Bảng này mô tả tổng hợp, giữ riêng kết luận của từng đợt bên dưới. Không gộp các biến thể bổ sung chỉ có ở một hoặc hai đợt. Số ngày và mức chi phí trung bình tính trên toàn bộ ngày, kể cả ngày thiếu vốn.

| Phương pháp | Regret TB | Chi phí TB | Ngày thiếu | Cửa sổ đạt | Tỷ lệ thiếu cao nhất |
|---|---:|---:|---:|---:|---:|
| MSE gốc | 1,3792 | 31,679 | 293 | 4.197/6.330 | 13,33% |
| MSE2 | 1,3349 | 31,020 | 251 | 4.603/6.330 | 13,33% |
| V3 | 1,6637 | 33,972 | 86 | 6.330/6.330 | 3,33% |
| V4 | 1,6060 | 33,897 | 80 | 6.308/6.330 | 6,67% |
| DP | 1,5859 | 33,924 | 93 | 6.308/6.330 | 6,67% |
| MIN | 1,3695 | 32,052 | 186 | 5.763/6.330 | 10,00% |

**Chi phí giữ thêm vốn và chi phí toàn hệ thống khác nhau.** V4 tăng dự phòng trung bình 5,24 triệu đồng trong 2.179 ngày đang bảo vệ. V3 tăng 7,37 triệu đồng trong 2.373 ngày. Nếu chỉ tính khoản tăng thêm trên toàn bộ 7.200 ngày, mức bình quân giảm từ 2,428 xuống 1,586 triệu đồng/ngày. Khi tính cả mức cơ sở và phạt thiếu hụt, chi phí quy ước trung bình chỉ giảm 0,22%. Regret giảm 3,47% vì chỉ số này còn chia cho chi phí tối ưu của từng ngày.

Khi áp hai quy tắc lên đúng 2.373 ngày và trạng thái V3 đang bảo vệ, mức dự phòng trung bình của V4 là 38,25 triệu đồng, thấp hơn mức 39,50 triệu đồng của V3 khoảng 3,16%. Đây là phép đối chiếu trên cùng trạng thái. Kết quả kiểm định chính dùng bộ đếm trượt riêng của từng chính sách.

## Kết quả từng đợt

| Đợt và commit chốt | MSE gốc | V3 | V4 | Cửa sổ V4 lỗi | Regret V4 trừ V3 và khoảng 95% |
|---|---:|---:|---:|---:|---:|
| [1 · 46001–46010](results/test/summary.csv), c33d857 | 1,4620 | 1,7681 | 1,7142 | 0/2.110 | −0,0539 [−0,1271, +0,0210] |
| [2 · 47001–47010](results/second/summary.csv), 782bb3c | 1,2658 | 1,4985 | 1,4222 | 17/2.110 | −0,0763 [−0,1234, −0,0295] |
| [3 · 48001–48010](results/safety/summary.csv), 756c762 | 1,4098 | 1,7246 | 1,6816 | 5/2.110 | −0,0430 [−0,1063, +0,0242] |

1. **V4** dùng phân phối dự báo để so sánh chi phí chuẩn hóa kỳ vọng trên 66 mức vốn, cộng mức phạt xác suất thiếu. Dự báo trung tâm gồm 60% dự báo điểm V2 và 40% mô hình dòng tiền theo tuần. Hệ số phạt giảm theo năm nhóm ngày khi gần hết thời gian bảo vệ. Ở đợt 1, V4 giảm 3,05% regret so với V3, đạt mọi cửa sổ nhưng vẫn cao hơn MSE gốc 17,25%. Khoảng ghép cặp V4 trừ MSE từ +0,1802 đến +0,3235.
2. **CAP** hạ mức cơ sở, đặt giới hạn cho xác suất thiếu ước lượng khi bảo vệ. Regret ở đợt 2 là 1,3867, vẫn cao hơn MSE 9,55%. Cả V4 và CAP đều có 17 cửa sổ lỗi. Trên chuỗi 47002, các lần thiếu ngày 29/08 và 11/09/2025 cách nhau 13 ngày. Lần thứ hai V4 thiếu 47.380 đồng. Mọi cửa sổ chứa cả hai ngày đều bị tính lỗi. CAP_LOW đạt regret 1,2228 nhưng có 151 cửa sổ lỗi.
3. **V4_PLUS** giữ thêm 1 triệu đồng trong mỗi ngày bảo vệ, chỉ đánh giá trên đợt 3. Regret là 1,7104, cao hơn V4 1,71%, số cửa sổ lỗi vẫn là 5. Trên chuỗi 48009, nhu cầu ngày 11/07/2025 là 39.135.934 đồng, trong khi V4 giữ 37 triệu đồng. Nâng lên 38 triệu đồng vẫn thiếu. Các ngày nêu trên là ngày mô phỏng.

Có hai cặp thiếu vốn gần nhau trong 30 chuỗi đối với V4. Các cặp này tạo ra 22 cửa sổ lỗi. Đếm tất cả cửa sổ theo yêu cầu, nhưng không coi chúng là quan sát độc lập. Khoảng 95% lấy mẫu lại theo cặp trên 10 chuỗi mỗi đợt, 10.000 lượt. Các số liệu dùng chung bộ sinh và chỉ kiểm tra kịch bản chuẩn. Chưa xác nhận hiệu quả trên dữ liệu thật hoặc khi trễ quyết toán.

## Vì sao giảm đệm chưa đủ?

Gọi q₀ là mức cơ sở và C* là chi phí tốt nhất nếu biết trước nhu cầu. Với mọi mức vốn q ≥ q₀, chi phí ít nhất bằng max(q₀, C*). Cận dưới của regret là max(0, q₀ − C*) chia cho max(1, C*). Với các mức cơ sở V4 đã chọn, trung bình cận này là **1,4427**, cao hơn regret MSE **1,3792**. Vì vậy, chỉ thay phần đệm tăng thêm không thể thắng MSE trên các chuỗi này. Đây là kiểm tra hậu nghiệm dành cho mức cơ sở cụ thể, không chứng minh mọi chính sách đều bất khả thi.

Các lần thử hạ cơ sở là lý do có đợt 2 và đợt 3. MIN có regret tổng hợp 1,3695, thấp hơn MSE nhưng trượt 567 cửa sổ. Không ứng viên nào trong từng đợt đạt đồng thời hai tiêu chí. Mô hình không thay đổi số tiền phạt, không loại ngày nhu cầu bằng 0 và không cộng mức phạt xác suất nội bộ vào chi phí báo cáo. Mỗi lần thiếu đều đặt lại đồng hồ bảo vệ 29 ngày. Mức dự phòng chỉ dùng dữ liệu sẵn có trước ngày dự báo.

## Tái lập

Xem [cách cài môi trường](../README.md) ở gốc dự án. Chạy từ thư mục gốc, chọn một thư mục đầu ra mới. Đã kiểm tra trên macOS Apple silicon, Python 3.13.

```sh
export PYTHON="$PWD/.venv/bin/python"
sh v4/run.sh reruns/v4
```

Để kiểm tra riêng các số liệu đã đóng gói chỉ cần Python và NumPy. Không chạy Python với tùy chọn -O.

```sh
for stage in test second safety; do
  python3 -m v4.audit "v4/results/$stage"
done
python3 -m v4.aggregate v4/results
python3 -m v4.report v4/results
```

- [2.804 cấu hình đợt 1](results/search.csv) và [1.200 cấu hình đợt 2](results/rebalance.csv) chỉ dùng 25 chuỗi phát triển. Thành phần dự báo tiền vào và tiền ra dùng 360 ngày đầu của từng chuỗi phát triển. Các hệ số đã chốt nằm trong [frozen.json](results/frozen.json) và [caps.json](results/caps.json).
- Trong mỗi thư mục kết quả, manifest.json lưu seed, commit và SHA-256. daily.csv.gz lưu lựa chọn cơ sở q0 và các mức dự phòng q1–q5, vốn chọn, nhu cầu và chi phí từng ngày. by_seed.csv, paired.csv và windows.csv ghi nhận từng chuỗi, chênh lệch ghép cặp và từng cửa sổ. Mốc đối chứng MSE và V2 giữ nguyên mã gốc.
- Kiểm tra độc lập từ các lựa chọn đã ghi gồm thời điểm và bộ đếm, ngân sách, nghiệm tối ưu khi biết trước, regret, trạng thái và toàn bộ cửa sổ. Có 93.600 dòng quyết định và 82.290 dòng cửa sổ trên tất cả các phương pháp, không phải 93.600 ngày độc lập.
