# V16 · Chi phí bảo vệ sau lần thiếu vốn

**V16 giảm phần vốn bảo vệ so với V15 ở cả tám kịch bản của đợt đầu.** So với MSE gốc, V16 đạt đủ ba mục tiêu ở 3/8 kịch bản. Còn 14 cửa sổ vượt ngưỡng. Đợt xác nhận độc lập cho thấy bản sửa V16G khắc phục lỗi khi hủy theo nhóm nhưng vẫn có 49 cửa sổ lỗi ở những kịch bản khác. Chưa có phương án đạt đủ yêu cầu trên cả tám kịch bản.

[Tải dashboard hai đợt](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/main/v16/results/test/comparison.html) · [Giao thức V16](PROTOCOL.md) · [Cấu hình khóa](results/frozen.json) · [Giao thức V16G](CONFIRM.md)

Mỗi đợt gồm 120 chuỗi mô phỏng mới, 8.294.400 giao dịch nền. Mỗi phương án được chấm trên 28.800 ngày và 25.320 cửa sổ trong từng kịch bản. Một cửa sổ đạt khi có tối đa 1 ngày thiếu vốn trong 30 ngày liên tiếp. Các cửa sổ dịch từng ngày. Chi phí bằng vốn dự phòng cộng 12 lần phần thiếu, tính bằng triệu đồng quy đổi. Regret chuẩn hóa phần chi phí vượt mức tối ưu nếu biết trước nhu cầu.

## Đợt 1 · V16 và chi phí của bảo vệ thích ứng

[Khóa V16](https://github.com/nhanlt2007/settlement-liquidity/commit/79b3c6e8bd210bc82f0f4885c07b313e3d0cd3c2) trước khi chấm seed 161001–161120. Mỗi dòng dùng cùng dòng tiền cho các phương án. Cột thay đổi so với MSE gốc dùng số liệu chưa làm tròn. Chi phí và chênh lệch tính bằng triệu đồng/ngày.

| Kịch bản | Regret MSE → V16 | Thay đổi | Chi phí MSE → V16 | Chênh lệch | Cửa sổ lỗi V16 | Đạt cả ba |
|---|---:|---:|---:|---:|---:|:---:|
| [Đầy đủ](results/test/clean/summary.csv) | 1,3350 → 1,2280 | −8,02% | 31,560 → 30,873 | −0,687 | 0 | **Có** |
| [Nhiễu nhẹ](results/test/mild/summary.csv) | 1,3060 → 1,2224 | −6,41% | 31,782 → 31,259 | −0,523 | 0 | **Có** |
| [Chuẩn](results/test/standard/summary.csv) | 1,2567 → 1,2216 | −2,79% | 32,313 → 32,161 | −0,152 | 0 | **Có** |
| [Nhiễu nặng](results/test/severe/summary.csv) | 1,1646 → 1,1806 | +1,37% | 33,693 → 33,947 | +0,255 | 0 | Chưa |
| [Ba đợt sốc](results/test/shift/summary.csv) | 1,2202 → 1,2119 | −0,67% | 33,110 → 33,196 | +0,086 | 0 | Chưa |
| [Hủy theo nhà bán](results/test/merchant/summary.csv) | 1,3055 → 1,2798 | −1,97% | 32,558 → 32,506 | −0,052 | 7 | Chưa |
| [Mất tin](results/test/outage/summary.csv) | 1,2567 → 1,2369 | −1,57% | 32,313 → 32,326 | +0,013 | 0 | Chưa |
| [Kết hợp](results/test/joint/summary.csv) | 1,3055 → 1,2964 | −0,69% | 32,558 → 32,686 | +0,128 | 7 | Chưa |

[Từng kịch bản và khoảng 95%](results/test/overview.csv) · [Chín phương án](results/test/comparisons.csv) · [Bình quân tám kịch bản](results/test/pooled.csv)

- V16 đạt 202.546/202.560 cửa sổ, cao nhất 6,67%. Regret thấp hơn MSE ở 7/8 kịch bản, chi phí thấp hơn ở 4/8. Bình quân, regret giảm 2,69% và chi phí giảm 116.456 đồng/ngày. Khoảng bootstrap 95% của chênh lệch chi phí từ −249.817 đến +16.193 đồng/ngày. Mức tiết kiệm vẫn chưa chắc chắn.
- Ở mức chuẩn, V16 đạt toàn bộ 25.320 cửa sổ. Regret giảm 2,79%, chi phí giảm 151.564 đồng/ngày. Regret thấp hơn MSE trên 78/120 chuỗi và chi phí thấp hơn trên 62/120 chuỗi. [Chênh lệch theo cặp](results/test/standard/paired.csv).
- V15, FLEX, CAUTIOUS và FLAT đều không có cửa sổ lỗi ở đợt đầu. FLEX của V15 đạt đủ tiêu chí ở 5/8 kịch bản, nhiều nhất trong chín phương án. Kết quả này không thay đổi phương án chính đã khóa.

### Phần vốn giữ thêm giảm bao nhiêu?

Trong 29 ngày sau lần thiếu, V16 điều chỉnh ngưỡng bảo vệ theo nhu cầu dự báo, biến động và số ngày còn lại. Ở mức chuẩn, phần vốn tăng thêm trên mỗi ngày đang được bảo vệ thay đổi như sau.

| Ngày sau lần thiếu | V15 | FLAT | V16 |
|---|---:|---:|---:|
| 1–10 | 6,208 | 5,979 | 5,930 |
| 11–20 | 6,332 | 6,092 | 6,068 |
| 21–29 | 6,345 | 6,129 | 6,194 |

Bảng tính bằng triệu đồng/ngày bảo vệ. Mỗi phương án có thể kích hoạt bảo vệ ở ngày khác nhau. [Chi tiết theo giai đoạn](results/test/guard_phases.csv).

Trên tất cả ngày kiểm định, kể cả ngày không bảo vệ, V16 giảm phần vốn bảo vệ bình quân 118.919 đồng/ngày và tổng chi phí 138.216 đồng/ngày so với V15. Trong kịch bản sốc, chi phí thấp hơn V15 302.810 đồng/ngày nhưng vẫn cao hơn MSE 85.720 đồng/ngày. Ở nhiễu nặng, phần vốn thực giữ cao hơn MSE 1,312 triệu/ngày, trong khi tiền phạt chỉ giảm 1,058 triệu/ngày. [Phân rã chi phí](results/test/cost_drivers.csv).

FLAT giữ dự báo và mức cơ sở V16, cố định ngưỡng bảo vệ. V16 giảm thêm 22.593 đồng/ngày so với FLAT nhưng có 14 cửa sổ lỗi. Do dự báo và mức cơ sở cũng thay đổi từ V15 lên V16, chỉ phép so sánh với FLAT cô lập tác động của ngưỡng thích ứng.

### Vì sao có 14 cửa sổ lỗi?

Ở [hủy theo nhà bán](results/test/merchant/events.csv) và [kết hợp](results/test/joint/events.csv), cùng chuỗi 161105 thiếu vốn ngày 01/05 và 07/05/2025. Lần thứ hai còn 24 ngày bảo vệ. Nhu cầu là 36,35933 triệu đồng. V16 giữ 36 triệu trong khi FLAT và V15 giữ 37 triệu. Mỗi kịch bản có 7 cửa sổ chứa cả hai ngày thiếu. Đây là cùng một cặp ngày trên hai kịch bản dùng chung dòng tiền.

## Đợt 2 · Kiểm định bản sửa V16G trên 120 chuỗi khác

Từ chẩn đoán đợt đầu, [V16G](https://github.com/nhanlt2007/settlement-liquidity/commit/e417ff88bc88d642862f818547d59431f5b80ee1) đặt thêm sàn dự phòng trong ngày bảo vệ khi chỉ số hủy theo nhóm từ lịch sử đạt 0,5. Mức sàn dùng ngưỡng dự báo 0,00008 của V15. Đợt này dùng seed 162001–162120. Các cột regret và chi phí so sánh V16G với MSE gốc của **đợt 2**.

| Kịch bản | Thay đổi regret V16G | Chênh lệch chi phí/ngày (triệu) | Cửa sổ lỗi V16 | Cửa sổ lỗi V16G |
|---|---:|---:|---:|---:|
| Đầy đủ | −7,72% | −0,756 | 26 | 26 |
| Nhiễu nhẹ | −5,99% | −0,534 | 3 | 3 |
| Chuẩn | −2,96% | −0,211 | 3 | 3 |
| Nhiễu nặng | +1,65% | +0,335 | 11 | 11 |
| Ba đợt sốc | −1,23% | +0,047 | 3 | 3 |
| Hủy theo nhà bán | −0,17% | +0,105 | 27 | 0 |
| Mất tin | −1,43% | −0,050 | 3 | 3 |
| Kết hợp | +1,18% | +0,242 | 27 | 0 |

**V16G giảm số cửa sổ lỗi từ 103 xuống 49** so với V16 trên cùng mẫu mới. Hai kịch bản hủy theo nhóm giảm từ 27 xuống 0 lỗi mỗi kịch bản. Sáu kịch bản còn lại đều có cửa sổ lỗi. Hai kịch bản đạt ngưỡng an toàn lại có chi phí cao hơn MSE. V16G đạt đủ ba tiêu chí ở 0/8 kịch bản. V15 cũng có 97 cửa sổ lỗi trên mẫu này.

So với MSE, V16G giảm regret bình quân 2,14% và giảm chi phí 102.775 đồng/ngày. Khoảng 95% của chênh lệch chi phí từ −243.489 đến +37.662 đồng/ngày. So với V16, V16G tăng chi phí 29.239 đồng/ngày để giảm số cửa sổ lỗi. Tỷ lệ thiếu cao nhất vẫn là 6,67%.

[Tổng hợp đợt 2](results/confirm/summary.csv) · [Khoảng 95%](results/confirm/paired.csv) · [Nhật ký từng ngày](results/confirm/daily.csv.gz) · [Số ngày thiếu trong từng cửa sổ](results/confirm/windows.csv.gz)

## Tái lập và giới hạn

Từ thư mục gốc với [môi trường dự án](../README.md), chọn thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v16/run.sh reruns/v16
```

Để kiểm tra lại số liệu đã công bố và tạo dashboard từ nhật ký hiện có, chạy từ thư mục gốc.

```sh
python3 -m v16.audit v16/results/test
python3 -m v16.aggregate v16/results/test
python3 -m v16.diagnose v16/results/test
python3 -m v16.audit_confirm v16/results/confirm
python3 -m v16.report v16/results/test
```

- Phát triển trên 175 chuỗi cũ. Trong 28.640 cấu hình, 7.820 cấu hình qua mọi cửa sổ phát triển. Tốt nhất theo số kịch bản đạt đủ ba tiêu chí là 6/8. Phương án chính được chọn theo điểm và giới hạn rủi ro trong giao thức.
- [Đợt 1](results/test/standard/manifest.json) kiểm tra 2.073.600 quyết định và 1.823.040 cửa sổ. Tạo lại 1.612.800 quyết định ngoài hai mốc MSE, đối chiếu đủ 30 mức của từng kế hoạch. Đối chiếu thêm MSE với hàm gốc trên 240 ngày của seed 161001 trong ba kịch bản chuẩn, hủy theo nhà bán và sốc.
- [Đợt 2](results/confirm/manifest.json) kiểm tra 921.600 quyết định và 810.240 cửa sổ. Sinh lại 691.200 kế hoạch ngoài mốc MSE. Nhật ký lưu mức cơ sở và ba mức bảo vệ. Trong tệp cửa sổ, mỗi cột từ `start_0` đến `start_210` là số ngày thiếu trong 30 ngày từ vị trí đó.
- Giới hạn tối đa 12 đơn và 3 khoản chi báo trước, giữ nguyên thông tin thiếu. Các chuỗi đều do cùng bộ sinh tạo ra. Bộ lọc dùng mức nhiễu danh định của mô phỏng và biết thời điểm kết thúc kỳ chấm. Chưa kiểm định bằng sổ giao dịch thật. Chi phí là hàm phạt mô phỏng, không phải khoản tiết kiệm ngân hàng đã thực hiện.
- Các cửa sổ chồng lấn, tám kịch bản dùng chung chuỗi nền trong từng đợt. Khoảng 95% dùng 10.000 lần bootstrap theo cặp chuỗi, chưa hiệu chỉnh nhiều so sánh. Không gộp hai đợt để chọn lại chính sách hay suy ra bảo đảm an toàn.
