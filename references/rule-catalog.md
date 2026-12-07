# Danh mục 56 quy tắc trong `scripts/vi_scanner.py`

Bảng tra cứu nhanh 56 mã quy tắc thuộc 6 nhóm khi đọc kết quả JSON từ lệnh `python scripts/vi_scanner.py scan`.

## Nhóm 1: Rào đón và dàn dựng kiểu chatbot (`AI_META_AND_STAGING`)

| Mã quy tắc | Mức | Dấu hiệu nhận diện | Cách viết lại tự nhiên |
| :--- | :---: | :--- | :--- |
| `VIS-AI-001` | `error` | Câu rào đón hoặc nịnh người dùng của chatbot (`Chắc chắn rồi! Dưới đây là`, `Một câu hỏi rất hay`, `Hy vọng thông tin này hữu ích`, `Là một mô hình ngôn ngữ`) hoặc hộp răn đe pháp lý tự phát. | Cắt bỏ hoàn toàn câu giao tiếp với người nhập lệnh và hộp giảng đạo lý thừa, vào trực tiếp thông tin chính. |
| `VIS-AI-002` | `error` | Chỗ trống chưa điền (`TODO`, `TBD`, `FIXME`, `[Điền tên...]`, `[Chèn...]`, `[TBA]`, `[cần bổ sung]`, `[chờ số liệu]`, `[cập nhật sau]`, `[tên đơn vị]`, `[số liệu]`, `???`) hoặc đuôi theo dõi (`utm_source=chatgpt.com`). | Điền thông tin thật, xóa thẻ giữ chỗ hoặc xóa phần đuôi theo dõi trong đường dẫn. |
| `VIS-AI-003` | `warning` | Mở bài chung chung sáo rỗng (`Trong bối cảnh... ngày càng phát triển`). | Mở trực tiếp bằng sự kiện, con số hoặc vấn đề thực tế của chủ thể. |
| `VIS-AI-004` | `error` | Câu dẫn dắt vòng vo (`Hãy cùng khám phá...`, `Câu hỏi đặt ra là... Câu trả lời là`, `Đó mới là điều quan trọng`, `thành thật mà nói`, `nói thẳng ra`, `điều thú vị là`, `mấu chốt nằm ở chỗ`). | Nêu rõ luận điểm hoặc số liệu ngay từ câu đầu. |
| `VIS-AI-005` | `warning` | Đoạn kết hứa hẹn tương lai chung chung (`Tóm lại... hứa hẹn mở ra kỷ nguyên mới`, `Dù đối mặt thách thức... vẫn vươn lên`). | Kết bằng kết luận giới hạn trong bằng chứng hoặc bước hành động cụ thể. |
| `VIS-AI-006` | `error` | Mở bài bắt người đọc hình dung tình huống giả (`Hãy thử tưởng tượng...`, `Hãy hình dung...`) thay vì vào trực tiếp dữ kiện. | Mở đầu trực tiếp bằng cơ chế vận hành, số liệu hoặc kết quả thực tế. |
| `VIS-AI-007` | `error` | Câu điều kiện gom mọi nhóm người đọc (`Dù bạn là A, B hay C, bạn đều...`) không bổ sung thông tin thực chất. | Nêu rõ chức năng cụ thể theo từng vai trò hoặc phạm vi sử dụng. |

## Nhóm 2: Phóng đại và ẩn dụ văn mẫu (`AI_RHETORICAL_INFLATION`)

| Mã quy tắc | Mức | Dấu hiệu nhận diện | Cách viết lại tự nhiên |
| :--- | :---: | :--- | :--- |
| `VIS-RHET-001` | `warning` | Cấu trúc `Không chỉ (đơn thuần) là X, mà (còn) là Y`, `Không phải vì X mà vì Y` hoặc lặp từ 3 lần các cụm phủ định bắc cầu (`chưa đồng nghĩa với`, `không có nghĩa là`). | Viết thành câu khẳng định nêu rõ chức năng hoặc kết quả. |
| `VIS-RHET-002` | `warning` | Lời khen phóng đại (`đóng vai trò then chốt`, `bước ngoặt lịch sử`, `minh chứng sống động`, `qua đó khẳng định`, `bứt phá ngoạn mục`, `sắc lẹm`, `sự thật phũ phàng`). | Bỏ tính từ tán dương hoặc cụm giật gân, để số liệu và sự kiện tự thể hiện mức độ. |
| `VIS-RHET-003` | `warning` | Ẩn dụ dịch từng chữ từ tiếng Anh của AI (`tấm thảm đa sắc`, `bức tranh toàn cảnh`, `ngọn hải đăng dẫn đường`, `kim chỉ nam`, `viên đá tảng`, `lặn sâu vào`, `đòn bẩy`, `con dao hai lưỡi`, `gói trọn`, `soi chiếu`). | Gọi đúng tên sự vật, rủi ro hoặc phạm vi công việc thực tế. |
| `VIS-RHET-004` | `error` | Ghép gượng hai vế không cùng trục đo (`Từ những A cho đến các B, tất cả đều...`). | Liệt kê cụ thể các bộ phận thực sự liên quan. |
| `VIS-RHET-005` | `warning` | Mượn uy tín không tên (`Các chuyên gia cho rằng`, `Nhiều nghiên cứu chỉ ra rằng`) mà không kèm trích dẫn ngay sau. | Ghi rõ tên tác giả, năm xuất bản hoặc bỏ vế mượn lời nếu câu sau đã có dữ kiện. |
| `VIS-RHET-006` | `warning` | Khung nâng tầm nhận định thiếu bằng chứng (`Hơn cả một X, đây là Y`, `Không phải X, mà chính là Y`). | Mô tả trực tiếp đầu ra hoặc tác nghiệp thực tế của công cụ. |
| `VIS-RHET-007` | `warning` | Cấu trúc tạo kịch tính giả (`Tưởng chừng..., nhưng...`, `Thoạt nhìn..., song...`) lặp lại dày đặc trong văn bản. | Ghi rõ quy mô lỗi, số bản ghi ảnh hưởng và bước xử lý cần làm. |
| `VIS-RHET-008` | `warning` | Khung đính chính (`Thay vì chỉ dựa vào X...`, `Điều này quan trọng vì...`) không kèm số liệu đối chiếu. | Bỏ vế đính chính hiển nhiên, giữ số liệu so sánh hai phương án. |
| `VIS-RHET-009` | `error` | Lập luận ba phải, khen nịnh người đọc hoặc khoe được báo chí nhắc tới thay cho bằng chứng. | Chọn một kết luận, nêu tiêu chí phân ranh và dẫn nguồn báo chí cụ thể. |
| `VIS-RHET-010` | `warning` | Tự dựng ý kiến phản đối giả định (`Nhiều người có thể cho rằng...`, `Điều này không có nghĩa là...`) hoặc câu triết lý sáo (`là ngôn ngữ của`). | Bỏ ý kiến giả định và câu triết lý sáo. Nêu rõ số liệu đối chiếu và điều kiện thực tế. |

## Nhóm 3: Định dạng và nhịp đoạn máy móc (`AI_STRUCTURAL_AND_FORMATTING`)

| Mã quy tắc | Mức | Dấu hiệu nhận diện | Cách viết lại tự nhiên |
| :--- | :---: | :--- | :--- |
| `VIS-FMT-001` | `warning` | Từ 3 dòng danh sách liên tiếp hoặc từ 5 mục chiếm từ 80% đóng khuôn nhãn in đậm đầu dòng (loại trừ bảng thuật ngữ, thẻ phát hiện kiểm toán 3–7 trường hoặc `Bên A/Bên B`). | Bỏ nhãn giả đầu dòng, viết thành câu hoàn chỉnh hoặc gộp gọn các ý cùng loại. |
| `VIS-FMT-002` | `warning` | Đặt quá nhiều từ nối sách vở đầu câu (`Hơn nữa,`, `Thêm vào đó,`, `Bên cạnh đó,`, `Ngoài ra,`) từ 3 lần trong một đoạn. | Mở câu bằng chủ thể thực hiện hành động hoặc nối nhân quả trực tiếp. |
| `VIS-FMT-003` | `error` | Dùng dấu gạch ngang dài (`—`, `--`), gạch ngang nối mệnh đề (` – `) hoặc dấu chấm phẩy (`;`) kiểu tiếng Anh trên cả 7 nhóm. | Thay bằng dấu phẩy, dấu hai chấm, ngoặc đơn hoặc tách câu ngắn. |
| `VIS-FMT-004` | `error` | Xếp chồng 3 tính từ khen ngợi theo nhịp văn mẫu (`nhanh chóng, chính xác và hiệu quả`, `chạy mượt mà trên cả`). | Thay bằng chỉ tiêu định lượng cụ thể (thời gian, số lượng, tỷ lệ lỗi). |
| `VIS-FMT-005` | `warning` | Từ 4 đoạn liên tiếp có độ dài quá đều (`CV < 0,15`) hoặc 3 câu liền nhau mở đầu cùng một từ (trừ dòng bảng và mục `Bước/Phần/Điều`). Nhận diện cả lỗi xoay vòng động từ đồng nghĩa đầu cột bảng để lách máy quét. | Chia đoạn theo ý thực tế, đổi chủ ngữ mở câu tự nhiên và bỏ động từ dẫn đầu trong ô bảng kỹ thuật. |
| `VIS-FMT-006` | `error` | Chuỗi từ 3 câu cực ngắn liên tiếp dưới `6` từ mỗi câu dùng như khẩu hiệu (`Không ngoại lệ. Không trì hoãn. Không thỏa hiệp.`) hoặc câu cụt thiếu chủ ngữ dùng để tăng biến thiên độ dài câu (`CV`) trong `audit_report` (`"Nổi lên ba tồn tại."`). | Gộp hoặc viết thành câu `7–10` từ đủ chủ ngữ, vị ngữ, hành động và thời hạn rõ ràng. |
| `VIS-FMT-007` | `warning` | Vế bình luận nối sau dấu phẩy (`..., từ đó khẳng định`, `..., góp phần thúc đẩy`) không bổ sung dữ kiện mới. | Chấm câu ngay sau dữ kiện hoặc thay vế nối bằng số liệu mới. |
| `VIS-FMT-008` | `error` | Câu hỏi tu từ ngắn tự hỏi tự đáp (`Và phần tuyệt vời nhất?`, `Kết quả?`) đi cùng chuỗi câu cụt. | Bỏ câu hỏi tu từ và nối trực tiếp hai mệnh đề thành câu đủ chủ ngữ, vị ngữ. |

## Nhóm 4: Dịch từng chữ từ tiếng Anh (`TRANSLATIONESE_EN_VI`)

| Mã quy tắc | Mức | Dấu hiệu nhận diện | Cách viết lại tự nhiên |
| :--- | :---: | :--- | :--- |
| `VIS-TRANS-001` | `warning` | Câu bị động dịch từng chữ từ tiếng Anh (`được/bị + V + bởi`, `được CMake tự động tải`, `đều được thiết kế bằng`, `được đọc/ghi ra`). | Đưa tác nhân lên đầu câu làm chủ ngữ chủ động hoặc dùng động từ trực tiếp. |
| `VIS-TRANS-002` | `warning` | Lặp lại dày đặc chữ `được` trước động từ trung tính (`được thực hiện`, `được sử dụng`, `được tiến hành`) từ 3 lần trong đoạn. | Bổ sung chủ thể thực hiện hoặc chuyển sang cấu trúc Đề - Thuyết tự nhiên. |
| `VIS-TRANS-003` | `warning` | Danh từ hóa nặng nề (`sự/việc + động từ + của + chủ thể`) lặp từ 2 lần trong đoạn. | Chuyển danh từ hóa trở lại thành động từ của chủ thể. |
| `VIS-TRANS-004` | `warning` | Lặp cụm `một cách + tính từ` dịch từ trạng từ đuôi `-ly` tiếng Anh từ 2 lần trong đoạn. | Dùng trạng từ ngắn trực tiếp (`tăng mạnh` thay cho `tăng một cách đáng kể`). |
| `VIS-TRANS-005` | `warning` | Chủ ngữ giả (`Nó là cần thiết để`), đại từ dịch thô (`nơi mà`, `điều mà`), nhân hóa văn bản hoặc đầu việc (`"Báo cáo lưu ý..."`, `"đầu việc tự ghi..."`, `bảng tính vô tình bỏ quên`) hoặc lặp `vẫn... vẫn`. Bao gồm cả đuôi kể công phủ định (`và không cần cài thêm...`), cụm `hỗ trợ + động từ` và bổ ngữ đặt sai chỗ (`báo mất kết nối nhầm`). | Nêu chủ ngữ thật chỉ người hoặc đơn vị, không gán tâm lý cho tài liệu vô tri, dùng động từ trực tiếp và đặt bổ ngữ đúng trật tự tiếng Việt. |
| `VIS-TRANS-006` | `warning` | Chuỗi ba quan hệ sở hữu nối tiếp (`của... của... của...`) làm câu nặng và khó tách thành phần. | Đưa đơn vị sở hữu lên làm chủ ngữ hoặc bỏ bớt chữ `của` trung gian. |
| `VIS-TRANS-007` | `warning` | Lặp lại dày đặc cặp quan hệ từ (`mặc dù... nhưng`, `bởi vì... nên`) làm nhịp câu nặng nề. | Giữ lại vế đối lập hoặc nhân quả bằng một liên từ gọn ở mệnh đề sau. |
| `VIS-TRANS-008` | `error` | Dùng `đến từ` để chỉ nguồn gốc trừu tượng theo cú pháp tiếng Anh (`giải pháp đến từ nhóm vận hành`). | Đổi sang `của`, `do` hoặc đặt nhóm thực hiện làm chủ ngữ trực tiếp. |
| `VIS-TRANS-009` | `warning` | Lặp hai từ chỉ vị trí trong cùng một cụm (`nằm trong... bên trong`, `bên trong... ở trong`). | Thay một vế bằng quan hệ thuộc tính (`của`, `thuộc`) hoặc ghi rõ đường dẫn. |
| `VIS-TRANS-010` | `warning` | Lặp lại dày đặc cụm `mang tính + danh/tính từ` (`mang tính chiến lược`, `mang tính định hướng`) làm câu trừu tượng. | Đổi sang động từ hoặc tính từ cụ thể gắn với số lượng và mốc thời gian. |
| `VIS-TRANS-011` | `warning` | Gán `bị/được` cho động từ trung tính (`bị đặt xong`, `bị đóng lại`) hoặc bị động truyền tin (`được tin là`, `được công nhận rằng`). | Bỏ `bị/được` với động từ trung tính và dùng chủ thể khái quát cho câu truyền tin. |
| `VIS-TRANS-012` | `warning` | Cụm cú pháp Trung Hoa dịch cứng (`đem... giao cho`, `cho ai + V`, `đối với... mà nói`, `bị do...`). | Đảo động từ lên trước, bỏ mẫu rào đón và dùng cấu trúc phân công chủ động. |
| `VIS-TRANS-013` | `error` | Trợ từ `đích/địa/đắc`, đảo định ngữ và bổ ngữ xu hướng còn sót từ bản `convert` Trung–Việt. | Xóa trợ từ, đưa danh từ chính lên trước và viết lại bổ ngữ theo tiếng Việt. |
| `VIS-TRANS-014` | `warning` | Câu dài dồn động từ xuống cuối theo trật tự SOV Nhật–Hàn, chỉ hướng dẫn rà thủ công. | Tách câu hoặc đưa động từ chính lên đầu vế. |
| `VIS-TRANS-015` | `warning` | Dùng danh từ trừu tượng ghép dịch từ `discipline`, `guardrails`, `gate` hoặc `alert` (`kỷ luật...`, `hàng rào...`, `cổng kiểm soát`, `cảnh báo pháp lý`). | Thay bằng `nguyên tắc`, `giới hạn kiểm soát`, `bước kiểm tra`, `lưu ý pháp lý` hoặc nêu rõ rủi ro cần xử lý. |

## Nhóm 5: Sáo ngữ hành chính và câu khách (`BUREAUCRATIC_AND_SEO_CLICHE`)

| Mã quy tắc | Mức | Dấu hiệu nhận diện | Cách viết lại tự nhiên |
| :--- | :---: | :--- | :--- |
| `VIS-CLICHE-001` | `warning` | Khẩu hiệu hành chính hoặc kiến nghị thiếu đầu ra (`đẩy mạnh công tác tuyên truyền`, `cần đẩy nhanh tiến độ`, `không lượng hóa được`). | Ghi rõ ai làm việc gì, sản phẩm bàn giao là gì và thời hạn hoàn thành. |
| `VIS-CLICHE-002` | `error` | Né động từ `là`, `có`, nhét động từ rỗng (`đóng vai trò như là một`, `thực hiện kiểm tra`) hoặc gắn tính từ quảng cáo rỗng (`cảnh báo thông minh`, `bảng trực quan`, `giao diện mượt`). | Dùng trực tiếp động từ `là`, `có`, động từ hành động chính (`kiểm tra`) và mô tả cơ chế thật. |
| `VIS-CLICHE-003` | `error` | Ghép thừa hai từ trùng nghĩa (`hoàn toàn tuyệt đối`, `tương lai sắp tới`, `nguyên nhân chính cốt lõi`, `phối hợp cùng nhau`). Ngoài ra, mức `warning` rà đuôi tăng cường rỗng sau động từ (`ngay`, `lập tức`, `tức thì`, `triệt để`, `dứt điểm`, `tận gốc`, `quyết liệt`, `mạnh tay`), cụm `+ ngay`, vị trí thừa như `ngay tại tiêu đề` và chữ `chặt` đứng lẻ ngoài `chặt chẽ`, nghĩa vật lý hay kinh tế vĩ mô. | Giữ lại một từ mang nghĩa chính xác nhất, xóa phó từ tăng cường rỗng khi câu đã đủ mốc hạn hoặc cơ chế, và viết đủ `chặt chẽ` khi cần nhấn mức độ kiểm soát. |
| `VIS-CLICHE-004` | `warning` | Mở bài câu khách kiểu SEO, lời mời gọi kiểu quảng cáo (`chạy thử ngay`, `trải nghiệm ngay`) hoặc câu chốt một dòng giật gân (`Bạn đã bao giờ tự hỏi`, `Tất tần tật những điều bạn cần biết`). | Giới thiệu trực diện nội dung tài liệu mà không mồi tương tác giả tạo. |
| `VIS-CLICHE-005` | `warning` | Chồng từ 2 lớp từ rào đón trở lên (`có thể có khả năng sẽ`, `dường như có vẻ như là`, `một cách nào đó`). | Chỉ giữ một từ tình thái phản ánh đúng mức chắc chắn của bằng chứng (`có thể`). |

## Nhóm 6: Giọng văn thực tế và trình bày bảng (`VOICE_AND_STRUCTURE`)

| Mã quy tắc | Mức | Dấu hiệu nhận diện | Cách viết lại tự nhiên |
| :--- | :---: | :--- | :--- |
| `VIS-LEX-001` | `warning` | Dùng sai nghĩa từ Hán - Việt (`thực chứng`, `yếu điểm`, `miễn trừ`, `chuẩn mực`) hoặc sai chính tả (`sồn sã`, `chỉnh chu`, `cập nhập`, `khuyên góp`, `bất chắc`). Nhận diện cả khung dịch từng chữ (`khung + <danh từ>`, `hiện thực + <danh từ>`, `chặn cứng`), `"khoảng trống"` trừu tượng, rác AI (`nói thẳng`, `ghi nhận thẳng`, `nhìn thẳng vào vấn đề`, `khóa số liệu`, `neo/nén/siết/đóng khung/bóc tách`; giữ ngoại lệ `đi thẳng vào vấn đề/nội dung`) và từ dịch máy Hán - Việt thô. | Dùng đúng từ chuẩn (`dựa trên bằng chứng`, `điểm yếu`, `chỉn chu`, `quyên góp`, `bất trắc`, phần còn thiếu), bỏ chữ `thẳng` dư thừa và đổi sang động từ tự nhiên (`xác định rõ`, `phân tích`, `rút gọn`). |
| `VIS-LEX-002` | `warning` | Dịch ngược từ tiếng Anh đã quen dùng (`thư điện tử`, `yêu cầu kéo`, `trang mạng`), chêm tiếng Anh tùy tiện (`booking lịch`, `workaround`) hoặc bê nguyên mã bảng, công thức kỹ thuật vào văn xuôi. | Giữ nguyên từ đã quen dùng (`email`, `pull request`, `web`, `placeholder`), diễn đạt bằng tiếng Việt cho từ chêm tùy tiện và giải thích thuật ngữ theo ngôn ngữ nghiệp vụ. |
| `VIS-TONE-001` | `warning` | Chào sồn sã (`Anh X ơi,`), dùng khẩu ngữ suồng sã (`rủi ro sát sườn`, `cố bấm nút`, `trực chiến 24/7`, `tử huyệt`), từ rút gọn sổ ghi chú (`rà`, `trình duyệt` dạng động từ, `chốt`, `vướng`, `hạn gửi`, `tiến độ thật`), `chuẩn chỉnh`, tự khoe xếp loại hoặc khen xã giao. Chữ `gắt` đứng lẻ cũng bị gắn cờ ngoài `12` từ ghép cố định và chủ ngữ cảm giác vật lý (không nhận chữ `vị` đứng lẻ). | Giữ giọng điềm tĩnh, mở rộng động từ đầy đủ (`rà soát`, `trình phê duyệt`, `xác định`, `vướng mắc`, `thời hạn phát hành`, `đúng chuẩn`), bỏ câu tự khen và thay `gắt` đứng lẻ bằng `nghiêm ngặt` hoặc `nghiêm khắc`. |
| `VIS-TONE-002` | `warning` | Bê động từ điều tra hình sự, cổ văn hoặc báo chí (`phát lộ`, `phát giác`, `bại lộ`, `vạch trần`, `phơi bày`, `hé lộ`) vào báo cáo, dữ liệu kỹ thuật. Chặn cả cụm kịch tính hóa sự cố hoặc con số (`sập API`, `gây tê liệt`, `khủng hoảng hệ thống`, `vỏn vẹn`, `giậm chân tại chỗ`). | Dùng động từ trung tính (`phát hiện`, `ghi nhận`, `bộc lộ`), mô tả đúng hiện tượng kỹ thuật (`mất kết nối`, `giữ nguyên ở mức`) và bỏ từ bình phẩm số liệu. |
| `VIS-TONE-003` | `warning` | Khẳng định tuyệt đối (`lỗi thời so với pháp luật`, `trái với pháp luật`, `trái luật`, `sai luật`, `đối chiếu 100%`) hoặc quy kết động cơ (`cố tình che giấu`, `thiếu trách nhiệm`) vượt quá bằng chứng. | Nêu rõ văn bản hiệu lực, cỡ mẫu kiểm tra và ngoại lệ đã xác minh, hoặc dùng diễn đạt thận trọng (`chưa phù hợp với quy định`). |
| `VIS-STRUCT-001` | `warning` | Tự thuyết minh bố cục hoặc tài liệu (`Để tránh trùng lặp...`, `Bảng dưới đây trình bày...`, `Tài liệu X mô tả chi tiết...`, `ghi lại lý do chọn`), lộ nhãn dàn ý (`Điểm nghẽn:`, `Bước ngoặt tư duy:`) hoặc đếm tuần tự né máy quét. | Xóa câu giải thích bố cục và nhãn dàn ý, nối trực tiếp mạch nội dung hoặc gộp liên kết vào danh sách. |
| `VIS-STRUCT-002` | `warning` | Ký tự ẩn, chồng dấu `****`, lỗi `#REF!`, mũi tên `->`, emoji trang trí và số phần trăm dùng dấu chấm (`59.9%`). Bao gồm tiêu đề nhảy cấp hay rỗng xếp chồng và nhãn ngắn ở `audit_report`. Rà ô bảng trống ở mọi chế độ, còn thiếu đơn vị, thiếu kỳ hay dấu `+` biến động khi chạy ở `audit_report` và Phụ lục La Mã ở `legal`. Ngoài ra rà biểu đồ định lượng thiếu chú thích hoặc nguồn, dẫn chiếu bảng biểu không khớp, danh sách đơn lẻ hoặc lẫn dấu câu. Trên `--profile all`, `--profile audit_report`, `--audience executive` và `--audience public`, công cụ mặc định chặn mọi mã theo dõi nội bộ (dạng ghép 2 tầng hoặc mã đệm `0`) ở cả văn xuôi lẫn mọi cột bảng. Ngoại lệ chỉ áp dụng cho quy chuẩn công khai hoặc mã được người dùng cho phép tường minh qua `--allow-codes`, `--allow-code-prefixes` hay `--ignore-table-cols`. Trình đọc `.docx` chuyển văn bản, kiểu `Heading 1–6` và bảng (kể cả bảng bố cục không viền Nghị định 30). Các thẻ `<w:drawing>`, `<c:chart>`, `<w:numPr>` và `<w:b/>` bị bỏ qua nên kiểm tra biểu đồ và danh sách chỉ chạy trên Markdown. | Chuẩn hóa dấu phẩy thập phân, đặt tiêu đề kết quả kèm phạm vi và khử từ lặp. Ghi đủ đơn vị, kỳ dữ liệu, dấu `+` cho biến động dương và dẫn chiếu hai chiều bảng biểu. Bổ sung chú thích đánh số kèm dòng nguồn cạnh biểu đồ định lượng, thống nhất danh sách và diễn đạt mã nội bộ bằng tiếng Việt. |
| `VIS-STRUCT-003` | `warning` | Lộ trình giả `G1–G4`, bảng giải thích điều hiển nhiên hoặc kịch bản hù dọa rủi ro, chỉ gắn cờ để rà thủ công. | Xóa bảng sáo rỗng, thay bằng mốc kiểm chứng hoặc điều kiện cụ thể. |
| `VIS-STRUCT-004` | `warning` | Lọt mã theo dõi hồ sơ nội bộ (`EV-xx`, `WP-xx`, `CL-xx`, `GAP-xx`), vết gạch bỏ Markdown còn sót (`~~...~~`) hoặc lời tự kể thay thế phương án cũ trong văn bản gửi ngoài. | Gỡ mã nội bộ, xóa đoạn gạch bỏ nháp `~~...~~`, dẫn tên biên bản kiểm chứng thực tế và bỏ lời tự kể quá trình soạn thảo. |
| `VIS-STRUCT-005` | `warning` | Viết hoa `Điểm`, `Khoản` giữa câu hoặc trong ngoặc đơn, hay viết thường `phần`, `chương`, `mục`, `tiểu mục`, `điều` trước tên văn bản cụ thể. | Chỉ viết hoa `Điểm`, `Khoản` đầu câu hay đầu dòng. Giữa câu viết thường `điểm`, `khoản` và viết hoa `Phần`, `Chương`, `Mục`, `Tiểu mục`, `Điều`. |
| `VIS-LEN-001` | `error` | Câu văn xuôi hoặc câu trong ô bảng dài quá `35` từ (`45` từ với văn bản pháp lý), báo lỗi trên `scan` và `score`. Bắt cả câu từ `28` từ nối từ `6` vế dấu phẩy hoặc mở đầu vòng vo (`Việc ...`, `Thông qua việc...`, `Liên quan đến vấn đề...`, `với mục đích nhằm`). Trọng số phạt lũy tiến từ `1,0` lên tới `2,5` theo số từ vượt ngưỡng. | Cắt bỏ cụm mở đầu vòng vo và chuyển danh sách dài sang gạch đầu dòng. Tách câu dài thành `2` đến `3` câu ngắn độc lập (`15` đến `25` từ mỗi câu), mỗi câu một chủ thể và một động từ chính. |
## Nguồn, độ mạnh và ngoại lệ

Bảng dưới đây ghi rõ trạng thái nguồn cho 24 quy tắc từng thiếu nguồn hoặc mới bổ sung. `source_status=verified` nghĩa là có nguồn công khai. `source_status=missing` nghĩa là chưa xác định được nguồn và không tự gán `internal`.

| STT | Mã quy tắc | `source_status` | `evidence_strength` | Ngoại lệ chính |
| :---: | :--- | :---: | :---: | :--- |
| 1 | `VIS-AI-006` | `verified` | `medium` | profile:marketing, profile:social_media, literal_guided_visualization |
| 2 | `VIS-AI-007` | `verified` | `medium` | profile:marketing, profile:social_media, quoted_speech |
| 3 | `VIS-RHET-006` | `verified` | `medium` | literal_comparison, quoted_speech |
| 4 | `VIS-RHET-007` | `verified` | `medium` | genuine_contrast, quoted_speech |
| 5 | `VIS-RHET-008` | `verified` | `strong` | so_lieu_doi_chieu, profile:legal |
| 6 | `VIS-RHET-009` | `verified` | `medium` | profile:marketing |
| 7 | `VIS-RHET-010` | `verified` | `strong` | direct_quotes, quoted_speech |
| 8 | `VIS-FMT-006` | `verified` | `medium` | headings, dialogue, poetry, code_block |
| 9 | `VIS-FMT-007` | `verified` | `medium` | so_lieu_moi_sau_phay, profile:marketing |
| 10 | `VIS-FMT-008` | `verified` | `medium` | direct_quotes, code_block |
| 11 | `VIS-STRUCT-003` | `verified` | `medium` | profile:legal, profile:audit_report, code_block |
| 12 | `VIS-STRUCT-004` | `verified` | `medium` | internal_workpaper, code_block |
| 13 | `VIS-TONE-003` | `verified` | `strong` | direct_quotes, court_judgment |
| 14 | `VIS-TRANS-006` | `verified` | `medium` | legal_chain_of_title, formal_organization_name |
| 15 | `VIS-TRANS-007` | `verified` | `medium` | emphatic_spoken_style, quoted_speech |
| 16 | `VIS-TRANS-008` | `verified` | `medium` | literal_arrival_or_delivery |
| 17 | `VIS-TRANS-009` | `missing` | `medium` | nested_physical_location_required |
| 18 | `VIS-TRANS-010` | `missing` | `medium` | legal_term_of_art, academic_classification |
| 19 | `VIS-TRANS-011` | `verified` | `strong` | profile:legal, profile:audit_report, legal_standard |
| 20 | `VIS-TRANS-012` | `verified` | `medium` | direct_quotes |
| 21 | `VIS-TRANS-013` | `missing` | `medium` | direct_quotes |
| 22 | `VIS-TRANS-014` | `missing` | `medium` | code_block |
| 23 | `VIS-TRANS-015` | `verified` | `strong` | direct_quotes, code_block |
| 24 | `VIS-STRUCT-005` | `missing` | `medium` | code_block, direct_quotes |

Toàn bộ 56 quy tắc hiện có 51 quy tắc `verified` và 5 quy tắc `missing`. Không quy tắc nào được gán `internal` khi chưa có xác nhận nguồn nội bộ thật.

## Bảng dương tính giả cho người đọc

| Nhóm rule | Ngữ cảnh không nên gắn cờ | Cách giảm thiểu |
| :--- | :--- | :--- |
| `VIS-AI-001..005` | Trích dẫn nguyên văn trong ngoặc kép hoặc khối mã. | Che vùng trích dẫn trước khi quét. |
| `VIS-RHET-002..005` | Câu mô tả sự kiện lịch sử có số liệu và nguồn cụ thể. | Kiểm tra số liệu và tên nguồn trong cùng câu. |
| `VIS-FMT-002..003` | Dòng hội thoại văn học hoặc bảng so sánh nhiều cột. | Bỏ qua dòng hội thoại và dòng bảng. |
| `VIS-TRANS-002..003` | Văn bản pháp lý, kiểm toán hoặc khoa học dùng bị động quy ước. | Áp dụng ngoại lệ cho `profile:legal` và `profile:audit_report`. |
| `VIS-CLICHE-001` | Chỉ thị hành chính hợp pháp có chủ thể và thời hạn. | Bỏ qua cờ khi `profile:legal`. |
| `VIS-TONE-001..002` | Trích dẫn phát ngôn trực tiếp của người khác. | Che ngoặc kép trước khi quét. |
| `VIS-LEX-001` | Từ Hán – Việt dùng đúng nghĩa trong ngữ cảnh chuyên môn. | Dùng danh sách ngoại lệ ngữ cảnh. |
| `VIS-STRUCT-002` | `alt` mô tả đúng tên hình, tối đa `8` chữ. | Chỉ gắn cờ khi vượt ngưỡng hoặc có khẩu hiệu. |

## Nguồn tham chiếu

- Wikipedia: Signs of AI writing.
- Humanizer, quy tắc biên tập văn AI.
- Kobak và cộng sự, nghiên cứu từ vựng dư thừa.
- ViDetect, bộ dữ liệu văn bản tiếng Việt.
- Cao Xuân Hạo, công trình về cấu trúc Đề–Thuyết và dịch thuật.
- Nghị định 30/2020/NĐ-CP về thể thức văn bản hành chính.
- Vale và write-good, triết lý kiểm lỗi văn xuôi.

Nhật ký 19 truy vấn và danh mục tài liệu tham khảo đầy đủ nằm trong `raw/`, không thuộc phạm vi skill. Kết quả so sánh ban đầu và đề xuất trong tài liệu khảo sát là dữ liệu lịch sử, không phải cam kết chất lượng hiện tại.
