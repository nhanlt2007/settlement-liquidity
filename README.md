# Đối soát có bằng chứng và dự phòng thanh khoản

**[Nhánh lộ trình ba năm](roadmap/README.md)** · [Bản thảo](roadmap/year3_release/PAPER.md) · [Bảng và biểu đồ](roadmap/year3_release/TABLES.md) · [Demo ngoại tuyến](roadmap/year3_release/DEMO.md) · [Nghiệm thu](roadmap/year3_release/REPRODUCE.md)

V24 LEAN là mốc đối chứng cho chạy song song. Trên 400 chuỗi kiểm định chung có 0/675.200 cửa sổ vi phạm và chỉ 1/8 kịch bản đạt cả ba mục tiêu. Nhánh này bổ sung công cụ kiểm toán và thử nghiệm, giữ nguyên các nghiên cứu đã khóa.

## Kết luận nghiên cứu đã khóa

**Kết thúc dự án tại V25.** Hệ thống kiểm tra chứng từ và chọn dự phòng từ tối đa 12 đơn và 3 khoản chi báo trước.<br>
Trên 400 chuỗi mô phỏng mới, V25 đạt ngưỡng an toàn trong **675.200/675.200 cửa sổ**. So với MSE gốc, regret giảm 1,02% nhưng chi phí tăng 1,74%.<br>
Chỉ kịch bản sạch đạt cả ba mục tiêu. Chi phí ở nhiễu nặng tăng 3,18%, kích hoạt điều kiện dừng.

[**Báo cáo kết thúc V25**](v25/README.md) · [PDF 5 trang](v25/output/pdf/Bao-cao-V25.pdf) · [Dashboard ngoại tuyến](v25/results/test/comparison.html) · [Ablation](v25/results/test/ablation.csv) · [Biên Pareto](v25/results/test/pareto.csv)

## Đối chứng trên cùng 400 chuỗi mới

| Phương pháp | MAE | Regret | Δ regret | Δ chi phí | Chi phí/ngày | Cửa sổ vi phạm | Đạt cả ba |
|---|---:|---:|---:|---:|---:|---:|---:|
| MSE gốc | 5,288 | 1,2784 | 0,00% | 0,00% | 32,637 | 232.717 / 675.200 | 0/8 |
| V23 | 4,103 | 1,2635 | −1,16% | +1,72% | 33,198 | 0 / 675.200 | 1/8 |
| V24 LEAN | 4,103 | 1,2501 | −2,22% | +1,59% | 33,156 | 0 / 675.200 | 1/8 |
| **V25** | **4,103** | **1,2654** | **−1,02%** | **+1,74%** | **33,205** | **0 / 675.200** | **1/8** |

MAE và chi phí tính bằng triệu đồng. V24 LEAN có chi phí và regret thấp nhất trong nhóm không vi phạm cửa sổ. Giờ và trạng thái xác nhận là tín hiệu mô phỏng. Các kết quả chưa kiểm chứng trên dữ liệu vận hành.

![Regret và chi phí V25 theo kịch bản](v25/results/test/changes.svg)

Tái lập từ thư mục gốc với [môi trường dự án](requirements.txt) và thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v25/run.sh reruns/v25
```

## Mốc V24 trên 400 chuỗi cũ

[![Dashboard V24](assets/dashboard-v24.png)](v24/README.md)

[**Báo cáo V24**](v24/README.md) · [PDF 5 trang](v24/output/pdf/Bao-cao-V24.pdf) · [Dashboard ngoại tuyến](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v24/v24/results/test/comparison.html) · [Kết quả 11 phương pháp](v24/results/test/summary.csv)

### Kết quả kiểm định V24

| Chính sách | MAE | Chi phí/ngày | Δ regret | Δ chi phí | Cửa sổ lỗi | Đạt cả ba |
|---|---:|---:|---:|---:|---:|---:|
| MSE gốc | 5,299 | 32,486 | — | — | 230.980 | — |
| V22 | 4,116 | 32,896 | −1,45% | +1,26% | 0 | 2/8 |
| V23 | 4,117 | 33,027 | −1,31% | +1,66% | 0 | 1/8 |
| **V24** | **4,117** | **33,044** | **−1,07%** | **+1,72%** | **0** | **1/8** |
| LEAN | 4,117 | 32,995 | −2,22% | +1,57% | 0 | 2/8 |
| OPEN | 4,117 | 31,407 | −13,16% | −3,32% | 8.607 | 0/8 |

MAE và chi phí tính bằng triệu đồng. Δ so với MSE gốc trên cùng mẫu. Chỉ kịch bản sạch đạt đồng thời cả ba tiêu chí với V24. Mọi cửa sổ 30 ngày có tối đa một ngày thiếu vốn. Cả 121.804 ngày bảo vệ đều chọn mức vốn đã có trong 17 lựa chọn cũ của đối chứng LADDER.

![Regret và chi phí V24 theo kịch bản](v24/results/test/changes.svg)

Chạy từ thư mục gốc với [môi trường dự án](requirements.txt) và thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v24/run.sh reruns/v24
```

## Mốc V23 trên hai mẫu cũ

[**Báo cáo V23 và V23G**](v23/README.md) · [PDF 5 trang](v23/output/pdf/Bao-cao-V23.pdf) · [Dashboard đợt 1](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v23/v23/results/test/comparison.html) · [Dashboard đợt 2](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v23/v23/results/confirm/comparison.html)

| Mẫu | Chính sách | MAE | Chi phí/ngày | Δ regret | Δ chi phí | Cửa sổ lỗi | Đạt cả ba |
|---|---|---:|---:|---:|---:|---:|---:|
| 400 chuỗi | V23 | 4,113 | 33,171 | −1,01% | +1,46% | 54 / 675.200 | 2/8 |
| 200 chuỗi mới | V23 | 4,109 | 33,048 | −1,63% | +1,42% | 0 / 337.600 | 2/8 |
| Cùng 200 chuỗi | V23G | 4,109 | 33,104 | −0,91% | +1,59% | 0 / 337.600 | 2/8 |

MAE và chi phí tính bằng triệu đồng, Δ so với MSE gốc cùng mẫu. Đợt đầu có hai lần thiếu cách nhau 12 ngày trên cùng một chuỗi trong ba kịch bản. Đợt hai, cả V23 và V23G có tối đa 1/30 ngày thiếu (3,33%) ở từng cửa sổ. V23G tốn thêm khoảng 55.592 đồng/ngày so với V23.

![Regret và chi phí V23 trên 400 chuỗi](v23/results/test/changes.svg)

Chạy lại hai đợt từ thư mục gốc với [môi trường dự án](requirements.txt) và thư mục kết quả mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v23/run.sh reruns/v23
```

## Mốc V22 trên mẫu cũ

[**Báo cáo V22 và V22G**](v22/README.md) · [PDF 5 trang](v22/output/pdf/Bao-cao-V22.pdf) · [Dashboard đợt 1](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v22/v22/results/test/comparison.html) · [Dashboard đợt 2](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v22/v22/results/confirm/comparison.html)

| Đợt | Chính sách | MAE | Δ regret | Δ chi phí | Cửa sổ lỗi | Đạt cả ba |
|---|---|---:|---:|---:|---:|---:|
| 1 · 320 chuỗi | V22 | 4,100 | −1,23% | +1,15% | 5 / 540.160 | 1/8 |
| 2 · 320 chuỗi khác | V22 | 4,109 | −1,64% | +1,00% | 0 / 540.160 | 2/8 |
| 2 · cùng mẫu | V22G | 4,109 | −1,48% | +1,47% | 0 / 540.160 | 2/8 |

Các cột Δ so với MSE gốc trên cùng mẫu. Ở đợt 1, hai ngày thiếu vốn cách nhau 25 ngày khiến năm cửa sổ nhiễu nhẹ vượt ngưỡng. Ở đợt 2, V22 và V22G đều có tối đa 3,33% ngày thiếu vốn trong từng cửa sổ. Chỉ mẫu sạch và nhiễu nhẹ đạt đồng thời cả ba tiêu chí.

![Chi phí và regret của V22 so với MSE ở đợt đầu](v22/results/test/changes.svg)

Từ thư mục gốc, dùng [môi trường dự án](requirements.txt) và thư mục kết quả mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v22/run.sh reruns/v22
```

## Mốc V21 trên mẫu cũ

[**Báo cáo đồ án V21**](v21/README.md) · [Bản PDF](v21/output/pdf/Bao-cao-V21.pdf) · [Dashboard ngoại tuyến](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v21/v21/results/test/comparison.html) · [Công thức và chỉ số](v21/METRICS.md) · [Dữ liệu kiểm định](v21/results/test/summary.csv)

| Phương pháp | MAE | RMSE | Regret | Chi phí mỗi ngày | Cửa sổ lỗi |
|---|---:|---:|---:|---:|---:|
| MSE gốc | 5,291 | 6,621 | 1,284 | 32,606 | 169.100 |
| MSE_INFO | 5,174 | 6,587 | 1,191 | 32,254 | 174.297 |
| V20 | 4,096 | 5,155 | 1,262 | 32,846 | 30 |
| **V21** | **4,096** | **5,155** | **1,258** | **33,071** | **0** |

MAE, RMSE và chi phí tính bằng triệu đồng. Hai kịch bản **sạch và nhiễu nhẹ** đạt đủ ba mục tiêu trên mẫu kiểm định. Trong sáu kịch bản còn lại, chi phí vẫn cao hơn MSE. Mức thiếu cao nhất của V21 là 1/30 ngày (3,33%). Dữ liệu mô phỏng chưa đủ để kết luận về vận hành thực tế.

![Thay đổi regret và chi phí V21 so với MSE theo kịch bản](v21/results/test/changes.svg)

Để chạy lại với [môi trường dự án](requirements.txt), dùng thư mục đầu ra mới.

```sh
PYTHON="$PWD/.venv/bin/python" sh v21/run.sh reruns/v21
```

## Luồng xử lý

```text
TRƯỚC NGÀY THANH TOÁN
  Đơn báo trước (tối đa 12) + lịch chi (tối đa 3) ----+
  Tin đến trễ -> đánh dấu thiếu, không lấy đơn bù ----+--> Dự báo nhu cầu
  Lịch sử đã chốt và tỷ lệ hủy đã quan sát -----------+          |
                                                                 v
  Có ngày thiếu vốn trong 29 ngày qua? -----------------> Chọn mức dự phòng
       Không -> mức cơ sở     Có -> bật bảo vệ            0 đến 65 triệu đồng
                                                                 |
KHI CHỐT SỔ                                                      v
  Khoản chi đột xuất + hủy đơn + điều chỉnh ------> So với dòng tiền thực tế
  Sổ SQLite + điều khoản phí -> EvidRoute (Rust)        |        |
       Thiếu bằng chứng -> ABSTAIN / REVIEW             |        v
       Đủ bằng chứng ---> đối chiếu phí và số tiền      |   Chấm chi phí,
                                                        |   regret và thiếu vốn
  Ngày kế tiếp <--------- cập nhật lịch sử đã chốt <----+
```

Khoản chi thứ tư chỉ xuất hiện khi chốt sổ. Tin báo trước đến trễ làm giảm số đầu vào dự báo. Cờ `REVIEW` thuộc bước kiểm chứng chứng từ. Các giao dịch bị gắn cờ vẫn được tính vào dòng tiền thực tế khi chấm kết quả.

## Kết quả trọng tâm của V13

[Tải dashboard V13 để mở ngoại tuyến](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/main/v13/results/test/comparison.html) · [Báo cáo V13](v13/README.md) · [V14 từ ECON](v14/README.md) · [V15 từ SAFE](v15/README.md) · [V16 và V16G](v16/README.md) · [V17](v17/README.md) · [V18](v18/README.md) · [V19](v19/README.md) · [V20 và V20G](v20/README.md)

Mỗi ô ghi **kịch bản chuẩn** ở dòng đầu và **tổng hợp 8 kịch bản** ở dòng sau. Mỗi kịch bản có 4.800 ngày kiểm định. Chi phí tính bằng triệu đồng quy đổi mỗi ngày. Mức giảm regret và chênh lệch chi phí đều so với MSE gốc trên cùng dòng tiền.

| Phương pháp | Cửa sổ đạt chuẩn (<5% ngày thiếu) | Regret và mức giảm | Chi phí/ngày và chênh lệch |
|---|---:|---:|---:|
| MSE gốc | 2.742/4.220<br>22.062/33.760 | 1,3070 · mốc<br>1,3062 · mốc | 32,363 · mốc<br>32,541 · mốc |
| MSE_INFO | 2.800/4.220<br>21.954/33.760 | 1,1764 · giảm 9,99%<br>1,2076 · giảm 7,54% | 31,849 (−0,514)<br>32,286 (−0,256) |
| **V13 đề xuất** | **4.220/4.220**<br>**33.760/33.760** | **1,2462 · giảm 4,66%**<br>**1,2502 · giảm 4,29%** | 32,803 (+0,439)<br>33,056 (+0,514) |

**V13 là phương án duy nhất trong bảng đạt ngưỡng ở mọi cửa sổ.** MSE_INFO có regret và chi phí thấp nhất, nhưng vượt ngưỡng ở 1.420 cửa sổ chuẩn. V13 có 50 ngày thiếu vốn trên 4.800 ngày chuẩn, tối đa một ngày thiếu trong bất kỳ 30 ngày liên tiếp nào. Chi phí tăng khoảng 439.000 đồng/ngày so với MSE gốc.

Ở kịch bản chuẩn, V13 giảm regret trên 16/20 chuỗi. Khoảng bootstrap 95% của chênh lệch regret từ −0,0987 đến −0,0262. Trong 4/8 kịch bản, khoảng này chứa 0. Các cửa sổ chồng lấn và dùng chung chuỗi nền. [Kiểm định V14 trên 50 chuỗi mới](v14/README.md) ghi nhận 22 cửa sổ vượt ngưỡng khi chạy lại V13. Kết quả trên mẫu cũ không bảo đảm an toàn trên dữ liệu mới.

[Số liệu chuẩn](v13/results/test/standard/summary.csv) · [Từng cửa sổ](v13/results/test/standard/windows.csv) · [Tám kịch bản](v13/results/test/overview.csv) · [Giao thức kiểm định](v13/PROTOCOL.md)

## Hành trình từ V7 đến V13

| Phiên bản | Thay đổi chính | Bài học từ kiểm định |
|---|---|---|
| [V7](v7/README.md) | Quy hoạch động cho mức cơ sở và bảo vệ | Đạt mọi cửa sổ, regret cao hơn MSE 10,43%. |
| [V8](v8/README.md) | Dùng phân vị có điều kiện | Đợt bổ sung có 3 cửa sổ vượt ngưỡng. |
| [V9](v9/README.md) | Ước lượng giới hạn regret và rủi ro thiếu lần hai | Giảm dự phòng mạnh khiến số cửa sổ lỗi tăng. |
| [V10](v10/README.md) | Dự báo từ từng giao dịch đã chốt | Lịch sử chi tiết vẫn chưa đủ để vượt MSE. |
| [V11](v11/README.md) | Thêm 12 đơn đã chốt và 3 khoản chi biết trước | Đạt cả hai mục tiêu khi có thông tin sớm. |
| [V12](v12/README.md) | Mô phỏng hủy, sửa và trễ trên tối đa 32 đơn | Regret giảm 11,01–25,78% ở bốn kịch bản nhiễu. |
| [V13](v13/README.md) | Giới hạn 12 đơn, thử hủy theo nhóm và mất tin | Đạt mọi cửa sổ trên mẫu V13, chi phí chuẩn tăng 0,439 triệu/ngày. |

## Chạy lại V13

Từ thư mục gốc, dùng môi trường `.venv` đã cài [các phụ thuộc](requirements.txt) và chọn thư mục kết quả mới. Phiên bản đã kiểm thử dùng Python 3.13 trên macOS Apple silicon.

```sh
PYTHON="$PWD/.venv/bin/python" sh v13/run.sh reruns/v13
```

Lệnh tạo lại dữ liệu mô phỏng, so khớp cấu hình đã khóa, chạy kiểm định theo thời gian và xuất `reruns/v13/test/comparison.html`. Mở tệp bằng trình duyệt để tra từng cửa sổ, không cần máy chủ.

- **MSE gốc** học bằng sai số bình phương trên lịch sử. **MSE_INFO** nhận thêm cùng thông báo như V13.
- **Chi phí** bằng vốn dự phòng cộng 12 lần phần thiếu. **Regret** là phần chi phí vượt mức tối ưu nếu biết trước nhu cầu, chia cho giá trị lớn hơn giữa 1 và chi phí tối ưu.
- **Cửa sổ đạt chuẩn** có tối đa 1 ngày thiếu trong 30 ngày. Cửa sổ dịch từng ngày, kể cả qua ngày huấn luyện lại.
- **ABSTAIN / REVIEW** tạm dừng xử lý tự động để kiểm tra bằng chứng.

[Hướng dẫn dữ liệu](DATA.md) · [Lịch sử thí nghiệm và cách cài đặt](https://github.com/nhanlt2007/settlement-liquidity/blob/study-v13/README.md#chạy-lại) · [Giới hạn nghiên cứu](v13/README.md#giới-hạn)
