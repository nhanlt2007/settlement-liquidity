# V9 · Giới hạn regret và nguy cơ thiếu vốn lặp lại

**V9 đạt 4.220/4.220 cửa sổ dưới 5%, nhưng regret cao hơn MSE gốc 14,00%.** Trong 13 phương án, BALANCED có regret thấp nhất khi yêu cầu mọi cửa sổ đạt. EDGE và COST vượt MSE nhưng trượt lần lượt 225 và 4.154 cửa sổ. Chưa có phương án đạt đồng thời hai tiêu chí.

[Dashboard ngoại tuyến](results/test/comparison.html) · [Bảng kết quả](results/test/summary.csv) · [Giao thức trước kiểm định](PROTOCOL.md) · [98 cấu hình](results/frontier.csv) · [Cận theo mô hình](results/bounds.csv)

## Kiểm định trên 20 chuỗi mới

Đã [khóa các chính sách](https://github.com/nhanlt2007/settlement-liquidity/commit/6ae02cd475316154a20ee23a8d37e96374c7f892) trước khi sinh dữ liệu kiểm định. Mỗi phương án dùng cùng 4.800 ngày trên lịch thu gốc, seed 91001–91020. Mỗi chuỗi có 720 ngày mô phỏng, 96 giao dịch mỗi ngày. Kiểm định 240 ngày cuối, trượt một ngày mỗi lần, không ghép các chuỗi. Ngày thiếu vốn có nhu cầu lớn hơn mức thực giữ. Hai ngày thiếu trong cùng 30 ngày là 6,67%, vượt ngưỡng.

| Phương án | Thực giữ bình quân, triệu đồng | Regret | Ngày thiếu | Cửa sổ lỗi | Cao nhất |
|---|---:|---:|---:|---:|---:|
| MSE gốc | 30,62 | 1,3749 | 181 | 1.414 | 16,67% |
| V7 | 33,60 | 1,5280 | 56 | 0 | 3,33% |
| V8 | 33,80 | 1,5683 | 62 | 0 | 3,33% |
| **V9** | **34,02** | **1,5673** | **50** | **0** | **3,33%** |
| ALTERNATE | 34,04 | 1,5690 | 51 | 0 | 3,33% |
| CAUTIOUS | 34,30 | 1,5967 | 47 | 0 | 3,33% |
| BALANCED | 33,51 | 1,5198 | 64 | 0 | 3,33% |
| LEAN | 32,74 | 1,4551 | 76 | 40 | 6,67% |
| COMPROMISE | 32,63 | 1,4450 | 80 | 68 | 6,67% |
| EDGE | 31,56 | 1,3495 | 102 | 225 | 10,00% |
| COST | 24,82 | 1,0053 | 816 | 4.154 | 36,67% |
| BASE_DP | 33,63 | 1,5382 | 50 | 0 | 3,33% |
| GUARD_DP | 34,36 | 1,6112 | 62 | 0 | 3,33% |

- V9 có regret thấp hơn MSE trên 1/20 chuỗi. Chênh lệch bình quân V9 trừ MSE là +0,1925, khoảng bootstrap 95% [0,1460, 0,2389]. So với V8, chênh lệch là −0,0010 [−0,0355, 0,0272]. Chưa thấy lợi thế ổn định so với V8.
- BALANCED giảm vốn bình quân khoảng 0,52 triệu đồng/ngày so với V9. Regret vẫn cao hơn MSE 10,54%. Đây là kết quả phụ. Mô hình ước tính xác suất cả 20 chuỗi không lỗi của BALANCED chỉ khoảng 62,85%, so với 95,04% của V9. Cả hai đạt mọi cửa sổ trong đợt này.
- EDGE giảm regret 1,84% so với MSE. Có 17 lần thiếu lặp lại trên 12 chuỗi, dẫn tới 225 cửa sổ lỗi. Chỉ nhìn tỷ lệ thiếu toàn kỳ 2,13% sẽ bỏ sót các cụm lỗi.
- Cận hậu kiểm của V9 là 1,4180 khi giữ mức cơ sở từng ngày làm sàn, cho phép tăng vốn và biết trước toàn bộ nhu cầu. Cận này vẫn cao hơn MSE 1,3749 trên mẫu này. Chi tiết phương pháp nằm trong [V7](../v7/bounds.py).

[Từng chuỗi](results/test/by_seed.csv) · [Khoảng theo cặp](results/test/paired.csv) · [Từng cửa sổ](results/test/windows.csv) · [Từng lần thiếu](results/test/events.csv)

## Giới hạn với thông tin trước một ngày

Các giá trị sau áp dụng cho mô hình rời rạc 49 mức quy mô giao dịch, 30 trạng thái bảo vệ và 7 pha tuần. Chúng mô tả **regret kỳ vọng trong mô hình**. Regret thực đo trên 20 chuỗi có thể nằm ngoài các khoảng này. Số liệu không chứng minh mọi thuật toán đều bất khả thi trên dữ liệu thực.

Một chuỗi có cửa sổ lỗi khi và chỉ khi có ngày thiếu vốn trong 29 ngày sau lần thiếu trước. Để chọn chính sách chính, đặt mục tiêu thiết kế là xác suất 95% cả 20 chuỗi độc lập cùng đạt. Điều đó tương ứng xác suất mỗi chuỗi có ít nhất một cửa sổ lỗi tối đa 1 − 0,95^(1/20), tức khoảng 0,2561%. Điều kiện chấm thực tế vẫn là dưới 5% **trong từng cửa sổ**.

| Xác suất lỗi tối đa mỗi chuỗi | Xác suất mục tiêu cả 20 chuỗi đạt | Cận dưới regret | Cận trên regret |
|---|---:|---:|---:|
| 0,2561% | 95,00% | 1,5551 | 1,5560 |
| 1% | 81,79% | 1,5203 | 1,5244 |
| 2,5% | 60,27% | 1,4889 | 1,4989 |
| 5% | 35,85% | 1,4582 | 1,4738 |
| 10% | 12,16% | 1,4162 | 1,4448 |
| Không ràng buộc | 0% tối thiểu | 0,9887 | 0,9887 |

### Cách tính

V9 dùng phân phối dự báo từ V5 và quan hệ giữa biến động dòng tiền với quy mô ngày sau từ V7. Tại cuối mỗi ngày, chọn vốn nguyên q từ 0 đến 65 triệu đồng. Chi phí là q + 12 max(0, y−q). Regret ngày bằng phần chi phí vượt tối ưu nếu biết y, chia cho max(1, chi phí tối ưu). Số ngày bảo vệ còn lại giảm một khi đủ vốn và trở về 29 sau bất kỳ lần thiếu nào.

Gọi R là tổng regret 240 ngày, F là biến cố có ít nhất một cửa sổ lỗi. Với mỗi giá phạt λ không âm, giải J(λ) = min E[R + λ 1(F)] bằng quy hoạch động. Bất kỳ chính sách nào thỏa P(F) ≤ b đều có E[R]/240 ≥ (J(λ) − λ b)/240. Lấy giá trị lớn nhất qua các giá phạt đã thử cho cận dưới. Cận trên là kết quả tốt nhất trong các chính sách đã thử thỏa giới hạn xác suất theo mô hình. Khoảng giữa hai cận là khoảng tối ưu hóa, không phải khoảng tin cậy.

Trong bài toán tính cận, sau khi đã có cửa sổ lỗi, chính sách được phép tối thiểu hóa regret từng ngày vì F đã xảy ra. Trong toàn bộ đánh giá chính sách, hệ thống vẫn bảo vệ lại sau mỗi lần thiếu. V9 cũng giải phiên bản phạt mọi lần thiếu lặp lại. Sau 49 giá phạt cho mỗi mục tiêu, phương án chính được chọn trên 25 chuỗi phát triển là phạt mọi lần lặp lại với λ = 2.000. Hệ số phạt chỉ dùng để chọn vốn.

[Mã quy hoạch động](model.py) · [Chọn chính sách](select.py) · [Tham số đã khóa](results/frozen.json)

### Kiểm tra xác suất thiếu lặp lại

Dùng cùng mô hình V9 để ước tính xác suất nhu cầu vượt mức vốn của từng phương án ở những ngày đang bảo vệ. Với V9 có 1.202 ngày như vậy, tổng xác suất là 0,0514 và thực tế quan sát 0 lần lặp lại. Với EDGE, tổng là 16,18 và quan sát 17. Với MSE, tổng là 114,39 và quan sát 115. Tổng xác suất theo ngày đo số lần kỳ vọng trên các trạng thái đã gặp. Xác suất có ít nhất một lỗi trong cả chuỗi được tính riêng bằng truy hồi.

[Bảng Brier score](results/test/repeat_risk.csv) gồm cả dự báo hằng 0 để đối chiếu. V9 không có lần lặp lại trong mẫu, nên dự báo hằng 0 cũng có Brier score bằng 0. Chưa đủ dữ liệu để xác nhận hiệu chuẩn chính xác ở vùng rủi ro rất thấp.

### Độ nhạy và thông tin cần bổ sung

Với cùng mục tiêu 95% cho cả 20 chuỗi, cận dưới thay đổi từ 1,5766 ở 25 nút xuống 1,5510 ở 73 nút. Thay đổi giả định độ phân tán có ảnh hưởng lớn hơn. [Bảng độ nhạy](results/sensitivity.csv) dùng một tập con giá phạt nên các cận có thể lỏng hơn bảng chính.

Sau khi kiểm định, thử giảm đồng thời độ lệch chuẩn log khoản thu và độ lệch chuẩn khoản chi trong mô hình, giữ các thành phần khác cố định. Mốc MSE trên tập phát triển giữ nguyên ở 1,2860. Khi giảm 9%, cận dưới là 1,3050. Khi giảm 10%, một chính sách trong mô hình đạt 1,2803 với cùng mục tiêu an toàn. Đây là [thử nghiệm giả định](results/spread.csv). Không thay đổi nhãn kiểm định. Việc tự thu hẹp khoảng dự báo trên dữ liệu cũ không tạo ra thông tin mới. Mốc này cũng chưa tính khả năng MSE sẽ cải thiện nếu được cấp thêm thông tin.

## Tái lập và giới hạn

Từ thư mục gốc, sau khi cài [phụ thuộc](../requirements.txt), dùng một thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v9/run.sh reruns/v9
```

Để kiểm tra [nhật ký quyết định](results/test/daily.csv.gz) và dựng lại dashboard từ dữ liệu đã lưu, chỉ cần Python và NumPy.

```sh
python3 -m v9.audit v9/results/test
python3 -m v9.report v9/results/test
```

Mở comparison.html trong thư mục v9/results/test. [Manifest](results/test/manifest.json) ghi seed, commit, cấu hình và SHA-256. Mô hình dùng tích phân số và xấp xỉ chuyển trạng thái, giả định phụ thuộc Gaussian và trạng thái ban đầu dừng. Khi phát lại, sử dụng dự báo liên tục cho ngày hiện tại và nhu cầu thực từ bộ sinh. Khoảng 95% dùng 10.000 mẫu bootstrap theo cặp chuỗi, chưa hiệu chỉnh nhiều so sánh. Các cửa sổ chồng lấn. Chỉ có 20 chuỗi kiểm định cùng bộ sinh. V9 kế thừa mô hình học từ nhiều chuỗi, còn MSE học riêng từng chuỗi. Chưa kiểm định trên giao dịch thật hay cú sốc thanh toán. Kết quả không bảo đảm các cửa sổ tương lai sẽ đạt.
