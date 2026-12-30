# Năm 2 · Hợp đồng dữ liệu và đối chứng cuốn chiếu

[Schema thực thi](schema.py) nhận **một chuỗi tổng hợp duy nhất**. Mỗi hàng là ảnh chụp ngày kèm kết quả đã chốt. Đầu vào phải có 720 ngày liên tục, bắt đầu vào thứ Hai, cùng giờ quyết định UTC. Dữ liệu thiếu ngày, trùng ngày, còn chờ quyết toán, đóng quá muộn hay có cột ngoài danh sách đều bị loại cả chuỗi. Không tự nội suy.

## Từ điển trường

| Tên | Kiểu và ý nghĩa |
| --- | --- |
| `asof` | Giờ quyết định dạng `YYYY-MM-DDTHH:MM:SSZ`, gắn múi giờ UTC |
| `limit_at`, `limit_vnd` | Giờ biết hạn mức không sau asof và hạn mức nguyên VND không âm. Chặn tại 65 triệu, làm tròn xuống triệu |
| `bookings`, `outlays` | Mảng tối đa 12 đơn và 3 chi. Mỗi phần tử có đúng `vnd` nguyên dương, `confirmed_at` và `received_at` UTC. Giờ nhận không trước giờ xác nhận. Chỉ dùng tiền nếu giờ nhận cộng trễ không sau asof |
| `closed_at`, `payment_status` | Sổ đã chốt sau asof và trước asof kế tiếp. Trạng thái `settled` hoặc `reversed`. Số liệu cuối ngày đã bao gồm đảo giao dịch |
| `size` | Trung bình log tự nhiên của giá trị gộp từng giao dịch tính theo triệu đồng, trong [−20,20] |
| `cancel` | Tỷ lệ hủy trong nhóm đơn có thể bị đảo, trong [0,1] |
| `revision` | Trung bình bình phương điều chỉnh khoản chi, đơn vị triệu đồng bình phương, trong [0,10⁶] |
| `need_vnd` | Nhu cầu thực tại chốt sổ, phần dương của chi trừ thu ròng, nguyên VND. Chỉ dùng chấm điểm và cập nhật sau quyết định |

Định dạng JSONL mỗi dòng một đối tượng, CSV tiêu đề như bảng với hai cột mảng mã hóa JSON, hoặc Parquet có danh sách cấu trúc lồng nhau và thời gian dạng chuỗi. Các trường tiền nguyên tối đa 10¹² đồng. Thông báo chưa xác nhận phải bị loại ở nguồn. Khoản có giờ nhận sau chốt bị che, không thay bằng tiền cuối ngày. Mảng rỗng có nghĩa là không nhận tin ở benchmark. Cổng chứng từ riêng trong demo dừng nếu thiếu một nhóm bằng chứng.

## Tách nhận dạng trước ingest

1. Trong môi trường được phép, loại tên, tài khoản, email, số điện thoại, mã giao dịch, ghi chú và mọi trường tự do. Nếu cần nối bảng, dùng bảng ánh xạ mã thay thế riêng trong hệ thống nguồn. Loại mã sau khi tổng hợp một chuỗi.
2. Chỉ giữ các trường trong bảng. Giới hạn 12/3 bằng thứ tự đăng ký định trước, không xếp theo giá trị cuối ngày. Chuyển múi giờ tại nguồn, lưu riêng giờ xác nhận và giờ hệ thống nhận. Không suy ngược giờ nhận từ giờ thanh toán.
3. Đối soát độc lập với sổ, duyệt quyền, rủi ro tái nhận dạng từ chuỗi tiền và giờ, kỳ lưu trữ và quyền xóa. Schema chặn cột lạ, không tự ẩn danh hay chứng nhận dữ liệu an toàn. Dữ liệu thật và đã ẩn danh đều phải nằm ngoài Git. Không gửi chúng tới adapter.
4. Chỉ sau phê duyệt, chạy ở nơi lưu dữ liệu được bảo vệ. Dùng một tệp tổng hợp cho mỗi lần chạy. Giữ đầu ra riêng trước khi chạy chuỗi tiếp theo.

```sh
python -m roadmap.year2_real_data.benchmark --input "$INPUT_FILE"
```

Tệp cục bộ `reruns/local_benchmark/aggregate.json` chứa số đo gộp cho trễ 0 và +60 phút cùng chênh lệch ghép cặp. Dùng tệp riêng được duyệt ngoài kho, không ghi đường dẫn cá nhân vào script. Khi thất bại lệnh trả lỗi, không sử dụng lại đầu ra phiên trước.

## Thiết kế đánh giá

- Dùng 480 ngày đầu để khởi tạo lịch sử, sau đó dự báo và cập nhật lần lượt 240 ngày. Báo cáo bốn đoạn 60 ngày liên tiếp. Cửa sổ 30 ngày trượt một ngày chạy xuyên ranh giới đoạn nhưng không nối chuỗi. Dữ liệu trễ từ hôm trước phải chốt trước giờ quyết định kế tiếp.
- V24 LEAN dùng bộ lọc và giá quyết định khóa trên mô phỏng. Dự báo chỉ đọc `size`, `cancel`, `revision` đến hôm qua. Ngày thiếu làm mới thời gian bảo vệ 29 ngày. Chặn vốn theo hạn mức và ghi số lần cắt. Điểm tham chiếu biết trước vẫn dùng lưới 0–65 của nghiên cứu, nên regret có thể phản ánh cả hạn mức.
- Các đối chứng chỉ dùng 60 ngày trước. VaR95 lấy phân vị thực nghiệm kiểu nghịch đảo CDF, CVaR95 lấy trung bình ba nhu cầu lớn nhất, Rolling lấy trung bình cộng hai độ lệch chuẩn tổng thể. Stochastic tối thiểu hóa chi phí trung bình trên 60 kịch bản lịch sử và 66 mức vốn. CalibratedPoint cộng phân vị 95% sai số có dấu quá khứ vào dự báo điểm LEAN. Mọi quy tắc làm tròn lên trước khi chặn hạn mức.
- Đo khoảng cách Wasserstein bậc một giữa nhu cầu lịch sử và kiểm định, MAE dự báo điểm, Brier của xác suất thiếu tại mức LEAN đã cấp, tỷ lệ ô thông báo trống, độ nhạy trễ, chi phí, regret và tỷ lệ cửa sổ lỗi. Phần hiệu chuẩn là đối chứng độc lập, không huấn luyện lại LEAN. Bộ đối chứng MSE gốc được đọc ở bảng lịch sử, chưa có mạng MSE huấn luyện trên dữ liệu thật.
- [Kết quả minh họa](../year3_release/TABLES.md) dùng dữ liệu tổng hợp V13. Cần kiểm tra lại giả định 96 giao dịch/ngày, 32 vị trí có thể bị đảo, bốn khoản chi và chu kỳ tuần trước khi diễn giải ngoài bộ sinh.

## Hợp đồng remote

Chế độ mặc định không đọc tệp môi trường và không dùng mạng. Ở `--mode remote`, cấu hình `PREAUDIT_URL` và `PREAUDIT_TOKEN` bằng biến môi trường hoặc tệp `.env` cục bộ theo [mẫu](../../.env.example), một cặp KEY=VALUE mỗi dòng, không đặt dấu nháy. Biến môi trường ưu tiên. Chỉ chọn dịch vụ HTTPS được phê duyệt. POST JSON một trong hai mẫu công khai. Dịch vụ trả HTTP 200 với đúng đối tượng đã trích xuất, không thêm trường và không sửa nội dung. Không theo chuyển hướng. Giới hạn phản hồi 16 KiB. Timeout socket 3 giây, tối đa ba lần cho timeout, mất kết nối, phản hồi thiếu, 429 hoặc 500/502/503/504, chờ 50 rồi 100 ms. Đây chưa phải thời hạn toàn yêu cầu. Lỗi còn lại chuyển ABSTAIN.

```sh
python -m unittest -v roadmap.year2_real_data.test_remote
PREAUDIT_LIVE=1 python -m unittest -v roadmap.year2_real_data.live_contract
```

Dòng đầu tiêm lỗi vào transport ngoại tuyến. Dòng sau chỉ dành cho job CI thủ công có endpoint và bí mật riêng. Không đưa bí mật vào log, tham số dòng lệnh hoặc CI của pull request không tin cậy. Bộ chạy mặc định không gọi endpoint thật.
