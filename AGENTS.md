# vietnamese-writing

Áp dụng khi viết, biên tập hoặc kiểm tra tiếng Việt. Hướng dẫn đầy đủ nằm tại [SKILL.md](SKILL.md).

## Nguyên tắc sử dụng

1. Mặc định chạy `scan` ở chế độ `all` để rà soát đủ chuẩn nền tối thiểu, và chỉ truyền `--profile <tên_nhóm>` khi người dùng chỉ định riêng. Khi cần chấm điểm báo cáo theo đối tượng đọc, dùng lệnh `score --audience <nhóm>`. Xác định rõ người đọc và quan hệ xưng hô trước khi viết hoặc sửa. Không tự ý sửa lại khi người dùng chỉ dán văn bản để hỏi nội dung.
2. Đưa kết luận và số liệu lên đầu câu hoặc đầu đoạn. Ưu tiên chủ thể chỉ người hoặc đơn vị cụ thể đi với động từ trực tiếp. Giữ mỗi câu văn xuôi và ô bảng tối đa `35` từ (`45` từ với văn bản pháp lý). Hễ vượt ngưỡng hoặc dùng dấu gạch ngang dài (`—`, `--`, ` – ` nối mệnh đề), `scan` báo `error` và cần sửa hết (cùng lỗi ghép từ `VIS-LEX-001`) trước khi bàn giao.
3. Bảo toàn nguyên vẹn số liệu, ngày tháng, từ phủ định, từ chỉ điều kiện, từ chỉ mức độ chắc chắn, đường dẫn, khối mã lệnh và nguồn trích dẫn. Toàn bộ `59` quy tắc chỉ dùng `2` mức `error` và `warning` (không còn `info`).
4. Tránh 5 lỗi sửa quá tay: đếm tuần tự, hạ giọng suồng sã, tự bịa từ, rơi mức chắc chắn và xoay vòng động từ đầu ô bảng. Khi rút gọn câu, không chêm tính từ vật lý dịch sát (`cứng, trắng, mềm, chết, trần, lạnh, lõi, gắt`).
5. Hoàn tất Bước 1 bằng `vi_scanner.py` chưa đủ để bàn giao văn bản từ `300` từ trở lên, báo cáo `audit_report`, văn bản `legal` hoặc tài liệu gửi lãnh đạo, đối tác. Lệnh `score` chặn ở mã thoát `3` (`PENDING_GATES_AND_STEP2`) và xuất đường dẫn tài liệu cần đọc cùng `thin_paragraphs`. Hãy mở `2` đến `3` `subagent` đọc kiểm tra độc lập, xử lý `cut`/`deepen` rồi nạp tệp JSON `--step2-review` trước khi bàn giao. Nếu chỉ muốn chạy thử phần tự động cho `scan_gate`, truyền thêm `--auto-only`.

## Chuyển tệp nguồn sang Markdown thô

Khi người dùng đưa bất kỳ tệp nào không phải `.txt` hay `.md`, Agent bắt buộc chuyển sang văn bản thô trước rồi mới chạy `vi_scanner.py`. Lệnh `scan`, `score` và `verify` tự trích xuất `.docx`, `.pptx`, `.html` (giữ cấu trúc tiêu đề `#`), `.xlsx` (theo từng trang tính) và `.pdf` (văn bản thô có lớp chữ, không đoán `#`). Các định dạng khác như `.rtf`, `.eml` chuyển trước sang `TEN_GOC.raw.md` qua `markitdown`, `liteparse`, `docling` hoặc `pandoc`. Chỉ dùng `vision` khi bước trực tiếp thất bại hoặc PDF không có lớp văn bản, và ghi `converter=vision`, `deterministic=false`, `needs_review=true` vào `TEN_GOC.raw.meta.json` cùng lời báo cho người dùng.

## Tự quét và kiểm tra trong repo

Sau khi viết mới hoặc biên tập (trừ hội thoại ngắn 1 đến 2 câu), luôn tự quét lại đầu ra từ thư mục gốc trước khi bàn giao:

```bash
python -B scripts/vi_scanner.py scan TEN_GOC.raw.md --json
python -B scripts/vi_scanner.py score TEN_GOC.raw.md --audience general --auto-only --json
python -B scripts/vi_scanner.py score BAN_SUA.md --audience general --step2-review step2.json --json
python -B scripts/vi_scanner.py verify TEN_GOC.raw.md BAN_SUA.md
python -B scripts/vi_scanner.py check-maintenance
ruff check scripts tests
ruff format --check scripts tests
mypy scripts tests
python -B -m pytest -v
```

Khi cập nhật quy tắc trong [data/vocab.csv](data/vocab.csv), [data/grammar.csv](data/grammar.csv) hoặc [scripts/vi_scanner.py](scripts/vi_scanner.py), giữ đồng bộ giữa [SKILL.md](SKILL.md), [README.md](README.md) và bốn tệp tham chiếu ([rule-catalog.md](references/rule-catalog.md), [voice-and-argument-patterns.md](references/voice-and-argument-patterns.md), [pattern-bank.md](references/pattern-bank.md), [sentence-craft-and-syntax.md](references/sentence-craft-and-syntax.md)). Hai tệp [data/vocab.csv](data/vocab.csv) và [data/grammar.csv](data/grammar.csv) bắt buộc giữ nguyên 3 byte `UTF-8 BOM` ở đầu tệp. Luôn ghi hai tệp CSV này qua Python với `encoding="utf-8-sig"`, không dùng trình sửa văn bản thuần của IDE để tránh mất BOM. Sau đó, chạy lại bộ kiểm thử đơn vị và tự quét đạt `0` lỗi trên toàn bộ `10` tệp `.md` trong repo (riêng bước tự quét tài liệu kỹ thuật nội bộ của repo miễn kiểm tra `VIS-HEAD-001..003`).
