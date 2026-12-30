# Phụ bảng thực nghiệm

Đơn vị tiền là triệu đồng. Số thập phân dùng dấu chấm. Mỗi Δ lấy trung bình của phương pháp chia trung bình MSE cùng mẫu rồi trừ một.

## 1. Mốc khóa trên từng tập gốc

| Mốc | Mô hình | Seed | Δ regret | Δ chi phí | Cửa sổ lỗi | Cả ba |
| --- | --- | --- | --- | --- | --- | --- |
| study-v23 | V23 | 231001–231400 | -1.009% | +1.456% | 54/675200 | 2/8 |
| study-v24 | V24 | 241001–241400 | -1.066% | +1.718% | 0/675200 | 1/8 |
| study-v24 | LEAN | 241001–241400 | -2.222% | +1.566% | 0/675200 | 2/8 |
| study-v25 | V25 | 251001–251400 | -1.019% | +1.740% | 0/675200 | 1/8 |

Các tập gốc khác nhau. Không suy ra hiệu ứng của việc đổi thuật toán từ chênh lệch giữa các hàng khác mẫu.

## 2. Đối chứng trên cùng 400 chuỗi 251001–251400

![So sánh chi phí và regret](comparison.svg)

| Mô hình | Safety Pass | Δ regret | Δ chi phí | Regret | Chi/ngày | Cửa sổ lỗi | Tail | Cả ba | Pareto |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MSE | 0/8 | +0.000% | +0.000% | 1.2784 | 32.6372 | 232717/675200 | 34.466% | 0/8 | Có |
| V23 | 8/8 | -1.164% | +1.717% | 1.2635 | 33.1976 | 0/675200 | 0.000% | 1/8 | — |
| V24_LEAN | 8/8 | -2.217% | +1.590% | 1.2501 | 33.1561 | 0/675200 | 0.000% | 1/8 | Có |
| V25 | 8/8 | -1.019% | +1.740% | 1.2654 | 33.2052 | 0/675200 | 0.000% | 1/8 | — |
| Fixed35 | 0/8 | +40.433% | +8.738% | 1.7953 | 35.4891 | 90739/675200 | 13.439% | 0/8 | — |
| StaticVaR95 | 0/8 | +29.472% | +4.634% | 1.6552 | 34.1495 | 193440/675200 | 28.649% | 0/8 | — |

Fixed35 giữ 35 mỗi ngày. StaticVaR95 giữ 33, làm tròn lên phân vị 95% của nhu cầu gộp tám kịch bản study-v24. Biên trong bảng chỉ xét sáu phương pháp, giảm đồng thời regret, chi phí và tỷ lệ cửa sổ lỗi.

### Biên Pareto đã khóa trên 12 phương pháp của V25

| Mô hình | Regret | Chi/ngày | Tail | Lỗi |
| --- | --- | --- | --- | --- |
| MSE_INFO | 1.1887 | 32.3185 | 34.01674% | 229681 |
| V24_LEAN | 1.2501 | 33.1561 | 0.00000% | 0 |
| FLEX | 1.2597 | 33.0824 | 0.00281% | 19 |
| OPEN | 1.2272 | 32.6860 | 0.14129% | 954 |

MSE gốc rời biên khi thêm MSE_INFO. Trong bốn điểm trên biên đã khóa, chỉ V24_LEAN không vi phạm cửa sổ nào.

### Vì sao LEAN chỉ đạt 1/8

| Kịch bản | Δ regret | Δ chi phí | Lỗi | Cả ba |
| --- | --- | --- | --- | --- |
| clean | -8.354% | -0.588% | 0 | Có |
| mild | -6.632% | +0.040% | 0 | Không |
| standard | -3.112% | +1.218% | 0 | Không |
| severe | +2.756% | +2.974% | 0 | Không |
| shift | -0.265% | +2.225% | 0 | Không |
| merchant | -0.254% | +2.362% | 0 | Không |
| outage | -1.897% | +1.618% | 0 | Không |
| joint | +0.796% | +2.706% | 0 | Không |

## 3. Tắt từng tín hiệu V25

| Tín hiệu | Bật − tắt (đồng/ngày) | Cận dưới 95% | Cận trên 95% | Lỗi khi tắt |
| --- | --- | --- | --- | --- |
| reliability | -7849 | -17763 | 2375 | 0/675200 |
| order | -15306 | -25996 | -4134 | 0/675200 |
| outlay | -15583 | -26255 | -4483 | 0/675200 |

Chi phí nhiễu nặng +3.184%. Dừng ở 1/8.

## 4. Kiểm tra sức chịu đựng của LEAN trên tám chuỗi

![Tác động thay đổi điều kiện](stress.svg)

| Điều kiện | MAE | W1 | Brier | Ô trống | Chi/ngày | Regret | Lỗi | Tail | Tệ nhất |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gốc | 4.24701 | 1.54772 | 0.00669 | 0.24149 | 34.3098 | 1.0779 | 0/1688 | 0.00% | 3.33% |
| Đảo đợt sốc | 4.54547 | 1.54772 | 0.00921 | 0.24149 | 34.9063 | 1.1297 | 0/1688 | 0.00% | 3.33% |
| Trễ 60 phút | 4.61114 | 1.54772 | 0.00508 | 0.59625 | 36.4926 | 1.2776 | 0/1688 | 0.00% | 3.33% |
| Trôi chậm | 4.69875 | 3.17070 | 0.01641 | 0.24149 | 36.5926 | 0.8389 | 0/1688 | 0.00% | 3.33% |

## 5. Đối chứng cuốn chiếu cùng ngày và cùng hạn mức

| Điều kiện | Chính sách | Chi/ngày | Regret | Lỗi | Tail | Tệ nhất |
| --- | --- | --- | --- | --- | --- | --- |
| Gốc | V24_LEAN | 34.3098 | 1.0779 | 0/1688 | 0.00% | 3.33% |
| Gốc | VaR95 | 34.0619 | 1.2464 | 921/1688 | 54.56% | 26.67% |
| Gốc | CVaR95 | 35.0721 | 1.3729 | 467/1688 | 27.67% | 13.33% |
| Gốc | Rolling | 36.0184 | 1.4483 | 228/1688 | 13.51% | 13.33% |
| Gốc | Stochastic | 33.9834 | 1.1781 | 1191/1688 | 70.56% | 36.67% |
| Gốc | CalibratedPoint | 30.9340 | 0.7960 | 825/1688 | 48.87% | 16.67% |
| Đảo đợt sốc | V24_LEAN | 34.9063 | 1.1297 | 0/1688 | 0.00% | 3.33% |
| Đảo đợt sốc | VaR95 | 33.9095 | 1.2261 | 877/1688 | 51.95% | 30.00% |
| Đảo đợt sốc | CVaR95 | 34.9886 | 1.3563 | 456/1688 | 27.01% | 20.00% |
| Đảo đợt sốc | Rolling | 35.9271 | 1.4344 | 191/1688 | 11.32% | 13.33% |
| Đảo đợt sốc | Stochastic | 33.8788 | 1.1619 | 1136/1688 | 67.30% | 40.00% |
| Đảo đợt sốc | CalibratedPoint | 31.7326 | 0.8695 | 838/1688 | 49.64% | 23.33% |
| Trễ 60 phút | V24_LEAN | 36.4926 | 1.2776 | 0/1688 | 0.00% | 3.33% |
| Trễ 60 phút | VaR95 | 34.0619 | 1.2464 | 921/1688 | 54.56% | 26.67% |
| Trễ 60 phút | CVaR95 | 35.0721 | 1.3729 | 467/1688 | 27.67% | 13.33% |
| Trễ 60 phút | Rolling | 36.0184 | 1.4483 | 228/1688 | 13.51% | 13.33% |
| Trễ 60 phút | Stochastic | 33.9834 | 1.1781 | 1191/1688 | 70.56% | 36.67% |
| Trễ 60 phút | CalibratedPoint | 31.6625 | 0.8705 | 984/1688 | 58.29% | 23.33% |
| Trôi chậm | V24_LEAN | 36.5926 | 0.8389 | 0/1688 | 0.00% | 3.33% |
| Trôi chậm | VaR95 | 35.9151 | 0.8849 | 973/1688 | 57.64% | 26.67% |
| Trôi chậm | CVaR95 | 36.8078 | 0.9771 | 553/1688 | 32.76% | 16.67% |
| Trôi chậm | Rolling | 37.6640 | 1.0331 | 300/1688 | 17.77% | 13.33% |
| Trôi chậm | Stochastic | 36.1235 | 0.8465 | 1298/1688 | 76.90% | 40.00% |
| Trôi chậm | CalibratedPoint | 32.7793 | 0.5897 | 1013/1688 | 60.01% | 20.00% |

Tail là tỷ lệ cửa sổ lỗi. Tệ nhất là tỷ lệ thiếu cao nhất trong một cửa sổ. Mỗi điều kiện có 8 × 211 cửa sổ. Không cộng các điều kiện thành các mẫu độc lập.
