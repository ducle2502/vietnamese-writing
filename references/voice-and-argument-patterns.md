# Mẫu giọng văn chức năng, khung chấm 100 điểm và nguyên tắc lập luận thực tế

Tài liệu này kết hợp bộ tiêu chí 100 điểm cho báo cáo tiếng Việt (`3` cổng bắt buộc, `9` tiêu chí `C1–C9`, `5` chế độ người đọc). Lệnh `python scripts/vi_scanner.py score` tự động chấm tầng hình thức theo âm tiết, rà soát khối `audit_evidence` và hợp nhất kết quả đọc kiểm tra độc lập Bước 2 qua `--step2-review`.

## 1. Hệ thống chấm báo cáo 100 điểm (`C1–C9`, 3 Cổng và 5 chế độ người đọc)

### 1.1. Ba cổng bắt buộc (đạt hoặc trượt trước khi tính điểm)

| Cổng | Nội dung kiểm tra | Ngưỡng chặn |
| :--- | :--- | :--- |
| Cổng 1 | Đúng sự thật và có căn cứ: mọi số liệu, ngày tháng, đơn vị khớp với dữ liệu gốc, kèm đơn vị và mốc đối chiếu. | `FAIL_GATE_1` |
| Cổng 2 | Trả lời đúng nhu cầu người nhận: đi thẳng câu hỏi hoặc quyết định người đọc cần duyệt. | `FAIL_GATE_2` |
| Cổng 3 | Đủ thể thức bắt buộc khi phát hành văn bản hành chính hoặc pháp lý theo Nghị định 30/2020/NĐ-CP. | `FAIL_GATE_3` |

### 1.2. Chín tiêu chí `C1–C9` (đo theo âm tiết) và bốn hạng xếp loại

Các tiêu chí định lượng (`C1`, `C4a`, `C5`, `C6`, `C7`) dùng nội suy tuyến tính giữa mục tiêu đạt chuẩn (`100%`) và ngưỡng cảnh báo (`0%`). Với `C1`, khi dữ kiện đặt trong bảng hoặc danh sách gạch đầu dòng, ngưỡng quá tải được nới rộng thêm `40%`. Khi chấm tay Bước 2 (`C2`, `C3`, `C4b`, `C8`, `C9`), biên tập viên chấm theo thang `4` bậc (`100%`, `75%`, `40%`, `0%`).

| Nhóm tiêu chí | Mã & Tiêu chí | Cách đo chính | Trọng số gốc (`general`) |
| :--- | :--- | :--- | :---: |
| 1. Thông tin & Tin cậy (35 điểm) | `C1`. Mật độ dữ kiện có dẫn chứng | Số dữ kiện có đơn vị, mốc so sánh, ngày, địa danh, đầu mối trên 100 âm tiết (`6–11` đạt chuẩn, dưới `3` hoặc trên `18` văn xuôi bằng `0`). | 15 điểm |
| 1. Thông tin & Tin cậy (35 điểm) | `C2`. Tín hiệu mới & rõ độ chắc chắn | Tỷ lệ câu mang phát hiện, nguyên nhân, bằng chứng mới từ `85%` trở lên, tách bạch dữ kiện thật với ước tính và không để mã nội bộ chưa được chấp thuận. | 20 điểm |
| 2. Cô đọng & Không lặp (20 điểm) | `C3`. Loại bỏ lặp ý & câu mào đầu rườm rà | Tỷ lệ câu lặp ý hoặc mở đầu, kết thúc bằng câu rào đón vô thưởng vô phạt dưới `5%` (trên `20%` bằng `0`). | 12 điểm |
| 2. Cô đọng & Không lặp (20 điểm) | `C4`. Nhất quán thuật ngữ (`C4b`) & gọn đoạn (`C4a`) | Một khái niệm gọi đúng một tên xuyên suốt (`C4b`, 4 điểm). Độ dài đoạn văn không vượt `120` âm tiết (`C4a`, 4 điểm). | 8 điểm |
| 3. Bình dị & Dễ hiểu (25 điểm) | `C5`. Độ dài câu & mạch cú pháp | Trung bình `18–26` âm tiết mỗi câu, dưới `10%` câu vượt ngưỡng dài mà thiếu số liệu kèm theo. | 10 điểm |
| 3. Bình dị & Dễ hiểu (25 điểm) | `C6`. Hạn chế từ đệm & sáo ngữ | Cụm thổi phồng rỗng nghĩa dưới `1,0` lỗi trên `100` âm tiết. Giữ nguyên rào đón khoa học có căn cứ như "ước tính", "gợi ý". | 8 điểm |
| 3. Bình dị & Dễ hiểu (25 điểm) | `C7`. Tránh lối hành chính hóa & từ khó | Chuỗi danh từ hóa rỗng, bị động giấu chủ thể và từ Hán - Việt hiếm dưới `1,0` lỗi trên `100` âm tiết. Không phạt bị/được chỉ trải nghiệm tự nhiên (như "khách được hoàn tiền"). | 7 điểm |
| 4. Quét nhanh & Hành động (20 điểm) | `C8`. Kết luận trước & dễ tìm ý | Kết luận nằm trong `3–5` dòng đầu (`BLUF`), tiêu đề mục định vị ngắn gọn (`2–6` từ) theo `VIS-HEAD-001..003`, danh sách từ `3` mục dùng bảng hoặc gạch đầu dòng. | 10 điểm |
| 4. Quét nhanh & Hành động (20 điểm) | `C9`. Rõ đầu mối & bước tiếp theo | Mọi kiến nghị nêu đủ bốn điểm: ai làm, làm gì, bao giờ xong và đo bằng gì. | 10 điểm |

Sau khi qua `scan_gate` và `3` cổng bắt buộc qua `--step2-review`, điểm tổng kết `0–100` chia thành bốn hạng. Hạng `85–100` là đạt chuẩn phát hành, `70–84` là đạt yêu cầu nhưng cần gọt nhẹ, `50–69` là rườm rà cần biên tập lại và `<50` là loãng hoặc sáo rỗng. Khi chưa truyền `--step2-review`, lệnh `score` chỉ trả điểm thô `earned/max_possible`, in hướng dẫn đọc tài liệu và thoát với mã `3` (`PENDING_GATES_AND_STEP2`). Truyền `--auto-only` nếu cần chạy thử trả mã `0` sau khi qua `scan_gate`. Nếu `scan_gate` còn lỗi chặn, lệnh chốt `FAIL_SCAN_ERRORS` với mã `1`.

### 1.3. Năm chế độ đối tượng đọc (`--audience`)

| Chế độ (`--audience`) | Trọng số (`TT / CĐ / BD / Q&HĐ`) | Auto / Thủ công | Dữ kiện chuẩn (trên 100 âm tiết) | Độ dài câu mục tiêu (âm tiết) | Trọng tâm điều chỉnh |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `general` | `35 / 20 / 25 / 20` (`C1:15`, `C2:20`, `C3:12`, `C4:8`, `C5:10`, `C6:8`, `C7:7`, `C8:10`, `C9:10`) | `44 / 56` | `6–11` | `18–26` (cảnh báo `>35`) | Báo cáo công việc phổ thông, giữ cân bằng bốn nhóm tiêu chí. |
| `executive` | `35 / 20 / 15 / 30` (`C5:6`, `C6:5`, `C7:4`, `C8:15`, `C9:15`) | `34 / 66` | `8–13` | `16–24` (cảnh báo `>32`) | Lãnh đạo duyệt nhanh: kết luận ở trang 1, quy đổi ra tiền và hạn. |
| `technical` | `45 / 15 / 20 / 20` (`C1:20`, `C2:25`, `C3:9`, `C4:6`, `C5:8`, `C6:6`, `C7:6`) | `43 / 57` | `9–15` | `20–28` (tới `38` có điều kiện) | Chuyên gia kỹ thuật: cỡ mẫu, sai số, phân rã cơ chế, tách giả thuyết. |
| `operational` | `25 / 20 / 25 / 30` (`C1:11`, `C2:14`, `C8:12`, `C9:18`) | `40 / 60` | `6–10` | `15–22` (cảnh báo `>32`) | Nhân sự vận hành: một câu một thao tác, rõ tên bộ phận, mốc SLA. |
| `public` | `20 / 20 / 40 / 20` (`C1:9`, `C2:11`, `C5:16`, `C6:12`, `C7:12`) | `53 / 47` | `3–6` | `12–18` (cảnh báo `>28`) | Đại chúng và khách hàng: bỏ Hán - Việt hiếm, xưng trực tiếp "bạn". |

Phần `Auto` gồm `C1 + C4a + C5 + C6 + C7` và phần `Thủ công` gồm `C2 + C3 + C4b + C8 + C9`. Nhóm tiêu chí `1` tách theo tỷ lệ gốc `3:4` (`C1:15`, `C2:20`) nên `operational` giữ `C1:11 / C2:14` (`Auto 40 / Thủ công 60`), còn `public` dồn `40` điểm vào ngôn ngữ bình dị (`C5:16`, `C6:12`, `C7:12`) nên đạt `Auto 53 / Thủ công 47`.

Báo cáo hành chính công theo Nghị định 30/2020/NĐ-CP dùng trọng số `executive` (`35/20/15/30`) kèm Cổng 3, giữ từ công vụ chuẩn nhưng cắt bỏ mở bài sáo rỗng và chuỗi danh từ hóa.

### 1.4. Bản chấm nhanh 3 phút (`50×2`) và 5 thói quen cần bỏ

Khi kiểm tra nhanh trong 3 phút, chấm 4 mục trên thang 50 điểm (`18/10/12/10`) theo 4 bậc rồi nhân đôi thành 100. Phép rút gọn này lệch tối đa 1 điểm ở trọng số từng nhóm tiêu chí:

1. Tín hiệu và dữ kiện có dẫn chứng (18 điểm).
2. Không lặp ý và không rào đón mở bài (10 điểm).
3. Câu gọn, không mắc sáo ngữ và lối công văn hóa (12 điểm).
4. Kết luận trước và rõ ai làm, làm gì, khi nào xong (10 điểm).

Có 5 thói quen "làm văn" cần cắt bỏ khi biên tập báo cáo tiếng Việt:

1. Mở bài "dọn họng" kể hoàn cảnh chung chung trước khi vào kết luận.
2. Chuỗi danh từ hóa kèm động từ rỗng như "tiến hành việc thực hiện công tác".
3. Bị động giấu chủ thể và dịch cứng như "được phê duyệt bởi".
4. Tính từ thổi phồng thay cho con số thực tế như "hết sức tích cực", "đồng bộ".
5. Dùng từ Hán - Việt hiếm gây khó hiểu cho người đọc phổ thông.

### 1.5. Tóm tắt 4 cặp đối chiếu trước – sau (`M1–M4`) và quy trình biên tập 10 phút

| Mẫu đối chiếu | Chế độ | Bản trước (lỗi điển hình) | Bản sau (hướng sửa chuẩn) |
| :--- | :--- | :--- | :--- |
| `M1` Lãnh đạo | `executive` | 230 âm tiết, 4 câu trung bình 57,5, "trong bối cảnh", 0,43 dữ kiện trên 100 âm tiết. | 188 âm tiết, kết luận doanh thu 148 tỷ đồng, 3 quyết định trước 15/10 và 30/11. |
| `M2` Kỹ thuật | `technical` | 208 âm tiết, câu 108 âm tiết, "tiến hành việc đánh giá", "hết sức cấp thiết". | Mẫu 1,2 triệu truy vấn, P50 và P99, giữ rào đón có căn cứ như "gợi ý", "kiểm chứng thêm". |
| `M3` Vận hành | `operational` | 158 âm tiết, bị động giấu chủ thể ("cần được sớm rà soát"), 0 dữ kiện. | `34%` (`412/1.210` phiếu), chốt nhân viên CSKH 15 phút, trưởng ca 2 giờ, chỉ tiêu 31/10. |
| `M4` Đại chúng | `public` | 178 âm tiết, nặng Hán - Việt ("theo quy chuẩn hiện hành", "ngoài ý muốn"). | Mốc 01/11/2026, ngưỡng 10 triệu đồng và 20 triệu đồng, hướng dẫn 3 bước xưng "bạn". |

Quy trình 5 bước biên tập báo cáo trong 10 phút giúp nâng điểm bản thảo trước khi gửi:

1. Chốt người nhận và câu hỏi chính (1 phút) rồi chọn đúng chế độ trong mục 1.3.
2. Đưa kết luận lên 5 dòng đầu (2 phút) và cắt đoạn mở bài hoàn cảnh chung chung.
3. Tìm 7 cụm báo động gồm "trong bối cảnh", "việc", "công tác", "tiến hành", "nhìn chung", "một cách", "bởi" (3 phút).
4. Cắt câu dài hơn 35 âm tiết và chuyển danh sách từ 3 hạng mục sang bảng hoặc gạch đầu dòng (2 phút).
5. Chạy bảng chấm nhanh `50×2` và đối chiếu số liệu với Cổng 1 (2 phút).

### 1.6. Xử lý đoạn thiếu dữ kiện (`thin_paragraphs`): Rút gọn hay Bổ sung dữ kiện

Công cụ gắn cờ `thin_paragraphs` cho các đoạn văn xuôi dài từ `50` âm tiết trở lên khi đoạn có `0` dữ kiện cụ thể hoặc mật độ dưới `1,0` dữ kiện trên `100` âm tiết. Quy tắc này bỏ qua tiêu đề, danh sách, bảng và khối mã. Ngưỡng heuristic `1,0` giữ đúng mức tối thiểu của nhóm đại chúng để các bảng số liệu tốt không che lấp đoạn văn chung chung kề bên. Nếu đoạn vừa sáo rỗng vừa mang ý trọng tâm, hãy cắt sáo ngữ trước rồi bổ sung số liệu cho phần ý chính. Bản thảo còn đoạn thiếu dữ kiện bị giới hạn tối đa dưới `85` điểm cho đến khi sửa xong. Mỗi đoạn thiếu dữ kiện còn lại phải ghi rõ `cut` hoặc `deepen` kèm từ khóa của đoạn đó trong `thin_paragraph_dispositions`.

| Hướng xử lý | Khi nào áp dụng | Cách sửa trực tiếp | Ví dụ mẫu tại chỗ làm việc |
| :--- | :--- | :--- | :--- |
| **Rút gọn** (`cut`) | Đoạn lặp ý `C3`, mở kết rào đón hoặc chứa sáo ngữ `C6`. | Xóa cả đoạn hoặc rút gọn về `1` câu nối sang bảng dữ liệu. | Rút gọn đoạn "Trong bối cảnh nhiều thách thức..." thành `1` câu mở đầu: "Quý 3/2026 ghi nhận doanh thu giảm 12 tỷ đồng." |
| **Bổ sung dữ kiện** (`deepen`) | Đoạn thuộc phần nguyên nhân, tác động, bằng chứng hay kiến nghị nhưng thiếu số đo và người làm. | Bổ sung con số có đơn vị, mốc đối chiếu, đầu mối và hạn chót cụ thể. | Đổi "Cần đẩy mạnh rà soát quy trình vận hành." thành "Phòng Vận hành rà soát 4 bước bàn giao phiếu và chốt SLA 24 giờ trước ngày 31/10/2026." |

## 2. 12 chiều bằng chứng và giới hạn lập luận (`audit_evidence`)

Trong 12 chiều dưới đây, lệnh `score` tự động đếm 4 nhóm dấu hiệu `d1`, `d6`, `d11`, `d12` cùng tỷ lệ `%`, lệch mẫu số và rào đón trong khối `audit_evidence`.

| Mã | Chiều | Câu hỏi kiểm tra trên bản thảo |
| :---: | :--- | :--- |
| `D1` | Phân tích | Kết luận có đi từ hiện tượng xuống nguyên nhân kiểm soát không? |
| `D2` | Sáng tạo | Cách tổ chức thông tin có giúp người đọc quyết định nhanh hơn không? |
| `D3` | Cảm xúc | Có từ ngữ biểu cảm cá nhân lấn át dữ kiện không? |
| `D4` | Chính xác ngôn ngữ | Thuật ngữ, số liệu và đơn vị có nhất quán không? |
| `D5` | Đạo đức | Bản thảo có bảo vệ quyền lợi khách hàng và tính toàn vẹn số liệu không? |
| `D6` | Tư duy chiến lược | Kiến nghị có điều kiện, phương án dự phòng và người chịu trách nhiệm không? |
| `D7` | Truy vết lịch sử | Có đối chiếu cam kết và kết quả các kỳ trước không? |
| `D8` | Thích ứng người đọc | Mỗi cấp người đọc có phần tóm tắt phù hợp không? |
| `D9` | Chuyên môn | Thuật ngữ chuyên ngành có đúng và đủ sâu không? |
| `D10` | Trực giác | Có nhận định nào dựa trên cảm tính thay vì dữ liệu không? |
| `D11` | Thời gian | Mốc quá hạn, đếm ngược và hạn xử lý có cụ thể không? |
| `D12` | Tự giới hạn | Bản thảo có nêu rõ giới hạn bằng chứng và điều kiện đổi kết luận không? |

## 3. Kỹ thuật đặt tiêu đề và mở đoạn theo từng kiểu giọng

### 3.1. Tiêu đề cụm danh từ ngắn hoặc câu hỏi điều hành trực diện (`DIRECT_EXECUTIVE_GATEKEEPER`)

Khi trình cấp phê duyệt cao nhất, dòng tiêu đề Markdown chỉ dùng nhãn định vị từ `2` đến `6` chữ theo `VIS-HEAD-001..003`. Trong bảng tóm tắt, đặt câu hỏi trực diện như *"Hạ tầng đã sẵn sàng tải thực tế chưa?"* rồi nêu rõ trạng thái đạt hay chưa ở câu đầu.

### 3.2. Câu mở đầu hai vế đối lập dưới tiêu đề (`BALANCED_COMPARATIVE_SUPERVISORY`)

Sau dòng tiêu đề ngắn, viết câu mở đầu hai vế để ghi nhận bước tiến của đơn vị mà không làm mờ rủi ro trọng yếu. Mở vế đầu bằng kết quả cụ thể, nối bằng chữ *nhưng* rồi nêu điểm nghẽn chủ yếu. Cách này giúp người đọc nắm kết luận ngay từ dòng đầu thay vì nhồi hai vế vào tiêu đề `#`.

### 3.3. Nhãn phân đoạn văn xuôi kết thúc bằng dấu chấm (`.`)

Áp dụng cho đoạn văn độc lập theo khung 5 bước (*Thực trạng và bằng chứng.*, *Yêu cầu cần đạt.*, *Nguyên nhân kiểm soát.*, *Rủi ro và ảnh hưởng.*, *Kiến nghị kiểm toán.*). Đặt nhãn ngắn kết thúc bằng dấu chấm ngay đầu đoạn văn xuôi (không thêm dấu gạch đầu dòng `-` hay số thứ tự) rồi viết tiếp câu chủ đề trên cùng một dòng.

### 3.4. Thứ tự tóm tắt nhận định trong ô bảng theo dõi (2 đến 4 mệnh đề ngắn)

Khi viết cột nhận xét tiến độ trong bảng lớn, hãy giữ thứ tự cố định. Mở đầu bằng trạng thái thời hạn (*quá hạn 62 ngày*, *còn 13 ngày đến hạn*, *chưa giao hạn cụ thể*), tiếp theo là độ lùi hạn (*dự kiến lùi 92 ngày*). Cuối cùng, chốt chất lượng đầu ra (*kết quả mới dừng ở hoạt động trung gian, chưa có sản phẩm kiểm chứng*).

## 4. 6 nguyên tắc dẫn số liệu và giới hạn bằng chứng

Công cụ [scripts/vi_scanner.py](../scripts/vi_scanner.py) tự động kiểm tra 6 nguyên tắc này qua quy tắc `VIS-STRUCT-002` và khối `audit_evidence` trong lệnh `score`:

### 4.1. Ghép cặp `Tử số/Mẫu số (Tỷ lệ %)` khi xác nhận kết luận

Không viết tỷ lệ phần trăm đứng trơ một mình. Cách viết thiếu mẫu số rất dễ che giấu quy mô mẫu nhỏ. Hãy ghi đủ cả tử số, mẫu số và tỷ lệ, chẳng hạn *Có 138/213 đơn vị gửi báo cáo đánh giá, tương đương 64,8%*.

### 4.2. Tách bạch hoạt động trung gian với đầu ra kiểm chứng được

Họp bàn, gửi công văn nhắc hay hướng dẫn lại chưa phải kết quả hoàn thành. Các hoạt động này chỉ phản ánh tiến độ xử lý trung gian. Chỉ ghi nhận đã đóng lỗi khi đơn vị có biên bản nghiệm thu hoặc kết quả kiểm tra lại thực tế đạt yêu cầu.

### 4.3. Tách tỷ lệ hoàn thành không lỗi khỏi tỷ lệ thực hiện còn vướng mắc

Tuyệt đối không gộp giao dịch còn lỗi vào tỷ lệ hoàn thành chung. Báo cáo kiểm thử phải tách rõ ba nhóm kết quả: hoàn thành không lỗi, thực hiện được nhưng còn vướng thao tác và không thực hiện được.

### 4.4. Không dùng cân đối tổng hợp hoặc bù trừ ròng để kết luận khớp đúng từng dòng

Tổng phát sinh Nợ bằng tổng phát sinh Có không chứng minh dữ liệu khớp ở cấp giao dịch đơn lẻ. Tương tự, tổng chênh lệch ròng bằng 0 do các khoản thừa thiếu tự bù trừ nhau vẫn có thể che khuất lỗi. Khi đối soát dữ liệu tài chính, hãy kiểm tra theo tổng giá trị tuyệt đối của chênh lệch trên từng tài khoản và hợp đồng.

### 4.5. Tam giác đối chứng đa nguồn và kiểm soát trôi mẫu số

Khi nhiều nguồn cùng báo cáo về một sự kiện, hãy đặt các con số cạnh nhau trong cùng một câu để đối chiếu trực tiếp. Kết hợp chạy `python scripts/vi_scanner.py score` để kiểm tra `ung_vien_lech_mau_so` và `so_cau_phan_tram_khong_neo`, phát hiện sớm chỗ lệch mẫu số hoặc sót tiêu đề (`template_title_mismatch`).

### 4.6. Thống nhất từ tình thái và phạm vi đánh giá (`Metacognition`)

Với sự kiện đã xảy ra và có số liệu, dùng động từ khẳng định hoặc phủ định dứt khoát (*mới đạt 48,6%*, *chưa hoàn thành*). Khi nêu hệ quả rủi ro tương lai nếu vận hành sớm, chỉ dùng đúng một từ tình thái *có thể* (*Khách hàng có thể bị tính sai dư nợ*). Không khẳng định tuyệt đối vô căn cứ và không chồng nhiều từ rào đón. Đầu báo cáo luôn nêu rõ nguồn dữ liệu tạm giả định, phạm vi chưa kiểm chứng độc lập và điều kiện thay đổi ý kiến đánh giá.

## 5. Chuyển ngữ từ dữ liệu kỹ thuật và báo cáo tiến độ sang văn phong quản trị

Ba tình huống dưới đây đối chiếu cách chuyển câu chữ từ báo cáo tiến độ hoặc nhật ký kỹ thuật sang giọng văn quản trị. Cả hai phương án viết lại đều bảo toàn 100% số liệu gốc:

| Câu gốc trong báo cáo tiến độ hoặc nhật ký kỹ thuật | Chuyển sang giọng **Giám sát đối sánh hai chiều** (`BALANCED_COMPARATIVE_SUPERVISORY`) | Chuyển sang giọng **Quản trị cổng chặn trực diện** (`DIRECT_EXECUTIVE_GATEKEEPER`) |
| :--- | :--- | :--- |
| "Trong mẫu khảo sát, 84,9% giao dịch được ghi nhận hoàn thành, kể cả các trường hợp còn vướng mắc thao tác; 65/67 phiếu lỗi đã được đánh dấu xử lý xong sau khi hướng dẫn lại trên bảng theo dõi." | "Đợt diễn tập đã thu thập được phản hồi trên diện rộng (điểm cải thiện). Tuy nhiên, tỷ lệ giao dịch hoàn thành không lỗi chỉ đạt 67,5%, còn 17,4% giao dịch vẫn vướng thao tác. Riêng 65/67 phiếu lỗi mới dừng ở bước hướng dẫn lại trên bảng theo dõi, chưa có bằng chứng kiểm tra thực tế." | "Chất lượng vận hành chưa đạt điều kiện nghiệm thu. Nhóm giao dịch còn lỗi hoặc không thực hiện được chiếm tới 32,5%. Cả 65/67 phiếu lỗi báo đóng mới dừng ở bước hướng dẫn trung gian, chưa có kết quả kiểm chứng lại." |
| "Tổng số dư Nợ bằng tổng số dư Có trên bảng tổng hợp cuối ngày. Có 06 giao dịch gốc báo lệch nhưng là 03 cặp bút toán điều chỉnh thủ công bù trừ đúng nhau nên tổng chênh lệch bằng 0." | "Bảng cân đối tổng hợp cuối ngày ghi nhận tổng Nợ khớp tổng Có. Tuy nhiên, số tổng hợp cân bằng nhờ 03 cặp bút toán thủ công tự bù trừ nhau. Kết quả này chưa chứng minh dữ liệu khớp từng dòng nếu chưa đối soát theo tổng giá trị tuyệt đối." | "Rủi ro sai lệch sổ kế toán ở cấp giao dịch đơn lẻ. Quy tắc ghép cặp hiện tại cho phép các khoản lệch tự bù trừ nhau khi tổng Nợ bằng tổng Có. Cơ chế này có thể che khuất sai sót số dư từng khách hàng nếu không đối soát theo giá trị tuyệt đối." |
| "Sự cố mất kết nối cổng tích hợp lúc 10:40 gây sập toàn tuyến trong 16 phút do thiếu cơ chế giao dịch phân tán hai pha, khiến 01 giao dịch mở sổ tiết kiệm 9 tỷ đồng bị trừ tiền nhưng chưa sinh hợp đồng." | "Từ 10:40 đến 10:56, cổng tích hợp mất kết nối làm gián đoạn giao dịch trực tuyến trong 16 phút. Do thiếu cơ chế đồng bộ hai chiều, tài khoản khách hàng đã bị trừ 9 tỷ đồng. Hệ thống lõi khi đó vẫn chưa khởi tạo hợp đồng tiền gửi." | "Lỗ hổng đồng bộ giao dịch trên kênh số có thể gây trừ tiền khống của khách hàng. Trong 16 phút ngắt kết nối, khách hàng bị trừ 9 tỷ đồng nhưng hệ thống không sinh sổ tiết kiệm và không tự hoàn tiền. Yêu cầu tạm dừng bước chuyển đổi cho đến khi nghiệm thu xong cơ chế tự động hoàn trả." |

### Chuyển ngữ thuật ngữ kỹ thuật CNTT sang ngôn ngữ quản trị

| Diễn đạt kỹ thuật | Cách viết cho cấp phê duyệt |
| :--- | :--- |
| `Deadlock bảng dữ liệu, API timeout 502/504 ở tải 100 tps` | Khi tải giao dịch tăng cao, hệ thống bị nghẽn và gián đoạn xử lý trong `[N]` phút. |
| `Thiếu giao dịch phân tán hai pha qua ESB` | Kênh số chưa đồng bộ hoàn trả khi mất kết nối, có thể trừ tiền khách nhưng chưa tạo hợp đồng. |
| `Chưa mask dữ liệu PII trên môi trường thử nghiệm` | Đơn vị dùng dữ liệu khách hàng thật khi thử nghiệm, vi phạm quy định bảo vệ dữ liệu cá nhân. |
| `Chạy khóa sổ cuối ngày chưa đạt, lỗi đối chiếu sổ cái` | Chưa kiểm chứng khóa sổ cuối ngày, số dư giữa sổ chi tiết và sổ cái đang lệch `[X]` đồng. |
| `Kế hoạch quay lui hệ thống chưa được kiểm thử` | Đơn vị chưa diễn tập phương án quay lại hệ thống cũ khi chuyển đổi gặp sự cố. |
| `Tỷ lệ đạt kiểm thử 89% nhưng còn lỗi mức nghiêm trọng 1 và 2` | Kiểm thử người dùng còn `[N]` lỗi nghiêm trọng chưa xử lý nên chưa đủ điều kiện vận hành an toàn. |

## 6. Quy trình biên tập đầu vào và hậu kiểm

Phần này tổng hợp quy trình xử lý từ vựng, quy trình dịch, khung yêu cầu đầu vào và nhịp hậu kiểm để giữ nguyên dữ kiện gốc trước khi bàn giao.

### 6.1. 4 bước xử lý từ vựng AI

1. Xóa biển báo dẫn dắt. Cắt các cụm chỉ báo thông tin sắp xuất hiện. Ví dụ: "Điều quan trọng cần lưu ý là", "Không thể phủ nhận rằng", "Hãy cùng khám phá". Mở câu trực tiếp bằng chủ thể hoặc dữ kiện.
2. Hạ động từ vĩ mô. Đổi động từ khẩu hiệu sang động từ kiểm chứng được. Ví dụ: "mở rộng" thành "phân tích", "xây dựng" thành "lập", "tối ưu hóa" thành "giảm 12% thời gian chờ".
3. Kiểm soát tính từ bằng số liệu. Chỉ giữ tính từ khi nó đi kèm kích thước, tốc độ, chi phí hoặc hiệu suất. Bỏ `"đầy đủ"`, `"liền mạch"`, `"đột phá"` nếu không có số đo.
4. Thay ẩn dụ và từ nối cứng. Bỏ "tấm thảm đa sắc", "ngọn hải đăng", "bức tranh toàn cảnh". Thay từ nối đầu đoạn bằng mạch ý tự nhiên.

### 6.2. 4 bước phi ngôn từ hóa khi dịch

1. Đọc hiểu toàn đoạn. Nắm ngữ cảnh, giọng điệu và đơn vị ý nghĩa trước khi chuyển ngữ.
2. Phi ngôn từ hóa. Xóa vỏ từ ngữ và trật tự cú pháp nguồn khỏi trí nhớ ngắn hạn. Giữ lại các đơn vị ý nghĩa.
3. Tái ngôn từ hóa. Viết lại bằng cấu trúc Đề–Thuyết, chuỗi động từ và từ láy tiếng Việt. Không giữ trật tự giới từ, định ngữ hay bị động của bản gốc.
4. Đọc thầm liên tục. Chỗ nào làm chậm nhịp đọc hoặc vấp nghĩa là chỗ còn cấu trúc ngoại lai. Sửa lại trước khi bàn giao.

### 6.3. Khung yêu cầu đầu vào `VEC`

Khung `VEC` xác định ba thông tin tối thiểu trước khi viết.

| Thành phần | Câu hỏi phải trả lời | Ví dụ |
| :--- | :--- | :--- |
| `V` (Vai trò) | Ai viết và chịu trách nhiệm nội dung? | Chuyên viên kiểm soát nội bộ viết cho Ban điều hành. |
| `E` (Bằng chứng) | Dữ kiện nào bắt buộc phải giữ? | Số liệu, ngày tháng, điều kiện, tên nguồn. |
| `C` (Cấu trúc) | Người đọc cần kết luận gì trước? | Kết luận trước, bằng chứng sau, kiến nghị cuối. |

### 6.4. Master Prompt 6 tầng

1. Role. Nêu vai trò chuyên môn cụ thể, không dùng vai trò chung.
2. Context. Nêu sản phẩm, nhóm người đọc hẹp và lợi thế cạnh tranh.
3. Task. Nêu sản phẩm bàn giao, độ dài và định dạng.
4. Anti-AI Constraints. Cấm từ trong [pattern-bank.md](pattern-bank.md), cấm gạch ngang dài và cấu trúc đối lập giả.
5. Examples. Dán 2 đến 3 đoạn mẫu do người viết tự viết để nạp nhịp điệu.
6. Output Format. Chốt kiểu trình bày, đơn vị số liệu và nhãn trạng thái.

### 6.5. 3 tầng kiểm soát

1. Bước đầu vào. Xác định đủ khung `VEC` và Master Prompt sáu tầng. Buộc gắn nhãn `[CHECK]` ở mọi chỗ thiếu nguồn.
2. Bước trọng tài. Dùng một phiên độc lập đối chiếu 25 cấu trúc AI và 25 cấu trúc dịch thô. Chỉ xuất mã lỗi và hướng sửa trong một dòng.
3. Bước hậu kiểm. Kiểm tra từng số liệu, mở từng đường dẫn, thay ví dụ chung bằng tình huống thật và đọc to để bắt câu giống thông cáo.

### 6.6. Lệnh kiểm tra trước khi bàn giao

```bash
python -B scripts/vi_scanner.py scan TEP.md --json
python -B scripts/vi_scanner.py score TEP.md --audience executive --auto-only
python -B scripts/vi_scanner.py score TEP.md --audience executive --step2-review step2.json --json
python -B scripts/vi_scanner.py verify BAN_GOC.md BAN_SAU_SUA.md
```

`scan` phải có `error_count = 0`. Lệnh `score` thoát mã `3` (`PENDING_GATES_AND_STEP2`) khi thiếu `--step2-review`, trả `0` khi `--auto-only` qua `scan_gate` hoặc `1` nếu lỗi chặn. Điểm cuối (`0–100`) chỉ xuất hiện khi `scan_gate` đạt và `--step2-review` qua kiểm định bằng chứng cùng `3` Cổng bắt buộc. `verify` bảo toàn số liệu, phủ định, điều kiện và mức chắc chắn.

## 7. Sổ tay giọng văn báo cáo quản trị và bảo đảm

Đây là bản tổng hợp theo chức năng, không phải bản sao của một hồ sơ cá nhân. Nội dung chỉ mô tả lựa chọn câu chữ, cấu trúc và cách dẫn bằng chứng trong câu chữ của văn bản. Sổ tay không dùng để suy đoán tính cách, năng lực hay động cơ của người viết.

### 7.1. Nguyên tắc chung

1. Kết luận trước. Câu đầu mỗi mục trả lời câu hỏi quan trọng nhất của người đọc.
2. Câu ngắn, ý rõ. Giữ câu văn xuôi trong khoảng `15–23` từ. Câu dài hơn `35` từ phải tách.
3. Nguyên tắc bằng chứng. Chưa có bằng chứng thì chưa được xem là hoàn thành.
4. Cổng điều kiện. Mọi kiến nghị phải nêu điều kiện, mốc thời gian và người chịu trách nhiệm.
5. Nhãn trạng thái. Dùng nhãn cố định cho hoạt động trung gian và đầu ra kiểm chứng.
6. Số liệu có mẫu số. Không nêu tỷ lệ phần trăm đứng một mình.
7. Một ẩn dụ tối đa. Chỉ dùng khi giúp giải thích cơ chế, không dùng để trang trí.
8. Ẩn danh. Không ghi tên đơn vị, dự án, khách hàng hoặc mã định danh nội bộ.

### 7.2. Cấu trúc báo cáo và tiêu đề

Báo cáo chuẩn chia ba phần theo chức năng, không chia theo nguồn dữ liệu.

| Phần | Nội dung | Người đọc chính |
| :--- | :--- | :--- |
| Mở đầu | Phạm vi, căn cứ, giới hạn bằng chứng và kết luận tổng quát. | Cấp phê duyệt |
| Thân bài | Hiện trạng, đối sánh, nguyên nhân gốc và điều kiện kiểm chứng. | Cấp điều hành và chuyên môn |
| Kết luận | Kết luận, kiến nghị, điều kiện dừng và phụ lục truy vết. | Cấp phê duyệt và kiểm soát |

Quy tắc tiêu đề:

- Tiêu đề cấp 1 viết hoa, đánh số La Mã và nêu đúng chức năng phần.
- Tiêu đề cấp 2 dùng cụm danh từ định vị từ `2` đến `6` chữ theo `VIS-HEAD-001..003`. Phần nhận định hoàn chỉnh hoặc hai vế tách bằng dấu hai chấm đặt ngay ở câu mở đầu bên dưới tiêu đề.
- Không đặt tiêu đề rỗng kiểu "Kết quả", "Tình hình" hoặc "Một số vấn đề".
- Không dùng Title Case kiểu tiếng Anh cho tiêu đề tiếng Việt.

Khối kết luận `takeaway` đặt cuối mỗi mục. Khối này mở bằng trạng thái bằng chứng, rồi nêu hệ quả vận hành. Hộp `comparison_box` đặt hai cột "Điểm cải thiện" và "Điểm chưa cải thiện" để giữ tính khách quan hai chiều.

### 7.3. Nhịp câu và số liệu

- Câu văn xuôi trung bình `15–23` từ. Đoạn ngắn tối đa `2` câu.
- Biên độ nhịp câu `CV` từ `0,45` đến `0,66` cho báo cáo quản trị.
- Số đếm dưới `10` viết hai chữ số cho sự cố, hồ sơ, mẫu và hệ thống: `01` đến `09`.
- Dấu thập phân dùng dấu phẩy. Dấu phân tách hàng nghìn dùng dấu chấm.
- Cặp số liệu luôn ghi `Tử số/Mẫu số (Tỷ lệ %)`.
- Nhãn hoàn thành chỉ dùng khi có đầu ra kiểm chứng.

| Bối cảnh | Độ dài câu mục tiêu | Mật độ số / 1.000 từ | Ghi chú |
| :--- | :---: | :---: | :--- |
| Báo cáo ngắn trình cấp phê duyệt | `15–20` từ | `40–50` | Ưu tiên kết luận và điều kiện dừng. |
| Báo cáo giám sát nhiều kỳ | `20–25` từ | `45–60` | Giữ nhãn đối sánh và truy vết lịch sử. |
| Hồ sơ bảo đảm kỹ thuật | `10–19` từ | `60–85` | Giữ mã lỗi, khung giờ và phép tính. |

### 7.4. Bằng chứng và truy vết

Bảy nhãn bằng chứng dùng thống nhất trong toàn bộ hồ sơ:

```text
[FACT]      Hiện vật hoặc số liệu đã kiểm chứng.
[CLAIM]     Lời tự công bố của đơn vị, chưa kiểm chứng độc lập.
[INFERENCE] Suy luận có căn cứ từ dữ kiện đã nêu.
[GAP]       Phần dữ liệu còn thiếu hoặc hồ sơ chưa thu thập.
[RISK]      Hệ quả tiềm ẩn nếu không xử lý.
[DECISION]  Quyết định hoặc điều kiện do cấp có thẩm quyền ban hành.
[MÂU THUẪN] Hai nguồn hoặc hai trang nêu số liệu khác nhau.
```

Bảng truy vết tối thiểu gồm năm cột.

| Mã | Nhận định | Nhãn | Nguồn hoặc hiện vật | Trạng thái |
| :--- | :--- | :---: | :--- | :--- |
| `E01` | Số liệu hoàn thành | `[FACT]` | Biên bản đối chiếu có chữ ký | Đã kiểm chứng |
| `E02` | Tỷ lệ tham gia | `[CLAIM]` | Báo cáo tự cập nhật của đơn vị | Chưa kiểm chứng |
| `E03` | Nguyên nhân chênh lệch | `[INFERENCE]` | Nhật ký và phép tính đối chiếu | Cần kiểm tra lại |

Phân nhóm người đọc theo ba cấp: cấp phê duyệt nhận kết luận và điều kiện dừng, cấp điều hành nhận đối sánh và kiến nghị, cấp kỹ thuật nhận mã lỗi và phụ lục. Mỗi cấp chỉ đọc phần phục vụ quyết định của mình.

### 7.5. Cổng và quyết định

Năm cổng chuyển đổi kiểm soát điều kiện trước khi mở vận hành chính thức.

```text
G0  Điều kiện tiên quyết, tài liệu vận hành đã duyệt, mốc chốt dữ liệu nguồn.
G1  Sau nạp dữ liệu: bảng kiểm soát tệp, nhật ký nạp và bản ghi bị từ chối.
G2  Sau đối soát: cân đối sổ cái, đối soát từng tầng và chữ ký đồng phê duyệt.
G3  Sau chạy xử lý cuối ngày đầu tiên: chuyển ngày, lỗi tồn đọng và bút toán dồn tích.
G4  Sau kiểm thử vận hành: giao dịch trọng yếu, kênh số và quyết định mở hoặc quay lui.
```

Bảy lớp đối soát dữ liệu, không dùng tổng ròng để kết luận khớp đúng.

```text
L1  Số lượng bản ghi giữa nguồn và hệ thống đích.
L2  Tổng giá trị tài chính tách theo Nợ, Có và từng loại tiền tệ.
L3  Trường định danh và tham số nghiệp vụ trọng yếu.
L4  Số dư từng tài khoản theo tổng giá trị tuyệt đối của chênh lệch.
L5  Khớp đúng giữa sổ cái và sổ chi tiết.
L6  Biến động dữ liệu trước và sau lần chạy xử lý cuối ngày đầu tiên.
L7  Chọn mẫu phân tầng đủ độ tin cậy thống kê.
```

18 điều kiện dừng bắt buộc `SL01–SL18`:

```text
SL01  Lệch số dư ngoài danh mục đã được phê duyệt.
SL02  Sai lệch số lượng bản ghi chưa giải trình.
SL03  Thiếu chữ ký đồng phê duyệt của kế toán và quản trị rủi ro.
SL04  Sổ cái mất cân đối.
SL05  Bút toán dồn tích sai kỳ hoặc sai lãi suất.
SL06  Sự cố nghiêm trọng chưa đóng.
SL07  Giao dịch trọng yếu chưa kiểm thử đầu cuối.
SL08  Kênh số chưa đạt kiểm thử chịu tải.
SL09  Chưa có kết quả kiểm thử lại của lỗi nghiêm trọng.
SL10  Chưa đối soát dữ liệu chuyển đổi theo đơn vị.
SL11  Chưa xác định phạm vi triển khai.
SL12  Thiếu kế hoạch quay lui đã diễn tập.
SL13  Lỗ hổng phân quyền đặc quyền hoặc mật khẩu trống.
SL14  Chưa tách nhiệm vụ tạo lập và phê duyệt.
SL15  Thiếu biên bản xác nhận của đơn vị nghiệp vụ.
SL16  Thiếu chứng từ gốc cho giao dịch trọng yếu.
SL17  Công cụ đối soát chưa được kiểm định.
SL18  Chưa đủ bộ hồ sơ tối thiểu trước mốc chuyển đổi.
```

22 yêu cầu bằng chứng `ER01–ER22`:

```text
ER01  Danh mục phạm vi và mốc chốt dữ liệu.
ER02  Runbook đã phê duyệt.
ER03  Bảng kiểm soát tệp nạp.
ER04  Nhật ký nạp và bản ghi bị từ chối.
ER05  Báo cáo đối soát từng lớp.
ER06  Chữ ký đồng phê duyệt của kế toán và quản trị rủi ro.
ER07  Nhật ký chạy xử lý cuối ngày.
ER08  Danh mục lỗi nghiêm trọng và trạng thái đóng.
ER09  Biên bản kiểm thử lại có xác nhận của đơn vị.
ER10  Kết quả kiểm thử đầu cuối giao dịch trọng yếu.
ER11  Báo cáo kiểm thử chịu tải kênh số.
ER12  Kế hoạch quay lui đã diễn tập.
ER13  Danh mục thay đổi cấu hình trước mốc chuyển đổi.
ER14  Báo cáo phân quyền và tách nhiệm vụ.
ER15  Danh mục tài khoản đặc quyền và biện pháp kiểm soát.
ER16  Biên bản đối chiếu dữ liệu theo đơn vị.
ER17  Danh mục chênh lệch và biên bản xử lý.
ER18  Xác nhận của kế toán trưởng.
ER19  Xác nhận của giám đốc quản trị rủi ro.
ER20  Kế hoạch truyền thông và hỗ trợ người dùng.
ER21  Nhật ký sự cố và thời gian khắc phục.
ER22  Báo cáo tổng hợp sau chuyển đổi.
```

Quy trình ra quyết định bốn bước:

1. Công bố tiêu chí nghiệm thu bằng số liệu và danh mục điều kiện bắt buộc.
2. Chỉ ghi nhận hoàn thành khi có đầu ra kiểm chứng.
3. Lập sổ ngoại lệ ghi rõ người chấp nhận rủi ro, biện pháp thay thế và hạn xử lý.
4. Chọn giảm phạm vi, thử nghiệm hẹp hoặc dời mốc nếu điều kiện chặn chưa đạt.

### 7.6. Kiến nghị và đối chiếu

Mẫu câu kiến nghị: `Chỉ ... khi ...`. Ví dụ: "Chỉ đóng lỗi khi có biên bản kiểm thử lại đạt." Câu kiến nghị phải nêu chủ thể, điều kiện và bằng chứng hoàn tất.

Bảng đối chiếu hai chiều tối thiểu gồm bốn cột.

| Tiêu chí | Điểm cải thiện | Điểm chưa cải thiện | Bằng chứng |
| :--- | :--- | :--- | :--- |
| Phạm vi | Mở rộng số kịch bản | Thiếu kịch bản trọng tâm | Danh mục kịch bản |
| Dữ liệu | Giảm chênh lệch tổng | Còn lệch từng tài khoản | Báo cáo đối soát |
| Kiểm soát | Bổ sung chữ ký | Chưa tách nhiệm vụ | Biên bản phê duyệt |

Một nhận định chuẩn đi theo năm bước:

1. Nêu trạng thái bằng một câu kết luận.
2. Dẫn số liệu tử số, mẫu số và tỷ lệ.
3. Chỉ ra yêu cầu chuẩn hoặc điều kiện phải đạt.
4. Phân tích nguyên nhân kiểm soát hoặc phần còn thiếu sót.
5. Chốt hệ quả vận hành và kiến nghị có điều kiện.

### 7.7. Danh mục kiểm tra trước khi bàn giao

- Mỗi mục mở bằng kết luận, không mở bằng bối cảnh chung.
- Câu văn xuôi không vượt `35` từ.
- Tỷ lệ phần trăm phải có tử số và mẫu số.
- Nhận định phải có nhãn bằng chứng hoặc nguồn cụ thể.
- Kiến nghị phải có điều kiện, chủ thể và hạn xử lý.
- Tránh câu ba phải, khen nịnh hoặc khoe phủ sóng truyền thông.
- Loại bỏ lộ trình giả, bảng giải thích điều hiển nhiên hoặc kịch bản hù dọa.
- Tuyệt đối không ghi tên đơn vị, dự án, khách hàng hoặc mã định danh nội bộ.
- Chạy `scan`, `score` và `verify` trước khi bàn giao.

### 7.8. Bố cục ba lớp, khung 5C và chống nói quá hoặc nói nhẹ

Quy chuẩn dưới đây tổng hợp từ 15 báo cáo kiểm toán và tư vấn giám sát đã duyệt.

| Lớp tài liệu | Dung lượng mục tiêu | Nội dung bắt buộc | Phần cấm đưa ra ngoài |
| :--- | :--- | :--- | :--- |
| Trang đầu | Tối đa 1 trang, `150–350` từ kèm bảng `3–6` dòng | Kết luận câu đầu, mốc quá hạn, giới hạn phạm vi, `3–5` quyết định cần chỉ đạo | Nhật ký theo phút, tên bảng dữ liệu, mã lỗi kỹ thuật, danh sách sự cố lẻ |
| Thân bài | `2.000–4.000` từ, mỗi đoạn tối đa `2` câu | Tác động quy đổi sang tiền, khách hàng, dịch vụ hoặc tuân thủ | Bảng lặp số liệu, chép nguyên văn báo cáo đơn vị, mô tả kỹ thuật thừa |
| Phụ lục | Đánh số `Phụ lục 1`, `Phụ lục 2`, `Phụ lục 3` | Chi tiết đủ đối chiếu hai chiều với từng nhận định thân bài | Kết luận mới không có ở thân bài, ảnh thừa, nhật ký thô hàng nghìn dòng |
| Giấy tờ làm việc | Lưu nội bộ, không gửi kèm báo cáo mặc định | Bằng chứng gốc kèm `SHA256`, biến thể tên đơn vị, biên bản rà soát | Mã theo dõi nội bộ (`EV-xx`, `WP-xx`, `CL-xx`, `GAP-xx`) |

Phát hiện kiểm toán trình bày theo khung `5C` rút gọn theo từng cấp đọc:
- Trang đầu chỉ giữ ba mảnh trên một dòng bảng gồm tên ngắn ở cột đầu, Hiện trạng kèm mức xác minh và Quyết định cần chỉ đạo. Nếu đặt thêm cột hệ quả thì viết ngắn dưới `12` từ và không đưa lên tiêu đề Markdown.
- Thân bài nêu ba thông tin phân loại (Hạng rủi ro, sáu mức bằng chứng kèm `not_measured` khi thiếu dữ liệu và năm màu giám sát). Mỗi phát hiện đi đủ Tiêu chí, Hiện trạng, Nguyên nhân, Hệ quả, Kiến nghị và Ý kiến Đơn vị.
- Mẫu phi thống kê nêu đủ năm thông số: quần thể, cỡ mẫu, số lỗi, tỷ lệ mẫu và câu không ngoại suy.
- Nguyên nhân gốc truy vấn 5 Whys tới bốn nhóm kiểm soát (thiết kế kiểm soát, trống đầu mối, thiếu đào tạo hoặc quá tải), không quy kết động cơ cá nhân.
- Bảng kiến nghị tách khắc phục ngắn hạn khỏi ngăn tái diễn với bốn cột: Kết quả cần đạt, Bằng chứng đóng, Một chức danh chủ trì và Ngày lịch `dd/mm/yyyy`.

Trích dẫn văn bản phải ghi rõ chủ đề trong câu (*"theo Thông báo về tổ chức đào tạo ngày..."*), giữ đủ kính ngữ `Ông` hoặc `Bà` trước tên riêng và tránh viết tắt dễ nhầm. Trước khi phát hành, đối chiếu hai chiều số liệu, quét `audit_report` đạt `0` lỗi và kiểm tra bản PDF bằng mắt về phông chữ, tràn lề, thứ tự ưu tiên từ cao xuống thấp.

| Tình huống | Nói quá hoặc tuyệt đối (Cấm) | Nói nhẹ hoặc né tránh (Cấm) | Diễn đạt chuẩn xác |
| :--- | :--- | :--- | :--- |
| Đối chiếu pháp luật | "Quy định hiện đã lỗi thời, hết hiệu lực hoặc trái pháp luật." | "Nội dung quy định cơ bản vẫn phù hợp thực tế vận hành." | Quy định chưa cập nhật theo văn bản hiệu lực từ `[dd/mm]`, chưa khớp Khoản, Điều liên quan. |
| Không thấy hồ sơ | "Đơn vị bỏ sót hoàn toàn và không thực hiện kiểm thử." | "Hồ sơ đang trong quá trình hoàn thiện thủ tục ký duyệt." | Đơn vị chưa quy định nội dung này, hoặc đến `[dd/mm]` tổ kiểm toán chưa tìm thấy hồ sơ chứng minh. |
| Phạm vi kiểm tra | "Đối chiếu và đáp ứng 100% toàn bộ tiêu chí pháp luật." | "Cơ bản bám sát các yêu cầu trọng tâm của quy định." | Đã đối chiếu `[A]/[B]` tiêu chí thuộc phạm vi kỳ kiểm toán. Tỷ lệ đạt chỉ phản ánh tập tiêu chí đã chọn. |
| Quá hạn đóng lỗi | "Đơn vị trì trệ, thiếu trách nhiệm làm dự án thất bại." | "Nhiệm vụ đang tích cực phối hợp, dự kiến sớm hoàn tất." | Nhiệm vụ quá hạn `[N]` ngày. Cập nhật mới dừng ở bước trình phê duyệt, chưa có văn bản ban hành kiểm chứng. |
| Hai nguồn lệch nhau | "Bộ phận dự án cố ý làm sai lệch số liệu báo cáo." | "Số liệu chênh nhẹ do thời điểm tổng hợp khác nhau." | Hai nguồn cùng kỳ chốt ghi `[A]` và `[B]`. Khi chưa giải trình nguyên nhân lệch, chưa đủ căn cứ kết luận. |
| Còn lỗi chặn | "Hệ thống chắc chắn sẽ sập khi đưa vào vận hành thật." | "Tiến độ đạt 89%, cơ bản sẵn sàng, chỉ còn vài lưu ý nhỏ." | Kiểm thử đạt `[X]%` nhưng còn `[N]` lỗi nghiêm trọng và chưa đối soát sổ cái. Hệ thống chưa đủ điều kiện vận hành. |
| Sát mốc vận hành | "Hệ thống hoàn toàn không thể đưa vào vận hành." | "Hệ thống cơ bản đáp ứng kế hoạch, tiếp tục theo dõi thêm." | Đến `[dd/mm]`, chưa đủ cơ sở xác nhận sẵn sàng. Nếu chưa xong điều kiện chặn trước `[dd/mm]`, cần dời mốc. |
| Đơn vị tự báo cáo | "Toàn hàng đã hoàn tất 90% khối lượng chuyển đổi." | "Các đơn vị phản hồi nhìn chung đã sẵn sàng triển khai." | Theo số liệu đơn vị gửi, tỷ lệ đạt `[X]%`. Dữ liệu này chưa đối soát nhật ký hệ thống hay biên bản gốc. |
| Tổng khớp bù trừ | "Dữ liệu chuyển đổi khớp chính xác 100% từng dòng." | "Chênh lệch nhỏ không ảnh hưởng tới tổng số dư cuối ngày." | Tổng Nợ khớp tổng Có nhờ các khoản lệch tự bù trừ nhau. Bảng tổng hợp chưa chứng minh khớp từng tài khoản. |

Chuẩn định lượng thực đo trên thân bài báo cáo kiểm toán: văn xuôi `2.000–4.000` từ, tối đa `2` câu mỗi đoạn và `dai_cau_tb` từ `15–23` từ. Giữ biên độ nhịp câu `CV` trong khoảng `0,45–0,65`, mật độ dữ kiện có căn cứ `8–13` trên `100` âm tiết (`C1`) và từ đệm sáo ngữ dưới `1,0` trên `100` âm tiết (`C6`).

### 7.9. Quy tắc viết cột ghi chú bảng kiểm đánh giá (`Có / Một phần / Chưa có`)

Cột ghi chú trả lời một câu hỏi: **vì sao dòng này được chấm trạng thái đó**. Ghi chú không kể lại quy trình, không liệt kê bằng chứng và không thay thế cột trạng thái.

1. Viết đúng **một câu duy nhất**, tối đa `35` từ, viết hoa chữ đầu và kết thúc bằng dấu chấm.
2. Đi thẳng vào lý do, không mở bằng `"Có vì"`, `"Một phần vì"` hay `"Chưa có vì"`.
3. Nêu phần đáp ứng với trạng thái Có. Nêu phần có cùng phần chưa tìm thấy với trạng thái Một phần, và nêu thành phần chưa tìm thấy với trạng thái Chưa có.
4. Không đưa mã bằng chứng, số ô, tên trường kỹ thuật, tên tệp hay đường dẫn vào cột ghi chú.
5. Không khẳng định tuyệt đối `"không có"` hoặc `"thiếu"` khi chưa đọc toàn bộ hồ sơ. Thay bằng `"chưa tìm thấy"`.
6. Chỉ giữ số đếm, ngày tháng hay trạng thái chi tiết khi là căn cứ trực tiếp cho kết luận.
7. Không gọi chênh lệch số liệu là `"mâu thuẫn"`. Chỉ nêu `"chưa tìm thấy"`, `"khác phạm vi"` hoặc `"cần xác nhận"`.
8. Ưu tiên phạm vi theo kỳ đánh giá. Tài liệu nhắc nội dung kỳ đang xét vẫn giữ trong phạm vi dù nhãn ngày bị ghi lệch.
9. Chỉ ghi điều đọc được trong tệp, không suy diễn ý định hay quy kết động cơ.
10. Giữ câu tự nhiên, chủ thể rõ, động từ trực tiếp, tránh danh hóa và rào đón.

| Trạng thái | Dạng ghi chú | Ví dụ chuẩn |
| :--- | :--- | :--- |
| `Có` | Nêu thành phần bắt buộc đã có | "Sổ rủi ro có danh sách vấn đề mở, người phụ trách và hạn." |
| `Một phần` | Nêu phần có và phần chưa tìm thấy | "Có mốc chuẩn bị nhưng chưa tìm thấy lịch theo giờ trong ngày diễn tập." |
| `Chưa có` | Nêu thành phần chưa tìm thấy | "Chưa tìm thấy bằng chứng kiểm tra lại hoặc đóng lỗi." |

Lỗi cần tránh: viết `"Thiếu tài liệu X"` hoặc `"Không có bằng chứng"` khi chưa đọc hết hồ sơ. Không chèn mã bằng chứng hoặc tên trường vào ghi chú, không viết hai đến ba câu và không gọi lệch số liệu chưa rõ phạm vi là `"mâu thuẫn"`.

### 7.10. Biên tập chọn lọc báo cáo giám sát và sách thực hành (`K1–K8`, `G1–G13`)

Khi biên tập báo cáo giám sát kiểm toán (`K1–K8`) và sách thực hành kỹ thuật (`G1–G13`), cần rà soát kỹ các lỗi thường lọt máy quét tự động dưới đây.

Mở rộng từ rút gọn và đặt đúng chủ thể (`K1`, `K3`, `K4`). Hãy đổi động từ sổ ghi chú sang ngữ pháp đầy đủ ("rà ba mục hồ sơ" thành rà soát ba mục hồ sơ, "đang trình duyệt" thành đang trình phê duyệt, "duyệt hồ sơ" thành phê duyệt hồ sơ). Tương tự, đổi "chốt ngân sách" thành xác định ngân sách và "vướng thủ tục" thành gặp vướng mắc thủ tục. Đưa người hoặc đơn vị chịu trách nhiệm làm chủ ngữ thay cho văn bản hay đầu việc vô tri ("Báo cáo lưu ý...", "đầu việc tự ghi...").

Giữ `CV >= 0,40` bằng câu ngắn đủ chủ–vị (`K2`). Xen kẽ câu `7–10` từ có đủ chủ ngữ và vị ngữ với câu dữ kiện `22–31` từ. Tuyệt đối không cắt câu thành đoạn `4–6` từ cụt chủ ngữ.

Tách thẩm định pháp lý, kiểm tra bản ghép và hậu kiểm (`K5–K8`). Giữ nguyên mức độ chắc chắn gốc khi sửa câu. Gắn cờ `NEEDS_AUTHOR_DECISION` nếu đổi chữ có nguy cơ làm lệch nghĩa pháp lý hoặc gặp mã viết tắt nội bộ thiếu tên đầy đủ. Quét giải nghĩa chữ viết tắt ở lần xuất hiện đầu tiên trên bản ghép hoàn chỉnh.

Giữ ngữ cảnh đọc lướt và rà soát ảnh sau biên tập (`K7`, `K8`): ghi đầy đủ tên văn bản quy phạm, đơn vị trọng yếu tài chính và phạm vi thẩm quyền ba tuyến phòng thủ. Kiểm tra chữ tiếng Việt trong ảnh PNG (`matplotlib`, `Pillow`) cùng phân trang PDF sau khi sửa. Lưu ý lệnh `verify` chỉ xuất cảnh báo đối chiếu cực tính khi chuyển từ vựng phủ định ("trái", "sai", "vướng", "thiếu") sang "chưa" hoặc "không".

Tránh đếm số listicle và đồng bộ sách thực hành (`G1–G13`): bỏ số đếm tùy ý trên tiêu đề và không thay máy móc bằng "một số", "những", "các". Chỉ giữ con số khi gắn với giới hạn thật của công cụ hoặc khung cấu trúc cố định. Giữ song hành ngữ pháp trong danh sách, bỏ văn điện tín, đổi cấu trúc mở và kết giữa các phần. Đồng bộ thuật ngữ xuyên suốt bìa, tiêu đề và thân bài, đồng thời đưa ví dụ đầu vào và đầu ra thật cho mọi câu lệnh hoặc `prompt`.

### 7.11. Vòng đọc kiểm tra độc lập bằng `subagent` theo vai người đọc

Đạt `0` lỗi trên `vi_scanner.py` mới là Bước 1 về hình thức. Từ `150` từ trở lên, `score` kiểm tra tối thiểu `2` vai đọc kiểm tra độc lập. Với tài liệu từ `300` từ trở lên, `audit_report`, `legal` hoặc tài liệu gửi lãnh đạo, đối tác, Agent chạy đầy đủ Bước 2 (miễn dưới `150` từ).

Ở Bước 2, Agent mở song song `2` đến `3` `subagent` ở ngữ cảnh mới, chỉ cấp bản thảo hoàn chỉnh và vai người đọc. Không gửi lịch sử chỉnh sửa hay kết quả quét để tránh thiên lệch xác nhận. Mỗi vai chấm bản thảo trên `4` trục đánh giá dưới đây:

| Trục đánh giá | Câu hỏi kiểm tra bắt buộc |
| :--- | :--- |
| Ngôn ngữ tự nhiên | Đọc thành tiếng có chỗ nào khựng, dịch ngầm, rập khuôn hay lẫn khẩu ngữ sổ ghi chú không? |
| Khả năng hiểu nhanh | Đọc lướt 30 giây có nắm rõ kết luận, nghĩa viết tắt và hành động tiếp theo không? |
| Tính nhất quán | Số liệu, mẫu số, thuật ngữ, đơn vị và xưng hô có khớp nhau giữa tiêu đề, thân bài, bảng và phụ lục không? |
| Không thể hiểu sai | Có câu nào hiểu được theo hai nghĩa, lệch thẩm quyền, rơi điều kiện hay khẳng định vượt bằng chứng không? |

Chọn `2` đến `3` vai phù hợp theo thể loại từ bảng dưới đây:

| Nhóm văn bản | Vai `subagent` đọc kiểm tra độc lập khuyến nghị |
| :--- | :--- |
| `audit_report` | Lãnh đạo phê duyệt đọc 30 giây, Pháp chế hoặc đơn vị bị kiểm tra soi kẽ hở và Biên tập viên đọc thành tiếng. |
| `general` và tài liệu kỹ thuật | Người mới làm theo hướng dẫn, Chuyên gia nghiệp vụ rà soát tính chính xác và Biên tập viên đọc thành tiếng. |
| `legal` | Pháp chế bên đối tác tìm câu hai nghĩa và Người trực tiếp thực thi nghĩa vụ theo văn bản. |
| `academic` | Phản biện cùng ngành soi phạm vi chứng cứ và Độc giả ngoài chuyên ngành hẹp kiểm tra độ rõ thuật ngữ. |
| `translation` | Người đọc tiếng Việt chưa từng xem bản gốc và Chuyên gia ngành đối chiếu thuật ngữ chuyên môn. |
| `marketing` và `social_media` | Khách hàng mục tiêu đọc lướt trên điện thoại và Người kiểm tra cam kết số liệu thực tế. |

Dùng nguyên khuôn giao việc dưới đây cho từng `subagent`, thay phần trong ngoặc vuông bằng vai và bản thảo cụ thể:

```text
Bạn đóng vai [TÊN VAI NGƯỜI ĐỌC]. Chỉ đọc bản thảo dưới đây như một tài liệu độc lập, không suy đoán bối cảnh ngoài văn bản.
Đánh giá trên 4 trục: (1) Ngôn ngữ tự nhiên khi đọc thành tiếng (soi cả cụm ghép tính từ vật lý dịch sát như "chốt cứng", "cài lạnh"), (2) Khả năng hiểu nhanh trong 30 giây, (3) Tính nhất quán số liệu và thuật ngữ, (4) Điểm có thể bị hiểu sai hoặc lệch thẩm quyền.
Cấm khen xã giao hay nhận xét chung chung. Chỉ trả về bảng gồm 5 cột: Mức độ (BLOCKER hoặc MINOR) | Vị trí | Trích dẫn nguyên văn | Trục lỗi | Cách sửa đề xuất.
Nếu không có lỗi đáng kể, ghi đúng một dòng: KHÔNG CÓ BLOCKER.
```

Agent chính viết chỉ dẫn chỉnh sửa Bước 2 hoàn toàn bằng tiếng Việt. Chỉ mở một vòng đối chất khi các `subagent` bất đồng về lỗi `BLOCKER` hoặc kết luận đạt hay chưa đạt. Khi biên tập lại, khôi phục đoạn gốc nếu bản sửa kéo câu quá `35` từ (`45` từ với văn bản pháp lý), thêm chữ rỗng hay làm lệch dữ kiện.

Riêng báo cáo kiểm toán và quản trị, xóa đoạn tóm tắt lặp lại thân bài mà thiếu quyết định, đầu mối hay hạn xử lý. Ngoại lệ hợp lệ gồm điều khoản hiệu lực theo Nghị định `30/2020` và mục Kết luận kiểm toán theo QĐ `08/2024/QĐ-KTNN`.

Trong `C2` (giữ `C8` riêng cho `BLUF`), hạ từ `1.0` xuống `0.75` khi có `1` đến `2` chỗ mở đầu mơ hồ ("điều này", "việc này"). Mức `0.75` cũng áp dụng khi câu định lượng thiếu đơn vị, kỳ, mốc hoặc còn `1` đến `2` mã nội bộ chưa được chấp thuận. Hạ còn `0.4` khi có từ `3` chỗ trở lên, và chấm `0.0` khi đoạn mở đầu hoàn toàn không rõ đối tượng. Không phạt câu dẫn định tính hay pháp lý hợp lệ. Với `C2` và `C5`, hạ điểm khi kiến nghị dùng từ thúc giục hay nhấn phạm vi rỗng mà thiếu hạn hoàn thành hoặc tiêu chí đóng cụ thể.

Agent chính xử lý toàn bộ `BLOCKER`, mở đọc các tệp được chỉ định trên màn hình lệnh rồi tổng hợp đủ khóa bắt buộc vào tệp JSON `--step2-review` trước khi chạy lại `scan`, `score` và `verify`. Công cụ kiểm định `target_sha256_16` (chuẩn NFC trước khi lọc cột bảng), `cold_read_roles` (`>=2` vai với `>=150` từ hoặc chế độ chuyên biệt) và điểm `C2/C3/C4b/C8/C9` theo 4 bậc `{0.0, 0.4, 0.75, 1.0}`. Đồng thời hệ thống kiểm tra giải trình riêng bám sát từ khóa tài liệu và đòi hỏi `cited_references` có ít nhất `2` mục phủ đủ hướng dẫn đối tượng cùng từng cảnh báo kích hoạt. Khi `thin_paragraphs` khác rỗng, mỗi phần tử trong `thin_paragraph_dispositions` bắt buộc gồm `para_id`, `action` (`"cut"` hoặc `"deepen"`) và `rationale` nhắc từ khóa của đoạn đó (chỉ để `[]` khi không có đoạn thiếu dữ kiện). Nếu thiếu, trùng giải trình, mâu thuẫn Cổng 1 hoặc dùng chữ điền tạm, lệnh từ chối với mã trạng thái `2`. Mẫu tệp `--step2-review`:

```json
{
  "target_sha256_16": "0123456789abcdef",
  "cold_read_roles": ["Lãnh đạo phê duyệt", "Biên tập viên đọc thành tiếng"],
  "gates": {"gate_1": true, "gate_2": true, "gate_3": true},
  "gate_rationales": {
    "gate_1": "Khớp 100% số doanh thu 148 tỷ đồng và biên ròng 7,8% theo sổ tổng hợp.",
    "gate_2": "Trả lời trực tiếp 3 phương án cắt lỗ để Ban Giám đốc duyệt trên trang đầu.",
    "gate_3": "Không thuộc văn bản hành chính nhà nước nên miễn bắt buộc thể thức Nghị định 30."
  },
  "criteria": {"C2": 1.0, "C3": 1.0, "C4b": 0.75, "C8": 1.0, "C9": 1.0},
  "criteria_rationales": {
    "C2": "Mỗi câu nêu rõ phát hiện doanh thu, nguyên nhân tồn kho và ngưỡng cắt lỗ mới.",
    "C3": "Đã xóa toàn bộ đoạn mở bài hoàn cảnh và không lặp lại ý giữa các mục.",
    "C4b": "Dùng thống nhất cụm biên ròng xuyên suốt, chỉ cần đồng bộ thêm mục phụ lục.",
    "C8": "Đặt kết luận doanh thu 148 tỷ đồng ở đoạn đầu và tiêu đề nêu rõ hành động.",
    "C9": "Đủ 3 đầu mối Phòng Kinh doanh, Chuỗi cung ứng, Ban Giám đốc kèm hạn 30/11."
  },
  "cited_references": [
    {
      "path": "references/voice-and-argument-patterns.md",
      "section": "1.1",
      "check_applied": "Kiểm tra đủ 3 cổng bắt buộc trước khi tổng hợp điểm Bước 2 cuối cùng."
    },
    {
      "path": "SKILL.md",
      "section": "Cắt gọn và Bổ sung dữ kiện",
      "check_applied": "Chốt cắt gọn đoạn rào đón mở bài và bổ sung dữ kiện số tồn kho tại 6 cửa hàng."
    }
  ],
  "thin_paragraph_dispositions": [
    {
      "para_id": "P2",
      "action": "deepen",
      "rationale": "Bổ sung số tồn kho 6 cửa hàng và hạn cắt lỗ vào đoạn P2."
    }
  ]
}
```

Nếu công cụ đang chạy không hỗ trợ `subagent`, tự kiểm tra tuần tự từng vai theo đúng `4` trục trên.

Giới hạn sử dụng: sổ tay này mô tả lựa chọn văn bản, không phải thước đo phẩm chất cá nhân. Khi chuyển sang thể loại khác, cần hiệu chỉnh lại nhịp câu và mật độ thuật ngữ.
