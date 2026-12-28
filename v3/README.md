# V3 — Kết hợp dự báo V2 và kiểm soát rủi ro trượt

**BLEND giữ tỷ lệ thiếu vốn dưới 5% trong cả 2.110 cửa sổ trượt của 10 chuỗi mới. Regret của BLEND cao hơn MSE gốc 17,09%.** Không phương pháp nào trong lần kiểm định này vừa có regret thấp hơn MSE gốc vừa đạt mọi cửa sổ. Trong các phương pháp đạt mọi cửa sổ, BLEND có regret trung bình thấp nhất.

[Mở bảng so sánh ngoại tuyến sau khi tải dự án](results/test/comparison.html) · [Tổng hợp](results/test/summary.csv) · [Theo chuỗi](results/test/by_seed.csv) · [Theo cửa sổ](results/test/windows.csv) · [So sánh ghép cặp](results/test/paired.csv)

## Thiết kế kiểm định

Đây là dữ liệu mô phỏng mới bằng cùng bộ sinh như V2. Mỗi chuỗi dài 720 ngày, 96 giao dịch/ngày. Mỗi phương pháp được chấm trên 240 ngày cuối của từng chuỗi. 10 chuỗi dùng seed 44001–44010, khác toàn bộ 15 seed phát triển. Mốc lịch được lặp lại, dữ liệu được sinh độc lập. Không có bản ghi ngân hàng thật. Chỉ đánh giá kịch bản chuẩn.

Các cấu hình được chốt tại commit bd62223 trước lần chạy mới. [Giao thức](PROTOCOL.md) mô tả giả định, cách chấm và điều kiện thành công. Tập phát triển gồm [1.925 cấu hình](results/selection.csv), trong đó [ba phương án](results/frozen.json) được chọn trước. Không lấy trung bình giữa cửa sổ tốt và xấu để kết luận đạt. Mỗi chuỗi có 211 cửa sổ 30 ngày liên tiếp, dịch từng ngày. Chỉ cần hai ngày thiếu trong một cửa sổ là vi phạm mục tiêu.

| Phương pháp | Regret TB | Chi phí TB | Ngày thiếu / 2.400 | Cửa sổ lỗi / 2.110 | Tỷ lệ cao nhất |
|---|---:|---:|---:|---:|---:|
| MSE gốc | 1,1988 | 31,497 | 84 | 563 | 13,33% |
| MSE2 | 1,1507 | 30,964 | 80 | 489 | 10,00% |
| V2 | 1,1509 | 31,002 | 81 | 508 | 10,00% |
| ROLL cũ | 1,5290 | 35,443 | 47 | 11 | 6,67% |
| MSE_ROLL | 1,5977 | 36,410 | 45 | 0 | 3,33% |
| MSE2_ROLL | 1,5261 | 35,379 | 47 | 11 | 6,67% |
| MATCHED | 1,4175 | 33,400 | 22 | 0 | 3,33% |
| **BLEND** | **1,4037** | **33,307** | **22** | **0** | **3,33%** |
| FRONTIER | 1,3269 | 33,017 | 23 | 20 | 6,67% |
| ECON | 1,0690 | 30,351 | 117 | 976 | 13,33% |

### Đọc kết quả

- **So với ROLL cũ**, BLEND giảm regret 8,20%, giảm từ 47 xuống 22 ngày thiếu và loại bỏ cả 11 cửa sổ vượt mốc trong mẫu. Khoảng 95% cho chênh lệch regret là [−0,2010, −0,0519].
- **So với MSE gốc**, chênh lệch regret là +0,2049, khoảng 95% [+0,1567, +0,2506]. BLEND có regret cao hơn trên cả 10 chuỗi. [Phân rã theo trạng thái](results/test/impact.csv) ghi nhận 626 ngày đã có lần thiếu trong 29 ngày trước. Trong nhóm này BLEND giữ thêm trung bình 7,49 triệu đồng so với MSE. Nhóm đóng góp 0,1450 vào chênh lệch 0,2049, tương ứng 70,8%. Đây là phân rã mô tả, không phải ước lượng tác động nhân quả.
- **So sánh cùng thiết kế** dùng MATCHED. Thay dự báo điểm V2 bằng MSE2, giữ nguyên phần dự báo mùa vụ và bộ bảo vệ. BLEND có regret thấp hơn 0,97% và thắng trên 10/10 chuỗi. Khoảng 95% của chênh lệch là [−0,0245, −0,0073]. Cả hai đạt mọi cửa sổ. Hệ số được chọn cho BLEND nên phép thử này chỉ cô lập việc thay dự báo ở cấu hình đã chọn. MSE_ROLL và MSE2_ROLL ghép hai dự báo MSE với bộ bảo vệ V2 cũ.
- **Rủi ro khi chỉ hạ dự phòng** thể hiện ở ECON. Regret đạt 1,0690, tỷ lệ thiếu chung chỉ 4,875%, nhưng có 976 cửa sổ không đạt. FRONTIER đạt trên tập phát triển và trượt 20 cửa sổ mới trong chuỗi 44004. Các cửa sổ có thể trùng ngày.
- Khoảng bootstrap dùng 10.000 mẫu ghép cặp theo chuỗi, không dùng 2.110 cửa sổ làm các quan sát độc lập. Chỉ có 10 chuỗi và một bộ sinh nên kết quả chưa xác nhận an toàn cho dữ liệu thực, trễ quyết toán hoặc cú sốc vượt ngân sách.

## Cách quyết định

BLEND dùng 20% dự báo điểm V2 và 80% dự báo dòng tiền mùa vụ. Dự báo mùa vụ dùng thứ trong tuần và quy mô giao dịch của ba ngày đã chốt để ước lượng tiền chi trừ tiền thu. Mô hình tính lại độ bất định theo quy mô tiền vào. Hệ số đệm trước hiệu chỉnh là 2,20 khi chưa thiếu vốn trong 29 ngày gần nhất và 3,75 khi đã thiếu. Dùng bộ đếm liên tục qua ranh giới kỳ. Giữ nguyên ngân sách 65 triệu, bước 1 triệu, chi phí giữ vốn 1 và phạt thiếu 12.

Dự báo điểm V2 được tái sử dụng. Phần đệm mới thay cận cuối của V2 và dùng quy tắc theo dõi của ROLL. Đây là xấp xỉ thực nghiệm, không có bảo đảm độ phủ conformal. Không sử dụng nhãn của ngày đang dự báo để chọn dự phòng. Dữ liệu của từng dòng gồm ngày chốt, ngày kết thúc huấn luyện, dự báo, hai mức vốn, số lần thiếu đã biết, vốn được chọn và chi phí. Xem [nhật ký nén](results/test/daily.csv.gz) và [dấu vân tay mã nguồn](results/test/manifest.json).

## Tái lập

Chạy từ thư mục gốc dự án sau khi cài phụ thuộc theo README. Dùng đường dẫn đầu ra mới. Bộ kiểm tra đòi hỏi 22 kiểm thử thành công và đối chiếu tệp cấu hình đã khóa trước khi kiểm định.

```sh
export PYTHON="$PWD/.venv/bin/python"
sh v3/run.sh reruns/v3
```

Để kiểm tra riêng số liệu đã lưu, chỉ cần Python 3.10 trở lên và NumPy. Không bật tối ưu Python vì các kiểm tra dùng assert.

```sh
python3 -m v3.audit v3/results/test
python3 -m v3.dashboard v3/results/test
```

Bộ kiểm tra tính lại 24.000 quyết định, đối chiếu lựa chọn mức dự phòng của các chính sách mới, chi phí tối ưu trên 66 mức, trật tự thời gian, số lần thiếu trước mỗi quyết định và 21.100 cửa sổ. Số cửa sổ mỗi phương pháp vẫn là 2.110.
