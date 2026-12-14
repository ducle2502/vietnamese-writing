<a id="top"></a>

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg">
  <img alt="vietnamese-writing" src="./assets/banner-dark.svg" width="100%">
</picture>

<br>

[![CI](https://github.com/ducle2502/vietnamese-writing/actions/workflows/ci.yml/badge.svg)](https://github.com/ducle2502/vietnamese-writing/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/python-3.11%2B-0969da?style=flat-square&labelColor=161b22) ![Rules](https://img.shields.io/badge/rules-59%20%286%20groups%29-3fb950?style=flat-square&labelColor=161b22) ![Vocab](https://img.shields.io/badge/vocab-2.600%20terms-2ea043?style=flat-square&labelColor=161b22) [![License](https://img.shields.io/badge/license-PolyForm--Noncommercial--1.0.0-58a6ff?style=flat-square&labelColor=161b22)](./LICENSE)

[Ví dụ](#ví-dụ-trước-và-sau) · [Tổng quan](#tổng-quan) · [Cài đặt nhanh](#cài-đặt-nhanh) · [6 nhóm quy tắc](#6-nhóm-quy-tắc-và-7-ngữ-cảnh-văn-bản) · [Dòng lệnh](#chạy-từ-dòng-lệnh) · [Cấu trúc thư mục](#cấu-trúc-thư-mục) · [Giới hạn phạm vi](#giới-hạn-phạm-vi)

</div>

**vietnamese-writing** là gói kỹ năng (`SKILL.md`) kèm công cụ dòng lệnh [scripts/vi_scanner.py](scripts/vi_scanner.py). Bộ công cụ giúp Agent viết, biên tập tiếng Việt tự nhiên, sát người đọc và giữ nguyên số liệu gốc. Mọi lệnh chạy trực tiếp trên `Python 3.11+` bằng thư viện chuẩn, không cần cài thêm gói ngoài.

## Ví dụ trước và sau

Đoạn báo cáo nháp bên dưới mắc lỗi dịch sát từ tiếng Anh, lộ mã hồ sơ nội bộ và khẳng định vượt bằng chứng:

```text
Tóm tắt điều hành: Quy định này đã lỗi thời so với pháp luật. Căn cứ WP-04,
báo cáo tuân thủ kỷ luật bằng chứng và đã được phê duyệt bởi Ban kiểm tra
với tỷ lệ đối chiếu 92,5%.
```

Khi chạy `python -B scripts/vi_scanner.py scan nhap.md --profile audit_report`, công cụ gắn cờ năm vị trí cần sửa:

```text
L1:1   [VIS-TRANS-005]  Tóm tắt điều hành        -> Thay bằng Tóm tắt hoặc Tóm tắt báo cáo
L1:33  [VIS-TONE-003]   đã lỗi thời so với...    -> Nêu rõ văn bản hiệu lực thay thế
L1:70  [VIS-STRUCT-004] WP-04                    -> Gỡ mã theo dõi nội bộ khỏi bản gửi ngoài
L2:18  [VIS-TRANS-015]  kỷ luật bằng chứng       -> Đổi sang nguyên tắc chứng cứ
L2:43  [VIS-TRANS-001]  được phê duyệt bởi Ban   -> Đưa chủ thể lên đầu câu chủ động
```

Bản viết lại dưới đây đạt `0` lỗi trên máy quét và giữ nguyên con số `92,5%` khi đối chiếu bằng lệnh `verify`:

> Tóm tắt báo cáo: Quy định chưa cập nhật theo thông tư hiệu lực từ ngày 01/01/2026. Ban kiểm tra đã phê duyệt báo cáo trên cơ sở biên bản nghiệm thu, đạt tỷ lệ đối chiếu 92,5% trong kỳ.

## Tổng quan

Công cụ không cấm từ Hán - Việt một cách máy móc. Thay vào đó, `59` quy tắc (`18` mức `error`, `41` mức `warning`, không còn `info`) rà soát câu rào đón, bị động dịch từng chữ, danh từ hóa và dấu gạch ngang dài (`—`). Mọi câu quá `35` từ (`45` từ với văn bản pháp lý, tính cả ô bảng) cùng `17` lỗi hình thức, tiêu đề vượt ngưỡng và ẩn dụ dịch sát rõ ràng đều báo `error`.

Mặc định lệnh `scan` chạy ở chế độ `all` để giữ chuẩn nền tối thiểu trên mọi loại văn bản. Khi người dùng chỉ định `--profile`, công cụ lọc bớt các ngoại lệ hợp lệ theo thể loại như câu bị động theo quy ước trong hợp đồng hay bài báo khoa học. Khi quét, vùng mã nguồn, đường dẫn URL và trích dẫn trong ngoặc kép tự động được bỏ qua mà không lệch số dòng, số cột.

Đạt `0` lỗi trên máy quét mới chỉ hoàn thành Bước 1 về tầng hình thức. Lệnh `score` luôn yêu cầu `--step2-review` (trừ khi truyền `--auto-only`), trong đó văn bản `general` dưới `150` từ chỉ cần tối thiểu `1` vai đọc kiểm tra độc lập thay vì `2` đến `3` vai. Ở bước này, Agent mở `2` đến `3` `subagent` đọc kiểm tra độc lập theo vai người đọc để chấm trên `4` trục đánh giá (ngôn ngữ tự nhiên, dễ hiểu, nhất quán, không thể hiểu sai).

| Lệnh chính | Công dụng thực tế | Đầu vào hỗ trợ |
|---|---|---|
| `scan` | Rà soát `59` quy tắc và `2.600` mục từ vựng, giữ chuẩn nền chung | Markdown thô, tệp UTF-8, `.docx`, `.pptx`, `.xlsx`, `.html`, `.pdf` |
| `score` | Chấm báo cáo `100` điểm, bắt `thin_paragraphs`, chỉ định tài liệu cần đọc (`exit 3` nếu thiếu `--step2-review`) | Markdown thô, tệp UTF-8, `.docx`, `.pptx`, `.xlsx`, `.html`, `.pdf` |
| `verify` | Đối chiếu `6` nhóm dữ kiện gốc trước và sau khi sửa (số liệu, phủ định, điều kiện...) | Cặp tệp gốc và tệp đã sửa |
| `list-rules` | Liệt kê danh mục `59` quy tắc hiện hành theo nhóm văn bản | Tùy chọn `--profile` và `--json` |
| `check-maintenance` | Nhắc lịch rà soát định kỳ danh sách từ tiếng Anh quen dùng (`63` phổ thông, `115` công sở) | Tự đọc từ [data/vocab.csv](data/vocab.csv) |

Từ bản `v3.0.0` trở đi, lệnh `profile` cũ cùng các chỉ số `MATTR-50`, `do_nen_zlib`, `TTR` và `normalized_auto_100` đã được thay bằng `score --audience <general|executive|technical|operational|public> --auto-only`. Trong đó, `executive` ánh xạ sang `audit_report`, `technical` sang `academic`, và các nhóm còn lại sang `general`. Riêng văn bản `legal` cần chạy `scan --profile legal` để giữ ngưỡng `45` từ/câu vì `score` chấm `general` ở mức `35` từ/câu. Lệnh `score` trả bốn mã trạng thái: `0` (đạt hoặc qua `scan_gate` với `final_score: null`), `1` (không đạt bước kiểm tra chặn), `2` (lỗi định dạng) và `3` (chờ Bước 2). Bản `v3.1.0` bổ sung `VIS-STRUCT-005` theo Nghị định `30/2020/NĐ-CP`, chống ghép tính từ vật lý dịch sát và kiểm tra cấu trúc tiêu đề, bảng biểu, biểu đồ, dẫn chiếu chéo và danh sách. Bản `v3.1.1` thêm [NOTICE](NOTICE). Công cụ thống nhất ký tự định dạng Word/PDF, bắt vết gạch bỏ nháp `~~...~~` và mặc định chặn mã theo dõi nội bộ trừ khi người dùng cho phép qua `--allow-codes`, `--allow-code-prefixes` hoặc `--ignore-table-cols`. Bản `v3.2.0` kiểm tra đuôi tăng cường rỗng sau động từ (`ngay`, `gắt` và `chặt` đứng lẻ) mức `warning` cùng quy tắc phép thử xóa trong [SKILL.md](SKILL.md). Xem mẫu JSON `--step2-review` tại [references/voice-and-argument-patterns.md](references/voice-and-argument-patterns.md).

Với tài liệu không phải `.txt` hay `.md`, Agent chuyển trước sang văn bản thô rồi mới chạy `vi_scanner.py`. Công cụ đọc tích hợp sẵn `.docx`, `.pptx`, `.xlsx`, `.html` và `.pdf` (dùng thư viện sẵn có trên máy, giữ cấu trúc `#` từ Word, trang trình chiếu và HTML). Phương án đọc ảnh `vision` chỉ dùng khi công cụ trực tiếp thất bại và phải gắn cờ `needs_review=true` vào tệp metadata. Riêng tệp Word `.docx`, `scan` và `score` đọc trực tiếp văn bản, kiểu `Heading 1–6` hay `Title` và bảng (hỗ trợ `--ignore-table-cols` cùng chuyển bảng bố cục không viền Nghị định 30 thành dòng thường). Công cụ cũng phát hiện lệch tiêu đề kỳ trước (`template_title_mismatch`) và cảnh báo lệch mẫu số trong cùng tài liệu. Các thẻ vẽ (`<w:drawing>`, `<c:chart>`) và danh sách gốc của Word (`<w:numPr>`, `<w:b/>`) hiện được bỏ qua, nên kiểm tra chú thích biểu đồ và danh sách chỉ chạy trên đầu vào Markdown.

## Cài đặt nhanh

Cài đặt trực tiếp vào Claude Code, Cursor, Codex, Antigravity hoặc chạy độc lập trong vòng 1 phút:

```bash
# Cài qua skills.sh CLI (hỗ trợ Claude Code, Cursor, Codex, Antigravity)
npx skills add ducle2502/vietnamese-writing

# Cài qua Skills Manager CLI
skills-manager-cli skills install https://github.com/ducle2502/vietnamese-writing.git

# Cài qua pi
pi install git:github.com/ducle2502/vietnamese-writing
```

Tải mã nguồn và chạy kiểm tra trên `Python 3.11+`:

```bash
git clone https://github.com/ducle2502/vietnamese-writing.git
cd vietnamese-writing
python -B scripts/vi_scanner.py selftest
python -B scripts/vi_scanner.py scan nhap.md --json
```

## 6 nhóm quy tắc và 7 ngữ cảnh văn bản

Bảng tra cứu đầy đủ từng quy tắc kèm ví dụ câu lỗi và cách sửa nằm tại [references/rule-catalog.md](references/rule-catalog.md).

| Nhóm mã | Nhóm lỗi câu chữ | Số quy tắc | Dấu hiệu thường gặp |
|---|---|---|---|
| `VIS-AI-001..007` | Câu chữ khuôn mẫu của AI | `7` | Rào đón kiểu chatbot, mở bài *"Trong bối cảnh..."*, bắt tưởng tượng tình huống giả, câu gom mọi nhóm người đọc và chỗ trống chưa điền. |
| `VIS-RHET-001..010` | Phóng đại và dàn ý lộ liễu | `10` | Khung *"không chỉ... mà còn"*, *"hơn cả X, đây là Y"*, kịch tính giả (*"tưởng chừng... nhưng"*), tự khen, phản biện khống, ẩn dụ sáo và dẫn nguồn chung chung. |
| `VIS-FMT-001..008` | Trình bày và nhịp đoạn máy móc | `8` | Danh sách `**Nhãn:**` đóng khuôn, từ nối đầu câu dày đặc, lạm dụng gạch ngang dài (`—`), xếp ba tính từ khen ngợi, chia đoạn đều tăm tắp hoặc chuỗi câu cụt. |
| `VIS-TRANS-001..015` | Dịch sát từng chữ | `15` | Bị động *"được... bởi..."*, danh từ hóa nặng nề, chuỗi sở hữu *"của... của... của"*, danh từ ghép kiểu *"kỷ luật/hàng rào/cổng/cảnh báo + lĩnh vực"* và lặp *"mang tính"*. |
| `VIS-CLICHE-001..005` | Sáo ngữ hành chính và quảng cáo | `5` | Động từ rỗng (*"tiến hành việc kiểm tra"*), khẩu hiệu thiếu đầu ra, ghép thừa từ trùng nghĩa, mời gọi SEO và chồng nhiều lớp từ rào đón. |
| `VIS-LEX` · `VIS-TONE` · `VIS-STRUCT` · `VIS-HEAD` · `VIS-LEN` | Từ vựng, giọng văn, tiêu đề, độ dài câu và bằng chứng | `14` | Chặn câu quá `35` từ (`45` từ với văn bản pháp lý, cả trong ô bảng), tiêu đề dài trên `6` từ hay chứa động từ hành động (`VIS-HEAD-001..003`), sai nghĩa Hán - Việt (`thực chứng`) và sai chính tả công sở (`sồn sã`, `chỉnh chu`, `cập nhập`). Đồng thời bắt dịch ngược (`thư điện tử`), giọng giật gân (`phát lộ`, `sập API`, `vỏn vẹn`), khẳng định quá bằng chứng, lộ mã nội bộ, viện dẫn pháp lý sai hoa thường và lỗi số liệu. |

## Chạy từ dòng lệnh

Chuyển tệp nguồn sang văn bản thô trước khi quét. Các tệp `.docx`, `.pptx`, `.xlsx`, `.html` và `.pdf` truyền trực tiếp vào `scan`, `score` hoặc `verify`:

```bash
# 1. Quét chuẩn nền chung trên toàn bộ 7 nhóm văn bản (mặc định)
python -B scripts/vi_scanner.py scan TEN_GOC.raw.md

# 2. Quét báo cáo kiểm toán và bỏ qua cột trích lục của bên thứ ba
python -B scripts/vi_scanner.py scan TEN_GOC.raw.md --profile audit_report --ignore-table-cols 2,3

# 3. Chấm điểm 100 điểm theo chế độ người đọc (trả exit 3 kèm hướng dẫn đọc nếu chưa có --step2-review)
python -B scripts/vi_scanner.py score TEN_GOC.raw.md --audience executive --ignore-table-cols 2,3 --json

# 4. Chạy thử tầng tự động (--auto-only) hoặc tính điểm tổng kết sau Bước 2 (--step2-review)
python -B scripts/vi_scanner.py score BAN_SUA.md --audience executive --step2-review step2.json --json

# 5. Đối chiếu số liệu, phủ định, điều kiện và trích dẫn trước - sau khi sửa
python -B scripts/vi_scanner.py verify TEN_GOC.raw.md BAN_SUA.md

# 6. Kiểm tra hạn rà soát định kỳ danh sách từ tiếng Anh quen dùng
python -B scripts/vi_scanner.py check-maintenance

# 7. Chạy trọn bộ kiểm thử tự động và kiểm tra giới hạn mã nguồn
python -B -m pytest -v
```

## Cấu trúc thư mục

| Đường dẫn | Vai trò trong gói kỹ năng |
|---|---|
| [SKILL.md](SKILL.md) | Hướng dẫn thao tác chính cho AI Agent. |
| [AGENTS.md](AGENTS.md) | Quy tắc rút gọn khi làm việc trực tiếp trong repo. |
| [data/vocab.csv](data/vocab.csv) · [data/grammar.csv](data/grammar.csv) · [data/heading_rules.json](data/heading_rules.json) | Bảng `2.600` mục từ vựng, `59` quy tắc ngữ pháp (`UTF-8 BOM`) và cấu hình lọc tiêu đề `VIS-HEAD-*`. |
| [scripts/vi_scanner.py](scripts/vi_scanner.py) | Công cụ quét văn bản, tự đọc `.docx`, `.pptx`, `.xlsx`, `.html`, `.pdf`, chấm báo cáo `100` điểm và đối soát dữ kiện gốc. |
| [references/rule-catalog.md](references/rule-catalog.md) | Bảng tra cứu `59` quy tắc, ngoại lệ hợp lệ và ma trận `7` ngữ cảnh văn bản. |
| [references/voice-and-argument-patterns.md](references/voice-and-argument-patterns.md) | Thang `100` điểm (`C1–C9`, `3` Cổng, `5` đối tượng đọc), bản chấm `50×2`, đọc kiểm tra độc lập Bước 2, khung `5C` và `10` quy tắc bảng kiểm. |
| [references/pattern-bank.md](references/pattern-bank.md) | Ngân hàng `50` cấu trúc, `500` khuôn câu AI hoặc dịch thô và `12` bộ lọc regex. |
| [references/sentence-craft-and-syntax.md](references/sentence-craft-and-syntax.md) | Quy tắc cấu trúc `C–V` nội tại, biến đổi câu, `5` phép liên kết, chọn từ 2 trục và bộ từ rác AI mới. |
| [evals/evals.json](evals/evals.json) | Bộ kịch bản kiểm tra hành vi biên tập thực tế của Agent. |
| [tests/](tests/) | Bộ kiểm thử `pytest` gồm `100+` mẫu đối chứng, hồi quy, giới hạn mã nguồn và tự kiểm tài liệu. |
| [pyproject.toml](pyproject.toml) | Cấu hình `mypy`, `ruff` và giới hạn độ dài mã nguồn `[tool.code_limits]`. |
| [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md) | Hướng dẫn đóng góp quy tắc mới và lịch sử phiên bản. |

## Giới hạn phạm vi

- Kết quả từ [scripts/vi_scanner.py](scripts/vi_scanner.py) chỉ đánh dấu chỗ câu chữ gượng gạo, sáo rỗng hoặc dịch sát cần đọc lại. Không dùng công cụ để kết luận văn bản do con người hay AI viết.
- Mục tiêu là tiếng Việt gọn rõ, đúng người đọc và nguyên vẹn dữ kiện gốc. Công cụ không tự chèn lỗi chính tả hay biến dạng văn phong để lách trình dò tự động.
- Khi người dùng dán hợp đồng, báo cáo hoặc tài liệu chỉ để hỏi nội dung bên trong, Agent giữ nguyên văn bản đó và trả lời trực tiếp câu hỏi.

## Giấy phép

Từ phiên bản `v3.0.0` trở đi, dự án phát hành theo [PolyForm Noncommercial License 1.0.0](LICENSE) (`PolyForm-Noncommercial-1.0.0`) kèm tệp thông báo bắt buộc [NOTICE](NOTICE). Giấy phép này miễn phí cho cá nhân dùng phi thương mại và các cơ quan nhà nước. Tổ chức từ thiện, giáo dục, nghiên cứu công khai, bảo vệ môi trường hoặc y tế công cộng cũng được miễn phí. Dùng nội bộ doanh nghiệp hoặc thương mại cần thỏa thuận riêng bằng văn bản từ `Duc Le` (`ducle2502`) qua mục Issues tại `https://github.com/ducle2502/vietnamese-writing`. Các bản từ `v2.8.0` (commit `036d715`) trở về trước giữ giấy phép `MIT`, nên người dùng thương mại cần giữ cố định ở bản đó qua `git checkout 036d715`.

```text
Required Notice: Copyright 2026 Duc Le (ducle2502) (https://github.com/ducle2502/vietnamese-writing)
```
