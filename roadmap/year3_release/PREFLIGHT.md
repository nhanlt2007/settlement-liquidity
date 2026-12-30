# Checklist trước khi trình chiếu và bàn giao

[PowerPoint bảo vệ](Bao-ve-do-an.pptx) · [PDF trình chiếu](Bao-ve-do-an.pdf) · [Word luyện nói và phản biện](Loi-thuyet-trinh-va-phan-bien.docx)

[Kịch bản ba phút](DEMO.md) · [Phản biện](DEFENSE_QA.md) · [Môi trường và nghiệm thu gốc](REPRODUCE.md)

Chạy từ thư mục gốc trong bản sao Git đầy đủ có các thẻ và môi trường Python đã kích hoạt. Chỉ dùng dữ liệu mẫu. Thực hiện phần kiểm tra trước khi chia sẻ màn hình. **Dừng nếu lệnh trả lỗi hoặc kết quả khác kỳ vọng.**

## Trước buổi bảo vệ

- [ ] Xác nhận nhánh, commit nguồn và các mốc khóa. Đoạn sau chạy trong shell con và không thay đổi Git. Chỉ cho phép ba tài liệu Markdown cùng bộ PowerPoint, PDF và Word khác bản `7741b9b`.

```sh
(
  set -eu
  test "$(git branch --show-current)" = roadmap/3y-preaudit-spo
  test -z "$(git status --porcelain --untracked-files=all)"
  git merge-base --is-ancestor 7741b9b HEAD
  test "$(git rev-parse refs/heads/main)" = "$(git rev-parse d743a6d)"
  git diff --exit-code 7741b9b HEAD -- . \
    ':(exclude)roadmap/year3_release/DEMO.md' \
    ':(exclude)roadmap/year3_release/DEFENSE_QA.md' \
    ':(exclude)roadmap/year3_release/PREFLIGHT.md' \
    ':(exclude)roadmap/year3_release/Bao-ve-do-an.pptx' \
    ':(exclude)roadmap/year3_release/Bao-ve-do-an.pdf' \
    ':(exclude)roadmap/year3_release/Loi-thuyet-trinh-va-phan-bien.docx'
  git diff --check 7741b9b HEAD
  python -m roadmap.locks
)
```

- [ ] Kiểm tra kết quả theo [mã khóa](../locks.py). Thẻ `study-v23` ở `dd6a846`, `study-v24` ở `ccc2b89`, `study-v25` và `main` ở `d743a6d`. Phải xác minh được cả ba cây tệp và 179 mã SHA-256. Nếu clone không có nhánh `main` cục bộ, kiểm tra ref `refs/remotes/origin/main` đã đồng bộ thay cho `refs/heads/main`. Không di chuyển thẻ hoặc đổi nhánh để bỏ qua lỗi.
- [ ] Chạy một lượt nghiệm thu ngoại tuyến. Lệnh dùng đúng Python đang kích hoạt, thiết lập thư viện trên macOS, chạy kiểm thử, tái tạo bảng và biểu đồ, đối chiếu snapshot, xuất phiếu mock và kiểm tra khóa lần cuối.

```sh
PYTHON="$(command -v python)" sh roadmap/run.sh
```

- [ ] Đối chiếu [nghiệm thu gốc](REPRODUCE.md). Cần thấy `Ran 194 tests` và `OK`, không bỏ qua test. Kiểm tra cả `TABLES.md`, `comparison.svg`, `stress.svg` và `synthetic_summary.json` đã đối chiếu thành công. Không thay tệp chuẩn để làm mất sai khác.
- [ ] Nếu chỉ cần kiểm tra lại ngay trước giờ chiếu, dùng hai lệnh nhanh sau. Lần kiểm tra nhanh đọc snapshot đã có, không thay thế lượt nghiệm thu đầy đủ.

```sh
python -m roadmap.year3_release.publication --check &&
python -m roadmap.year3_release.demo --mode mock
```

## Khi kết nối máy chiếu

- [ ] Kiểm tra Times New Roman trên máy chiếu và ký hiệu toán ở slide 6. Nếu máy hiển thị sai phông hoặc công thức, dùng bản PDF 17 trang. Giữ tài liệu Word trên màn hình riêng của người thuyết trình.

- [ ] Mở PowerPoint ở chế độ xem của diễn giả để đọc lời thuyết trình và nguồn trong ghi chú. Chỉ chiếu trang trình bày cho hội đồng. Chuyển sang demo ở slide 4, kết luận ở slide 14 và dùng slide 15–17 khi phản biện.

- [ ] Chỉ chia sẻ cửa sổ cần thiết. Ẩn thông báo, lịch sử lệnh, tên người dùng và đường dẫn cá nhân trên prompt, thanh tiêu đề và thanh địa chỉ. Đóng tệp môi trường, log, tab tài khoản và mọi hồ sơ ngoài hai mẫu công khai. Không bật remote.
- [ ] Mở [mẫu lỗi](../../packaging/preaudit_spo/samples/dirty.json), [mẫu sạch](../../packaging/preaudit_spo/samples/clean.json), `reruns/ticket_mock/ticket.html`, [TABLES.md](TABLES.md) ở bảng chung và [OPERATIONS.md](OPERATIONS.md) ở phần ngắt và khôi phục. Giữ [phụ lục âm](../../packaging/preaudit_spo/NEGATIVE_ABLATION.md) để trả lời câu hỏi về chi phí.
- [ ] Chạy [kịch bản](DEMO.md) bằng lệnh bên dưới. Chờ mốc `02:20`, tải lại phiếu rồi đối chiếu mã cuối với terminal và `head` trong `reruns/ticket_mock/ticket.json`. Cùng mã băm không chứng minh phiếu vừa được tạo vì mock có thể tái lập. Phải có kết quả thành công của chính phiên đang chạy.

```sh
python -m roadmap.year3_release.demo --mode mock --paced
```

- [ ] Hồ sơ bẩn trả `ABSTAIN / TERMS` và `risk: null`. Hồ sơ sạch trả `SHADOW / VERIFIED`. Cả hai đều có `execution: false`. Kết thúc phải thấy `Không thực thi giao dịch`. Nếu sai trạng thái, có lỗi xác minh hoặc có dấu hiệu phát lệnh, dừng ngay và theo [quy trình xử lý sự cố](OPERATIONS.md). Không dùng dữ liệu thật để chữa lỗi demo.

## Sau phiên

- [ ] Xác nhận cây làm việc vẫn sạch. Hai lệnh đầu không có đầu ra. Lệnh cuối phải liệt kê đủ các phiếu do Git bỏ qua.

```sh
git status --porcelain --untracked-files=all
git diff --exit-code d743a6d HEAD -- v23 v24 v25
git check-ignore reruns/ticket_mock/ticket.html reruns/ticket_mock/ticket.json reruns/ticket_mock/ticket.md
```

- [ ] Bàn giao liên kết nhánh, mã commit tài liệu và mốc bằng chứng `7741b9b`. Không đính kèm thư mục `reruns/`, log hay thông tin xác thực. Nếu có thay đổi lạ, dừng để kiểm tra riêng và giữ nguyên chứng cứ.
