# Phụ lục toán học và kiểm toán chỉ số V21

Ký hiệu $i$ là một ngày của một chuỗi trong một kịch bản. Mỗi kịch bản có $N=300\times240$ ngày. Gộp cả tám cho $N=576000$ quan sát có phụ thuộc. Tất cả phương pháp được chấm trên cùng $y_i$, kể cả khi một phần chứng từ cần kiểm tra. Đơn vị tiền là triệu đồng.

## 1. Dự báo điểm

Đặt $e_i=\hat y_i-y_i$. Sai số dùng dự báo nhu cầu trước khi chọn dự phòng. Trường `point` lưu $\hat y_i$, còn `reserve` lưu quyết định $q_i$.

$$
\mathrm{MAE}=\frac{1}{N}\sum_i|e_i|,\qquad
\mathrm{MSE}=\frac{1}{N}\sum_i e_i^2,\qquad
\mathrm{RMSE}=\sqrt{\mathrm{MSE}},\qquad
\mathrm{Bias}=\frac{1}{N}\sum_i e_i.
$$

MAE, RMSE và Bias tính bằng triệu đồng. MSE có đơn vị triệu đồng bình phương. Tên phương pháp MSE chỉ mạng được huấn luyện với mất mát bình phương. Bias dương nghĩa là dự báo cao hơn thực tế theo trung bình. Có thể có ngày nhu cầu bằng 0 nên không dùng MAPE.

Với MOMENT, $p_j$ là xác suất dự báo $P(Y>j)$ tại $j=0,\ldots,65$. Gán khối lượng $1-p_0$ cho 0, $p_j-p_{j+1}$ cho $j+0.5$ với $j<65$ và $p_{65}$ cho 66. Đây là phép xấp xỉ đuôi. Chỉ dùng khi tính kỳ vọng của mô hình. Dữ liệu thực hiện vẫn giữ nguyên giá trị liên tục.

$$
\hat y=\sum_{j=0}^{64}(j+0.5)(p_j-p_{j+1})+66p_{65}
=\frac{p_0+p_{65}}{2}+\sum_{j=1}^{64}p_j+p_{65}.
$$

HYBRID, V20, V20G và cả bốn biến thể Bellman dùng cùng phân phối. MAE giống nhau giữa bảy phương pháp này. Phần cải tiến của V21 nằm ở lựa chọn hành động.

## 2. Chi phí, regret và rủi ro

$$
C_i(q)=q+12\max(y_i-q,0),\quad O_i=\min_{q\in\{0,1,\ldots,65\}} C_i(q),\quad
R_i=\frac{C_i(q_i)-O_i}{\max(1,O_i)}.
$$

Báo cáo $\bar C$ và $\bar R$ bằng trung bình các giá trị ngày. $O_i$ duyệt đủ 66 lựa chọn, kể cả khi nhu cầu vượt 65. Vì cả vốn và phạt đều không âm, chi phí tuyệt đối ở đây là mức chi phí gốc, chưa chuẩn hóa. Tách $\bar C$ thành dự phòng cơ sở, phần bảo vệ bổ sung và phạt thiếu. Hệ số phạt nội bộ của Bellman không được cộng vào kết quả.

- `p95_regret` là phân vị 95% của $R_i$ với nội suy tuyến tính. `tail5_regret` là trung bình $\lceil0.05N\rceil$ giá trị lớn nhất, kể cả khi đồng hạng ở biên.
- Với một chỉ tiêu $X$, chênh lệch tuyệt đối là $\bar X_{V21}-\bar X_{MSE}$ và thay đổi tương đối bằng $100(\bar X_{V21}/\bar X_{MSE}-1)$ phần trăm. Giá trị âm biểu thị giảm. CSV lưu tỷ lệ dưới dạng số thập phân.
- Chỉ báo thiếu $I_i=\mathbf{1}\{y_i>q_i\}$. Tỷ lệ vi phạm ngày bằng $\sum I_i/N$, độ bao phủ dự phòng bằng một trừ tỷ lệ này. Bằng nhau về số tiền được tính là đủ vốn.

Với chuỗi $s$ và ngày bắt đầu $u=0,\ldots,210$ trong 240 ngày kiểm định, đặt

$$
D_{su}=\sum_{t=u}^{u+29}I_{st},\quad
W_{su}=D_{su}/30,\quad
\mathrm{CVR}_{30}=\frac{1}{300\times211}\sum_{s,u}\mathbf{1}\{D_{su}\ge2\}.
$$

Từng kịch bản đạt an toàn khi $\max W_{su}<0.05$, tương đương $\mathrm{CVR}_{30}=0$. Một cặp ngày thiếu cách nhau dưới 30 ngày có thể gây lỗi nhiều cửa sổ. Số lần thiếu lặp, số cửa sổ lỗi và số chuỗi có lỗi là ba đại lượng khác nhau. Không coi các cửa sổ chồng lấn là mẫu độc lập.

## 3. Mô hình quyết định

Sáu chế độ thông tin kết hợp bốn khoảng dự báo điểm, tạo 24 nhóm $g$. Ước lượng $T_{gh}$ bằng tần suất chuyển nhóm giữa hai ngày kế tiếp trong cùng chuỗi phát triển. Không nối hai chuỗi. Với ngưỡng $a$, hành động chọn $q=\min(65,\sum_{j=0}^{65}\mathbf{1}\{p_j>a\})$. Các xác suất đuôi giảm theo mức vốn. Nếu $p_{65}>a$ thì giữ 65 và vẫn ghi nhận thiếu thực tế.

Với mỗi cặp $(g,a)$, lấy trung bình kỳ vọng chi phí, kỳ vọng regret và xác suất thiếu ở mức vốn đã chọn trên các ngày thuộc nhóm. Gọi ba giá trị này là $c_{ga},r_{ga},p_{ga}$. Đặt $d=\max(n-1,0)$, với $n$ là số ngày bảo vệ còn lại. Kết thúc kỳ chấm, $V_{240}=0$. Tính lùi từ ngày 239 về 0.

$$
F_t(g,k)=\sum_h T_{gh}V_{t+1}(h,k),\qquad L_{ga}=(1-\beta)c_{ga}+23\beta r_{ga}.
$$

$$
V_t(g,n)=\min_{a\in A(g,n)}\left[L_{ga}+(1-p_{ga})F_t(g,d)+p_{ga}\left(F_t(g,29)+\lambda\mathbf{1}\{n>0\}\right)\right].
$$

Khi $n=0$ dùng 16 ngưỡng cơ sở. Khi $n>0$ chọn trong 17 ngưỡng bảo vệ, có lọc theo trần đã khóa. Một lần thiếu ở bất kỳ trạng thái nào cũng đưa về 29 vào ngày kế tiếp. Mô hình gộp xấp xỉ phân phối tương lai bằng ma trận chuyển nhóm, độc lập với việc thiếu hôm nay khi đã biết nhóm. Nghiệm tối ưu chỉ áp dụng cho bài toán rời rạc xấp xỉ với tập hành động và điều kiện đã nêu.

## 4. Hiệu chuẩn và độ bao phủ

Hai mạng MSE và MSE_INFO được huấn luyện lại mỗi 30 ngày với lịch sử mở rộng. Giữ 120 ngày ngay trước mỗi đợt cho hiệu chuẩn. Khởi tạo $\alpha=0.05$ mỗi đợt. Với điểm dư $s_i=\max(0,y_i-\hat y_i)$, lấy phần tử thứ $\lceil121(1-\alpha)\rceil$ theo thứ tự tăng dần, đánh số từ 1. Cận trên $U_i$ bằng dự báo cộng điểm dư phân vị. Sau khi thấy kết quả, cập nhật 120 điểm dư gần nhất và

$$
\alpha_{i+1}=\mathrm{clip}\left(\alpha_i+0.01(0.05-\mathbf{1}\{y_i>U_i\}),0.01,0.5\right).
$$

Độ bao phủ conformal thực nghiệm bằng $N^{-1}\sum_i\mathbf{1}\{y_i\le U_i\}$. Cột `aci_min_window` lấy mức thấp nhất trên mọi cửa sổ 30 ngày. `infeasible_bounds` đếm cận vượt 65. Cận có thể là số lẻ và khác mức vốn cuối cùng. V21 không có cận ACI, ô này để trống. Xem [số ngày được bao phủ ở từng cửa sổ](results/test/covered_days.csv.gz).

## 5. Đối soát và bằng chứng

Với lệch thực tế là lớp dương, báo cáo riêng cờ vi phạm dung sai và trạng thái REVIEW. Giao dịch bị từ chối không được tính là dự đoán REVIEW. Nhãn lệch của giao dịch đó vẫn tham gia mẫu số Recall.

$$
P=\frac{TP}{TP+FP},\quad R=\frac{TP}{TP+FN},\quad F_1=\frac{2TP}{2TP+FP+FN}.
$$

- `abstain` là phần giao dịch bị từ chối. `invalid_rejected` là phần bị từ chối trong nhóm bằng chứng sai hoặc thiếu. `missing_rejected` giới hạn mẫu số ở nhóm thiếu bằng chứng. `abstain_precision` là phần có nhãn bằng chứng không hợp lệ trong tất cả lượt từ chối. Thiếu độ tin cậy cũng có thể dẫn tới từ chối dù chứng từ đúng.
- Sắp xếp theo điểm rủi ro tăng dần, gộp đồng điểm. Tại nhóm $j$, độ bao phủ $c_j$ là tỷ phần được nhận, rủi ro $r_j$ là tỷ lệ lệch hoặc bằng chứng không hợp lệ trong số được nhận. Tính $\mathrm{AURC}=\sum_j(c_j-c_{j-1})r_j$ với $c_0=0$. Tệp vẽ đường cong chỉ giữ các điểm đại diện. AURC dùng đủ các nhóm.
- p50 và p95 là trung vị và phân vị 95% thời gian gọi hàm đối soát từng bản ghi, đơn vị ms. Chưa tính đọc SQLite, chờ chứng từ, huấn luyện hay quá trình rà soát thủ công.

## 6. Dấu vết kiểm toán

[Nhật ký mẫu chuẩn](results/test/standard/daily.csv.gz) · [Mọi cửa sổ](results/test/windows.csv.gz) · [Chỉ số tổng hợp](results/test/summary.csv) · [Khoảng bootstrap](results/test/paired.csv) · [Chỉ số chứng từ](results/reconciliation.csv) · [Dữ liệu vẽ đường cong](results/risk_coverage.csv).

Bộ kiểm toán tính lại trạng thái từ lần thiếu gần nhất. Kiểm tra số lần thiếu bằng cả cửa sổ trượt và tích chập, đối chiếu chuỗi có ít nhất một lần thiếu lặp với chuỗi có cửa sổ lỗi. Kiểm thử số học có trường hợp nhu cầu bằng 0, dưới 1, vượt trần, ranh giới 29 và 30 ngày, nhóm đồng điểm, thay đổi dữ liệu tương lai và truy hồi Bellman hai ngày bằng duyệt độc lập.
