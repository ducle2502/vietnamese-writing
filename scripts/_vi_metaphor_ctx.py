"""Bảng ngữ cảnh nghĩa đen, vật lý và phủ quyết nghĩa bóng hai chiều cho `VIS-RHET-003` và `VIS-LEX-001`."""

from __future__ import annotations

import re as stdlib_re

from _vi_text_norm import clause_around, normalize_vi_tone_placement

_CTX_GROUPS_A: tuple[tuple[tuple[str, ...], str], ...] = (
    (("bàn đạp",), r"(?i)\b(?:xe\s+đạp|phanh|ga|côn|đàn\s+piano|máy\s+may|bàn\s+chân|tập\s+thể\s+dục|đạp\s+xe)\b"),
    (("bệ phóng",), r"(?i)\b(?:tên\s+lửa|vệ\s+tinh|tàu\s+vũ\s+trụ|quân\s+sự|pháo)\b"),
    (
        ("chất xúc tác", "xúc tác"),
        r"(?i)\b(?:phản\s+ứng|hóa\s+học|enzyme|nhiệt\s+độ|dung\s+môi|kết\s+tủa|ống\s+xả|khí\s+thải)\b",
    ),
    (("chèo lái",), r"(?i)\b(?:thuyền|tàu|ghe|xuồng|sông|biển|mái\s+chèo|sóng)\b"),
    (("chỗ dựa",), r"(?i)\b(?:ghế|tựa\s+lưng|giường|tường)\b"),
    (
        ("điểm sáng",),
        r"(?i)\b(?:x-quang|màn\s+hình|ảnh\s+(?:chụp|x-quang|kính\s+hiển\s+vi)|bức\s+ảnh|pixel|quang\s+học|ánh\s+sáng|kính\s+hiển\s+vi)\b",
    ),
    (
        ("đặt nền móng", "đặt nền móng cho", "nền móng"),
        r"(?i)\b(?:xây\s+dựng|đổ\s+móng|đổ\s+bê\s+tông|công\s+trình|nhà\s+máy|tòa\s+nhà|nền\s+móng\s+công\s+trình)\b",
    ),
    (
        ("khoảng trống",),
        r"(?i)\b(?:mét|cm|mm|m2|tòa\s+nhà|bức\s+tường|mặt\s+bằng|sân\s+bãi|"
        r"chỗ\s+đậu\s+xe|lề\s+trang|trang\s+giấy|giữa\s+hai\s+cột|giữa\s+các\s+dòng|ký\s+tự\s+trắng)\b",
    ),
    (("mảnh ghép",), r"(?i)\b(?:xếp\s+hình|trò\s+chơi|đồ\s+chơi|puzzle|ghép\s+tranh)\b"),
    (
        ("mở khóa",),
        r"(?i)^\s*(?:tài\s+khoản|màn\s+hình|thiết\s+bị|điện\s+thoại|thẻ\s+(?:từ|atm|tín\s+dụng|nhớ)|"
        r"cổng\s+(?:sắt|nhà|ra\s+vào|làng|usb|mạng|lan|api)|cửa\s+(?:sắt|gỗ|kính|nhà|phòng|xe|khóa\s+từ|thang\s+máy)|két|ổ\s+khóa|phiên)\b",
    ),
    (("nút thắt",), r"(?i)\b(?:dây|thừng|buộc|tháo\s+nút|lụa|áo)\b"),
    (("soi chiếu",), r"(?i)\b(?:hành\s+lý|sân\s+bay|hải\s+quan|an\s+ninh|x-quang|kiện\s+hàng|hàng\s+hóa)\b"),
    (
        ("trụ cột",),
        r"(?i)\b(?:bê\s+tông|kiến\s+trúc|công\s+trình|ngôi\s+nhà|xây\s+nhà|mái\s+nhà|nền\s+nhà|"
        r"cầu\s+(?:đường|vượt|bê\s+tông)|cột\s+đá|đá\s+(?:tự\s+nhiên|granite|hoa\s+cương)|gỗ)\b",
    ),
    (("ươm mầm",), r"(?i)\b(?:hạt\s+giống|cây\s+con|vườn\s+ươm|nông\s+nghiệp|gieo\s+trồng|đất)\b"),
    (
        ("ranh giới", "đường ranh"),
        r"(?i)\b(?:(?:ranh\s+giới|đường\s+ranh)\s+(?:hành\s+chính|địa\s+giới|quốc\s+gia|thửa\s+đất|khu\s+đất|tỉnh|huyện|xã|phường)|"
        r"địa\s+giới(?:\s+hành\s+chính)?|địa\s+lý|thửa\s+đất|đất\s+đai|"
        r"biên\s+giới|bản\s+đồ\s+(?:địa\s+lý|địa\s+chính|hành\s+chính|địa\s+hình|hàng\s+hải)|"
        r"cắm\s+mốc|mốc\s+giới|khu\s+đất|địa\s+bàn\s+(?:tỉnh|huyện|xã|phường))\b",
    ),
    (
        ("đường biên",),
        r"(?i)\b(?:sân\s+bóng|bóng\s+đá|bóng\s+chuyền|quần\s+vợt|cầu\s+lông|"
        r"hình\s+học|đa\s+giác|biên\s+giới|thửa\s+đất|địa\s+giới|bản\s+đồ\s+(?:địa\s+lý|địa\s+chính|hành\s+chính))\b",
    ),
    (
        ("đường gân",),
        r"(?i)\b(?:lá\s+cây|gân\s+lá|thớ\s+gỗ|tấm\s+tôn|dập\s+gân|thép|vải|thịt|giải\s+phẫu|cánh\s+tay)\b",
    ),
    (
        ("đường ngăn",),
        r"(?i)\b(?:vách\s+ngăn|kiến\s+trúc|bức\s+tường|phòng\s+(?:ngủ|học|khách)|sàn\s+nhà|mặt\s+bằng|xây\s+dựng\s+nhà)\b",
    ),
    (("hố sâu",), r"(?i)\b(?:đào\s+hố|công\s+trường|sụt\s+lún|địa\s+hình|núi|sông|hố\s+ga|đất\s+đá|hầm)\b"),
    (("vực thẳm",), r"(?i)\b(?:núi|đèo|vách\s+đá|địa\s+hình|sông|thung\s+lũng|trượt\s+lở)\b"),
    (
        ("vết nứt",),
        r"(?i)\b(?:tường|bê\s+tông|mặt\s+đường|dầm\s+cầu|nhịp\s+cầu|mố\s+cầu|đập|kết\s+cấu|vật\s+liệu|"
        r"kim\s+loại|địa\s+chất|động\s+đất|xương|kính|gạch)\b",
    ),
    (
        ("điểm mù",),
        r"(?i)\b(?:gương\s+chiếu\s+hậu|ô\s+tô|xe\s+tải|xe\s+đầu\s+kéo|giao\s+thông|"
        r"lái\s+xe|cảm\s+biến|võng\s+mạc|thị\s+lực|nhãn\s+cầu|camera)\b",
    ),
    (("vòng xoáy",), r"(?i)\b(?:dòng\s+nước|xoáy\s+nước|sông|biển|lốc\s+xoáy|gió|khí\s+động|thủy\s+lực)\b"),
    (("cái bẫy", "chiếc bẫy"), r"(?i)\b(?:bẫy\s+chuột|săn\s+bắt|thú\s+rừng|côn\s+trùng|chim|rừng|động\s+vật)\b"),
    (("mê cung",), r"(?i)\b(?:trò\s+chơi|giải\s+đố|công\s+viên|tai\s+trong|ốc\s+tai|kiến\s+trúc|vườn)\b"),
    (
        ("ngã rẽ",),
        r"(?i)\b(?:quốc\s+lộ|ngã\s+tư|ngã\s+ba|giao\s+lộ|tuyến\s+đường|km|biển\s+báo|rẽ\s+trái|rẽ\s+phải|làn\s+đường)\b",
    ),
    (
        ("phao cứu sinh",),
        r"(?i)\b(?:tàu\s+(?:thủy|biển|thuyền)|bến\s+tàu|thuyền|hồ\s+bơi|bãi\s+biển|cứu\s+hộ|đuối\s+nước|áo\s+phao|sông|biển)\b",
    ),
    (
        ("mạch máu",),
        r"(?i)\b(?:y\s+tế|bác\s+sĩ|động\s+mạch|tĩnh\s+mạch|tuần\s+hoàn|vỏ\s+não|sọ\s+não|cắt\s+lớp\s+vi\s+tính|"
        r"huyết\s+áp|tim\s+mạch|phẫu\s+thuật|cơ\s+thể\s+(?:người|sống)|xét\s+nghiệm|mao\s+mạch)\b",
    ),
    (
        ("xương sống",),
        r"(?i)\b(?:cột\s+sống|đốt\s+sống|y\s+tế|bác\s+sĩ|chấn\s+thương|phẫu\s+thuật|giải\s+phẫu|xương\s+cá|thịt)\b",
    ),
    (
        ("la bàn",),
        r"(?i)\b(?:kim\s+la\s+bàn|từ\s+trường|hàng\s+hải|tàu\s+biển|đi\s+rừng|hướng\s+bắc|địa\s+bàn|"
        r"bản\s+đồ\s+(?:địa\s+lý|địa\s+hình|hàng\s+hải))\b",
    ),
    (
        ("tâm bão", "cơn bão"),
        r"(?i)\b(?:bão\s+số|khí\s+tượng|thủy\s+văn|đổ\s+bộ|sức\s+gió|mưa\s+lớn|"
        r"lũ\s+lụt|áp\s+thấp|biển\s+đông|thiên\s+tai|cấp\s+\d+)\b",
    ),
    (("cửa ải",), r"(?i)\b(?:biên\s+ải|lịch\s+sử|chiến\s+tranh|di\s+tích|triều\s+đại|quân\s+sự)\b"),
    (("góc khuất",), r"(?i)\b(?:camera|giao\s+thông|kiến\s+trúc|ánh\s+sáng|góc\s+tường|chiếu\s+sáng|tầm\s+nhìn)\b"),
    (
        ("pháo đài",),
        r"(?i)\b(?:di\s+tích|lịch\s+sử|chiến\s+tranh|quân\s+sự|thành\s+cổ|tường\s+thành|công\s+sự|khẩu\s+pháo)\b",
    ),
    (("đi trên dây",), r"(?i)\b(?:xiếc|nghệ\s+sĩ|biểu\s+diễn|rạp\s+xiếc|nhào\s+lộn)\b"),
    (("mỏ vàng",), r"(?i)\b(?:khai\s+thác\s+vàng|khoáng\s+sản|địa\s+chất|trữ\s+lượng|mỏ\s+quặng|quặng\s+vàng)\b"),
    (
        ("chiếc áo mới",),
        r"(?i)\b(?:may\s+mặc|thời\s+trang|quần\s+áo|mua\s+chiếc\s+áo|thử\s+áo|xưởng\s+may|vải|mặc\s+áo|đồng\s+phục)\b",
    ),
    (("lưỡi hái",), r"(?i)\b(?:nông\s+nghiệp|gặt\s+lúa|nông\s+cụ|đồng\s+ruộng|cắt\s+cỏ)\b"),
    (("bóng ma",), r"(?i)\b(?:phim|truyện|kinh\s+dị|tiểu\s+thuyết|văn\s+học)\b"),
    (("lăng kính",), r"(?i)\b(?:quang\s+học|ánh\s+sáng|khúc\s+xạ|vật\s+lý|thấu\s+kính|kính\s+hiển\s+vi|quang\s+phổ)\b"),
    (("cơn khát",), r"(?i)\b(?:nước\s+uống|uống\s+nước|mất\s+nước|sinh\s+lý|y\s+tế|nắng\s+nóng|khát\s+nước)\b"),
    (
        ("ngọn hải đăng", "ngọn hải đăng dẫn đường", "ngọn hải đăng soi sáng", "ngọn hải đăng dẫn lối"),
        r"(?i)\b(?:tàu\s+thuyền|hàng\s+hải|mực\s+nước\s+biển|trên\s+đảo|cửa\s+vịnh|ra\s+vào\s+vịnh|"
        r"hải\s+lý|đèn\s+biển|hoa\s+tiêu|bờ\s+biển)\b",
    ),
    (
        ("tấm thảm", "tấm thảm đa sắc", "tấm thảm phong phú", "tấm thảm rực rỡ"),
        r"(?i)\b(?:nghề\s+dệt|dệt\s+thủ\s+công|dệt\s+may|tơ\s+tằm|khung\s+cửi|sợi\s+len|thảm\s+trải\s+sàn)\b",
    ),
)

_CTX_GROUPS_B: tuple[tuple[tuple[str, ...], str], ...] = (
    (
        ("bản đồ",),
        r"(?i)\b(?:bản\s+đồ\s+(?:địa\s+lý|địa\s+chính|hành\s+chính|địa\s+hình|giao\s+thông|ngập\s+lụt|"
        r"địa\s+chất|thời\s+tiết|hiện\s+trạng|quy\s+hoạch|việt\s+nam|thế\s+giới|tp\.?hcm|nhiệt)|"
        r"tỷ\s+lệ\s+1\s*[:/]\s*\d|kinh\s+độ|vĩ\s+độ|hải\s+đồ|gps|gis|vn-2000|thửa\s+đất)\b",
    ),
    (
        ("đường ống",),
        r"(?i)\b(?:áp\s+suất|rò\s+rỉ\s+(?:nước|khí|dầu|hơi|gas)|cấp\s+nước|thoát\s+nước|dẫn\s+(?:nước|dầu|khí)|"
        r"nước\s+(?:sạch|thải)|hơi\s+quá\s+nhiệt|ống\s+(?:thép|nhựa|gang|inox)|hdpe|ppr|upvc|pvc|dn\d+|d\d{2,4}|"
        r"mối\s+hàn|mặt\s+bích|ăn\s+mòn|trạm\s+bơm|pccc|nhà\s+máy\s+nước)\b",
    ),
    (
        ("bộ lọc", "màng lọc"),
        r"(?i)\b(?:regex|biểu\s+thức\s+chính\s+quy|bộ\s+lọc\s+(?:âm\s+vị|ngữ\s+nghĩa|mã\s+theo\s+dõi|phân\s+biệt|neo|"
        r"thông\s+thấp|thông\s+cao|thông\s+dải|kalman|fir|iir|gói\s+tin|tần\s+số|không\s+khí|bụi|hepa|dầu|nước)|"
        r"màng\s+lọc\s+(?:ro|uf|thận|máu|sợi\s+rỗng|hepa|không\s+khí|nước)|tuổi\s+thọ\s+màng\s+lọc|"
        r"máy\s+(?:lọc\s+nước|chạy\s+thận|lọc\s+không\s+khí)|nước\s+tinh\s+khiết|micron|khẩu\s+trang|n95|ống\s+kính|quang\s+học)\b",
    ),
    (
        ("phác đồ",),
        r"(?i)\b(?:phác\s+đồ\s+(?:điều\s+trị|tiêm\s+chủng|xử\s+trí|hóa\s+trị|xạ\s+trị|kháng\s+sinh|cấp\s+cứu|phục\s+hồi)|"
        r"bệnh\s+nhân|lâm\s+sàng|vắc-xin|vaccine|phản\s+vệ|ung\s+thư|sốt\s+xuất\s+huyết|who|mũi\s+tiêm|mg/kg|bộ\s+y\s+tế)\b",
    ),
    (
        ("công thức",),
        r"(?i)(?:\b(?:công\s+thức\s+(?:toán\s+học|hóa\s+học|vật\s+lý|phân\s+tử|cấu\s+tạo|hóa\s+trị|tính|bảng\s+tính|"
        r"excel|kỹ\s+thuật|phối\s+trộn|bê\s+tông)|sữa\s+công\s+thức|phương\s+trình|"
        r"biến\s+phụ\s+thuộc|hệ\s+số\s+góc|tử\s+số|mẫu\s+số|diện\s+tích|thể\s+tích|chu\s+vi|c6h12o6)\b|"
        r"(?:^|[\s(])[a-z]\s*=\s*[\d(a-z+\-*/^.,\s]*[\d+\-*/^])",
    ),
    (
        ("tọa độ",),
        r"(?i)\b(?:kinh\s+độ|vĩ\s+độ|vĩ\s+bắc|kinh\s+đông|gps|vn-2000|wgs84|trục\s+[xyz]|hệ\s+tọa\s+độ|"
        r"gốc\s+tọa\s+độ|tọa\s+độ\s+(?:điểm|dòng|hàng|pixel|địa\s+lý)|dòng\s+và\s+cột|điểm\s+ảnh|cnc|đo\s+đạc|địa\s+chính)\b|"
        r"[a-z]\(\s*-?\d+",
    ),
    (
        ("cầu chì",),
        r"(?i)\b(?:mạch\s+điện|dòng\s+điện|quá\s+tải\s+điện|ngắn\s+mạch|tủ\s+điện|ổ\s+cắm|trạm\s+biến\s+áp|"
        r"bo\s+mạch|đèn\s+pha|cầu\s+chì\s+(?:tự\s+rơi|nhiệt|\d+\s*(?:a|ma))|\d+\s*(?:ma|kv|ampe|vôn)|"
        r"ampe|vôn|fco|hộp\s+cầu\s+chì|thay\s+cầu\s+chì|đứt\s+cầu\s+chì)\b",
    ),
    (
        ("van an toàn",),
        r"(?i)\b(?:áp\s+suất|đường\s+ống|nồi\s+hơi|lò\s+hơi|bình\s+(?:gas|khí)|bồn\s+chứa|lpg|khí\s+nén|"
        r"xả\s+áp|hiệu\s+chuẩn|\d+\s*(?:bar|mpa|psi)|thủy\s+lực|bếp\s+gas|van\s+an\s+toàn\s+(?:có\s+)?(?:bị\s+)?rò\s+rỉ)\b",
    ),
    (
        ("trái tim",),
        r"(?i)\b(?:tim\s+mạch|tuần\s+hoàn|bơm\s+máu|cơ\s+tim|nhịp\s+tim|van\s+tim|ghép\s+tim|"
        r"siêu\s+âm\s+tim|điện\s+tâm\s+đồ|phẫu\s+thuật|động\s+mạch|tâm\s+thất|tâm\s+nhĩ|lồng\s+ngực|co\s+bóp|"
        r"hình\s+trái\s+tim|quả\s+tim|trái\s+tim\s+valentine|mặt\s+dây\s+chuyền\s+trái\s+tim|thiệp\s+valentine)\b",
    ),
    (("tọa lạc tại trái tim",), r"(?i)\b(?:tim\s+mạch|tuần\s+hoàn|phẫu\s+thuật|động\s+mạch|lồng\s+ngực)\b"),
    (
        ("bộ não",),
        r"(?i)\b(?:não\s+bộ|vỏ\s+não|tiểu\s+não|hộp\s+sọ|tế\s+bào\s+thần\s+kinh|nơ-ron|điện\s+não\s+đồ|eeg|"
        r"chụp\s+ct|ct\s+scanner|cắt\s+lớp\s+vi\s+tính|mri|sọ\s+não|đột\s+quỵ|lượng\s+oxy|phẫu\s+thuật)\b",
    ),
    (
        ("bản thiết kế", "bản thiết kế chi tiết"),
        r"(?i)\b(?:kiến\s+trúc\s+sư|kỹ\s+sư|công\s+trình|nhà\s+máy|tòa\s+nhà|chung\s+cư|"
        r"cầu\s+(?:vượt|treo|dây\s+văng|bê\s+tông|thép)|bản\s+vẽ|thi\s+công|kết\s+cấu|"
        r"vi\s+mạch|bán\s+dẫn|gdsii|mạch\s+in|pcb|autocad|cad|bim|khuôn\s+mẫu|chi\s+tiết\s+máy|pccc)\b",
    ),
    (
        ("tối ưu hóa",),
        r"(?i)\b(?:hàm\s+mục\s+tiêu|ràng\s+buộc|tuyến\s+tính|phi\s+tuyến|bài\s+toán\s+lồi|tối\s+ưu\s+hóa\s+lồi|"
        r"gradient|truy\s+vấn\s+sql|sql|bộ\s+biên\s+dịch|thuật\s+toán\s+tối\s+ưu|bộ\s+nhớ|mã\s+máy|tham\s+số|độ\s+phức\s+tạp)\b",
    ),
    (("cốt lõi",), r"(?i)\b(?:nguyên\s+nhân\s+cốt\s+lõi|giá\s+trị\s+cốt\s+lõi)\b"),
    (("toàn diện",), r"(?i)\b(?:kiểm\s+toán|báo\s+cáo\s+thu\s+nhập|thanh\s+tra|giám\s+định)\s+toàn\s+diện\b"),
    (
        ("giải phóng",),
        r"(?i)\bgiải\s+phóng\s+(?:mặt\s+bằng|tài\s+sản\s+bảo\s+đảm|ký\s+quỹ|bộ\s+nhớ|ram|nhiệt|"
        r"năng\s+lượng\s+(?:tự\s+do|nhiệt|hạt\s+nhân|nguyên\s+tử|ion)|miền\s+nam|thủ\s+đô)\b",
    ),
    (
        ("chuẩn hóa",),
        r"(?i)\b(?:(?:tiêu\s+)?chuẩn\s+hóa\s+(?:dữ\s+liệu|unicode|nfc|nfd|nfkc|nfkd|z-score|3nf|bcnf|"
        r"tập\s+đặc\s+trưng|dấu\s+thanh|chuỗi|ký\s+tự|đầu\s+vào|tcvn|iso\s*\d+|đo\s+lường|vàng)|"
        r"(?:tiêu\s+)?chuẩn\s+hóa\s+[^,.;!?]{1,25}(?:vàng|đo\s+lường|tcvn|iso\s*\d+)[^,.;!?]{0,20}"
        r"(?:tiêu\s+chuẩn\s+(?:quốc\s+tế|quốc\s+gia|tcvn|iso\s*\d+))?|"
        r"(?:tiêu\s+)?chuẩn\s+hóa\s+(?:vàng|sản\s+phẩm\s+vàng|đơn\s+vị\s+đo)\s+[^,.;!?]{0,20}"
        r"tiêu\s+chuẩn\s+(?:quốc\s+tế|quốc\s+gia|tcvn|iso\s*\d+))\b",
    ),
    (
        ("tinh vi",),
        r"(?i)\b(?:giấy\s+tờ\s+giả|làm\s+giả|giả\s+mạo|cạo\s+sửa|chế\s+tạo|hàng\s+(?:giả|lậu)|buôn\s+lậu|"
        r"gian\s+lận(?:\s+thương\s+mại)?|phạm\s+tội|tội\s+phạm|lừa\s+đảo|tham\s+nhũng|ma\s+túy|chiếm\s+đoạt)"
        r"\s+[^,.;!?]{0,35}\btinh\s+vi\b|\btinh\s+vi\b[^,.;!?]{0,35}\b(?:lừa\s+đảo|chiếm\s+đoạt|buôn\s+lậu|hàng\s+lậu|làm\s+giả)\b",
    ),
    (("phân định",), r"(?i)\bphân\s+định\s+(?:thẩm\s+quyền|địa\s+giới\s+hành\s+chính)\b"),
    (("đồng bộ hóa",), r"(?i)\bđồng\s+bộ\s+hóa\s+(?:tiến\s+trình|ntp|đồng\s+hồ|hòa\s+lưới|cơ\s+sở\s+dữ\s+liệu|tệp)\b"),
    (("hiệu ứng domino",), r"(?i)\b(?:quân\s+domino|xếp\s+domino|trò\s+chơi\s+domino)\b"),
    (
        ("dòng chảy",),
        r"(?i)\b(?:sông|suối|kênh\s+rạch|lũ\s+lụt|thủy\s+văn|lưu\s+lượng|m3/s|chất\s+lỏng|dòng\s+chảy\s+(?:tầng|rối)|reynolds|thủy\s+lực|dầu\s+thủy\s+lực)\b",
    ),
    (
        ("vùng trắng",),
        r"(?i)\b(?:phủ\s+sóng|trạm\s+(?:phát\s+sóng|bts)|sóng\s+(?:4g|5g|di\s+động)|radar|ra-đa|tín\s+hiệu\s+vô\s+tuyến)\b",
    ),
    (
        ("báo cáo sức khỏe", "kiểm tra sức khỏe"),
        r"(?i)\b(?:khám\s+sức\s+khỏe|bệnh\s+nhân|người\s+lao\s+động|học\s+sinh|trẻ\s+em|bác\s+sĩ|phòng\s+khám|xét\s+nghiệm\s+máu|huyết\s+áp|y\s+tế\s+định\s+kỳ)\b",
    ),
    (
        ("cẩm nang",),
        r"(?i)\b(?:quyết\s+định\s+số|thông\s+tư\s+số|ban\s+hành\s+kèm(?:\s+theo)?\s+(?:quyết\s+định|thông\s+tư))\b",
    ),
    (
        ("khung tham chiếu",),
        r"(?i)\b(?:khung\s+tham\s+chiếu\s+(?:theo\s+(?:chuẩn\s+)?)?(?:coso|cobit|iso\s*\d+|nist|itil|togaf|basel|"
        r"kiểm\s+soát\s+nội\s+bộ\s+coso|vật\s+lý|quán\s+tính|địa\s+lý|không\s+gian|wgs84|vn-2000)|wgs84|vn-2000|gis|hệ\s+tọa\s+độ|vật\s+lý)\b",
    ),
    (
        ("đèn xanh", "đèn vàng", "đèn đỏ"),
        r"(?i)\b(?:giao\s+thông|ngã\s+tư|ngã\s+ba|giao\s+lộ|làn\s+đường|csgt|vượt\s+đèn|"
        r"tủ\s+ups|bộ\s+lưu\s+điện|ắc\s+quy|mặt\s+tủ|bảng\s+điện|đèn\s+báo\s+lỗi)\b",
    ),
    (
        ("cờ đỏ", "cờ xanh", "cờ vàng"),
        r"(?i)\b(?:bãi\s+biển|cứu\s+hộ\s+biển|sóng\s+lớn|đua\s+xe|trường\s+đua|f1|quốc\s+kỳ|treo\s+cờ|cột\s+cờ)\b",
    ),
    (
        ("chặng",),
        r"(?i)\b(?:chặng\s+(?:bay|đua)|chuyến\s+bay|vé\s+máy\s+bay|hàng\s+không|tuyến\s+bay|xe\s+khách|vận\s+tải)\b",
    ),
    (
        ("hành trình",),
        r"(?i)\b(?:pít-tông|xi-lanh|công\s+tắc\s+hành\s+trình|hành\s+trình\s+(?:công\s+tác|chuyến\s+bay|bay|xe|tàu)|vé\s+máy\s+bay)\b",
    ),
    (
        ("bỏ túi",),
        r"(?i)\b(?:đồng\s+hồ\s+vạn\s+năng\s+bỏ\s+túi|máy\s+tính\s+bỏ\s+túi|đèn\s+pin\s+bỏ\s+túi|kích\s+thước\s+bỏ\s+túi)\b",
    ),
    (
        ("hộp đen", "hộp đen thông tin"),
        r"(?i)\b(?:hộp\s+đen\s+(?:máy\s+bay|tàu\s+bay|ô\s+tô|xe\s+tải|hành\s+trình)|"
        r"kiểm\s+thử\s+hộp\s+đen|mô\s+hình\s+hộp\s+đen|chuyến\s+bay|tai\s+nạn\s+giao\s+thông|camera\s+hành\s+trình)\b",
    ),
    (
        ("chiếc hộp",),
        r"(?i)\b(?:thùng\s+carton|bìa\s+cứng|hộp\s+gỗ|hộp\s+nhựa|hộp\s+giấy|hộp\s+quà|đóng\s+hộp\s+sản\s+phẩm|nắp\s+hộp)\b",
    ),
    (
        ("phễu", "chiếc phễu"),
        r"(?i)\b(?:rót\s+chất\s+lỏng|phễu\s+(?:thủy\s+tinh|nhựa|lọc|chiết)|phòng\s+thí\s+nghiệm|hóa\s+chất)\b",
    ),
    (
        ("chìa khóa", "chìa khóa vàng", "chìa khóa vạn năng"),
        r"(?i)\b(?:ổ\s+khóa|thợ\s+khóa|đánh\s+chìa|chìa\s+khóa\s+(?:xe|cửa|két|nhà|phòng|tủ|cơ)|mật\s+mã\s+học)\b",
    ),
    (
        ("rào chắn", "giàn giáo"),
        r"(?i)\b(?:bến\s+cảng|công\s+trường|công\s+nhân|thi\s+công|cao\s+tầng|hàng\s+rào\s+chắn|giao\s+thông|đào\s+đường)\b",
    ),
    (
        ("lưới an toàn",),
        r"(?i)\b(?:công\s+trường|cao\s+tầng|xây\s+dựng|thi\s+công|bảo\s+hộ|lưới\s+an\s+toàn\s+tài\s+chính)\b",
    ),
    (
        ("vùng đệm",),
        r"(?i)\b(?:vùng\s+đệm\s+(?:vốn|bảo\s+toàn\s+vốn|phản\s+chu\s+kỳ|thanh\s+khoản|cây\s+xanh|sinh\s+thái|bảo\s+tồn)|basel|ccb|ccyb|bộ\s+nhớ\s+đệm)\b",
    ),
    (
        ("vùng trũng",),
        r"(?i)\b(?:địa\s+hình|ngập\s+lụt|triều\s+cường|thoát\s+nước|thủy\s+lợi|đất\s+thấp|trũng\s+thấp)\b",
    ),
    (
        ("vùng an toàn",),
        r"(?i)\b(?:bức\s+xạ|phóng\s+xạ|pccc|cháy\s+nổ|sơ\s+tán|thoát\s+hiểm|khoảng\s+cách\s+ly|hóa\s+chất\s+độc)\b",
    ),
    (
        ("lát cắt",),
        r"(?i)\b(?:chụp\s+ct|ct\s+scanner|mri|cộng\s+hưởng\s+từ|mô\s+học|giải\s+phẫu|độ\s+dày\s+lát\s+cắt|địa\s+chất|mẫu\s+bệnh\s+phẩm)\b",
    ),
    (
        ("điểm uốn", "giao điểm"),
        r"(?i)\b(?:đồ\s+thị|hàm\s+số|đạo\s+hàm|tọa\s+độ|hình\s+học|đường\s+thẳng|mặt\s+phẳng|cắt\s+nhau|giao\s+lộ|tuyến\s+đường)\b",
    ),
    (
        ("điểm tựa", "bệ đỡ", "bánh đà", "bánh răng", "mắt xích", "điểm neo"),
        r"(?i)\b(?:cơ\s+khí|động\s+cơ|hộp\s+số|trục\s+khuỷu|dây\s+xích|xe\s+tăng|cánh\s+tay\s+đòn|dây\s+bảo\s+hộ|giàn\s+giáo|mỏ\s+neo)\b",
    ),
    (
        ("khung xương", "khung sườn"),
        r"(?i)\b(?:giải\s+phẫu|xương\s+sống|cột\s+sống|đốt\s+sống|phẫu\s+thuật|"
        r"cơ\s+thể\s+người|khung\s+xe|ô\s+tô|xây\s+dựng|kết\s+cấu\s+thép)\b",
    ),
    (("chân dung",), r"(?i)\b(?:ảnh\s+chân\s+dung|cccd|cmnd|ekyc|hộ\s+chiếu|nhiếp\s+ảnh|vẽ\s+tranh|họa\s+sĩ)\b"),
    (
        ("hiệu ứng tuyết lở",),
        r"(?i)\b(?:mật\s+mã|sha-256|hàm\s+băm|aes|đảo\s+bit|bán\s+dẫn|điện\s+áp\s+đánh\s+thủng)\b",
    ),
    (
        ("đường cong học tập",),
        r"(?i)\b(?:học\s+máy|machine\s+learning|epoch|hàm\s+mất\s+mát|loss|huấn\s+luyện\s+mô\s+hình|tập\s+kiểm\s+thử)\b",
    ),
    (
        ("cầu nối",),
        r"(?i)\b(?:nha\s+khoa|răng\s+sứ|layer\s*2|mạng\s+lan|liên\s+kết\s+disulfide|axit\s+amin|cầu\s+bắc\s+qua\s+sông|cây\s+cầu\s+nối)\b",
    ),
    (
        ("nhịp đập", "liều thuốc", "mã gen", "hệ thần kinh", "hệ miễn dịch", "mổ xẻ"),
        r"(?i)\b(?:y\s+tế|bác\s+sĩ|bệnh\s+nhân|phẫu\s+thuật|lâm\s+sàng|"
        r"tế\s+bào|sinh\s+học|giải\s+phẫu|huyết\s+áp|tim\s+mạch|xét\s+nghiệm|kháng\s+thể|bạch\s+cầu)\b",
    ),
    (
        ("sóng ngầm", "làn sóng"),
        r"(?i)\b(?:hải\s+dương|biển|thủy\s+triều|sóng\s+biển|dịch\s+bệnh|ca\s+nhiễm|covid|cúm)\b",
    ),
    (
        ("đích đến", "bến đỗ", "quỹ đạo", "đường ray", "đường băng"),
        r"(?i)\b(?:địa\s+chỉ\s+ip|gói\s+tin|định\s+tuyến|cảng\s+biển|bến\s+xe|vệ\s+tinh|tay\s+máy\s+robot|parabol|đường\s+sắt|sân\s+bay|máy\s+bay)\b",
    ),
    (
        ("cổng kiểm tra", "cổng kiểm tra bắt buộc"),
        r"(?i)\b(?:sân\s+bay|hải\s+quan|an\s+ninh|soát\s+vé|cửa\s+khẩu|hành\s+lý)\b",
    ),
    (("lá chắn",), r"(?i)\b(?:bức\s+xạ|áo\s+giáp|giáp\s+bảo\s+hộ|chống\s+đạn|lá\s+chắn\s+nhiệt)\b"),
    (("phép thử quỳ",), r"(?i)\b(?:giấy\s+quỳ|axit|bazơ|độ\s+ph|dung\s+dịch|phòng\s+thí\s+nghiệm|hóa\s+học)\b"),
    (
        ("cảnh quan",),
        r"(?i)\b(?:cây\s+xanh|quy\s+hoạch\s+cảnh\s+quan|kiến\s+trúc\s+cảnh\s+quan|thiên\s+nhiên|du\s+lịch\s+sinh\s+thái|vườn)\b",
    ),
    (("cộng hưởng",), r"(?i)\b(?:cộng\s+hưởng\s+từ|mri|chụp\s+cộng\s+hưởng|tần\s+số|dao\s+động|âm\s+học|vật\s+lý)\b"),
    (
        ("khuếch đại",),
        r"(?i)\b(?:pcr|khuếch\s+đại\s+(?:gen|adn|dna)|op-amp|mạch\s+khuếch\s+đại|tín\s+hiệu\s+điện|âm\s+thanh|tần\s+số)\b",
    ),
    (
        ("điều hướng",),
        r"(?i)\b(?:thanh\s+điều\s+hướng|điều\s+hướng\s+quán\s+tính|ins|gps|la\s+bàn|giao\s+diện|trình\s+duyệt)\b",
    ),
    (
        ("hệ sinh thái",),
        r"(?i)\b(?:sinh\s+học|rừng\s+ngập\s+mặn|khu\s+bảo\s+tồn|san\s+hô|động\s+thực\s+vật|môi\s+trường\s+biển|đa\s+dạng\s+sinh\s+học)\b",
    ),
    (("hệ quy chiếu",), r"(?i)\b(?:vn-2000|wgs84|vật\s+lý|cơ\s+học|quán\s+tính|hệ\s+tọa\s+độ)\b"),
    (
        ("bước ngoặt",),
        r"(?i)\b(?:chiến\s+dịch\s+năm\s+19\d{2}|kháng\s+chiến|độc\s+lập\s+dân\s+tộc|lịch\s+sử\s+thế\s+giới)\b",
    ),
    (
        ("cơn gió ngược", "gió ngược"),
        r"(?i)\b(?:hàng\s+không|máy\s+bay|đường\s+băng|hải\s+lý|khí\s+tượng|sức\s+gió|tốc\s+độ\s+gió)\b",
    ),
    (("kim tự tháp",), r"(?i)\b(?:ai\s+cập|khảo\s+cổ|giza|lăng\s+mộ|du\s+lịch)\b"),
    (
        ("vắng mặt",),
        r"(?i)\b(?:xét\s+xử\s+vắng\s+mặt|bỏ\s+phiếu\s+vắng\s+mặt|ủy\s+quyền\s+khi\s+vắng\s+mặt|"
        r"phiên\s+tòa|tòa\s+án|hội\s+đồng\s+xét\s+xử|triệu\s+tập|tố\s+tụng|cuộc\s+họp|buổi\s+họp|"
        r"hội\s+nghị|đại\s+hội|buổi\s+phỏng\s+vấn|điểm\s+danh|chấm\s+công|có\s+phép|không\s+phép|"
        r"nghỉ\s+phép|xin\s+nghỉ|ở\s+(?:công\s+ty|cơ\s+quan|nhà)|vắng\s+mặt\s+quá\s+\d+\s+phút|"
        r"vắng\s+mặt\s+(?:có|không(?:\s+rõ)?)\s+lý\s+do|(?:bị\s+cáo|bị\s+đơn|nguyên\s+đơn|bị\s+hại|"
        r"đương\s+sự|nhân\s+chứng|luật\s+sư|đại\s+biểu|thành\s+viên|nhân\s+viên|cán\s+bộ|học\s+sinh|"
        r"sinh\s+viên|thí\s+sinh|ứng\s+viên|nhân\s+sự|kỹ\s+sư|bác\s+sĩ|y\s+tá|giảng\s+viên|giáo\s+viên|"
        r"chuyên\s+viên|giám\s+đốc|phó\s+giám\s+đốc|kế\s+toán\s+trưởng|cổ\s+đông|lãnh\s+đạo|"
        r"chủ\s+tịch|tổng\s+thư\s+ký|thư\s+ký|trưởng\s+phòng|người\s+lao\s+động|cử\s+tri|khách\s+mời|"
        r"ông|bà|anh|chị|tôi)\s+(?:[^,.;!?]{0,20}\s+)?(?:đã\s+|đang\s+|sẽ\s+|bị\s+|tạm\s+|"
        r"thường\s+xuyên\s+|nhiều\s+lần\s+|cố\s+tình\s+|liên\s+tục\s+|vẫn\s+)?vắng\s+mặt)\b",
    ),
    (
        ("vắng",),
        r"(?i)\b(?:vắng\s+(?:nhà|khách|người|chủ|vẻ|tanh|lặng|ngắt|học|có\s+phép|không\s+phép|"
        r"mẹ|cha|bố|ông|bà|vợ|chồng|con|thầy|cô|bạn|(?:\d+|một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|"
        r"vài|nhiều)\s*(?:người|em|bạn|học\s+sinh|sinh\s+viên|thí\s+sinh|nhân\s+viên|đại\s+biểu|thành\s+viên))|"
        r"(?:đường|phố|ngõ|hẻm|nhà|phòng|quán|chợ|bãi|sân|vùng|khu|nơi|cảnh|trời|cửa\s+hàng|bệnh\s+viện|"
        r"thư\s+viện|nhà\s+hàng|văn\s+phòng|công\s+ty|cơ\s+quan|lớp(?:\s+học)?|trường|rạp|khách\s+sạn|"
        r"cuộc\s+họp|buổi\s+họp|hội\s+nghị)\s+[^,.;!?]{0,20}\bvắng|(?:thanh|yên|hoang|trống|đi|báo|xin|nghỉ)\s+vắng)\b",
    ),
)

LITERAL_METAPHOR_CTX = {k: stdlib_re.compile(p) for g in (_CTX_GROUPS_A, _CTX_GROUPS_B) for ks, p in g for k in ks}

_FIGURATIVE_VETO_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:chiến\s+lược|tư\s+duy|quyền\s+lực|văn\s+hóa|bán\s+hàng|chuyển\s+đổi\s+số|"
    r"nhân\s+sự|tăng\s+trưởng|thành\s+công|truyền\s+thông|đạo\s+đức|cạnh\s+tranh|khủng\s+hoảng|"
    r"niềm\s+tin|thị\s+phần|tầm\s+nhìn|sứ\s+mệnh|lãnh\s+đạo|ứng\s+viên|thương\s+hiệu|kinh\s+doanh|"
    r"tài\s+chính\s+doanh\s+nghiệp|(?:cơ\s+thể|trái\s+tim|bộ\s+não|mã\s+gen|quản\s+trị|tổ\s+chức)\s+doanh\s+nghiệp)\b"
)

_VANG_ABS_NOUNS = (
    r"quy\s+định|kiểm\s+soát|bằng\s+chứng|số\s+liệu|dữ\s+liệu|quy\s+trình|chứng\s+từ|hồ\s+sơ|thủ\s+tục|cơ\s+chế|tiêu\s+chí|"
    r"giải\s+pháp|tài\s+liệu|hợp\s+đồng|báo\s+cáo|chỉ\s+tiêu|thông\s+tin|dấu\s+hiệu|kết\s+quả|rủi\s+ro|căn\s+cứ|chữ\s+ký|"
    r"mẫu\s+số|chế\s+tài|dẫn\s+chứng|chiến\s+lược|tầm\s+nhìn|sứ\s+mệnh|văn\s+hóa|tư\s+duy|niềm\s+tin|đạo\s+đức|"
    r"chính\s+sách|giám\s+sát|kế\s+hoạch|ngân\s+sách|tính\s+năng|điều\s+khoản|minh\s+bạch|yếu\s+tố|giải\s+trình|pháp\s+lý|"
    r"cam\s+kết|trách\s+nhiệm|nguyên\s+tắc|chuẩn\s+mực|phương\s+án|biện\s+pháp|nội\s+dung|thành\s+phần|chức\s+năng|"
    r"thông\s+số|thị\s+trường|cạnh\s+tranh|tăng\s+trưởng|ý\s+tưởng|tinh\s+thần|phản\s+biện|công\s+tâm|đồng\s+thuận|"
    r"chuyển\s+đổi\s+số|thương\s+hiệu"
)
_VANG_ABSTRACT_VETO_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    rf"(?i)\b(?:sự\s+vắng\s+mặt\s+của\s+(?:{_VANG_ABS_NOUNS})|"
    rf"(?:{_VANG_ABS_NOUNS}|đoạn\s+văn|bài\s+viết|bảng|danh\s+sách|hệ\s+thống)\s+"
    r"(?:hoàn\s+toàn\s+|gần\s+như\s+|đang\s+|vẫn\s+|còn\s+|lại\s+)?(?:đi\s+)?vắng(?:\s+mặt)?|"
    r"(?:báo\s+cáo|hồ\s+sơ|tài\s+liệu|thị\s+trường|bức\s+tranh\s+kinh\s+tế|sân\s+chơi|mảng\s+bán\s+lẻ|"
    r"nền\s+kinh\s+tế)\s+[^,.;!?]{0,60}\bvắng\s+(?:vẻ|tanh|lặng|ngắt|khách)|"
    rf"vắng(?:\s+mặt)?\s+(?:(?:những|các|mọi|sự)\s+)?(?:{_VANG_ABS_NOUNS})|"
    r"vắng\s+(?:mặt\s+)?(?:trong|ở|tại)\s+(?:báo\s+cáo|tài\s+liệu|hợp\s+đồng|hệ\s+thống|thị\s+trường|"
    r"quy\s+trình|văn\s+bản|dự\s+thảo)|(?:chỉ\s+tiêu|dữ\s+liệu|số\s+liệu|bằng\s+chứng|tên|hạng\s+mục)\s+"
    r"[^,.;!?]{0,20}\bvắng(?:\s+mặt)?\s+(?:trong|ở|tại)\s+(?:bảng|hồ\s+sơ|danh\s+sách|dự\s+án))\b"
)

_OPT_V = r"quy\s+trình|chi\s+phí|vận\s+hành|trải\s+nghiệm|hiệu\s+suất|doanh\s+thu|lợi\s+nhuận|nguồn\s+lực|năng\s+suất"
_HEALTH_V = r"hệ\s+thống|tài\s+chính|doanh\s+nghiệp|ngân\s+hàng|quy\s+trình|máy\s+chủ|dự\s+án|thương\s+hiệu"
_VETO_SPECS = (
    ("tối ưu hóa", _OPT_V),
    ("tinh vi", r"tiếp\s+thị|bán\s+hàng|quảng\s+cáo|tối\s+ưu|sản\s+phẩm|thương\s+hiệu"),
    ("bản đồ", r"quyền\s+lực|lộ\s+trình|thị\s+trường|rủi\s+ro\s+chiến\s+lược"),
    ("dòng chảy", r"dòng\s+tiền|tiền\s+tệ|vốn|giao\s+dịch|aml|xu\s+hướng|thông\s+tin|dữ\s+liệu"),
    ("vùng trắng", r"tín\s+dụng|bảo\s+hiểm|thị\s+trường|pháp\s+lý|dữ\s+liệu|kiểm\s+soát"),
    ("hiệu ứng domino", r"tài\s+chính|ngân\s+hàng|thị\s+trường|kinh\s+tế|lây\s+lan|vỡ\s+nợ|thanh\s+khoản"),
    ("bước ngoặt", r"doanh\s+nghiệp|thương\s+hiệu|sản\s+phẩm|kinh\s+doanh"),
    ("báo cáo sức khỏe", _HEALTH_V),
    ("kiểm tra sức khỏe", _HEALTH_V),
)
_TERM_EXTRA_VETO: dict[str, stdlib_re.Pattern[str]] = {
    **{k: stdlib_re.compile(rf"(?i)\b(?:{pat})\b") for k, pat in _VETO_SPECS},
    "vắng": _VANG_ABSTRACT_VETO_RE,
    "vắng mặt": _VANG_ABSTRACT_VETO_RE,
}
_STRICT_KEYS = (
    "cốt lõi,toàn diện,giải phóng,chuẩn hóa,đồng bộ hóa,khung tham chiếu,cẩm nang,phân định,"
    "trái tim,tọa lạc tại trái tim"
)
_STRICT_CLAUSE_ONLY_KEYS = (frozenset(_TERM_EXTRA_VETO) - {"vắng", "vắng mặt"}) | frozenset(_STRICT_KEYS.split(","))


def _has_veto(key: str, text: str, extra_veto: stdlib_re.Pattern[str] | None) -> bool:
    if key in ("vắng", "vắng mặt"):
        return extra_veto is not None and bool(extra_veto.search(text))
    return bool(_FIGURATIVE_VETO_RE.search(text)) or (extra_veto is not None and bool(extra_veto.search(text)))


def _check_clause_or_fallback(
    key: str,
    pat: stdlib_re.Pattern[str],
    extra_veto: stdlib_re.Pattern[str] | None,
    prose_text: str,
    span: tuple[int, int],
) -> bool:
    start, end = span
    clause = normalize_vi_tone_placement(clause_around(prose_text, start, end))
    if _has_veto(key, clause, extra_veto):
        return False
    if pat.search(clause):
        return True
    if key in _STRICT_CLAUSE_ONLY_KEYS:
        return False
    prep_clause = normalize_vi_tone_placement(clause_around(prose_text, start, end, allow_prep_head=True))
    return not _has_veto(key, prep_clause, extra_veto) and bool(pat.search(prep_clause))


def is_metaphor_literally_exempt(key: str, prose_text: str, start: int, end: int) -> bool:
    """Kiểm tra ngữ cảnh nghĩa đen cục bộ và phủ quyết nghĩa bóng hai chiều cho khóa trong `LITERAL_METAPHOR_CTX`."""
    pat = LITERAL_METAPHOR_CTX.get(key)
    if pat is None:
        return False
    if key == "mở khóa":
        return bool(pat.search(normalize_vi_tone_placement(prose_text[end : end + 38])))
    return _check_clause_or_fallback(key, pat, _TERM_EXTRA_VETO.get(key), prose_text, (start, end))
