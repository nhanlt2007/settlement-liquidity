# V17 · Kế hoạch kiểm định

**Mục tiêu chính** là một cấu hình duy nhất, không nhận tên kịch bản. Trong từng kịch bản, cả chi phí trung bình và regret trung bình phải thấp hơn MSE gốc trên cùng mẫu, đồng thời mọi cửa sổ 30 ngày phải có nhiều nhất một ngày thiếu vốn. Không thay đổi ngưỡng hay thay mô hình chính sau khi xem kết quả.

## Phát triển

- Dùng lại hai đợt V16 (161001–161120, 162001–162120) để hiệu chuẩn và chọn tham số. Mọi điểm số trên 240 chuỗi này đều là trong mẫu.
- Dùng dự báo V16, điều chỉnh đuôi theo tỉ số số lần thiếu quan sát được trên số dự kiến ở ba ngưỡng. Co về mức chung, gộp theo số ngày của từng nhóm. Phân nhóm ưu tiên mất tín hiệu, hủy theo cụm, chuyển trạng thái, nhiễu cao, thông thường.
- Chọn mức cơ sở theo hàm mục tiêu V15. Mỗi lần thiếu vốn bắt đầu lại 29 ngày bảo vệ với 87 đơn vị ngân sách. Mỗi ngày chọn chi 1–9 đơn vị, giữ ít nhất 1 cho mỗi ngày còn lại. Bảng Bellman xấp xỉ chi phí tương lai bằng phân bố giả định của độ dốc đuôi và phần làm tròn. Kiểm tra thêm giới hạn chi cuối kỳ và sàn dự phòng theo phân phối gốc. Ngân sách áp lên xác suất mô hình đã điều chỉnh, không bảo đảm tần suất thực tế. Ghi lại mọi lần chạm trần 65 mà vẫn vượt hạn mức.
- Bốn lưới gồm 3.168, 3.456, 4.320 và 4.608 cấu hình. Giữ cấu hình có hiệu chuẩn đầy đủ, không thiếu lặp và không vượt ngân sách trên tập phát triển. Ưu tiên số kịch bản đạt cả ba mục tiêu, sau đó tối thiểu hóa max(D) + 0,7 mean(D) + 0,3 mean(ΔC), với D = max(ΔC, 23 ΔR) và chênh lệch tính so với MSE. Hệ số 23 quy đổi thang đo để xếp hạng. Phá hòa bằng tổng rủi ro mô hình trung bình mỗi chuỗi ở kịch bản cao nhất.
- Đối chứng gồm MSE gốc, V16, V16G, STRICT (ngân sách ≤ 0,0006), RELAX (cho phép tối đa bốn lần thiếu lặp trên tập phát triển), ECON (chỉ tối ưu điểm kinh tế), RAW (bỏ hiệu chuẩn nhóm), NO_CAP (bỏ giới hạn cuối kỳ và sàn bổ sung). Không chọn lại theo kết quả kiểm định.

## Kiểm định độc lập

150 chuỗi mô phỏng mới 171001–171150. Tạo trước dữ liệu và dự báo đối chứng MSE. Khóa cấu hình trước khi chạy và chấm các chính sách trên mẫu này. Dùng tám kịch bản V13, tối đa 12 đơn và ba khoản chi báo trước. Mỗi chuỗi dài 720 ngày, chấm 240 ngày cuối. Trạng thái bảo vệ bắt đầu trống, liên tục qua các mốc tái huấn luyện. Cửa sổ trượt bước một ngày, không nối chuỗi, không bỏ ngày mất tín hiệu.

Đơn vị triệu đồng. Với q nguyên từ 0 đến 65 và nhu cầu y, C = q + 12 max(y − q, 0). O là chi phí nhỏ nhất nếu biết y trên cùng lưới. R = (C − O) / max(1, O). Thiếu vốn khi y > q. Báo cáo tỷ lệ thay đổi của các trung bình, khoảng percentile 95% của chênh lệch tuyệt đối bằng bootstrap ghép cặp theo chuỗi (10.000 lượt, seed 171234). Khi gộp, lấy trung bình tám kịch bản trong từng chuỗi trước khi lấy mẫu. Khoảng riêng lẻ chưa hiệu chỉnh đa so sánh. Kiểm tra an toàn bằng đếm trực tiếp từng cửa sổ.
