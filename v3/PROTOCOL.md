# Kế hoạch đánh giá V3

Chỉ dùng dữ liệu mô phỏng, giữ nguyên bộ sinh, mục tiêu, tập thông tin cuối ngày, phiên bản V2 và các đối chứng tại c8330ab. Dùng 15 seed phát triển 41001–41005, 42001–42005 và 43001–43005. 10 seed đầu từng dùng ở V2 nên nay được coi là đã biết. Chỉ sử dụng các seed 44001–44010 cho xác nhận mới. Không bỏ seed, cửa sổ hay ngày nào. Chỉ kiểm định kịch bản chuẩn trong lần này.

Mỗi seed sinh 720 ngày, mỗi ngày có 96 giao dịch. Dùng 240 ngày cuối cho 8 kỳ kiểm định liên tiếp, cửa sổ hiệu chuẩn 120 ngày. Mỗi kỳ, mô hình phụ hồi quy riêng tiền chi và log tiền thu trên phần huấn luyện giống V2. Đầu vào gồm chu kỳ tuần và trung bình log giá trị giao dịch ở ba ngày trước. Dòng tiền quan sát của ngày dự báo không được đưa vào quyết định. Giả định độc lập phần dư chi và thu để ước lượng độ lệch chuẩn và độ lệch phân phối. Hiệu chỉnh phân vị theo độ lệch chỉ là xấp xỉ.

Kết hợp dự báo điểm V2 với dự báo phụ và dùng cơ chế đếm trượt của ROLL. Tại ngày t, chỉ tăng đệm khi đã có ít nhất một lần thiếu trong 29 ngày trước. Không đặt lại ở ranh giới kỳ. Đệm được tính lại theo độ bất định từng ngày. Dùng lưới 0–65 triệu đồng, làm tròn gần nhất với nửa bước làm tròn lên. Mức đệm là quy tắc quyết định thực nghiệm, không có bảo đảm độ phủ conformal. Mọi nhánh đều chấm cùng chi phí dự phòng cộng 12 lần thiếu hụt và cùng regret chuẩn hóa của V2.

## Chọn trước khi mở tập xác nhận

- **BLEND** là phương án chính. Tối thiểu hóa regret phát triển với điều kiện không có cửa sổ lỗi và hệ số bảo vệ trước hiệu chỉnh độ lệch luôn ít nhất 3,75. Đây là biên an toàn chọn theo thiết kế, không phải một định lý.
- **FRONTIER** tối thiểu hóa regret với điều kiện không có cửa sổ lỗi trên tập phát triển, bỏ điều kiện hệ số bảo vệ tối thiểu.
- **ECON** tối thiểu hóa regret tự do trong cùng lưới. Đây là đối chứng về đánh đổi.
- **MATCHED** thay đúng dự báo điểm V2 trong BLEND bằng MSE2. Giữ nguyên hệ số, dự báo mùa vụ và bộ đếm riêng. MSE_ROLL và MSE2_ROLL áp dụng bộ đệm ROLL gốc trực tiếp lên hai dự báo MSE.
- Lưu toàn bộ 1.925 cấu hình trong results/selection.csv. Khóa lựa chọn tại results/frozen.json. Mô hình phụ được ước lượng lại theo từng kỳ từ dữ liệu quá khứ. Không điều chỉnh các hệ số chính sách dựa trên kết quả xác nhận.

## Điều kiện thành công

Mục tiêu chính là regret trung bình của BLEND thấp hơn MSE gốc, đồng thời **tất cả** cửa sổ trượt 30 ngày có tỷ lệ thiếu vốn dưới 5%. Công bố riêng so sánh với MSE2, V2, ROLL và các đối chứng dùng chung cơ chế bảo vệ. Mỗi seed có 211 cửa sổ hoàn chỉnh, không ghép các seed với nhau. Hai lần thiếu trong 30 ngày đã là thất bại. Không dùng tỷ lệ trung bình để bù cho cửa sổ không đạt.

Báo cáo chênh lệch ghép cặp theo seed, khoảng bootstrap phân vị 95% lấy lại 10 chuỗi cùng cặp, 10.000 lần, seed 771. Khoảng này mô tả bất định giữa các chuỗi, không coi các cửa sổ chồng lấn là độc lập. Nếu mục tiêu không đạt, giữ nguyên và công bố kết quả.
