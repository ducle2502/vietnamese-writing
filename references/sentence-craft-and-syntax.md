# Kỹ thuật đặt câu tiếng Việt tự nhiên, cú pháp nội tại và lọc từ rác AI

Tài liệu này bổ sung tầng ngữ pháp nội tại tiếng Việt và bộ từ rác AI mới phát sinh, giúp người viết dựng câu tự nhiên thay vì chỉ né lỗi dịch thô.

## 1. Sáu lỗi cấu trúc nòng cốt C–V và bảy kiểu câu ghép

Ngoài lỗi giới từ đầu câu nuốt chủ ngữ đã nêu tại [pattern-bank.md](pattern-bank.md), văn bản công việc tiếng Việt còn hay vấp sáu lỗi cấu trúc `C–V` dưới đây:

1. Lỗi thiếu vị ngữ xảy ra khi nhồi định ngữ quá dài sau danh từ đầu câu. Cả câu khi đó chỉ còn một cụm danh từ treo lơ lửng.
2. Thiếu cả chủ ngữ lẫn vị ngữ khi mở đầu bằng chuỗi trạng ngữ *"Từ... đến..."* rồi kết câu mà quên mệnh đề chính `C–V`.
3. Câu ghép thiếu vế hô ứng khi mở bằng *"Mặc dù..."*, *"Vì..."*, *"Nếu..."* rồi kéo dài giải thích, bỏ quên vế kết quả tương ứng.
4. Nhập nhằng trạng ngữ với chủ ngữ ở mẫu *"Qua... của... cho thấy..."*. Hãy chữa bằng cách bỏ chữ *"Qua"* hoặc bỏ chữ *"của"*.
5. Sai trật tự thành phần khi đưa cụm mục đích lên đầu một vế bị động khuyết chủ thể, làm câu mất tác nhân thực hiện hành động.
6. Lệch chủ thể quan sát ở mẫu *"Qua [tài liệu], [đối tượng được kể]..."*. Khi câu đã lấy chủ ngữ từ nội dung tài liệu thay vì người đọc báo cáo, hãy thêm chủ thể quan sát (*đoàn kiểm toán*) cùng động từ ghi nhận.

Khi nối hai vế câu ghép, hãy chọn đúng cặp quan hệ từ theo bảy kiểu quan hệ câu ghép tiếng Việt. Nhóm đẳng lập gồm ba kiểu: liệt kê, đối lập và lựa chọn. Nhóm chính phụ gồm bốn kiểu: nhân quả, giả thiết (điều kiện), mục đích và nhượng bộ.

```text
[Thiếu vị ngữ]
Sai:  Hồ sơ giải ngân quý III với hơn 40 chứng từ đối chiếu phức tạp, kèm biên bản kiểm tra đột xuất của tổ kiểm toán.
Sửa:  Tổ kiểm toán đã kiểm tra đột xuất và xác nhận đầy đủ hồ sơ giải ngân quý III kèm hơn 40 chứng từ đối chiếu.

[Thiếu cả C-V]
Sai:  Từ chi nhánh đầu mối miền Bắc cho đến các kho vệ tinh ở miền Nam trong đợt kiểm kê cuối quý.
Sửa:  Từ chi nhánh đầu mối miền Bắc đến các kho vệ tinh miền Nam, các bảng kiểm kê cuối quý đều đã đối soát xong theo từng dòng.

[Nhập nhằng trạng ngữ - chủ ngữ]
Sai:  Qua báo cáo kiểm tra của phòng Kế toán cho thấy tỷ lệ thu hồi công nợ đã tăng.
Sửa1: Báo cáo kiểm tra của phòng Kế toán cho thấy tỷ lệ thu hồi công nợ đã tăng.
Sửa2: Qua báo cáo kiểm tra, ban giám đốc ghi nhận tỷ lệ thu hồi công nợ đã tăng.

[Lệch chủ thể quan sát với "Qua..."]
Sai:  Qua biên bản kiểm tra quý III, ba chi nhánh đã phê duyệt chi vượt hạn mức.
Sửa:  Qua biên bản kiểm tra quý III, đoàn kiểm toán ghi nhận ba chi nhánh đã phê duyệt chi vượt hạn mức.

[Sai trật tự với cụm mục đích]
Sai:  Nhằm rút ngắn thời gian xử lý khiếu nại, tổ trực kỹ thuật mới được thành lập.
Sửa:  Công ty thành lập tổ trực kỹ thuật mới nhằm rút ngắn thời gian xử lý khiếu nại.
```

## 2. Tương hợp ngữ nghĩa, quan hệ logic và thông tin mới

Các lỗi này lọt qua máy kiểm tra chính tả vì từng chữ đều đúng. Tuy nhiên, câu sẽ sai nghĩa ngay khi đối chiếu thực tế.

- Liệt kê lệch trường logic do ghép hai đối tượng khác khung đối chiếu vào cùng một vế, như trộn tên thiết bị kỹ thuật với địa danh hành chính.
- Sai hoặc thiếu quan hệ từ so với quan hệ nghĩa thực tế, như dùng *"nhưng"* nối hai vế cùng chiều kết quả hay thiếu chữ *"vì"* làm mất quan hệ nguyên nhân.
- Sai tương hợp từ loại và kết hợp trục ngang khi viết nháp. Sau *"bị"* không đi trực tiếp tính từ thuần túy, còn sau *"trở nên"* phải là tính từ hoặc cụm tính từ chỉ trạng thái. Động từ *"cho phép"* đòi hỏi đủ cả đối tượng tiếp nhận lẫn hành động đi sau. Không đặt *"rất"* hay *"rất là"* trực tiếp trước danh từ, đồng thời phân biệt danh từ *"kết cấu"* với động từ *"cấu kết"*.
- Tránh câu thừa thông tin hiển nhiên, vô bổ. Mỗi câu phải mang thuộc tính hoặc dữ kiện khu biệt mới.

```text
[Lệch trường logic]
Sai: Chi nhánh gặp hai sự cố: một ở máy chủ sao lưu và một ở Đà Nẵng.
Sửa: Chi nhánh Đà Nẵng gặp hai sự cố: hỏng máy chủ sao lưu và đứt đường truyền dự phòng.

[Sai/thiếu quan hệ từ]
Sai: Phòng Kinh doanh mở rộng tệp khách mới nhưng doanh thu quý IV tăng 18%. -> Đổi "nhưng" thành "nên".
Sai: Tỷ lệ khách hàng phản ánh và hủy gói cước lỗi đường truyền đã giảm.  -> Thêm "vì": "...hủy gói cước vì lỗi đường truyền...".

[Thiếu bổ ngữ bắt buộc sau động từ "cho phép"]
Sai: Quy định mới không cho nhân viên kho.
Sửa: Quy định mới không cho phép nhân viên kho tự sửa phiếu xuất.

[Sai từ loại và kết hợp từ]
Sai: Khoản chi bị sai.                         -> Sửa: Khoản chi sai quy định.
Sai: Lưu lượng truy cập năm nay kéo dài.        -> Sửa: Đợt cao điểm truy cập năm nay kéo dài 3 giờ.
Sai: Chuyên viên mới rất là năng lực.           -> Sửa: Chuyên viên mới rất có năng lực.
Sai: Quy trình đối soát trở nên tự động xử lý. -> Sửa: Quy trình đối soát đã vận hành tự động.
Sai: Hai bên bị nghi kết cấu lập chứng từ khống. -> Sửa: Hai bên bị nghi cấu kết lập chứng từ khống.

[Thông tin vô bổ -> thông tin mới]
Vô bổ: Kế toán lập bảng đối chiếu bằng số liệu.
Đạt:   Kế toán lập bảng đối chiếu từ sổ phụ ngân hàng ngày 30/09.
```

## 3. Bốn thao tác biến đổi câu tự nhiên

Chỉnh sửa câu không chỉ là xóa lỗi. Bốn thao tác dưới đây giúp điều chỉnh nhịp điệu và sắc thái theo đúng ngữ cảnh.

1. Mở rộng câu có chủ đích bằng cách thêm định ngữ, bổ ngữ, trạng ngữ hoặc đề ngữ để cụ thể hóa dữ kiện. Ngược lại, rút gọn thành phần phụ khi cần câu chốt ngắn gọn hoặc tóm lược.
2. Đảo trật tự Đề–Thuyết để đẩy phần cần nhấn mạnh hoặc cần nối ý ra đầu câu mà vẫn giữ nguyên nghĩa sự việc. Tránh các cặp đảo làm đổi nghĩa như *"kiểm tra hàng"* (hành động) với *"hàng kiểm tra"* (đối tượng). Có thể dùng trợ từ *"thì"* để tách đề khi đối chiếu hai vế.
3. Chuyển đổi kiểu câu linh hoạt thay vì xóa chữ *"được"* một cách máy móc. Hãy giữ bị động tiếng Việt thuần khi cần giữ một chủ thể xuyên suốt đoạn văn. Phủ định của phủ định (*"không phải là không có cơ sở"*) giúp khẳng định chừng mực. Câu hỏi tu từ đầy đủ nghĩa và tiểu từ tình thái (*"chăng"*, *"đâu"*, *"thôi"*, *"chứ"*, *"nhỉ"*) chỉ dùng trong bài chia sẻ hoặc nghị luận, tuyệt đối không đưa vào `audit_report` hay `legal`.
4. Chuyển lời dẫn trực tiếp sang gián tiếp theo ba bước rõ ràng. Bỏ dấu hai chấm cùng ngoặc kép, đổi ngôi đại từ rồi điều chỉnh lại từ định vị thời gian và địa điểm theo mốc thuật lại.

```text
[1. Mở rộng cụ thể hóa]
Gốc: Chi phí tăng.
Mở:  Chi phí thuê kho lạnh tại miền Bắc tăng 11,4% trong quý III năm 2026.

[2. Bốn trật tự Đề-Thuyết cùng nghĩa sự việc]
- Phòng Kỹ thuật bàn giao tài liệu vận hành cho nhóm trực ca.
- Phòng Kỹ thuật bàn giao cho nhóm trực ca tài liệu vận hành.
- Tài liệu vận hành, phòng Kỹ thuật đã bàn giao cho nhóm trực ca.
- Với nhóm trực ca, phòng Kỹ thuật đã bàn giao tài liệu vận hành.

[3. Giữ bị động nối mạch & phủ định giảm nhẹ]
- Nhóm trực ca bị chặn quyền truy cập lúc 09h15 do lỗi đồng bộ. Sau khi khoanh vùng sự cố, nhóm trực được bộ phận hạ tầng cấp lại quyền xem nhật ký gốc.
- Đề xuất này không phải không có cơ sở, nhưng còn thiếu dự toán chi phí vận hành.

[4. Trực tiếp -> Gián tiếp]
Trực tiếp: Chiều thứ Hai, trưởng phòng thông báo: "Ngày mai tôi sẽ ký duyệt dự toán".
Gián tiếp: Chiều thứ Hai, trưởng phòng thông báo rằng sẽ ký duyệt dự toán vào hôm sau.
```

## 4. Năm phép liên kết câu và ba lỗi phá mạch lạc

Khi giảm từ nối đầu câu sách vở theo `VIS-FMT-002`, hãy nối câu bằng năm phép liên kết tự nhiên sau:

- Lặp từ khóa có chủ ý hoặc lặp móc xích, lấy ý cuối câu trước làm cơ sở mở câu sau.
- Thay thế cụm danh từ đã nêu bằng đại từ hoặc từ đồng nghĩa ngắn gọn.
- Liên tưởng ngữ nghĩa bằng cách đặt các từ cùng trường nghĩa cạnh nhau qua nhiều câu liên tiếp.
- Tỉnh lược có ngữ cảnh để rút gọn thành phần đã rõ ở câu liền trước.
- Chuyển ý bằng cụm nối đời thường (*"Vẫn biết... nhưng"*, *"Còn... thì"*, hay *"Ấy vậy mà"* cho bài chia sẻ `social_media`) thay cho *"Hơn nữa"* hay *"Bên cạnh đó"*.

Đồng thời rà soát ba lỗi phá vỡ mạch lạc đoạn văn gồm lạc chủ đề chung, hai câu kế nhau mâu thuẫn ý và dùng sai phương tiện liên kết.

```text
[Phép liên tưởng theo trường nghĩa]
Hồ sơ thanh toán quý III có bốn điểm cần đối chiếu lại. Kế toán viên rà soát từng hóa đơn GTGT theo ngày phát hành.
Thủ quỹ đối chiếu chứng từ chuyển khoản với sao kê ngân hàng. Trưởng phòng kiểm tra chữ ký phê duyệt chi trước khi khóa sổ.

[Lặp móc xích nối mạch lập luận]
... Tránh bỏ qua bước kiểm thử tải. Kiểm thử tải giúp phát hiện sớm nút cổ chai trước ngày mở hệ thống.
```

## 5. Ba lỗi dấu câu nội tại tiếng Việt

Ngoài gạch ngang dài và chấm phẩy đã chặn ở `VIS-FMT-003`, người viết hay vấp ba lỗi dấu câu dưới đây:

1. Ngắt dấu chấm sớm khi cụm đứng trước mới là phần chủ ngữ dài, khiến câu bị tách đôi thành câu cụt thiếu vị ngữ.
2. Quên dấu phẩy tách trạng ngữ dài đầu câu hoặc quên dấu chấm tách hai câu hoàn chỉnh, sinh ra câu dồn dài trên `35` từ.
3. Đặt nhầm dấu chấm hỏi cuối câu tường thuật gián tiếp chỉ vì trong câu có từ *"cái gì"*, *"tại sao"*, *"ai"* hay *"như thế nào"*.

```text
[Quên dấu phẩy và dấu chấm]
Sai: Sau đợt nâng cấp máy chủ cơ sở dữ liệu vào cuối tháng 8 (-) thời gian phản hồi giảm còn 120 mili giây (*) điểm nghẽn còn lại nằm ở khâu đồng bộ báo cáo.
Sửa: Thêm dấu phẩy ở (-) và dấu chấm ở (*).

[Dùng nhầm dấu chấm hỏi ở câu tường thuật]
Sai: Biên bản chưa ghi rõ bộ phận nào phê duyệt hạn mức và mốc hoàn tất vào ngày nào?
Sửa: Biên bản chưa ghi rõ bộ phận nào phê duyệt hạn mức và mốc hoàn tất vào ngày nào.
```

## 6. Chọn từ theo 2 trục, sắc thái văn bản và lỗi chính âm

Khi chọn từ, cần đối chiếu trên **trục dọc liên tưởng** để chọn đúng sắc thái trong nhóm từ gần nghĩa (*"rà soát"*, *"kiểm tra"*, *"đối chiếu"*, *"thẩm định"*). Sau đó kiểm tra **trục ngang kết hợp** để xem từ trung tâm có hợp với động từ, danh từ xung quanh hay không.

Người viết cũng phải giữ đúng **sắc thái xưng hô và phong cách văn bản** (*"trình"* gửi cấp trên, *"gửi"* giữa phòng ban ngang cấp, *"ban hành"* cho văn bản chỉ đạo). Cần phân biệt phạm vi phong cách để giữ nhất quán trường nghĩa toàn đoạn. Các từ hành chính chuẩn (*bổ nhiệm*, *miễn nhiệm*, *nghị quyết*, *phê duyệt*) phù hợp với `audit_report` hay `legal`. Ngược lại, khẩu ngữ và từ địa phương (*mô*, *tê*, *răng rứa*) chỉ hợp với giao tiếp thân mật hoặc văn chương.

| Cụm lỗi | Cách viết đúng | Lý do | Hướng xử lý |
| :--- | :--- | :--- | :--- |
| `khuyên góp` | `quyên góp` | Sai chính tả gần âm | Báo `VIS-LEX-001` |
| `chí lực` | `trí lực` | Sai chính tả gần âm | Báo `VIS-LEX-001` |
| `bất chắc` | `bất trắc` | Sai chính tả gần âm | Báo `VIS-LEX-001` |
| `năng xuất` | `năng suất` | Sai chính tả gần âm | Báo `VIS-LEX-001` |
| `kết cấu với nhau` | `cấu kết với nhau` | Nhầm danh từ với động từ | Báo `VIS-LEX-001` |
| `rất là năng lực` | `rất có năng lực` | Đặt phó từ trước danh từ | Báo `VIS-LEX-001` |
| `không ngừng ngày một` | `không ngừng` hoặc `ngày một` | Thừa vế trùng nghĩa | Báo `VIS-CLICHE-003` |
| `tính thời sự của hạn xử lý` | `tính kịp thời của việc xử lý` | Nhầm sắc thái nghĩa | Ghi chú ngữ cảnh |
| `tranh cãi nguyên nhân` | `đối chiếu nguyên nhân` | Lệch ngữ khí báo cáo | Ghi chú ngữ cảnh |

## 7. Viết hoa theo Nghị định 30/2020/NĐ-CP và xử lý thuật ngữ ngoại

- Theo Phụ lục II Nghị định 30/2020/NĐ-CP, danh từ chung chỉ địa hình viết thường trước tên riêng như *sông Hồng*, *biển Đông*. Riêng địa danh ghép hóa thành tên riêng thì viết hoa đủ âm tiết như *Cửa Lò*, *Tây Nguyên*. Tên cơ quan viết hoa chữ cái đầu bộ phận chỉ loại hình và chức năng như *Bộ Tài chính*, *Ngân hàng Nhà nước Việt Nam*, hoặc *Quốc hội*.
- Khi đưa thuật ngữ và tên riêng nước ngoài vào văn bản tiếng Việt, hãy giữ nguyên dạng quen ngành (`API`, `ISO 24495-1`, `Tokyo`, `Seoul`) hoặc kèm giải thích tiếng Việt ở lần đầu (*độ trễ đuôi (`tail latency`)*). Với hệ chữ phi Latin hoặc tên riêng cần phiên âm trong công văn hành chính, hãy dùng thống nhất một quy ước xuyên suốt cả tài liệu.
- Mở đầu báo cáo bằng kết luận trực tiếp hoặc nghịch lý số liệu thay cho mở bài hoàn cảnh chung chung, đồng thời đối chứng lập luận để nêu rõ giới hạn bằng chứng.

## 8. Bộ từ rác AI tiếng Việt mới bổ sung (`VIS-LEX-001`, `VIS-AI-004`, `VIS-RHET-002/003`)

Các mô hình ngôn ngữ hay tạo vẻ sắc bén giả bằng chữ *"thẳng"*, động từ *"khóa"* hoặc động từ cơ học, y khoa. Tiêu chí sàng lọc cũng chặn các cụm dẫn dắt làm màu. Công cụ `scripts/vi_scanner.py` tự động gắn cờ bốn nhóm dưới đây và giữ ngoại lệ cho nghĩa thật.

| Nhóm rác AI | Quy tắc | Hướng xử lý | Ngoại lệ hợp lệ |
| :--- | :--- | :--- | :--- |
| Cụm gắn chữ `thẳng` dư thừa | `VIS-LEX-001` | Bỏ chữ dư hoặc dùng rõ ràng, trực tiếp | Đường thẳng, bay thẳng, đi thẳng 200 mét, đi thẳng vào vấn đề/nội dung |
| Động từ `khóa` ý trừu tượng | `VIS-LEX-001` | Thay bằng cố định, xác định rõ | Khóa sổ kế toán, khóa tài khoản, khóa cửa |
| Động từ cơ học và y khoa | `VIS-LEX-001`, `VIS-RHET-003` | Đổi sang phân tích, đối chiếu, rút gọn | Máy soi chiếu hành lý, bóc tách khối lượng, giải phẫu bệnh |
| Cụm dẫn và tính từ gồng mình | `VIS-AI-004`, `VIS-RHET-002/003`, `VIS-TONE-001` | Bỏ cụm dẫn thừa, nêu số liệu trực tiếp | Lời thoại trong ngoặc kép hoặc mã nguồn |

```text
[Cụm gắn chữ "thẳng" bị chặn]  nói thẳng, ghi nhận thẳng, nêu thẳng, nhìn thẳng vào vấn đề
[Động từ "khóa" bị chặn]       khóa số liệu, khóa ranh giới, khóa thuật ngữ, khóa chặt điều kiện
[Cơ học/y khoa làm màu]        neo bằng chứng, nén nhận định, siết câu chữ, đóng khung vấn đề, bóc tách, giải phẫu, soi chiếu
[Dẫn dắt/tính từ gồng mình]    thành thật mà nói, nói thẳng ra, điều thú vị là, mấu chốt nằm ở chỗ, chuẩn chỉnh, sắc lẹm, sự thật phũ phàng, con dao hai lưỡi, gói trọn
[Ngoại lệ sạch lỗi]            đường thẳng, bay thẳng Hà Nội, đi thẳng vào vấn đề, đi thẳng vào nội dung, khóa sổ kế toán, khóa tài khoản, máy soi chiếu hành lý, bóc tách khối lượng, giải phẫu bệnh, nén tệp ảnh PNG, siết tín dụng
```
