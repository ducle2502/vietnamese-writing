"""Bảng ngữ cảnh nghĩa đen và vật lý cho các ẩn dụ `VIS-RHET-003` và `VIS-LEX-001`."""

from __future__ import annotations

import re as stdlib_re

_GEO_BOUNDARY_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:(?:ranh\s+giới|đường\s+ranh)\s+(?:hành\s+chính|địa\s+giới|quốc\s+gia|thửa\s+đất|khu\s+đất|tỉnh|huyện|xã|phường)|"
    r"địa\s+giới(?:\s+hành\s+chính)?|địa\s+lý|thửa\s+đất|đất\s+đai|"
    r"biên\s+giới|bản\s+đồ|cắm\s+mốc|mốc\s+giới|khu\s+đất|địa\s+bàn\s+(?:tỉnh|huyện|xã|phường))\b"
)
_TRAP_PHYS_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:bẫy\s+chuột|săn\s+bắt|thú\s+rừng|côn\s+trùng|chim|rừng|động\s+vật)\b"
)
_STORM_WEATHER_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:bão\s+số|khí\s+tượng|thủy\s+văn|đổ\s+bộ|sức\s+gió|mưa\s+lớn|"
    r"lũ\s+lụt|áp\s+thấp|biển\s+đông|thiên\s+tai|cấp\s+\d+)\b"
)
_FOUNDATION_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:xây\s+dựng|đổ\s+móng|công\s+trình|nhà\s+máy|tòa\s+nhà)\b"
)

LITERAL_METAPHOR_CTX: dict[str, stdlib_re.Pattern[str]] = {
    "bàn đạp": stdlib_re.compile(r"(?i)\b(?:xe\s+đạp|phanh|ga|côn|đàn\s+piano|máy\s+may|chân)\b"),
    "bệ phóng": stdlib_re.compile(r"(?i)\b(?:tên\s+lửa|vệ\s+tinh|tàu\s+vũ\s+trụ|quân\s+sự|pháo)\b"),
    "chất xúc tác": stdlib_re.compile(r"(?i)\b(?:phản\s+ứng|hóa\s+học|enzyme|nhiệt\s+độ|dung\s+môi|kết\s+tủa)\b"),
    "chèo lái": stdlib_re.compile(r"(?i)\b(?:thuyền|tàu|ghe|xuồng|sông|biển|mái\s+chèo|sóng)\b"),
    "chỗ dựa": stdlib_re.compile(r"(?i)\b(?:ghế|tựa\s+lưng|giường|tường)\b"),
    "điểm sáng": stdlib_re.compile(r"(?i)\b(?:x-quang|màn\s+hình|ảnh|pixel|quang\s+học|ánh\s+sáng|kính\s+hiển\s+vi)\b"),
    "đặt nền móng": _FOUNDATION_CTX_RE,
    "đặt nền móng cho": _FOUNDATION_CTX_RE,
    "khoảng trống": stdlib_re.compile(
        r"(?i)\b(?:mét|cm|mm|m2|tòa\s+nhà|bức\s+tường|mặt\s+bằng|sân\s+bãi|"
        r"chỗ\s+đậu\s+xe|lề\s+trang|trang\s+giấy|giữa\s+hai\s+cột|giữa\s+các\s+dòng|ký\s+tự\s+trắng)\b"
    ),
    "mảnh ghép": stdlib_re.compile(r"(?i)\b(?:xếp\s+hình|trò\s+chơi|đồ\s+chơi|puzzle|ghép\s+tranh)\b"),
    "mở khóa": stdlib_re.compile(
        r"(?i)^\s*(?:tài\s+khoản|màn\s+hình|thiết\s+bị|điện\s+thoại|thẻ|cổng|cửa|két|ổ\s+khóa|phiên)\b"
    ),
    "nút thắt": stdlib_re.compile(r"(?i)\b(?:dây|thừng|buộc|tháo\s+nút|lụa|áo)\b"),
    "soi chiếu": stdlib_re.compile(
        r"(?i)\b(?:hành\s+lý|sân\s+bay|hải\s+quan|an\s+ninh|x-quang|kiện\s+hàng|hàng\s+hóa)\b"
    ),
    "trụ cột": stdlib_re.compile(r"(?i)\b(?:bê\s+tông|kiến\s+trúc|công\s+trình|nhà|cầu|đá|gỗ)\b"),
    "ươm mầm": stdlib_re.compile(r"(?i)\b(?:hạt\s+giống|cây\s+con|vườn\s+ươm|nông\s+nghiệp|gieo\s+trồng|đất)\b"),
    "ranh giới": _GEO_BOUNDARY_CTX_RE,
    "đường ranh": _GEO_BOUNDARY_CTX_RE,
    "đường biên": stdlib_re.compile(
        r"(?i)\b(?:sân\s+bóng|bóng\s+đá|bóng\s+chuyền|quần\s+vợt|cầu\s+lông|"
        r"hình\s+học|đa\s+giác|biên\s+giới|thửa\s+đất|bản\s+đồ|địa\s+giới)\b"
    ),
    "đường gân": stdlib_re.compile(
        r"(?i)\b(?:lá\s+cây|gân\s+lá|thớ\s+gỗ|tấm\s+tôn|dập\s+gân|thép|vải|thịt|giải\s+phẫu|cánh\s+tay)\b"
    ),
    "đường ngăn": stdlib_re.compile(
        r"(?i)\b(?:vách\s+ngăn|kiến\s+trúc|bức\s+tường|phòng\s+(?:ngủ|học|khách)|sàn\s+nhà|mặt\s+bằng|xây\s+dựng\s+nhà)\b"
    ),
    "hố sâu": stdlib_re.compile(
        r"(?i)\b(?:đào\s+hố|công\s+trường|sụt\s+lún|địa\s+hình|núi|sông|hố\s+ga|đất\s+đá|hầm)\b"
    ),
    "vực thẳm": stdlib_re.compile(r"(?i)\b(?:núi|đèo|vách\s+đá|địa\s+hình|sông|thung\s+lũng|trượt\s+lở)\b"),
    "vết nứt": stdlib_re.compile(
        r"(?i)\b(?:tường|bê\s+tông|mặt\s+đường|dầm\s+cầu|nhịp\s+cầu|mố\s+cầu|đập|kết\s+cấu|vật\s+liệu|"
        r"kim\s+loại|địa\s+chất|động\s+đất|xương|kính|gạch)\b"
    ),
    "điểm mù": stdlib_re.compile(
        r"(?i)\b(?:gương\s+chiếu\s+hậu|ô\s+tô|xe\s+tải|xe\s+đầu\s+kéo|giao\s+thông|"
        r"lái\s+xe|cảm\s+biến|võng\s+mạc|thị\s+lực|nhãn\s+cầu|camera)\b"
    ),
    "vòng xoáy": stdlib_re.compile(
        r"(?i)\b(?:dòng\s+nước|xoáy\s+nước|sông|biển|lốc\s+xoáy|gió|khí\s+động|thủy\s+lực)\b"
    ),
    "cái bẫy": _TRAP_PHYS_CTX_RE,
    "chiếc bẫy": _TRAP_PHYS_CTX_RE,
    "mê cung": stdlib_re.compile(r"(?i)\b(?:trò\s+chơi|giải\s+đố|công\s+viên|tai\s+trong|ốc\s+tai|kiến\s+trúc|vườn)\b"),
    "ngã rẽ": stdlib_re.compile(
        r"(?i)\b(?:quốc\s+lộ|ngã\s+tư|ngã\s+ba|giao\s+lộ|tuyến\s+đường|km|biển\s+báo|rẽ\s+trái|rẽ\s+phải|làn\s+đường)\b"
    ),
    "phao cứu sinh": stdlib_re.compile(
        r"(?i)\b(?:tàu|thuyền|hồ\s+bơi|bãi\s+biển|cứu\s+hộ|đuối\s+nước|áo\s+phao|sông|biển)\b"
    ),
    "mạch máu": stdlib_re.compile(
        r"(?i)\b(?:y\s+tế|bệnh\s+viện|bác\s+sĩ|động\s+mạch|tĩnh\s+mạch|tuần\s+hoàn|"
        r"huyết\s+áp|tim\s+mạch|phẫu\s+thuật|cơ\s+thể|xét\s+nghiệm|mao\s+mạch)\b"
    ),
    "xương sống": stdlib_re.compile(
        r"(?i)\b(?:cột\s+sống|đốt\s+sống|y\s+tế|bệnh\s+viện|bác\s+sĩ|chấn\s+thương|"
        r"phẫu\s+thuật|giải\s+phẫu|xương\s+cá|thịt)\b"
    ),
    "la bàn": stdlib_re.compile(
        r"(?i)\b(?:kim\s+la\s+bàn|từ\s+trường|hàng\s+hải|bản\s+đồ|tàu\s+biển|đi\s+rừng|hướng\s+bắc|địa\s+bàn)\b"
    ),
    "tâm bão": _STORM_WEATHER_CTX_RE,
    "cơn bão": _STORM_WEATHER_CTX_RE,
    "cửa ải": stdlib_re.compile(r"(?i)\b(?:biên\s+ải|lịch\s+sử|chiến\s+tranh|di\s+tích|triều\s+đại|quân\s+sự)\b"),
    "góc khuất": stdlib_re.compile(
        r"(?i)\b(?:camera|giao\s+thông|kiến\s+trúc|ánh\s+sáng|góc\s+tường|chiếu\s+sáng|"
        r"tầm\s+nhìn\s+(?:lái\s+xe|giao\s+thông|camera)|che\s+khuất\s+tầm\s+nhìn)\b"
    ),
    "pháo đài": stdlib_re.compile(
        r"(?i)\b(?:di\s+tích|lịch\s+sử|chiến\s+tranh|quân\s+sự|thành\s+cổ|tường\s+thành|công\s+sự|khẩu\s+pháo)\b"
    ),
    "đi trên dây": stdlib_re.compile(r"(?i)\b(?:xiếc|nghệ\s+sĩ|biểu\s+diễn|rạp\s+xiếc|nhào\s+lộn)\b"),
    "mỏ vàng": stdlib_re.compile(
        r"(?i)\b(?:khai\s+thác\s+vàng|khoáng\s+sản|địa\s+chất|trữ\s+lượng|mỏ\s+quặng|quặng\s+vàng)\b"
    ),
    "chiếc áo mới": stdlib_re.compile(
        r"(?i)\b(?:may\s+mặc|thời\s+trang|quần\s+áo|cửa\s+hàng|vải|mặc\s+áo|đồng\s+phục)\b"
    ),
    "lưỡi hái": stdlib_re.compile(r"(?i)\b(?:nông\s+nghiệp|gặt\s+lúa|nông\s+cụ|đồng\s+ruộng|cắt\s+cỏ)\b"),
    "bóng ma": stdlib_re.compile(r"(?i)\b(?:phim|truyện|kinh\s+dị|tiểu\s+thuyết|văn\s+học)\b"),
    "lăng kính": stdlib_re.compile(
        r"(?i)\b(?:quang\s+học|ánh\s+sáng|khúc\s+xạ|vật\s+lý|thấu\s+kính|kính\s+hiển\s+vi|quang\s+phổ)\b"
    ),
    "cơn khát": stdlib_re.compile(
        r"(?i)\b(?:nước\s+uống|uống\s+nước|mất\s+nước|sinh\s+lý|y\s+tế|nắng\s+nóng|khát\s+nước)\b"
    ),
}
