# V15 · Dự phòng từ SAFE trên 100 chuỗi mới

**V15 đạt 168.800/168.800 cửa sổ dưới 5% ngày thiếu vốn.** Tỷ lệ cao nhất là 3,33%. So với MSE gốc, cả regret và chi phí bình quân cùng giảm ở **3/8 kịch bản** gồm đầy đủ, nhiễu nhẹ và chuẩn. Chưa phương án nào đạt cả ba tiêu chí ở đủ tám kịch bản.

[Tải dashboard ngoại tuyến](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/main/v15/results/test/comparison.html) · [Kết quả từng kịch bản](results/test/overview.csv) · [So sánh 8 phương án](results/test/comparisons.csv) · [Giao thức](PROTOCOL.md) · [Cấu hình khóa](results/frozen.json)

## Kết quả so với MSE gốc

Mỗi dòng gồm 24.000 ngày kiểm định. Chi phí tính bằng triệu đồng quy đổi mỗi ngày. Chênh lệch là V15 trừ MSE, tính trước khi làm tròn. Cột cuối yêu cầu cả hai chỉ số thấp hơn MSE và mọi cửa sổ có tối đa 1 ngày thiếu trên 30 ngày.

| Kịch bản | Regret MSE → V15 | Thay đổi | Chi phí MSE → V15 | Chênh lệch | Cửa sổ đạt | Đủ 3 tiêu chí |
|---|---:|---:|---:|---:|---:|:---:|
| [Đầy đủ](results/test/clean/summary.csv) | 1,3877 → 1,2757 | −8,07% | 31,560 → 30,883 | −0,677 | 21.100/21.100 | **Có** |
| [Nhiễu nhẹ](results/test/mild/summary.csv) | 1,3667 → 1,2774 | −6,53% | 31,795 → 31,287 | −0,508 | 21.100/21.100 | **Có** |
| [Chuẩn](results/test/standard/summary.csv) | 1,3241 → 1,2860 | −2,88% | 32,301 → 32,253 | −0,047 | 21.100/21.100 | **Có** |
| [Nhiễu nặng](results/test/severe/summary.csv) | 1,2430 → 1,2595 | +1,32% | 33,730 → 34,143 | +0,413 | 21.100/21.100 | Chưa |
| [Ba đợt sốc](results/test/shift/summary.csv) | 1,2895 → 1,2896 | +0,008% | 33,071 → 33,414 | +0,342 | 21.100/21.100 | Chưa |
| [Hủy theo nhà bán](results/test/merchant/summary.csv) | 1,3752 → 1,3587 | −1,20% | 32,598 → 32,697 | +0,099 | 21.100/21.100 | Chưa |
| [Mất tin](results/test/outage/summary.csv) | 1,3241 → 1,3004 | −1,79% | 32,301 → 32,397 | +0,097 | 21.100/21.100 | Chưa |
| [Kết hợp](results/test/joint/summary.csv) | 1,3752 → 1,3760 | +0,063% | 32,598 → 32,877 | +0,279 | 21.100/21.100 | Chưa |

Ở [kịch bản chuẩn](results/test/standard/paired.csv), V15 giảm regret trên 68/100 chuỗi và chi phí trên 56/100 chuỗi. Khoảng bootstrap 95% của chênh lệch regret từ −0,0596 đến −0,0160. Chênh lệch chi phí là −47.425 đồng/ngày, khoảng 95% từ −238.654 đến +146.309 đồng/ngày. Mức tiết kiệm chưa chắc chắn. V15 có 222 ngày thiếu vốn, không có lần nào lặp lại trong 29 ngày sau đó.

[Tổng hợp với trọng số bằng nhau](results/test/pooled.csv), regret giảm 2,45% từ 1,3357 xuống 1,3029. Chi phí từ 32,494194 xuống 32,493958 triệu đồng/ngày, chênh khoảng **−235 đồng/ngày**. Khoảng 95% của chênh lệch chi phí từ −155.286 đến +159.691 đồng/ngày. Hai phương án gần như ngang nhau về chi phí bình quân.

## V15 cải thiện gì so với SAFE?

V15 dùng lịch sử dài khi tín hiệu ổn định, cập nhật nhanh khi tỷ lệ trễ và mức điều chỉnh chi biến động cùng lúc. Mô hình tính thêm rủi ro các đơn cùng nhà bán bị hủy đồng thời. Mức dự phòng cơ sở tính đến số ngày còn có thể phát sinh chi phí bảo vệ trong kỳ kiểm định. V15 giữ ngưỡng xác suất dự báo 0,00008 của SAFE trong 29 ngày sau khi thiếu vốn. Ngưỡng này khác với tiêu chí dưới 5% ngày thiếu trên cửa sổ thực tế.

- Trên cùng 100 chuỗi, V15 giảm regret so với SAFE ở cả tám kịch bản. Chi phí thấp hơn SAFE ở nhiễu nhẹ và ba đợt sốc, cao hơn ở sáu kịch bản còn lại.
- SAFE có 4 cửa sổ lỗi, đều do [hai lần thiếu trên chuỗi 151063](results/test/shift/events.csv) vào 09/07 và 04/08/2025. Trong kịch bản sốc, V15 giảm chi phí 0,222 triệu đồng/ngày so với SAFE và đạt đủ cửa sổ. Khi so với MSE, chi phí vẫn cao hơn 0,342 triệu.
- TIGHT cũng đạt mọi cửa sổ nhưng chi phí bình quân cao hơn MSE 0,424 triệu/ngày. FLEX và EDGE giảm được cả hai chỉ số bình quân, song vượt ngưỡng lần lượt ở 4 và 91 cửa sổ. V14 có 15 cửa sổ lỗi. MSE gốc có 60.063 cửa sổ lỗi.

## Vì sao chi phí vẫn cao ở năm kịch bản?

[Phân rã chi phí](results/test/cost_drivers.csv) cho thấy dự phòng cơ sở V15 thấp hơn MSE ở cả tám kịch bản. Sau khi cộng phần bảo vệ, mức vốn thực giữ cao hơn MSE ở cả tám. Tiền phạt giảm đủ bù vốn tăng thêm ở ba kịch bản đầu.

Ở nhiễu nặng, mức cơ sở giảm 0,0675 triệu/ngày nhưng bảo vệ cộng thêm 1,6155 triệu. Vốn thực giữ tăng 1,548 triệu, trong khi tiền phạt chỉ giảm 1,135 triệu. Chênh lệch ròng là +0,413 triệu/ngày. Khi hủy theo nhà bán hoặc mất tin, regret vẫn giảm vì mỗi ngày được chuẩn hóa theo chi phí tối ưu riêng. Chi phí tuyệt đối tính trực tiếp bằng số vốn giữ cộng 12 lần phần thiếu.

Cột `break_even` cho biết hệ số phạt mà chi phí hai bên bằng nhau nếu giữ nguyên quyết định. Đây là phân tích độ nhạy sau kiểm định. Hệ số dùng để chấm luôn là 12. Không thể suy ra giới hạn tối ưu của mọi chính sách từ các cấu hình đã thử.

## Thiết kế và giới hạn

- Phát triển trên 75 chuỗi, gồm 25 chuỗi cũ và 50 chuỗi từng kiểm định V14. Trong 4.760 cấu hình, 3.024 cấu hình đạt mọi cửa sổ phát triển. Cấu hình tốt nhất theo số kịch bản đạt đủ ba tiêu chí đạt 6/8. Chính sách chính được chọn theo điểm và giới hạn rủi ro đã ghi trong [giao thức](PROTOCOL.md).
- Tạo dữ liệu và hai mốc MSE độc lập với khâu chọn cấu hình. [Khóa chính sách tại 08a1bdc](https://github.com/nhanlt2007/settlement-liquidity/commit/08a1bdce89a4d5b3014ba58e37dd6d6b2360c7cd) trước khi chấm V15. Seed mới 151001–151100, mỗi chuỗi có 720 ngày × 96 giao dịch, tổng cộng 6.912.000 giao dịch nền. Chấm 240 ngày cuối, giữ tối đa 12 đơn và 3 khoản chi báo trước. Không thay đơn đến trễ.
- Bốn chính sách V15, hai mốc MSE, SAFE và V14 dùng cùng dòng tiền trong mỗi cặp chuỗi và kịch bản. Kiểm tra 1.536.000 quyết định và 1.350.400 cửa sổ. Sinh lại độc lập 1.152.000 quyết định ngoài hai mốc MSE. Đối chiếu thêm MSE gốc với `policy.evaluate` ở ba kịch bản chuẩn, hủy theo nhà bán và sốc trên seed 151001.
- Bootstrap 10.000 lần theo cặp chuỗi, không hiệu chỉnh nhiều so sánh. Các cửa sổ chồng lấn và các kịch bản dùng chung chuỗi nền. Mô phỏng cùng bộ sinh, mốc kết thúc đã biết và chi phí giả định hạn chế khả năng suy rộng. Chưa có kiểm định trên sổ ngân hàng thật hoặc bảo đảm cho các cửa sổ tương lai.

## Chạy lại

Từ thư mục gốc với [môi trường dự án](../README.md), chọn thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v15/run.sh reruns/v15
```

Để kiểm toán nhật ký có sẵn và tạo lại dashboard mà không huấn luyện lại, chạy các lệnh sau từ thư mục gốc.

```sh
python3 -m v15.audit v15/results/test
python3 -m v15.aggregate v15/results/test
python3 -m v15.diagnose v15/results/test
python3 -m v15.report v15/results/test
```

[Manifest](results/test/standard/manifest.json) · [Nhật ký theo ngày](results/test/standard/daily.csv.gz) · [Cửa sổ chuẩn](results/test/standard/windows.csv) · [Thông tin nhận được](results/test/information.csv) · [Dashboard](results/test/comparison.html)
