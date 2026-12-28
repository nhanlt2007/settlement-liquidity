# V13 — Giao thức kiểm định với tối đa 12 đơn

## Thông tin được dùng

Tại ngày t, giới hạn ở 12 vị trí đầu trong 96 giao dịch, chưa trừ tin đến trễ. Không thay thế đơn trễ, không xếp theo giá trị. Mọi phương án nhận tin trước đều chỉ thấy giá trị gộp hoặc trạng thái thiếu của 12 vị trí đó. Giữ tối đa 3 thông báo chi như V12. Mô hình không nhận mã kịch bản, seed, thông báo của đơn thứ 13 trở đi, khoản chi còn lại, số liệu thực nhận, điều chỉnh hoặc hủy của ngày t.

Cuối mỗi ngày quan sát sổ giao dịch, tỷ lệ hủy của 32 vị trí có thể bị đảo và trung bình bình phương điều chỉnh chi. Giữ nguyên phạm vi đảo 32 đơn của V12 để không thay đổi dòng tiền khi giảm số thông báo. MSE gốc giữ mạng dự báo, đặc trưng sổ, huấn luyện mở rộng và hiệu chuẩn ACI của dự án. MSE_INFO nhận thêm tóm tắt từ cùng 12 vị trí, thông báo chi và chỉ báo độ tin cậy. Mỗi kịch bản dùng đúng một đường nhu cầu chung cho mọi phương án của cùng seed.

## Kịch bản

Giữ năm kịch bản V12. Tỷ lệ hủy tính cho từng đơn trong 32 vị trí, điều chỉnh chi là độ lệch chuẩn mỗi khoản, xác suất trễ áp dụng trên mỗi thông báo.

| Mã | Hủy | Điều chỉnh chi, triệu đồng | Trễ |
|---|---:|---:|---:|
| clean | 0% | 0 | 0% |
| mild | 1% | 0,20 | 5% |
| standard | 3% | 0,45 | 15% |
| severe | 8% | 0,90 | 30% |
| shift | 3% lên 12% | 0,45 lên 1,20 | 15% lên 45% |

Trong shift có ba đợt sốc 24 ngày bắt đầu từ chỉ số 500, 580 và 660 tính từ 0. Ba tình huống mới dựa trên standard.

- merchant dùng một biến hủy chung cho từng nhà bán mỗi ngày với xác suất 3%. Các đơn cùng nhà bán trong 32 vị trí bị đảo đồng thời.
- outage che toàn bộ 12 thông báo đơn và 3 thông báo chi trong 3, 5 và 7 ngày liên tiếp. Mỗi đợt bắt đầu ngẫu nhiên trong một khối 80 ngày kiểm định. Sổ cuối ngày vẫn có sẵn. Dòng tiền giống standard.
- joint kết hợp hủy theo nhà bán và ba đợt mất tin. Dòng tiền giống merchant.

## Chọn chính sách

Dùng 25 chuỗi phát triển V12 với giới hạn thông tin mới. Quét ban đầu 1.620 cấu hình dùng chung mức điều chỉnh cho hai pha. Quét tiếp 3.840 cấu hình cho phép tách mức điều chỉnh, thay đổi trọng số theo nhu cầu dự báo và bổ sung dự phòng khi có dấu hiệu hủy theo nhóm hoặc mất tin. Hai lưới có thể trùng nhau.

V13 chọn từ lưới thứ hai. Yêu cầu không có cửa sổ lỗi khi phát triển, điều chỉnh đầy đủ khi đang bảo vệ, áp dụng khoản tăng khi có dấu hiệu bất thường và tổng xác suất thiếu dự báo trong thời gian bảo vệ chia số chuỗi không quá 0,008 ở từng kịch bản. Tối thiểu hóa tỷ số regret so với MSE cao nhất cộng 0,5 lần tỷ số trung bình trên tám kịch bản. Đây là tiêu chí chọn trên tập phát triển. Chỉ báo xác suất không bảo đảm an toàn.

V13 dùng trọng số 1,25, độ dốc 0, hiệu chỉnh một nửa ở mức cơ sở, giá phạt 700 ở mức bảo vệ. LEAN và SAFE dùng giới hạn 0,012 và 0,003. ECON bỏ phần tăng theo tình trạng và dùng giới hạn 0,02. FULL điều chỉnh đầy đủ cả hai pha. NO_BUFFER giữ cấu hình V13 và bỏ phần tăng. V11 và V12_K12 giữ quy tắc cũ nhưng đều bị giới hạn ở 12 vị trí kể cả chỉ báo trễ. POINT_ACI dùng dự báo điểm V13 và hiệu chuẩn gốc.

## Kiểm định

Khóa trước khi chạy seed 131001–131020. Mỗi chuỗi có 720 ngày, chấm 240 ngày cuối. Mục tiêu chính là V13 so với MSE ở standard. Báo cáo riêng từng kịch bản. Chỉ kết luận đạt toàn bộ khi cả tám kịch bản đều có regret trung bình thấp hơn MSE tương ứng và mọi cửa sổ trượt 30 ngày có tối đa một ngày thiếu. Cửa sổ dịch từng ngày, không nối các chuỗi và không đặt lại khi huấn luyện lại.

Dự phòng nguyên từ 0 đến 65 triệu. Chi phí bằng dự phòng cộng 12 lần phần thiếu. Regret bằng chênh lệch với chi phí tối ưu biết trước chia cho giá trị lớn hơn giữa 1 và chi phí tối ưu. Khoảng 95% dùng 10.000 lần bootstrap theo cặp chuỗi, seed 131234. Không đổi chính sách chính theo kết quả kiểm định.
