# V14 · Chi phí dự phòng và nguy cơ thiếu vốn lần hai

**V14 đạt cả ba mục tiêu ở kịch bản chuẩn và mất tin, tương ứng 2/8 kịch bản.** Ở mức chuẩn, regret giảm 2,51%, chi phí giảm 0,217 triệu đồng/ngày và cả 10.550 cửa sổ có dưới 5% ngày thiếu vốn. Trên tám kịch bản, V14 còn 104 cửa sổ vượt ngưỡng. Không phương án nào trong bảy phương án đạt cả ba mục tiêu ở mọi kịch bản.

[Dashboard ngoại tuyến](results/test/comparison.html) · [Kết quả và khoảng 95%](results/test/overview.csv) · [Bảy phương án](results/test/comparisons.csv) · [Giao thức](PROTOCOL.md) · [Cấu hình khóa](results/frozen.json)

## Kiểm định trên 50 chuỗi mới

Mỗi chuỗi mô phỏng có 720 ngày và 96 giao dịch/ngày. Tổng cộng có 3.456.000 giao dịch nền. Tám kịch bản dùng lại cùng các chuỗi nền. Mỗi kịch bản chấm 240 ngày cuối của mỗi chuỗi, tương ứng 12.000 quyết định và 10.550 cửa sổ trượt 30 ngày trên mỗi phương án. Chỉ một ngày thiếu đã kích hoạt 29 ngày bảo vệ. Hai ngày thiếu trong cùng cửa sổ tương ứng 6,67%, vượt mức cho phép.

Chi phí tính bằng triệu đồng quy đổi mỗi ngày. Hai cột thay đổi lấy MSE gốc trên cùng kịch bản làm mốc. Mỗi liên kết ở cột đầu mở bảng kết quả đầy đủ.

| Kịch bản | Regret MSE → V14 | Thay đổi | Chi phí MSE → V14 | Chênh lệch | Cửa sổ lỗi V14 | Đạt cả ba |
|---|---:|---:|---:|---:|---:|:---:|
| [Đầy đủ](results/test/clean/summary.csv) | 1,3334 → 1,2500 | −6,25% | 31,682 → 30,976 | −0,706 | 35 | Không |
| [Nhiễu nhẹ](results/test/mild/summary.csv) | 1,3112 → 1,2425 | −5,24% | 31,924 → 31,365 | −0,558 | 32 | Không |
| [Chuẩn](results/test/standard/summary.csv) | 1,2593 → 1,2277 | −2,51% | 32,399 → 32,181 | −0,217 | 0 | **Có** |
| [Nhiễu nặng](results/test/severe/summary.csv) | 1,1595 → 1,1761 | +1,43% | 33,786 → 33,949 | +0,163 | 0 | Không |
| [Ba đợt sốc](results/test/shift/summary.csv) | 1,2085 → 1,2357 | +2,25% | 33,185 → 33,535 | +0,350 | 19 | Không |
| [Hủy theo nhà bán](results/test/merchant/summary.csv) | 1,2850 → 1,2717 | −1,03% | 32,652 → 32,608 | −0,044 | 18 | Không |
| [Mất tin](results/test/outage/summary.csv) | 1,2593 → 1,2397 | −1,56% | 32,399 → 32,234 | −0,164 | 0 | **Có** |
| [Kết hợp](results/test/joint/summary.csv) | 1,2850 → 1,2853 | +0,03% | 32,652 → 32,690 | +0,038 | 0 | Không |

Ở mức chuẩn, V14 có regret thấp hơn MSE trên 33/50 chuỗi và chi phí thấp hơn trên 29/50 chuỗi. [Khoảng bootstrap 95% theo cặp](results/test/standard/paired.csv) của chênh lệch regret từ −0,0535 đến −0,0089. Khoảng của chênh lệch chi phí từ −0,511 đến +0,077 triệu đồng/ngày, nên mức tiết kiệm trên mẫu vẫn chưa chắc chắn. MSE gốc thiếu vốn trên 4,17% số ngày nhưng có 3.774 cửa sổ vượt ngưỡng. V14 có 118 ngày thiếu, mỗi cửa sổ tối đa một ngày.

## Điều gì thay đổi so với ECON?

Trên 25 chuỗi phát triển, nhóm thử nghiệm gồm 5.040 cấu hình dùng giá phạt và 3.136 cấu hình dùng ngưỡng xác suất. Giữ giới hạn 12 đơn và 3 khoản chi báo trước. V14 ước lượng chi phí giữ vốn và phạt thiếu trên lưới 0–65 triệu, cộng giá trị tiếp diễn từ quy hoạch động. Sau lần thiếu, mức bảo vệ dựa trên ngưỡng xác suất thiếu dự báo 0,0002. [Commit ace953a](https://github.com/nhanlt2007/settlement-liquidity/commit/ace953a19c30a67214174001df8919a3898e7171) khóa cấu hình trước khi chấm V14 trên seed 141001–141050. Dữ liệu và hai mốc MSE được tạo song song với giai đoạn phát triển, không dùng để chọn cấu hình.

Ở mức chuẩn, dự phòng cơ sở giảm từ 31,020 xuống 30,652 triệu, phần tăng do bảo vệ tăng từ 1,120 lên 1,356 triệu/ngày. Tổng chi phí thấp hơn ECON 0,144 triệu/ngày, nhưng regret tăng 0,0594. Nguyên nhân chính là các ngày nhu cầu thấp. Khi nhu cầu không quá 5 triệu, phần đóng góp vào regret bình quân tăng từ 0,4731 lên 0,5363 vì chi phí được chia cho mức tối ưu nhỏ.

## Khi ưu tiên mọi cửa sổ

[Tổng hợp tám kịch bản với trọng số bằng nhau](results/test/pooled.csv) cho thấy V14 giảm regret 1,71% và chi phí 0,44% so với MSE. Bảy lần thiếu lặp lại trong thời gian bảo vệ tạo ra **104 cửa sổ lỗi** do các cửa sổ chồng lấn. Ví dụ ở [kịch bản đầy đủ](results/test/clean/events.csv), chuỗi 141021 thiếu ngày 17/07/2025 và ngày 22/07/2025. Lần sau nhu cầu là 40,017387 triệu trong khi dự phòng là 40 triệu. Mọi khoản thiếu đều được tính dù nhỏ.

**SAFE** là biến thể duy nhất đạt 84.400/84.400 cửa sổ, cao nhất 3,33%. So với MSE, regret bình quân giảm 0,99%, chi phí bình quân tăng 0,048 triệu đồng/ngày. SAFE đạt cả ba mục tiêu ở bốn kịch bản gồm đầy đủ, nhiễu nhẹ, chuẩn và mất tin. SAFE là đối chứng đã khóa trước, V14 vẫn là phương án chính. Khi kiểm định lại trên cùng mẫu lớn, V13 có 22 cửa sổ lỗi và ECON có 113.

## Tái lập và giới hạn

Từ thư mục gốc với môi trường trong [hướng dẫn](../README.md), dùng một thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v14/run.sh reruns/v14
```

Để chỉ kiểm tra số liệu đã lưu, chạy các mô-đun sau từ thư mục gốc.

```sh
python3 -m v14.audit v14/results/test
python3 -m v14.aggregate v14/results/test
python3 -m v14.report v14/results/test
```

[Manifest](results/test/standard/manifest.json) · [Quyết định chuẩn từng ngày](results/test/standard/daily.csv.gz) · [Từng cửa sổ](results/test/standard/windows.csv) · [Thông tin sẵn có](results/test/information.csv)

Kiểm tra 672.000 quyết định và 590.800 cửa sổ của bảy phương án. Mô-đun `v14.recheck` sinh lại 480.000 quyết định của năm chính sách ngoài hai mốc MSE, kiểm tra thời gian bảo vệ bằng phép tích chập. MSE gốc được đối chiếu thêm với `policy.evaluate` trên 240 ngày của seed 141001 trong ba kịch bản chuẩn, hủy theo nhà bán và sốc.

Các khoảng 95% dùng 10.000 mẫu bootstrap theo chuỗi. Bảng tổng hợp giữ tám kịch bản của một seed cùng nhau khi lấy mẫu. Các so sánh chưa hiệu chỉnh đa kiểm định. Chi phí là hàm phạt giả định, không phải chi phí vốn quan sát tại ngân hàng. Mô hình dùng bộ lọc ước lượng từ nhiều chuỗi, MSE huấn luyện riêng từng chuỗi. Dữ liệu mới vẫn do cùng bộ sinh mô phỏng tạo ra. Ngưỡng xác suất ước lượng và kết quả trong mẫu không bảo đảm tỷ lệ thiếu vốn ở cửa sổ tương lai.
