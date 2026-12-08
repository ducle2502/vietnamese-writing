# Lịch sử phiên bản (Changelog)

Tệp này ghi lại các thay đổi chính của dự án theo chuẩn [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) và quy tắc đánh số phiên bản [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Thêm mới (Added)

- Bổ sung [scripts/_vi_shorthand_checks.py](scripts/_vi_shorthand_checks.py) tương thích `google-re2` dưới mã `VIS-TONE-001` (`warning`) cho 5 nhóm văn bản (`general`, `audit_report`, `academic`, `legal`, `translation`). Mô-đun mới phát hiện 4 nhóm từ rút gọn và khẩu ngữ gồm `soát` đứng lẻ, `soát xét`, động từ cắt một tiếng và khẩu ngữ công sở.
- Bổ sung bộ kiểm thử [tests/test_shorthand_verbs.py](tests/test_shorthand_verbs.py) kiểm tra dương tính trên 4 nhóm, ngoại lệ ngữ cảnh, giới hạn tốc độ tuyến tính và tự quét sạch gợi ý.
- Bổ sung `51` ẩn dụ hoa mỹ kiểu AI ít dùng trong giao tiếp ("ranh giới, lằn ranh, cạm bẫy, đường gân, mê cung, vùng xám") và kích hoạt bắt ngay cho `xương sống` trong [data/vocab.csv](data/vocab.csv) (`2.378` mục), kèm ngoại lệ nghĩa đen tại [scripts/_vi_metaphor_ctx.py](scripts/_vi_metaphor_ctx.py).

### Thay đổi (Changed)

- Nâng cấp hai biểu ngữ động SVG chế độ tối và sáng tại [assets/banner-dark.svg](assets/banner-dark.svg) và [assets/banner-light.svg](assets/banner-light.svg) dùng hoạt ảnh thuần `SMIL` theo chuẩn kiểm thử không `@`.
- Gỡ bỏ `references/loanwords-and-exceptions.md`, chuyển tiêu chí bảo trì từ mượn sang [CONTRIBUTING.md](CONTRIBUTING.md) cùng bảng ngoại lệ hợp lệ và ma trận bảy hồ sơ sang [references/rule-catalog.md](references/rule-catalog.md).
- Làm sạch động từ rút gọn và ghép tắt trong toàn bộ gợi ý CSV, chuỗi CLI và `10` tài liệu Markdown của kho mã.

## [3.2.0] - 2026-12-07

### Thêm mới (Added)

- Bổ sung [scripts/_vi_booster_checks.py](scripts/_vi_booster_checks.py) tương thích `google-re2` ở mức `warning` nhằm rà soát ba nhóm đuôi động từ tăng cường rỗng nghĩa (`ngay`, `lập tức`, `tức thì`, `triệt để`, `dứt điểm`, `tận gốc`, `quyết liệt`, `mạnh tay`, cụm `+ ngay`, vị trí thừa ở `VIS-CLICHE-003`; chữ `gắt` đứng lẻ thuộc `VIS-TONE-001`; chữ `chặt` đứng lẻ theo `VIS-CLICHE-003`). Mô-đun này áp dụng danh sách ngoại lệ hợp lệ ngoài vùng mã nguồn và trích dẫn.
- Bổ sung bộ kiểm thử [tests/test_v320.py](tests/test_v320.py) rà soát tình huống dương tính, phản ví dụ ngoại lệ và giới hạn thời gian tuyến tính. Bộ kiểm thử cũng đối chiếu tương thích `google-re2` và tự quét sạch gợi ý CSV cùng chuỗi giao diện dòng lệnh.

### Thay đổi (Changed)

- Thêm quy tắc phép thử xóa đuôi động từ tăng cường trong [SKILL.md](SKILL.md), bảng bốn nhóm kèm ma trận ngoại lệ tại [references/pattern-bank.md](references/pattern-bank.md), mô tả cập nhật tại [references/rule-catalog.md](references/rule-catalog.md) và tiêu chí chấm `C2`/`C5` ở [references/voice-and-argument-patterns.md](references/voice-and-argument-patterns.md).
- Rà soát sạch phần đuôi tăng cường rỗng còn sót trong `19` gợi ý của [data/vocab.csv](data/vocab.csv), chuỗi gợi ý trên [scripts/](scripts/vi_scanner.py) và toàn bộ tài liệu hướng dẫn, đồng thời nâng cấp phiên bản và `schema_version` lên `3.2.0`.

## [3.1.1] - 2026-12-06

### Thêm mới (Added)

- Bổ sung [scripts/_vi_text_norm.py](scripts/_vi_text_norm.py) dùng chung cho `scan`, `verify` và `thin_paragraphs`. Mô-đun này thống nhất khoảng trắng, gạch nối và nháy đơn từ Word/PDF ngoài vùng mã nguồn và phần đầu YAML, đồng thời giữ nguyên ngoặc kép cong `“...”`.
- Bổ sung bộ lọc mã theo dõi nội bộ mặc định chặn (`VIS-STRUCT-002`) trên toàn bộ cột bảng và văn xuôi ở `--profile all`, `--profile audit_report`, `--audience executive` và `--audience public` (đồng bộ `--allow-codes`, `--allow-code-prefixes`, `--ignore-table-cols` giữa `scan` và `score`). Quy chuẩn công khai và văn bản quy phạm giữ ngoại lệ, còn mọi mã nội bộ khác phải được người dùng cho phép tường minh hoặc đổi sang tiếng Việt.
- Bổ sung phát hiện vết chữ gạch bỏ còn sót từ bản nháp (`~~...~~`) ngoài vùng mã nguồn dưới mã `VIS-STRUCT-004` tại [scripts/_vi_text_norm.py](scripts/_vi_text_norm.py), [data/grammar.csv](data/grammar.csv) và [references/rule-catalog.md](references/rule-catalog.md). Các lỗi bên trong vùng gạch bỏ này vẫn bị chặn tại `scan_gate`.
- Tạo tệp [NOTICE](NOTICE) độc lập chứa dòng `Required Notice:` theo yêu cầu `PolyForm-Noncommercial-1.0.0`, đưa vào cấu hình đóng gói tại [pyproject.toml](pyproject.toml) và bổ sung bộ kiểm thử [tests/test_v311_patch.py](tests/test_v311_patch.py).

### Thay đổi (Changed)

- Củng cố [SKILL.md](SKILL.md) với quy tắc mặc định cấm mọi mã nội bộ chưa được chấp thuận, tách dữ liệu nguồn khỏi chỉ thị thao tác và dự phòng minh bạch khi thiếu `vi_scanner.py`. Đồng thời cập nhật `C2` tại [references/voice-and-argument-patterns.md](references/voice-and-argument-patterns.md), [references/rule-catalog.md](references/rule-catalog.md), [NOTICE](NOTICE) và [references/pattern-bank.md](references/pattern-bank.md).
- Đồng bộ phiên bản và `schema_version` lên `3.1.1` trên toàn bộ cấu hình gói, biểu ngữ SVG, [SKILL.md](SKILL.md), [README.md](README.md), [scripts/_vi_types.py](scripts/_vi_types.py) và kiểm thử phát hành.
- Di chuyển một số hàm thuần dùng chung sang [scripts/_vi_text_norm.py](scripts/_vi_text_norm.py) để rút ngắn các tệp mã nguồn và cố định giới hạn lớp `SemanticMasker`.

## [3.1.0] - 2026-12-06

### Thêm mới (Added)

- Bổ sung `1` quy tắc mới (`VIS-STRUCT-005`) và nâng cấp `9` biểu thức trong bộ `56` quy tắc tương thích `google-re2`. Đồng thời thêm [scripts/_vi_norm_checks.py](scripts/_vi_norm_checks.py) để kiểm tra dấu thanh, thể thức Nghị định `30/2020/NĐ-CP`, số thập phân và khoảng cách đơn vị `SI`. Mô-đun này cũng kiểm tra chữ viết tắt và cụm lặp mở câu.
- Bổ sung kiểm tra cấu trúc tài liệu và bảng biểu tại [scripts/_vi_doc_structure.py](scripts/_vi_doc_structure.py) và [scripts/_vi_table_caption_checks.py](scripts/_vi_table_caption_checks.py). Hai mô-đun này kiểm tra tiêu đề nhảy cấp hay rỗng xếp chồng, nhãn ngắn ở `audit_report`, cấu trúc danh sách và thẻ giữ chỗ mở rộng. Máy quét đồng thời kiểm tra ô bảng trống trên mọi văn bản, cùng đơn vị, kỳ và dấu `+` biến động ở `audit_report`. Quy tắc này cũng rà soát chú thích biểu đồ, dẫn chiếu chéo và Phụ lục La Mã ở `legal`.
- Bổ sung `6` quy tắc kiểm duyệt Bước 2 tại [SKILL.md](SKILL.md) và [references/pattern-bank.md](references/pattern-bank.md). Nội dung gồm gắn cờ `NEEDS_AUTHOR_DECISION`, giải nghĩa viết tắt, kiểm tra thể thời gian, giữ nguyên trích dẫn, bỏ kết bài lặp ý và chấm `C2`.
- Thêm `75` mục từ ròng (`40` từ đợt 1 và `35` từ đợt chống ghép tính từ vật lý dịch sát, đưa [data/vocab.csv](data/vocab.csv) từ `2.252` lên `2.327` mục) cùng hai bộ kiểm thử [tests/test_v31_wave1.py](tests/test_v31_wave1.py) và [tests/test_v31_wave2.py](tests/test_v31_wave2.py).

### Thay đổi (Changed)

- Nâng cấp phiên bản và `schema_version` lên `3.1.0` trên toàn bộ cấu hình gói, biểu ngữ SVG, [SKILL.md](SKILL.md), [scripts/_vi_types.py](scripts/_vi_types.py) và kiểm thử phát hành (bổ sung trường `borderless_layout_tables` trong kết quả `.docx`).
- Quy chuẩn nguyên tắc chống ghép tính từ vật lý dịch sát gồm `cứng, trắng, sạch, mềm, chết, trần, lạnh, khô, sống, lõi, gắt, thẳng`. Đồng thời tách các ví dụ xấu tự đặt khỏi [SKILL.md](SKILL.md) sang khối mã tại [references/pattern-bank.md](references/pattern-bank.md).
- Cập nhật [scripts/_vi_docx_dhdna.py](scripts/_vi_docx_dhdna.py) để chuyển bảng bố cục không viền Nghị định 30 trong `.docx` thành dòng văn bản. Khi đọc `.docx`, máy quét xử lý đoạn văn, kiểu `Heading 1–6` và bảng, còn thẻ vẽ (`<w:drawing>`, `<c:chart>`) và danh sách Word (`<w:numPr>`, `<w:b/>`) bị bỏ qua nên chỉ kiểm tra trên Markdown.

### Sửa lỗi (Fixed)

- Rà soát và sửa toàn bộ tài liệu hướng dẫn, thông báo dòng lệnh, mô tả quy tắc và `2.327` gợi ý trong CSV để tự quét sạch về `0` cảnh báo. Chuyển bước che dấu chấm phẩy trong ngoặc đơn khỏi biểu thức `VIS-FMT-003` nhằm giữ an toàn `google-re2`.
- Khắc phục cơ chế che khối mã nguồn lồng nhau hoặc dùng dấu `~~~` tại [scripts/_vi_masker.py](scripts/_vi_masker.py). Sửa lọc cột bảng ở [scripts/_vi_hygiene_rules.py](scripts/_vi_hygiene_rules.py) và bỏ qua thẻ giấy tờ nội bộ `[Phụ lục ...]` khỏi lỗi dẫn chiếu.

## [3.0.0] - 2026-12-05

### Thay đổi không tương thích ngược (Breaking Changes)

- Bỏ lệnh `profile` cùng các chỉ số cũ (`MATTR-50`, `do_nen_zlib`, `TTR`, `weighted_density_score`, `info_count`, `skew` và `VoiceArchetype`). Hãy chuyển sang `score --audience <general|executive|technical|operational|public> --auto-only`.
- Lệnh `score` (`schema_version = "3.0.0"`) chấm mặc định theo âm tiết cho `5` đối tượng đọc (`executive` tự ánh xạ `audit_report`, `technical` sang `academic`, các nhóm còn lại sang `general`). Văn bản `legal` cần tiếp tục dùng `scan --profile legal` để giữ ngưỡng `45` từ/câu.
- Khi thiếu `--step2-review`, `score` trả mã trạng thái `3` (`PENDING_GATES_AND_STEP2`), còn `0` khi đạt hoặc dùng `--auto-only`, `1` khi không đạt bước kiểm tra chặn và `2` khi `--step2-review` sai định dạng. Bỏ `normalized_auto_100` để chỉ xuất `earned/max_possible` (`final_score` giữ `null` dưới `--auto-only`).
- Đổi giấy phép sang [PolyForm Noncommercial License 1.0.0](LICENSE) (`PolyForm-Noncommercial-1.0.0`) áp dụng từ `v3.0.0` trở đi. Dùng thương mại hoặc nội bộ doanh nghiệp cần thỏa thuận riêng với tác giả, hoặc giữ cố định bản `<= v2.8.0` (commit `036d715`) dưới giấy phép `MIT`.

### Thêm mới (Added)

- Bổ sung hệ thống chấm báo cáo `100` điểm (`C1–C9`, `3` Cổng bắt buộc) và khối `audit_evidence` (`%` thiếu mẫu số, lệch mẫu số, rào đón, `d1/d6/d11/d12`) tại [scripts/_vi_report_score.py](scripts/_vi_report_score.py).
- Bổ sung phát hiện đoạn loãng tin `thin_paragraphs` (`>= 50` âm tiết với `0` dữ kiện hoặc mật độ `< 1,0/100` âm tiết) kèm quy tắc Rút gọn (`cut`) và Bổ sung dữ kiện (`deepen`) trong [SKILL.md](SKILL.md) và [references/voice-and-argument-patterns.md](references/voice-and-argument-patterns.md).
- Bổ sung kiểm định bằng chứng đọc tài liệu và đọc kiểm tra độc lập cho `--step2-review` tại [scripts/_vi_score_step2.py](scripts/_vi_score_step2.py).
- Bổ sung `22` cụm `"công văn hóa"` vào [data/vocab.csv](data/vocab.csv) (`2.252` mục). Đồng thời cập nhật bộ tiêu chí `100` điểm, bản chấm nhanh `50×2`, `5` thói quen cần bỏ và `4` cặp `M1–M4` trong [references/voice-and-argument-patterns.md](references/voice-and-argument-patterns.md).
- Bổ sung Thỏa thuận quyền đóng góp (CLA) tại [CONTRIBUTING.md](CONTRIBUTING.md) và ô xác nhận CLA trong [mẫu Pull Request](.github/PULL_REQUEST_TEMPLATE.md).

### Thay đổi (Changed)

- Nâng cấp phiên bản đồng bộ lên `3.0.0` trên `pyproject.toml`, `package.json`, các tệp cấu hình mở rộng, [SKILL.md](SKILL.md), biểu ngữ SVG và mã nguồn [scripts/_vi_types.py](scripts/_vi_types.py).
- Chuẩn hóa đầu vào Unicode `NFC` trong [scripts/_vi_masker.py](scripts/_vi_masker.py) (vẫn băm `sha256` trên bản gốc trong `verify`) và giữ `100%` đồng bộ bộ lọc ngữ nghĩa tại [scripts/_vi_phrase_matcher.py](scripts/_vi_phrase_matcher.py).
- Viết lại toàn bộ ví dụ minh họa tại [references/sentence-craft-and-syntax.md](references/sentence-craft-and-syntax.md) theo ngữ cảnh công việc, bổ sung quy tắc bổ ngữ sau `"cho phép"`, phạm vi phong cách hành chính và đối chiếu Nghị định `30/2020/NĐ-CP`.
- Đồng bộ kiểm tra tự quét lên đủ `11` tệp `.md` trong [.github/workflows/ci.yml](.github/workflows/ci.yml) và miễn cụm tự nhiên `"đi thẳng vào..."` khỏi `VIS-LEX-001` tại [data/grammar.csv](data/grammar.csv).

### Gỡ bỏ (Removed)

- Xóa lệnh `profile`, toàn bộ mã chỉ số hình thức cũ (`MATTR-50`, `do_nen_zlib`, `TTR`, `VoiceArchetype`) và `1.412` nhãn phân loại nội bộ cũ trong [data/vocab.csv](data/vocab.csv).

## [2.8.0] - 2026-11-27

### Thêm mới (Added)

- Thêm tệp [references/sentence-craft-and-syntax.md](references/sentence-craft-and-syntax.md) hướng dẫn sửa lỗi nòng cốt `C–V`, tương hợp từ loại và dấu câu nội tại. Tài liệu cũng bổ sung bốn phép biến đổi câu, năm phép liên kết, chọn từ hai trục và kỹ thuật nghị luận.
- Mở rộng quy tắc `VIS-LEX-001` cùng `33` mục mới trong [data/vocab.csv](data/vocab.csv) (`2.230` mục) để bắt bảy lỗi chính âm và từ rác AI. Nhóm này gồm đuôi *thẳng*, động từ *khóa* trừu tượng, động từ cơ học và cụm dẫn làm màu.
- Bổ sung ngoại lệ ngữ cảnh vật lý, kế toán, y tế và an ninh tại [scripts/_vi_context_and_echo.py](scripts/_vi_context_and_echo.py) cùng bộ kiểm thử tại [tests/test_new_rules.py](tests/test_new_rules.py).

### Thay đổi (Changed)

- Sửa hết cách diễn đạt lặp chữ *thẳng* và động từ *khóa* trừu tượng trong gợi ý sửa lỗi ([scripts/_vi_regex_anchors.py](scripts/_vi_regex_anchors.py), [data/vocab.csv](data/vocab.csv)) và toàn bộ `11` tệp `.md` của kho mã.

## [2.7.0] - 2026-11-27

### Thay đổi (Changed)

- Gỡ bỏ hoàn toàn mức `info` khỏi `55` quy tắc hoạt động trong [data/grammar.csv](data/grammar.csv). Chuyển `13` lỗi cấu trúc rõ sang `error` (`16` quy tắc) và `10` quy tắc ngữ cảnh sang `warning` (`39` quy tắc).
- Mở rộng quy tắc `VIS-FMT-003` (`error`) cho toàn bộ `7` nhóm văn bản để chặn `—`, `--` và cặp dấu ` – ` nối mệnh đề ngoài lời thoại. Giữ nguyên cụm viết hoa (`Bắc – Nam`), cặp đối xứng (`nhập – xuất`) và khoảng số (`7–10`).
- Sửa cơ chế tách lời thoại trong [scripts/_vi_scanner_core.py](scripts/_vi_scanner_core.py) dựa trên văn bản gốc và bổ sung hỗ trợ ký tự đánh dấu `–` tại [scripts/_vi_regex_anchors.py](scripts/_vi_regex_anchors.py). Cập nhật đồng bộ [SKILL.md](SKILL.md), [AGENTS.md](AGENTS.md), [README.md](README.md) và bộ kiểm thử.

## [2.6.0] - 2026-11-27

### Thêm mới (Added)

- Bổ sung quy trình kiểm duyệt 2 bước kèm vòng đọc kiểm tra độc lập `2–3` `subagent` theo vai người đọc tại [SKILL.md](SKILL.md), [AGENTS.md](AGENTS.md) và [references/voice-and-argument-patterns.md](references/voice-and-argument-patterns.md). Mỗi vai chấm bản thảo trên `4` tiêu chí: ngôn ngữ tự nhiên, hiểu nhanh, nhất quán và không thể hiểu sai.
- Thêm trường `next_step` vào đầu ra JSON và dòng nhắc `BƯỚC 2 (BẮT BUỘC)` trong [scripts/vi_scanner.py](scripts/vi_scanner.py). Nhắc nhở này bật khi văn bản đạt `0` lỗi và có từ `300` từ trở lên hoặc thuộc nhóm `audit_report`, `legal`.

## [2.5.0] - 2026-11-26

### Thêm mới (Added)

- Bổ sung `42` mục từ vựng từ khảo sát báo cáo giám sát (`K1–K8`), bộ sách thực hành (`G1–G13`) và cụm `"khoảng trống"` vào [data/vocab.csv](data/vocab.csv) (`2.197` mục).
- Cập nhật `4` quy tắc trong [data/grammar.csv](data/grammar.csv): `VIS-TONE-001` (động từ rút gọn sổ nội bộ), `VIS-TONE-003` (`"trái luật"`, `"sai luật"`), `VIS-TRANS-005` (nhân hóa văn bản, đầu việc) và `VIS-FMT-006` (bật thêm cho `audit_report`).
- Bổ sung cảnh báo đối chiếu cực tính khi thay thế từ vựng phủ định sang `"chưa"` hoặc `"không"` trong `verify_text` ([scripts/_vi_masker.py](scripts/_vi_masker.py) và [scripts/_vi_cli.py](scripts/_vi_cli.py)).
- Tích hợp hướng dẫn `K1–K8` và `G1–G13` (nhịp câu `CV`, `NEEDS_AUTHOR_DECISION`, giải nghĩa viết tắt trên bản ghép, chữ trong ảnh PNG và bỏ đếm số máy móc) vào [SKILL.md](SKILL.md) và `references/`.

## [2.4.0] - 2026-11-20

### Thêm mới (Added)

- Bổ sung `66` cụm từ vựng mới (`61` cụm AI dịch ngầm và `5` cụm dịch đặc tả kỹ thuật) vào [data/vocab.csv](data/vocab.csv) (`2.155` mục) cùng `4` quy tắc (`VIS-TRANS-015`, `VIS-TONE-003`, `VIS-RHET-010`, `VIS-STRUCT-004`) vào [data/grammar.csv](data/grammar.csv) (`55` quy tắc).
- Thêm bộ loại bỏ cảnh báo trùng lặp giữa các quy tắc `deduplicate_overlapping_findings` trong [scripts/_vi_extra_rules.py](scripts/_vi_extra_rules.py) và ngoại lệ nghĩa đen cho 7 ẩn dụ ngắn mới.
- Thêm kiểm tra mật độ đoạn, biến thiên độ dài câu, trùng lặp bảng tóm tắt, trích dẫn cộc lốc và mở đầu cột ghi chú bảng kiểm trong `VIS-STRUCT-002`.
- Tích hợp quy chuẩn báo cáo kiểm toán 3 lớp, khung 5C, chống nói quá/nói nhẹ và 10 quy tắc viết cột ghi chú bảng kiểm vào [references/voice-and-argument-patterns.md](references/voice-and-argument-patterns.md).

### Thay đổi (Changed)

- Viết lại tự nhiên toàn bộ tài liệu giới thiệu chính gồm [README.md](README.md), [SKILL.md](SKILL.md), [AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md) và `references/`. Cập nhật ví dụ trước/sau cùng số liệu đồng bộ lên `v2.4.0`.
- Chuẩn hóa đầu vào: Agent chuyển mọi tệp nguồn sang `TEN_GOC.raw.md` kèm `TEN_GOC.raw.meta.json` trước khi quét. Công cụ chuyển đổi trực tiếp chạy trước, `vision` chỉ dùng khi công cụ thất bại và phải ghi `deterministic=false` cùng `needs_review=true`.
- Vá 4 lỗ hổng chuẩn tối thiểu chung (`VIS-FMT-008`, `VIS-TRANS-012`, `VIS-TRANS-013`, `VIS-TRANS-014`) về `profiles=all` để mọi nhóm đều đạt mức nền tối thiểu.

## [2.3.0] - 2026-11-13

### Thêm mới (Added)

- Thêm chín quy tắc: `VIS-RHET-008`, `VIS-RHET-009`, `VIS-FMT-007`, `VIS-FMT-008`, `VIS-STRUCT-003`, `VIS-TRANS-011`, `VIS-TRANS-012`, `VIS-TRANS-013` và `VIS-TRANS-014`.
- Thêm cột `source_status` cho `grammar.csv` với ba giá trị `verified`, `missing`, `internal`, không tự gán `internal`.
- Bổ sung `references/pattern-bank.md` tổng hợp khuôn câu AI và dịch thô, mở rộng `references/voice-and-argument-patterns.md` với quy trình biên tập và sổ tay giọng văn.
- Phân loại giọng văn sinh thêm `MULTI_READER_ASSURANCE` khi có ít nhất `2` nhãn bằng chứng hoặc cấu trúc phân luồng người đọc.
- Thêm metric đếm nhãn bằng chứng và cấu trúc phân luồng người đọc vào hồ sơ DHDNA.

### Thay đổi (Changed)

- `BUREAUCRATIC_OR_MONOTONE_DRAFT` không còn là mã riêng, nhánh `CLEAN_GENERAL_VIETNAMESE` trả mã này trong `warnings`.
- Đặt giới hạn `8` chữ cho `alt` và nhãn Mermaid, khuyến nghị `2–8` chữ.
- Bổ sung từ vựng AI, `convert` và ngữ cảnh kiểm toán, `vocab.csv` tăng lên `2.089` mục.

### Sửa lỗi (Fixed)

- Tách kiểm tra tiêu đề, `alt` và nhãn Mermaid khỏi các quy tắc văn xuôi để tránh dương tính giả.
- Bổ sung nguồn công khai cho tám rule từng thiếu `source_url`, giữ `missing` cho bốn rule chưa xác định được nguồn.

## [2.2.0] - 2026-11-10

### Thêm mới (Added)

- Bổ sung lệnh `profile` trong [scripts/vi_scanner.py](scripts/vi_scanner.py). Lệnh mới tính 18 chỉ số nhịp câu (`stylometry`), 12 chỉ số nguyên tắc lập luận (`DHDNA v2.0`), phát hiện lệch mẫu số (`ung_vien_lech_mau_so`) và xếp loại 4 kiểu giọng văn chức năng.
- Bổ sung trình đọc tệp Word `.docx` bằng thư viện chuẩn (`zipfile` + `xml.etree.ElementTree`). Người dùng có thể truyền `--ignore-table-cols` để bỏ qua cột trích lục của bên thứ ba và kiểm tra lỗi sót tiêu đề kỳ trước (`template_title_mismatch`).
- Mở rộng `VIS-STRUCT-002` và `VIS-TONE-001` để rà soát nguyên tắc số liệu và bằng chứng. Máy quét phát hiện lỗi gộp mục còn vướng mắc vào tỷ lệ hoàn thành, đóng lỗi bằng hướng dẫn trung gian và dùng bù trừ ròng kết luận khớp đúng. Bộ quét cũng chặn lỗi xác nhận tỷ lệ thiếu `Tử số/Mẫu số` và từ kịch tính hiện trường.
- Bổ sung quy tắc `VIS-TONE-002` bắt họ động từ điều tra/cổ văn (`phát lộ`, `phát giác`, `bại lộ`, `vạch trần`) và mẫu câu kịch tính hóa sự cố hoặc con số (`sập API`, `vỏn vẹn`, `giậm chân tại chỗ`).
- Khái quát hóa khung ngữ pháp dịch từng chữ của `VIS-LEX-001` (`hiện thực + <danh từ>`, `khung + <danh từ>`, `hợp đồng/giao kèo + <danh từ>`) và bổ sung họ lỗi chính tả công sở (`cập nhập`, `sát nhập`, `dậm chân`, `xoay sở`, `xuất sứ`).
- Thêm [references/voice-and-argument-patterns.md](references/voice-and-argument-patterns.md) tổng hợp 4 kiểu giọng văn chức năng, 6 nguyên tắc dẫn số liệu và bảng chuyển ngữ quản trị.

### Thay đổi (Changed)

- Hạ ngưỡng tối đa độ dài câu `VIS-LEN-001` xuống `35` từ (`45` từ với văn bản pháp lý) và quét cả câu trong ô bảng. Cả hai lệnh `scan` và `profile` đều trả mã lỗi `1` ngay khi gặp câu vượt ngưỡng.

### Sửa lỗi (Fixed)

- Gỡ ngưỡng gom cụm ẩn (`>= 3` lần/đoạn) trên các ẩn dụ dịch sát không mơ hồ của `VIS-RHET-002`, `VIS-RHET-003`, `VIS-CLICHE-002` và `VIS-CLICHE-004` để bắt từ lần xuất hiện đầu tiên.
- Thống nhất `2.057` mục từ tại [data/vocab.csv](data/vocab.csv), mở rộng kiểm tra lặp từ sát nhau, tiêu đề dịch từng chữ và chuyển kiểm tra giới hạn mã sang `pytest` tại [tests/test_code_limits.py](tests/test_code_limits.py). Gợi ý `suggestion_vi` nay khớp trực tiếp với từng nhánh biểu thức chính quy, cụm lặp vượt ngưỡng và bộ 3 tính từ khen ngợi.

## [2.1.0] - 2026-11-10

### Thêm mới (Added)

- Tích hợp 100% tập mẫu P0/P1/P2 và 18 chỉ số nhịp câu (`stylometry`) của `viet-humanize` vào báo cáo JSON của [scripts/vi_scanner.py](scripts/vi_scanner.py).
- Mở rộng `SemanticMasker` để quét bên trong bảng Markdown, bảng HTML và chú thích tiếng Việt sau dấu `#` trong cây thư mục (`├──`, `└──`), đồng thời tự che phần tiếng Anh sau thẻ đánh dấu `<a id="english"></a>` trong tài liệu song ngữ.
- Bổ sung bộ nhận diện cụm dịch từng chữ trong tài liệu kỹ thuật (`khung hợp đồng`, `khung vận hành`, `khóa hợp đồng`, `giao kèo dữ liệu`, `khung chạy sẵn`, `hiện thực lớp`). Máy quét kiểm tra thêm lỗi xoay vòng động từ đầu cột bảng (`VIS-FMT-005`), thuộc tính `alt` ảnh nhồi từ khóa, chú thích cây thư mục quá `10` từ, hộp HTML `01` đến `04` trùng lặp và bọc dấu nháy ngược quanh từ tiếng Việt thường (`VIS-STRUCT-002`).

## [2.0.0] - 2026-11-10

### Thêm mới (Added)

- Chuẩn hóa repo thành gói kỹ năng đa nền tảng (`SKILL.md`, `AGENTS.md`, `package.json`, `.claude-plugin/`, `.cursor-plugin/`, `evals/evals.json`).
- Mở rộng công cụ [scripts/vi_scanner.py](scripts/vi_scanner.py) lên 30 quy tắc chia thành 6 nhóm (`VIS-AI`, `VIS-RHET`, `VIS-FMT`, `VIS-TRANS`, `VIS-CLICHE` cùng nhóm `VIS-LEX`, `VIS-TONE`, `VIS-STRUCT`).
- Hỗ trợ 7 nhóm văn bản (`general`, `audit_report`, `academic`, `legal`, `marketing`, `social_media`, `translation`) với chế độ quét mặc định `--profile all` xuất đủ 100% tín hiệu kèm danh sách nhóm áp dụng và nhóm không áp dụng.
- Bổ sung bộ tách riêng vùng không quét (`SemanticMasker`) giữ nguyên tọa độ dòng và cột cho khối code, đoạn mã ngắn trong câu, đường dẫn liên kết và câu trích dẫn trong ngoặc kép.
- Bổ sung lệnh `verify` đối chiếu 6 nhóm dữ kiện gốc (số liệu, phủ định, điều kiện, mức chắc chắn, đường dẫn và nguồn trích dẫn) cùng lệnh `check-maintenance` nhắc lịch rà soát từ mượn định kỳ.
- Thiết lập quy trình kiểm thử tự động [ci.yml](.github/workflows/ci.yml) trên Ubuntu, macOS và Windows cùng bộ hơn 100 mẫu kiểm thử độc lập tại [tests/test_vi_scanner.py](tests/test_vi_scanner.py).

### Thay đổi (Changed)

- Gỡ bỏ toàn bộ hằng số ghi cố định theo dự án riêng lẻ, chỉ duy trì hai tập từ tiếng Anh đã quen dùng (`UNIVERSAL_NATURALIZED_LOANWORDS` và `WORKPLACE_TECH_LOANWORDS`) kèm cơ chế nạp quy tắc ngoài qua `--custom-rules`.
- Viết lại toàn bộ biểu thức chính quy theo hướng khớp một lượt, ngăn lỗi treo máy trên văn bản dài.
