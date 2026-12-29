# Đối soát có bằng chứng và dự phòng thanh khoản

Hệ thống đối chiếu giao dịch với điều khoản phí, chuyển chứng từ thiếu hoặc đến trễ sang kiểm tra thủ công.<br>
V13 dùng tối đa **12 đơn báo trước** và 3 khoản chi để chọn mức dự phòng cho ngày kế tiếp.<br>
Trên 20 chuỗi mô phỏng, **33.760/33.760 cửa sổ** có dưới 5% ngày thiếu vốn. Ở kịch bản chuẩn, regret giảm **4,66%** so với MSE gốc.

[![Dashboard ngoại tuyến V13 ở mức nhiễu chuẩn. Cả 4.220 cửa sổ đạt ngưỡng, chi phí tăng 0,439 triệu đồng mỗi ngày.](assets/dashboard-v13.png)](v13/results/test/comparison.html)

[Tải dashboard V13 để mở ngoại tuyến](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/main/v13/results/test/comparison.html) · [Báo cáo V13](v13/README.md) · [V14 từ ECON](v14/README.md) · [V15 từ SAFE](v15/README.md) · [V16 và V16G](v16/README.md) · [V17](v17/README.md) · [V18](v18/README.md) · [V19](v19/README.md) · [V20 và V20G](v20/README.md)

> **V20 · Hai đợt mô phỏng, mỗi đợt 240 chuỗi mới.** V20 giảm regret lần lượt 1,33% và 1,98% so với MSE, chi phí tăng 0,88% và 0,41%. Đợt đầu có 2 cửa sổ lỗi ở kịch bản nhiễu nặng. Đợt hai, V20 và V20G đều qua 405.120 cửa sổ, đạt đồng thời ba mục tiêu ở 2/8 kịch bản. [Báo cáo V20](v20/README.md) · [Dashboard đợt 1](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v20/v20/results/test/comparison.html) · [Dashboard đợt 2](https://raw.githubusercontent.com/nhanlt2007/settlement-liquidity/study-v20/v20/results/confirm/comparison.html)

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
