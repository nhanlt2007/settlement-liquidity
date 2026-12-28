# Dữ liệu và nguồn phương pháp

## Hợp đồng đầu vào

Dùng cơ sở dữ liệu SQLite do người dùng kiểm soát, tạo đúng thứ tự cột trong schema.sql. Đầu vào được mở chỉ đọc. Mỗi ngày ISO YYYY-MM-DD phải liên tiếp, có bản ghi cash và ít nhất một giao dịch. Với mặc định cần ít nhất 460 ngày. Mỗi ledger.id phải có một nhãn truth. Các khóa tài liệu phải ổn định và không tái sử dụng giữa phiên bản. Câu phí chuẩn có dạng `M01 fee 125 bps`. Mức 125 bps tương ứng 1,25%. Nguồn cần chuẩn hóa trước bằng bộ chuyển đổi riêng nếu dùng PDF hoặc ảnh quét. Chỉ dùng bản sao đã loại bỏ dữ liệu định danh. Nhật ký xuất vẫn chứa mã giao dịch, mã điều khoản và chênh lệch, cần lưu trong phạm vi được phép.

```sh
PYTHON="$PWD/.venv/bin/python" sh launch.sh --db /duong/dan/da-an-danh.sqlite --out external-run
```

- ledger.paid là giá trị thanh toán của dòng đã quan sát khi chốt sổ. cash.inflow là tiền đã về thực tế. Không suy ra dòng tiền thực bằng cách loại bỏ khoản đang rà soát.
- truth.mismatch là nhãn sai lệch đã xác nhận độc lập. truth.invalid biểu thị thiếu nguồn, câu sai hoặc số không có căn cứ. Độ tin cậy thấp tự nó không phải nhãn sai. Cần đồng bộ quy ước dung sai khi so sánh với nhãn. Dữ liệu mô phỏng cố định nhãn theo dung sai gốc 1 đồng.
- Mỗi đặc trưng phải có trước quyết định, kể cả dòng tiền ngày vừa chốt. Nếu nguồn có bản ghi đến muộn, cần dựng ảnh chụp đúng thời điểm, lưu thời gian nhãn sẵn sàng và sửa lịch cập nhật trước khi chạy. Công cụ chưa tự khôi phục lịch sử sửa đổi hay kiểm chứng nguồn gốc của hợp đồng.
- B1, B2 và RAW vẫn kiểm tra đẳng thức theo mức phí ứng viên. Điểm cổng để dựng AURC là 2 lần chỉ báo bằng chứng lỗi cộng 1 trừ độ tin cậy, cộng min(20 × |chênh lệch| / doanh số, 1). Nhánh bỏ cổng chỉ dùng số hạng cuối. Chấm rủi ro trên mọi điểm đồng hạng cùng lúc. Quyết định vận hành dùng quy tắc ưu tiên ABSTAIN, REVIEW rồi AUTO.
- Phần tối ưu dùng nghiệm đỉnh chính xác trên lưới hữu hạn trong PyTorch. Không cần cvxpylayers hay PyEPO. Cách này chỉ áp dụng cho bài toán một quỹ với các mức vốn liệt kê được. Chưa có tối ưu liên kỳ hoặc cơ chế giao dịch tiền thật.

## Cơ sở phương pháp

Hàm mất mát dựa trên [Elmachtoub và Grigas](https://arxiv.org/abs/1710.08005). Bước cập nhật mức sai số tham khảo [Gibbs và Candès](https://arxiv.org/abs/2106.00170). Thuật toán dùng cửa sổ hữu hạn, chặn và đặt lại mức sai số mỗi kỳ. Mục tiêu 5% cần đánh giá thực nghiệm. Thư viện [EvidRoute](https://github.com/nhanlt2007/evidroute) kiểm tra trích dẫn và độ khớp. Quy tắc phí trong ledger.py là quy tắc mẫu tự xây dựng vì chưa có kho merchant-revenue-assurance-agent để đối chiếu.
