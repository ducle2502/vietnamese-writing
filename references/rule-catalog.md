# Danh mục 59 quy tắc trong `scripts/vi_scanner.py`

Bảng tra cứu nhanh 59 mã quy tắc thuộc 6 nhóm khi đọc kết quả JSON từ lệnh `python scripts/vi_scanner.py scan`.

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
| `VIS-RHET-003` | `error` | Thành ngữ tiếng Anh dịch thô, ẩn dụ sáo rỗng (`tấm thảm đa sắc`, `bức tranh toàn cảnh`, `ngọn hải đăng`, `viên đạn bạc`, `nút cổ chai`, `vắng bóng`, `vắng mặt`, `vắng`) hoặc ghép `động từ + gọn` (`cắt gọn`, `viết gọn`, `chốt gọn`, `tóm gọn`), chỉ miễn ngữ cảnh nghĩa đen chuyên ngành hẹp hay thao tác đồ vật. | Gọi đúng tên sự vật, rủi ro hoặc phạm vi công việc thực tế. |
| `VIS-RHET-004` | `error` | Ghép gượng hai vế không cùng trục đo (`Từ những A cho đến các B, tất cả đều...`). | Liệt kê cụ thể các bộ phận thực sự liên quan. |
| `VIS-RHET-005` | `warning` | Mượn uy tín không tên (`Các chuyên gia cho rằng`, `Nhiều nghiên cứu chỉ ra rằng`) mà không kèm trích dẫn ngay sau. | Ghi rõ tên tác giả, năm xuất bản hoặc bỏ vế mượn lời nếu câu sau đã có dữ kiện. |
| `VIS-RHET-006` | `warning` | Khung phóng đại nhận định thiếu bằng chứng (`Hơn cả một X, đây là Y`, `Không phải X, mà chính là Y`). | Mô tả trực tiếp đầu ra hoặc tác nghiệp thực tế của công cụ. |
| `VIS-RHET-007` | `warning` | Cấu trúc tạo kịch tính giả (`Tưởng chừng..., nhưng...`, `Thoạt nhìn..., song...`) lặp lại dày đặc trong văn bản. | Ghi rõ quy mô lỗi, số bản ghi ảnh hưởng và bước xử lý cần làm. |
| `VIS-RHET-008` | `warning` | Khung đính chính (`Thay vì chỉ dựa vào X...`, `Điều này quan trọng vì...`) không kèm số liệu đối chiếu. | Bỏ vế đính chính hiển nhiên, giữ số liệu so sánh hai phương án. |
| `VIS-RHET-009` | `error` | Lập luận ba phải, khen nịnh người đọc hoặc khoe được báo chí nhắc tới thay cho bằng chứng. | Chọn một kết luận, nêu tiêu chí phân ranh và dẫn nguồn báo chí cụ thể. |
| `VIS-RHET-010` | `warning` | Tự dựng ý kiến phản đối giả định (`Nhiều người có thể cho rằng...`, `Điều này không có nghĩa là...`) hoặc câu triết lý sáo (`là ngôn ngữ của`). | Bỏ ý kiến giả định và câu triết lý sáo. Nêu rõ số liệu đối chiếu và điều kiện thực tế. |

## Nhóm 3: Định dạng và nhịp đoạn máy móc (`AI_STRUCTURAL_AND_FORMATTING`)

| Mã quy tắc | Mức | Dấu hiệu nhận diện | Cách viết lại tự nhiên |
| :--- | :---: | :--- | :--- |
| `VIS-FMT-001` | `warning` | Từ 3 dòng danh sách liên tiếp hoặc từ 5 mục chiếm từ 80% đóng khuôn nhãn in đậm đầu dòng (loại trừ bảng thuật ngữ, thẻ phát hiện kiểm toán 3–7 trường hoặc `Bên A/Bên B`). | Bỏ nhãn giả đầu dòng, viết thành câu hoàn chỉnh hoặc gộp lại các ý cùng loại. |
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
| `VIS-TRANS-014` | `warning` | Câu dài dồn động từ xuống cuối theo trật tự SOV Nhật–Hàn, chỉ hướng dẫn kiểm tra thủ công. | Tách câu hoặc đưa động từ chính lên đầu vế. |
| `VIS-TRANS-015` | `warning` | Dùng danh từ trừu tượng ghép dịch từ `discipline`, `guardrails`, `gate` hoặc `alert` (`kỷ luật...`, `hàng rào...`, `cổng kiểm soát`, `cảnh báo pháp lý`). | Thay bằng `nguyên tắc`, `giới hạn kiểm soát`, `bước kiểm tra`, `lưu ý pháp lý` hoặc nêu rõ rủi ro cần xử lý. |

## Nhóm 5: Sáo ngữ hành chính và câu khách (`BUREAUCRATIC_AND_SEO_CLICHE`)

| Mã quy tắc | Mức | Dấu hiệu nhận diện | Cách viết lại tự nhiên |
| :--- | :---: | :--- | :--- |
| `VIS-CLICHE-001` | `warning` | Khẩu hiệu hành chính hoặc kiến nghị thiếu đầu ra (`đẩy mạnh công tác tuyên truyền`, `cần đẩy nhanh tiến độ`, `không lượng hóa được`). | Ghi rõ ai làm việc gì, sản phẩm bàn giao là gì và thời hạn hoàn thành. |
| `VIS-CLICHE-002` | `error` | Né động từ `là`, `có`, nhét động từ rỗng (`đóng vai trò như là một`, `thực hiện kiểm tra`) hoặc gắn tính từ quảng cáo rỗng (`cảnh báo thông minh`, `bảng trực quan`, `giao diện mượt`). | Dùng trực tiếp động từ `là`, `có`, động từ hành động chính (`kiểm tra`) và mô tả cơ chế thật. |
| `VIS-CLICHE-003` | `error` | Ghép thừa hai từ trùng nghĩa (`hoàn toàn tuyệt đối`, `tương lai sắp tới`, `nguyên nhân chính cốt lõi`, `phối hợp cùng nhau`). Ngoài ra, mức `warning` kiểm tra đuôi tăng cường rỗng sau động từ (`ngay`, `lập tức`, `tức thì`, `triệt để`, `dứt điểm`, `tận gốc`, `quyết liệt`, `mạnh tay`), cụm `+ ngay`, vị trí thừa như `ngay tại tiêu đề` và chữ `chặt` đứng lẻ ngoài `chặt chẽ`, nghĩa vật lý hay kinh tế vĩ mô. | Giữ lại một từ mang nghĩa chính xác nhất, xóa phó từ tăng cường rỗng khi câu đã đủ mốc hạn hoặc cơ chế, và viết đủ `chặt chẽ` khi cần nhấn mức độ kiểm soát. |
| `VIS-CLICHE-004` | `warning` | Mở bài câu khách kiểu SEO, lời mời gọi kiểu quảng cáo (`chạy thử ngay`, `trải nghiệm ngay`) hoặc câu chốt một dòng giật gân (`Bạn đã bao giờ tự hỏi`, `Tất tần tật những điều bạn cần biết`). | Giới thiệu trực diện nội dung tài liệu mà không mồi tương tác giả tạo. |
| `VIS-CLICHE-005` | `warning` | Chồng từ 2 lớp từ rào đón trở lên (`có thể có khả năng sẽ`, `dường như có vẻ như là`, `một cách nào đó`). | Chỉ giữ một từ tình thái phản ánh đúng mức chắc chắn của bằng chứng (`có thể`). |

## Nhóm 6: Giọng văn thực tế và trình bày bảng (`VOICE_AND_STRUCTURE`)

| Mã quy tắc | Mức | Dấu hiệu nhận diện | Cách viết lại tự nhiên |
| :--- | :---: | :--- | :--- |
| `VIS-LEX-001` | `warning` | Dùng sai nghĩa từ Hán - Việt (`thực chứng`, `yếu điểm`, `miễn trừ`, `chuẩn mực`) hoặc sai chính tả (`sồn sã`, `chỉnh chu`, `cập nhập`, `khuyên góp`, `bất chắc`). Nhận diện cả khung dịch từng chữ (`khung + <danh từ>`, `hiện thực + <danh từ>`, `chặn cứng`), `"khoảng trống"` trừu tượng, rác AI (`nói thẳng`, `ghi nhận thẳng`, `nhìn thẳng vào vấn đề`, `khóa số liệu`, `neo/nén/siết/đóng khung/bóc tách`; giữ ngoại lệ `đi thẳng vào vấn đề/nội dung`) và từ dịch máy Hán - Việt thô. | Dùng đúng từ chuẩn (`dựa trên bằng chứng`, `điểm yếu`, `chỉn chu`, `quyên góp`, `bất trắc`, phần còn thiếu), bỏ chữ `thẳng` dư thừa và đổi sang động từ tự nhiên (`xác định rõ`, `phân tích`, `rút gọn`). |
| `VIS-LEX-002` | `warning` | Dịch ngược từ tiếng Anh đã quen dùng (`thư điện tử`, `yêu cầu kéo`, `trang mạng`), chêm tiếng Anh tùy tiện (`booking lịch`, `workaround`) hoặc bê nguyên mã bảng, công thức kỹ thuật vào văn xuôi. | Giữ nguyên từ đã quen dùng (`email`, `pull request`, `web`, `placeholder`), diễn đạt bằng tiếng Việt cho từ chêm tùy tiện và giải thích thuật ngữ theo ngôn ngữ nghiệp vụ. |
| `VIS-TONE-001` | `warning` | Chào sồn sã (`Anh X ơi,`), khẩu ngữ (`rủi ro sát sườn`, `cố bấm nút`, `chuẩn chỉnh`, `hạn gửi`), `gắt` đứng lẻ hay tự khoe xếp loại. Bắt cả 4 nhóm động từ rút gọn hay khẩu ngữ (`soát` đứng lẻ, `soát xét`, `đọc soát`, `rà`, `chỉnh`, `kiểm chéo`, `khớp số`, `báo`, `duyệt`, `chốt`, `vướng`, `cấp số`, `gọt câu`, `đẩy tiến độ`, `vá lỗ hổng`). | Giữ giọng điềm tĩnh và mở rộng cụm đầy đủ (`rà soát`, `kiểm tra`, `đối chiếu`, `chỉnh sửa`, `báo cáo`, `phê duyệt`, `xác định`, `gặp vướng mắc`, `cung cấp số liệu`). Bỏ câu tự khen và thay `gắt` đứng lẻ bằng `nghiêm ngặt` hoặc `nghiêm khắc`. |
| `VIS-TONE-002` | `warning` | Bê động từ điều tra hình sự, cổ văn hoặc báo chí (`phát lộ`, `phát giác`, `bại lộ`, `vạch trần`, `phơi bày`, `hé lộ`) vào báo cáo, dữ liệu kỹ thuật. Chặn cả cụm kịch tính hóa sự cố hoặc con số (`sập API`, `gây tê liệt`, `khủng hoảng hệ thống`, `vỏn vẹn`, `giậm chân tại chỗ`). | Dùng động từ trung tính (`phát hiện`, `ghi nhận`, `bộc lộ`), mô tả đúng hiện tượng kỹ thuật (`mất kết nối`, `giữ nguyên ở mức`) và bỏ từ bình phẩm số liệu. |
| `VIS-TONE-003` | `warning` | Khẳng định tuyệt đối (`lỗi thời so với pháp luật`, `trái với pháp luật`, `trái luật`, `sai luật`, `đối chiếu 100%`) hoặc quy kết động cơ (`cố tình che giấu`, `thiếu trách nhiệm`) vượt quá bằng chứng. | Nêu rõ văn bản hiệu lực, cỡ mẫu kiểm tra và ngoại lệ đã xác minh, hoặc dùng diễn đạt thận trọng (`chưa phù hợp với quy định`). |
| `VIS-STRUCT-001` | `warning` | Tự thuyết minh bố cục hoặc tài liệu (`Để tránh trùng lặp...`, `Bảng dưới đây trình bày...`, `Tài liệu X mô tả chi tiết...`, `ghi lại lý do chọn`), lộ nhãn dàn ý (`Điểm nghẽn:`, `Bước ngoặt tư duy:`) hoặc đếm tuần tự né máy quét. | Xóa câu giải thích bố cục và nhãn dàn ý, nối trực tiếp mạch nội dung hoặc gộp liên kết vào danh sách. |
| `VIS-STRUCT-002` | `warning` | Ký tự ẩn, chồng dấu `****`, lỗi `#REF!`, mũi tên `->`, emoji trang trí và số phần trăm dùng dấu chấm (`59.9%`). Bao gồm tiêu đề nhảy cấp hay rỗng xếp chồng (quy tắc độ dài và cấu trúc tiêu đề tách riêng sang `VIS-HEAD-001..003`). Kiểm tra ô bảng trống ở mọi chế độ, còn thiếu đơn vị, thiếu kỳ hay dấu `+` biến động khi chạy ở `audit_report` và Phụ lục La Mã ở `legal`. Ngoài ra kiểm tra biểu đồ định lượng thiếu chú thích hoặc nguồn, dẫn chiếu bảng biểu không khớp, danh sách đơn lẻ hoặc lẫn dấu câu. Trên `--profile all`, `--profile audit_report`, `--audience executive` và `--audience public`, công cụ mặc định chặn mọi mã theo dõi nội bộ (dạng ghép 2 tầng hoặc mã đệm `0`) ở cả văn xuôi lẫn mọi cột bảng. Ngoại lệ chỉ áp dụng cho quy chuẩn công khai hoặc mã được người dùng cho phép tường minh qua `--allow-codes`, `--allow-code-prefixes` hay `--ignore-table-cols`. Trình đọc `.docx` chuyển văn bản, kiểu `Heading 1–6` hay `Title` và bảng (kể cả bảng bố cục không viền Nghị định 30). Các thẻ `<w:drawing>`, `<c:chart>`, `<w:numPr>` và `<w:b/>` bị bỏ qua nên kiểm tra biểu đồ và danh sách chỉ chạy trên Markdown. | Thống nhất dấu phẩy thập phân, khử từ lặp và giữ cấp tiêu đề liên tiếp. Ghi đủ đơn vị, kỳ dữ liệu, dấu `+` cho biến động dương và dẫn chiếu hai chiều bảng biểu. Bổ sung chú thích đánh số kèm dòng nguồn cạnh biểu đồ định lượng, thống nhất danh sách và diễn đạt mã nội bộ bằng tiếng Việt. |
| `VIS-STRUCT-003` | `warning` | Lộ trình giả `G1–G4`, bảng giải thích điều hiển nhiên hoặc kịch bản hù dọa rủi ro, chỉ gắn cờ để kiểm tra thủ công. | Xóa bảng sáo rỗng, thay bằng mốc kiểm chứng hoặc điều kiện cụ thể. |
| `VIS-STRUCT-004` | `warning` | Lọt mã theo dõi hồ sơ nội bộ (`EV-xx`, `WP-xx`, `CL-xx`, `GAP-xx`), vết gạch bỏ Markdown còn sót (`~~...~~`) hoặc lời tự kể thay thế phương án cũ trong văn bản gửi ngoài. | Gỡ mã nội bộ, xóa đoạn gạch bỏ nháp `~~...~~`, dẫn tên biên bản kiểm chứng thực tế và bỏ lời tự kể quá trình soạn thảo. |
| `VIS-STRUCT-005` | `warning` | Viết hoa `Điểm`, `Khoản` giữa câu hoặc trong ngoặc đơn, hay viết thường `phần`, `chương`, `mục`, `tiểu mục`, `điều` trước tên văn bản cụ thể. | Chỉ viết hoa `Điểm`, `Khoản` đầu câu hay đầu dòng. Giữa câu viết thường `điểm`, `khoản` và viết hoa `Phần`, `Chương`, `Mục`, `Tiểu mục`, `Điều`. |
| `VIS-LEN-001` | `error` | Câu văn xuôi hoặc câu trong ô bảng dài quá `35` từ (`45` từ với văn bản pháp lý), báo lỗi trên `scan` và `score`. Bắt cả câu từ `28` từ nối từ `6` vế dấu phẩy hoặc mở đầu vòng vo (`Việc ...`, `Thông qua việc...`, `Liên quan đến vấn đề...`, `với mục đích nhằm`). Trọng số phạt lũy tiến từ `1,0` lên tới `2,5` theo số từ vượt ngưỡng. | Cắt bỏ cụm mở đầu vòng vo và chuyển danh sách dài sang gạch đầu dòng. Tách câu dài thành `2` đến `3` câu ngắn độc lập (`15` đến `25` từ mỗi câu), mỗi câu một chủ thể và một động từ chính. |
| `VIS-HEAD-001` | `error` | Tiêu đề Markdown vượt `6` từ (`warning`) hoặc `8` từ (`error`) sau khi bỏ nhãn mục đầu dòng (`data/heading_rules.json`). Mỗi ngày tháng hay mã văn bản tính `1` từ. | Xóa động từ và từ đệm để chỉ giữ nhãn định vị ngắn không quá `6` từ. |
| `VIS-HEAD-002` | `warning` | Tiêu đề Markdown chứa động từ hành động (`tổng hợp`, `phân tích`, `kiểm tra`) hoặc danh từ vỏ bọc (`việc`, `thực trạng`, `vấn đề`) ngoài cụm danh từ cố định hợp lệ. | Đổi sang danh từ sự vật cụ thể hoặc dùng đúng cụm danh từ cố định (`Kiểm soát nội bộ`). |
| `VIS-HEAD-003` | `warning` | Tiêu đề Markdown chứa dấu tách vế (`,`, `;`, `:`, `?`, ` — `, ` - `) hoặc từ nối mệnh đề (`và`, `hoặc`, `nhưng`, `để`), trừ tên riêng viết hoa như `Bộ Kế hoạch và Đầu tư`. | Giữ một vế danh từ chính ở tiêu đề và chuyển phần giải thích xuống đoạn văn dưới. |
## Nguồn, độ mạnh và ngoại lệ

Bảng dưới đây ghi rõ trạng thái nguồn cho `27` quy tắc từng thiếu nguồn hoặc mới bổ sung. `source_status=verified` nghĩa là có nguồn công khai. `source_status=missing` nghĩa là chưa xác định được nguồn và không tự gán `internal`.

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
| 25 | `VIS-HEAD-001` | `missing` | `strong` | code_block, profile:marketing, profile:social_media, profile:translation |
| 26 | `VIS-HEAD-002` | `missing` | `strong` | code_block, profile:marketing, profile:social_media, profile:translation, heading_allowlist |
| 27 | `VIS-HEAD-003` | `missing` | `strong` | code_block, profile:marketing, profile:social_media, profile:translation, proper_noun_and |

Toàn bộ 59 quy tắc hiện có 51 quy tắc `verified` và 8 quy tắc `missing`. Không quy tắc nào được gán `internal` khi chưa có xác nhận nguồn nội bộ thật.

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

## Ngoại lệ hợp lệ không được sửa máy móc

Lệnh `scripts/vi_scanner.py scan` mặc định xuất đủ tín hiệu ở cả 7 nhóm. Quy tắc độ dài `VIS-LEN-001` áp dụng đồng bộ. Với các nhóm còn lại, hãy đối chiếu theo bảng sau:

| Tín hiệu máy quét báo | Khi nào cần sửa | Khi nào phải giữ nguyên |
| :--- | :--- | :--- |
| Cụm `được thực hiện`, `được áp dụng`, `được sử dụng` (`VIS-TRANS-002`) | Bài viết phổ thông, bản dịch hoặc mạng xã hội lặp lại dày đặc chữ `được` làm câu trì trệ, thiếu chủ thể. | Báo cáo kiểm toán (`audit_report`), bài báo khoa học (`academic`) và văn bản pháp quy (`legal`) dùng câu khuyết chủ thể theo chuẩn nghề nghiệp (*"Cuộc kiểm toán được thực hiện theo..."*). |
| Cụm danh từ `việc thực hiện của`, `sự thay đổi của` (`VIS-TRANS-003`) | Câu văn thường có thể viết trực tiếp bằng động từ (*"vì thị trường giảm"* thay cho *"do sự sụt giảm của thị trường"*). | Điều khoản hợp đồng hoặc luật định (`legal`) cần gọi tên hành vi pháp lý làm chủ ngữ (*"Việc thực hiện của các bên theo Điều 288..."*). |
| Danh sách `- **Nhãn:** Nội dung` (`VIS-FMT-001`) | Mọi gạch đầu dòng trong bài đăng hoặc cột phải của bảng đều gắn nhãn in đậm rập khuôn. | Điều khoản *"Giải thích từ ngữ"* trong hợp đồng (`legal`) hoặc bảng chú giải thuật ngữ. |
| Mẫu câu `không đơn thuần là X, mà còn là Y` (`VIS-RHET-001`) | Dùng để khen ngợi phóng đại sáo rỗng (*"không đơn thuần là phần mềm, mà còn là cuộc cách mạng"*). | Phân biệt hai nghĩa vụ tài chính hoặc pháp lý có thật kèm viện dẫn Điều, Khoản cụ thể (*"không đơn thuần là tiền đặt cọc, mà còn là khoản thanh toán đợt 1 theo Điều 4.2"*). |
| Đoạn văn có độ dài đồng đều (`VIS-FMT-005`) | Bài luận hoặc bài chia sẻ chia thành 4 đến 5 đoạn có số câu và số chữ y hệt nhau như đúc khuôn. | Văn bản pháp luật chia theo từng Điều hoặc thuyết minh báo cáo kiểm toán trình bày song song từng khoản mục. |
| Câu mời gọi `Hãy cùng khám phá`, `Bí quyết không thể bỏ qua` (`VIS-AI-004`, `VIS-CLICHE-004`) | Lọt vào báo cáo quản trị, tài liệu học thuật, pháp lý hoặc bản dịch kỹ thuật. | Bài quảng cáo thương mại (`marketing`) hoặc bài đăng tương tác ngắn trên mạng xã hội (`social_media`) khi đúng giọng thương hiệu. |
| Động từ gợi sự `hé lộ`, `lộ diện` (`VIS-TONE-002`) | Gắn với báo cáo, kiểm thử, dữ liệu hoặc lỗi kỹ thuật trong văn bản quản trị, học thuật, pháp lý (`"diễn tập hé lộ lỗ hổng"`). | Bài giới thiệu sản phẩm (`marketing`), bài đăng mạng xã hội (`social_media`) hoặc miêu tả vật lý ngoài ngữ cảnh phân tích. |
| Cụm ghép `cảnh báo + lĩnh vực` (`VIS-TRANS-015`) | Dùng làm cụm danh từ dịch sát (`"cảnh báo pháp lý"`, `"cảnh báo tuân thủ"`, `"cảnh báo tài chính"`). | Động từ `cảnh báo` dẫn mệnh đề hoặc bản tin thiên tai, sự cố cụ thể (*"cảnh báo bão"*, *"cảnh báo hệ thống có thể quá tải"*). |
| Từ `trình duyệt` (`VIS-TONE-001`) | Dùng như động từ rút gọn trong quy trình phê duyệt (`đang trình duyệt`, `bước trình duyệt`). Hãy đổi thành trình phê duyệt hoặc kính trình. | Dùng làm danh từ chỉ phần mềm mở trang web ("trình duyệt web", "mở trình duyệt Chrome"). |
| Từ rút gọn và khẩu ngữ (`VIS-TONE-001`, `VIS-LEX-001`) | Bắt `soát` đứng lẻ, `soát xét`, `đọc soát`, `rà`, `chỉnh`, `kiểm chéo`, `khớp số`, `báo`, `duyệt`, `chốt`, `vướng`, `cấp số`, `gọt câu`, `đẩy tiến độ` và `vá lỗ hổng`. | Giữ nguyên `rà soát`, `kiểm soát`, `đối soát`, `tra soát`, `cung cấp số liệu`, `cấp số công văn`, `tỷ lệ khớp dữ liệu`, `chốt phiên giao dịch` và `vá lỗ hổng bảo mật`. |
| Cụm "khoảng trống" (`VIS-LEX-001`) | Dùng theo nghĩa trừu tượng dịch sát `gap` ("khoảng trống kiểm soát", "khoảng trống pháp lý", "khoảng trống dữ liệu"). Hãy đổi sang thiếu sót, phần còn thiếu, lỗ hổng kiểm soát hoặc điểm chưa quy định. | Dùng cho không gian vật lý hoặc dàn trang thật có đơn vị hay mốc không gian đi kèm ("chừa khoảng trống 2 cm ở lề trang giấy"). |
| Động từ `khóa`, chữ `thẳng`, `nha`, `khuyến mãi` và `convert` (`VIS-LEX-001`) | Ghép gượng (`nói thẳng`, `khóa` số liệu, `quy định cứng`), `nha`, `convert` (`phun`, `đầu năm nay`, `nhân gia`) kèm dấu hiệu dịch máy, hoặc `khuyến mãi` ở hồ sơ `legal`. | Vật lý (`vào thẳng` nhà, `ổ khóa`, `khóa chặt`), tên riêng (`Nha Trang`), từ ghép (`hôn nhân gia đình`). Giữ `chuẩn mực` (`quản trị công ty`, `kỹ thuật`, `pháp lý`, `ứng xử`, tự chuẩn hóa dấu thanh) và `khuyến mãi` ngoài `legal`. |
| Động từ cơ học hoặc y khoa làm màu (`VIS-LEX-001`, `VIS-RHET-003`) | Gắn cho văn bản, lập luận (như `neo`, `nén`, `siết`, `đóng khung`, `bóc tách`, `soi chiếu`, `giải phẫu` thay cho phân tích). | Ngữ cảnh an ninh, xây dựng hay y tế thật như máy soi chiếu hành lý, bóc tách khối lượng, giải phẫu bệnh, nén tệp ảnh hay siết tín dụng. |
| Ẩn dụ, thuật ngữ và động từ ghép `gọn` (`VIS-RHET-003`) | Ẩn dụ AI (`trái tim`, `cầu nối`), khen (`toàn diện`, `tối ưu hóa`), `tóm gọn` báo cáo, hoặc `tinh vi` đi với `thuật toán`, `hệ thống`, `phần mềm`. | Bắt giữ tội phạm (`tóm gọn`) và hành vi `rửa tiền`, `gian lận`, `trá hình` `tinh vi`. Nghĩa đen gồm `cơn bão nhiệt đới`, `gió giật`, `đường ray` `tàu hỏa` hay `metro`, `công thức` `phân bổ`, `định giá`, `chiết khấu`, `tính toán` và `giải phóng` `công suất`, `hàng hóa`, `hàng tồn kho`. |
| Đuôi `chặt`, `chốt giá`, `hỗ trợ thêm` và `ngay` (`VIS-CLICHE-003`, `VIS-TONE-001`, `VIS-TRANS-005`) | Đuôi `bám chặt` trừu tượng, `siết chặt` phi vĩ mô, `chốt giá` dịch vụ, `hỗ trợ thêm` phần mềm, hoặc `biết ngay` ngoài ngữ cảnh dẫn mốc thời gian. | Cụm `bám chặt` ngoài danh từ trừu tượng, `chốt giá` sàn hàng hóa, `hỗ trợ thêm` bằng tiền, và `cho biết ngay từ` kèm mốc thời gian (`tháng`, `năm`, `ngày`, `quý` hoặc số). |
| Mẫu `cho ai + V`, cặp quan hệ từ và dấu `/` (`VIS-TRANS-012`, `VIS-TRANS-007`, `VIS-STRUCT-002`) | Sai khiến `cho tôi nộp học phí`, `tuy... nhưng` lồng trong `tuy nhiên`, `vì vậy... do đó`, `vì... nên` có vế chính, hoặc lặp `Quận/Huyện`. | Tên riêng viết hoa (`cho anh Đức`), trao gửi chuẩn (`cho tôi một`, `tư vấn cho`, `bố trí cho`), `vì vậy`/`vì thế`/`vì lẽ đó` đơn, `không`/`chẳng`/`tạo`/`làm`/`gây` + `nên` đơn và đơn vị `đồng/lít`. |

### Hiệu chuẩn rút gọn tiêu đề (`VIS-HEAD-001..003`)

Tiêu đề chỉ định vị mục, không tóm tắt nội dung và không rào đón. Hãy xóa động từ và từ đệm, rồi cắt đôi liên tục tới khi cắt thêm một chữ nữa là mất nghĩa thì dừng. Cấm cắt nhát tay bằng cách nén cụm danh từ kiểu dịch.

| Tiêu đề gốc | Cắt nhát tay `[SAI]` | Đạt chuẩn `[ĐÚNG]` |
| :--- | :--- | :--- |
| `Tổng hợp kiến trúc kế hoạch và đối chiếu chỉ tiêu nền ngày 10/12/2026` | `Chỉ tiêu nền kế hoạch (10/12/2026)` | `Chỉ tiêu 10/12/2026` |
| `Sai lệch kiểm soát và phân tích nguyên nhân trên thiết kế kế hoạch` | `Sai lệch kiểm soát thiết kế` | `Sai lệch của kế hoạch` |
| `Kết quả kiểm tra và sai lệch trọng yếu` | `Kết quả kiểm tra và sai lệch` | `Sai lệch trọng yếu` |

## Ma trận bảy hồ sơ thể loại

Mặc định lệnh `scan` chạy ở chế độ `all` để giữ chuẩn nền tối thiểu trên mọi văn bản. Bảy hồ sơ dưới đây đóng vai trò gợi ý áp dụng và chỉ lọc riêng khi người dùng chỉ định `--profile`.

| Hồ sơ | Quy tắc áp dụng nghiêm ngặt | Quy tắc bỏ qua hoặc nâng ngưỡng |
| :--- | :--- | :--- |
| `general` | Kích hoạt toàn bộ nhóm AI, tu từ và dịch thô. | Cho phép một cụm `một cách` và 1 đến 2 từ nối đầu câu mỗi đoạn. |
| `audit_report` | Kiểm soát chặt chẽ nhóm phóng đại, dẫn nguồn không tên, khẩu hiệu rỗng và rào đón chồng lớp. | Bỏ qua bị động quy ước và độ đều đoạn trong thuyết minh báo cáo. |
| `academic` | Siết nhóm AI, tu từ và mở bài kiểu SEO. | Bỏ qua danh từ hóa thuật ngữ và bị động khách quan. |
| `legal` | Siết lỗi chatbot, phóng đại, bị động dịch từng chữ và rào đón chồng lớp. | Bỏ qua khẩu hiệu chỉ đạo, danh từ hóa quyền nghĩa vụ và bảng giải thích từ ngữ. |
| `marketing` | Chặn lỗi chatbot, ẩn dụ sáo rỗng và toàn bộ nhóm dịch thô. | Cho phép lời mời khám phá, bộ ba tính từ và mở bài câu khách. |
| `social_media` | Chặn lỗi chatbot, đối lập giả, danh sách in đậm và dịch thô. | Cho phép giọng cá nhân, bộ ba tính từ và kết bài ngắn. |
| `translation` | Kích hoạt tối đa nhóm dịch thô và nhóm AI. | Bỏ qua gạch ngang hội thoại văn học và nghĩa đen của ẩn dụ địa lý. |

## Nguồn tham chiếu

- Wikipedia: Signs of AI writing.
- Humanizer, quy tắc biên tập văn AI.
- Kobak và cộng sự, nghiên cứu từ vựng dư thừa.
- ViDetect, bộ dữ liệu văn bản tiếng Việt.
- Cao Xuân Hạo, công trình về cấu trúc Đề–Thuyết và dịch thuật.
- Nghị định 30/2020/NĐ-CP về thể thức văn bản hành chính.
- Vale và write-good, triết lý kiểm tra lỗi văn xuôi.

Nhật ký 19 truy vấn và danh mục tài liệu tham khảo đầy đủ nằm trong `raw/`, không thuộc phạm vi skill. Kết quả so sánh ban đầu và đề xuất trong tài liệu khảo sát là dữ liệu lịch sử, không phải cam kết chất lượng hiện tại.
