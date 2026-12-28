# V13 — Dự phòng với tối đa 12 đơn báo trước

**Trên 20 chuỗi mô phỏng mới, V13 giảm regret trung bình so với MSE gốc trong cả tám kịch bản. Tất cả 33.760 cửa sổ đều có tối đa một ngày thiếu vốn, tương đương 3,33%.** Ở kịch bản chuẩn, mức giảm là 4,66%. Ở mức nhiễu nặng, chênh lệch chỉ còn 0,90% và khoảng tin cậy chứa 0.

[Dashboard ngoại tuyến](results/test/comparison.html) · [Tổng hợp và khoảng 95%](results/test/overview.csv) · [So sánh 11 phương án](results/test/comparisons.csv) · [Thông báo thực nhận](results/test/information.csv) · [Cấu hình đã khóa](results/frozen.json)

## Kết quả trên cùng giới hạn thông tin

Khóa chính sách ở commit `f41cac7` trước khi kiểm định seed 131001–131020. Mỗi chuỗi gồm 720 ngày, chấm 240 ngày cuối. Trong mỗi kịch bản có 4.800 quyết định và 4.220 cửa sổ 30 ngày dịch từng ngày, bao gồm cả những cửa sổ đi qua ngày huấn luyện lại. Chuỗi thắng là chuỗi V13 có regret trung bình thấp hơn MSE. Cột thay đổi tính theo MSE của từng kịch bản.

| Kịch bản | MSE | V13 | Thay đổi | Chuỗi thắng | Ngày thiếu V13 | Cửa sổ lỗi V13 |
|---|---:|---:|---:|---:|---:|---:|
| [Đầy đủ](results/test/clean/summary.csv) | 1,3797 | 1,2400 | −10,13% | 19/20 | 40 | 0 |
| [Nhiễu nhẹ](results/test/mild/summary.csv) | 1,3380 | 1,2242 | −8,51% | 19/20 | 38 | 0 |
| [Chuẩn](results/test/standard/summary.csv) | 1,3070 | 1,2462 | −4,66% | 16/20 | 50 | 0 |
| [Nhiễu nặng](results/test/severe/summary.csv) | 1,1991 | 1,1883 | −0,90% | 11/20 | 54 | 0 |
| [Ba đợt sốc](results/test/shift/summary.csv) | 1,2570 | 1,2201 | −2,93% | 12/20 | 46 | 0 |
| [Hủy theo nhà bán](results/test/merchant/summary.csv) | 1,3308 | 1,3062 | −1,85% | 12/20 | 45 | 0 |
| [Mất tin](results/test/outage/summary.csv) | 1,3070 | 1,2603 | −3,58% | 12/20 | 51 | 0 |
| [Kết hợp](results/test/joint/summary.csv) | 1,3308 | 1,3163 | −1,09% | 12/20 | 44 | 0 |

Ở kịch bản chuẩn, V13 nhận trung bình 10,21/12 đơn và 2,55/3 khoản chi mỗi ngày. Regret V13 trừ MSE bằng −0,0609 với khoảng bootstrap 95% từ −0,0987 đến −0,0262. Khoảng 95% nằm hoàn toàn dưới 0 ở các kịch bản đầy đủ, nhẹ, chuẩn và mất tin. Với nhiễu nặng, ba đợt sốc, hủy theo nhà bán và kết hợp, khoảng này chứa 0. Mức giảm quan sát được ở bốn kịch bản sau cần kiểm định thêm.

## Kịch bản chuẩn

Giả định hủy 3%, độ lệch chuẩn thay đổi mỗi khoản chi 0,45 triệu đồng và trễ thông báo 15%. RMSE, vốn và chi phí tính bằng triệu đồng. Chi phí bằng vốn dự phòng cộng 12 lần phần thiếu. Regret chuẩn hóa lấy chi phí trừ chi phí tối ưu biết trước, chia cho giá trị lớn hơn giữa 1 và chi phí tối ưu.

| Phương án | Regret | RMSE | Vốn thực giữ | Chi phí | Cửa sổ lỗi |
|---|---:|---:|---:|---:|---:|
| MSE | 1,3070 | 6,578 | 31,155 | 32,363 | 1478 |
| V11 | 1,2430 | 5,083 | 32,521 | 32,905 | 26 |
| V12_K12 | 1,3050 | 5,047 | 33,079 | 33,255 | 0 |
| V13 | 1,2462 | 5,056 | 32,580 | 32,803 | 0 |
| LEAN | 1,2373 | 5,056 | 32,300 | 32,526 | 0 |
| SAFE | 1,2912 | 5,056 | 32,633 | 32,802 | 0 |
| ECON | 1,2172 | 5,056 | 32,290 | 32,541 | 0 |
| FULL | 1,2475 | 5,047 | 32,613 | 32,793 | 0 |
| NO_BUFFER | 1,2462 | 5,056 | 32,580 | 32,803 | 0 |
| MSE_INFO | 1,1764 | 6,103 | 30,670 | 31,849 | 1420 |
| POINT_ACI | 0,9757 | 5,056 | 28,623 | 29,620 | 1298 |

- **Regret và chi phí.** Phân vị 95% regret giảm từ 3,7525 của MSE xuống 3,4286. V13 có 50 ngày thiếu, MSE có 199. Chi phí bình quân V13 vẫn cao hơn khoảng 0,439 triệu đồng/ngày. Chuẩn hóa riêng từng ngày khiến thứ hạng regret có thể khác thứ hạng chi phí.
- **Đối chứng cùng thông tin.** MSE_INFO có regret 1,1764, thấp hơn V13, nhưng trượt 1.420 cửa sổ. MSE gốc trượt 1.478 cửa sổ. V12_K12 không trượt cửa sổ nào nhưng chỉ đạt đồng thời hai mục tiêu ở 4/8 kịch bản. V11 đạt 5/8.
- **Phương án tiết kiệm.** ECON đạt cả hai tiêu chí ở tám kịch bản và có regret thấp hơn V13 ở cả tám trên mẫu này. ECON dùng giá phạt thiếu lặp 350, bỏ khoản tăng dự phòng khi có dấu hiệu bất thường. Đây là đối chứng phụ đã khóa. Không chọn lại V13 theo kết quả kiểm định. NO_BUFFER có cùng regret với V13 ở mức chuẩn và thấp hơn ở kịch bản kết hợp, không phát sinh cửa sổ lỗi. Chưa thấy lợi ích của khoản tăng thêm này trên mẫu kiểm định.

## Mất thông báo và hủy theo nhóm

Mỗi chuỗi mất toàn bộ thông báo đơn và chi trong ba đợt dài 3, 5 và 7 ngày. Tổng cộng có 300 ngày mất tin trong từng kịch bản gián đoạn. Hủy theo nhà bán dùng một biến hủy chung trên mỗi nhà bán mỗi ngày. Trường hợp kết hợp áp dụng đồng thời hai cơ chế. Các mức nhiễu và thời điểm sốc được mô tả trong [giao thức](PROTOCOL.md).

[So sánh theo cặp trên cùng dòng tiền](results/test/outages.csv) cho thấy trong 300 ngày bị gián đoạn, mất tin làm regret V13 tăng từ 1,0230 lên 1,2649 và vốn giữ tăng 2,197 triệu đồng/ngày so với kịch bản chuẩn. Với hủy theo nhóm, regret trong những ngày này tăng từ 0,9967 lên 1,2051 và vốn giữ tăng 2,167 triệu đồng/ngày. Các ngày sau gián đoạn cũng có thể bị ảnh hưởng vì trạng thái bảo vệ kéo dài 29 ngày.

## Ranh giới thông tin

- **Trước ngày thanh toán** chỉ có 12 vị trí cố định đầu tiên trong 96 giao dịch, tối đa ba khoản chi, lịch tuần và lịch sử đến cuối ngày trước. Tin trễ bị che, không thay bằng đơn khác. Cả số tiền và tỷ lệ trễ của các vị trí 13 trở đi đều bị loại khỏi đầu vào. Kịch bản, seed và lịch mất tin không đi vào dự báo.
- **Sau khi đóng ngày** quan sát sổ trước đảo, tỷ lệ hủy của nhóm 32 vị trí có thể bị đảo và bình phương điều chỉnh chi. Vẫn mô phỏng hủy trên 32 vị trí để giữ dòng tiền giống V12 khi giảm số thông báo. Tỷ lệ hủy ngày hiện tại chỉ được dùng từ ngày sau.
- **Đối chứng.** MSE giữ thuật toán gốc, dữ liệu sổ và hiệu chuẩn ACI, huấn luyện lại trên dòng tiền tương ứng. MSE_INFO được cấp thêm thông tin từ 12 vị trí, các khoản chi thông báo đúng hạn và chỉ báo độ tin cậy. POINT_ACI dùng dự báo điểm V13 và cách hiệu chuẩn gốc. V11 và V12_K12 dùng quy tắc cũ trên cùng giới hạn 12 vị trí. Khác với báo cáo V12 trước đây, V12_K12 ở đây không có thống kê trễ của 20 vị trí ngoài giới hạn.

## Chính sách và cách chọn

V13 tách hai quyết định. Khi không thiếu vốn trong 29 ngày qua, mô hình lấy trung bình tham số dự báo có và không hiệu chỉnh hủy đơn, thay đổi chi. Chọn vốn cơ sở bằng cách tối thiểu hóa regret dự báo cộng chi phí bảo vệ tương lai có trọng số 1,25. Nếu đã thiếu vốn trong 29 ngày qua, dùng dự báo hiệu chỉnh đầy đủ và mức phạt 700 nhân xác suất thiếu. Dự phòng không thấp hơn mức cơ sở, bị giới hạn ở 65 triệu đồng. Mỗi lần thiếu khởi động lại 29 ngày bảo vệ.

Để phát hiện hủy theo nhóm, mô hình so sánh phương sai tỷ lệ hủy trong 120 ngày trước với phương sai kỳ vọng khi các đơn hủy độc lập. Khi đang bảo vệ, phần tăng theo chỉ báo này tối đa 3 triệu đồng và tăng thêm 1 triệu nếu mất toàn bộ tin báo trước. Việc mất tin không làm mất dữ liệu sổ cuối ngày.

Trên 25 chuỗi phát triển, [lưới đầu](results/search.csv) có 1.620 cấu hình và [lưới thứ hai](results/split.csv) có 3.840 cấu hình, có thể trùng nhau. Mỗi cấu hình dùng chung cho tám kịch bản. Áp dụng [giao thức chọn](PROTOCOL.md) trên lưới thứ hai và lưu [các phương án theo ngưỡng rủi ro](results/frontier.csv). Mức 0,008 là giới hạn của chỉ báo số lần thiếu lặp ước tính trên mỗi chuỗi khi phát triển. Tiêu chí đánh giá cuối cùng dùng số ngày thiếu thực tế trong từng cửa sổ.

LEAN và SAFE thay đổi giới hạn chọn chính sách. ECON ưu tiên chi phí và bỏ khoản tăng theo tình trạng. FULL áp dụng hiệu chỉnh đầy đủ ở cả hai pha. NO_BUFFER chỉ bỏ khoản tăng theo tình trạng của V13. Các kết quả này là đối chứng đã khóa trước kiểm định.

## Tái lập

Sau khi cài [phụ thuộc](../requirements.txt), chạy từ thư mục gốc với thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v13/run.sh reruns/v13
```

Để kiểm tra nhật ký, phân tích mất tin và tạo lại dashboard chỉ cần Python và NumPy.

```sh
python3 -m v13.audit v13/results/test
python3 -m v13.outages v13/results/test
python3 -m v13.report v13/results/test
```

Chạy `python3 -m v13.recheck v13/results/test` trong môi trường dự án để sinh lại tám chính sách dự phòng và đối chiếu từng ngày. Lệnh này không huấn luyện lại MSE. [Manifest](results/test/standard/manifest.json) ghi seed, commit và mã SHA-256. Xem thêm [nhật ký thông báo](results/test/messages.csv.gz), [từng cửa sổ chuẩn](results/test/standard/windows.csv), [chi phí từng ngày](results/test/standard/daily.csv.gz) và [chênh lệch theo cặp](results/test/standard/paired.csv).

## Giới hạn

Đây là mô phỏng với 20 chuỗi mới cùng bộ sinh. Các kịch bản dùng chung chuỗi nền, các cửa sổ chồng lấn. Khoảng 95% dùng 10.000 mẫu bootstrap theo cặp chuỗi với seed 131234, chưa hiệu chỉnh nhiều so sánh. Các cấu hình phát triển đã gặp cùng loại nhiễu. V13 kế thừa tham số gộp từ nhiều chuỗi, còn MSE học riêng từng chuỗi. Cơ chế hủy cùng nhà bán là giả định cực đoan trong một ngày. Mất tin là mất thông báo trước, không phải gián đoạn toàn bộ hệ thống quyết toán. Chưa có xác thực dấu thời gian trên giao dịch thật hoặc bằng chứng bảo đảm tỷ lệ cho cửa sổ tương lai.
