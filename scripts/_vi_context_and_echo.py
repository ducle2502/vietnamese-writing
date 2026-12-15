"""Kiểm tra ngữ cảnh từ đa nghĩa, lỗi lặp từ gần nhau và tiêu đề dịch thô cho `vi_scanner`."""

from __future__ import annotations

import re as stdlib_re
from typing import TYPE_CHECKING

from _vi_masker import make_finding, sentence_around
from _vi_metaphor_ctx import LITERAL_METAPHOR_CTX, is_metaphor_literally_exempt
from _vi_regex_anchors import safe_lower_preserve_len
from _vi_text_norm import clause_around, normalize_vi_tone_placement

if TYPE_CHECKING:
    from _vi_phrase_matcher import PhraseEntry
    from _vi_types import Finding, Profile, RuleDefinition, _ScanBuffer

_VI_CHAR_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"[à-ỹđÀ-ỸĐ]")
_PROSE_WORD_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"[A-Za-zÀ-ỹĐđ0-9]+")
_ECHO_SENT_SPLIT_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"[.!?…]+(?:[*_)\]\s]+)|;\s+|\n(?=[ \t]*(?:[-*•◦–>]|\d+[.)])[ \t]+)"
)
_BULLET_STRIP_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"^\s*(?:[-*•◦–>]|\d+[.)])\s+")
_CONTRAST_BRIDGE_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?i)\b(?:mà|nhưng|chứ\s+không|hay)\b")
_NON_LEGAL_PROFILES: tuple[str, ...] = (
    "general",
    "audit_report",
    "academic",
    "marketing",
    "social_media",
    "translation",
)

_BAN_CHI_EXEMPT_TAIL_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?i)^\s*(?:đạo|huy)\b")
_BANG_QUANG_LEAD_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?i)(?:thái\s+độ|vẻ|đứng|sống)\s+$")
_BANG_QUANG_TAIL_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?i)^\s*(?:trước|với)\b")
_NHAN_PREFIX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?i)(?:xác|ghi|chấp|công|thừa)\s+$")
_YEU_DIEM_BAD_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:khắc\s+phục|sửa\s+chữa|nhược\s+điểm|hạn\s+chế|bộc\s+lộ|che\s+giấu|chí\s+mạng|chết\s+người)\b"
)

_SON_SA_VALID_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:chào(?:\s+hỏi)?|đón(?:\s+tiếp)?|tiếp\s+đón|bắt\s+chuyện|hỏi\s+thăm|vồn\s+vã|đon\s+đả|niềm\s+nở)\b"
)
_MIEN_TRU_VALID_LEAD_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)(?:quyền|điều\s+khoản|thỏa\s+thuận|cam\s+kết|chế\s+định|cơ\s+chế|hưởng)\s+$"
)
_MIEN_TRU_VALID_TAIL_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)^\s*(?:trách\s+nhiệm|nghĩa\s+vụ|thuế|ngoại\s+giao|lãnh\s+sự|pháp\s+lý|hình\s+sự|truy\s+cứu|bồi\s+thường)\b"
)
_CHUAN_MUC_VALID_TAIL_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)^\s*(?:kiểm\s+toán|kế\s+toán|báo\s+cáo\s+tài\s+chính|đạo\s+đức|hành\s+nghề|nghề\s+nghiệp|"
    r"quốc\s+tế|quốc\s+gia|pháp\s+lý|kỹ\s+thuật|chuyên\s+môn|quản\s+trị\s+công\s+ty|ứng\s+xử|ngành|vas|ifrs|ias|isa|iso|coso|basel)\b"
)
_DON_BAY_VALID_LEAD_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)(?:tỷ\s+lệ|hệ\s+số|cánh\s+tay|nguyên\s+lý|điểm\s+tựa|cơ\s+học)\s+$"
)
_DON_BAY_VALID_TAIL_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)^\s*(?:tài\s+chính|nợ|kinh\s+doanh|hoạt\s+động|tín\s+dụng|vốn|vật\s+lý)\b"
)
_PHYSICAL_STRAIGHT_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:mét|km|ngã\s+tư|ngã\s+ba|rẽ\s+(?:trái|phải)|đường\s+thẳng|phía\s+trước|"
    r"ra\s+(?:sân|đường|vườn|biển|hành\s+lang|mặt\s+phố))\b"
)
_VAO_THANG_PHYS_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)^\s+(?:nhà(?:\s+riêng)?|phòng\s+(?:khám|bệnh|ngủ|trọ|cấp\s+cứu)|"
    r"cửa|cổng|sân|kho|xưởng|bệnh\s+viện|cấp\s+cứu)\b"
)
_THUC_CHUNG_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:chủ\s+nghĩa|triết\s+học|trường\s+phái)\s+thực\s+chứng\b"
)
_NHA_VALID_COMPOUND_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)^\s*(?:trang|khoa|sĩ|sỹ|chu|đam|phiến|trượng|vệ|tập|lệ)\b"
)
_NHA_TAY_BAN_PREV_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?i)\btây\s+ban\s+$")
_NHA_PUNCT_AFTER_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"^\s*[,!?]")
_CUNG_COMPOUND_TAIL_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?i)^\s+(?:nhắc|cáp|rắn|cỏi|đầu)\b")
_TRANS012_PREV_WORDS_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?:([A-Za-zÀ-ỹĐđ]+)\s+)?([A-Za-zÀ-ỹĐđ]+)\s+$")
_TRANS012_HOI_LEAD_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\s*(?:(?:(?:dạ|vâng|thưa)\s+)?(?:xin(?:\s+phép)?|làm\s+ơn|vui\s+lòng|mạn\s+phép|phiền|chào|xin\s+lỗi)"
    r"(?:\s+(?:anh|chị|em|bạn|cô|chú|bác|thầy|ông|bà|quý\s+khách)(?:\s+ơi)?)?(?:\s*,\s*|\s+)"
    r"|(?:dạ|vâng|thưa|anh|chị|cô|chú|bác|thầy|ông|bà)(?:\s+ơi)?(?:\s*,\s*|\s+))?"
)
_TRANS012_HOI_OBJ_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)^\s*(?:lại\s+)?(?:anh|chị|em|bạn|cô|chú|ông|bà|thầy|sếp|nhân\s+viên|đối\s+tác|họ|mọi\s+người)(?:\s+ấy)?\b"
)
_HT_THEM_PREV_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:được|tính|xin|cần|sẽ|phải|chi|mức|khoản|gói|tiền|phụ\s+cấp|trợ\s+cấp)\s+$"
)
_HT_THEM_TAIL_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)^\s*(?:(?:đến|tới|khoảng)\s+)?(?:\d|triệu|tỷ|nghìn|ngàn|đồng|usd|%)|^\s*(?:[.,;!?]|$)"
)


def _wset(raw: str) -> frozenset[str]:
    return frozenset(raw.split())


_TRANS012_NON_CALQUE_AFTER = _wset(
    "ta ấy này đó kia nọ mình họ em anh chị bà mẹ bố cha con cháu bé trai gái bạn của "
    "bán mua giấy tiền hàng nhà xe được bị một hai ba vài các những nhiều mọi cả và hay hoặc nhưng vợ chồng"
)
_TRANS012_VN_LEAD_VERBS = _wset(
    "đưa giao trao gửi làm viết nhắn gọi bán trả mua tặng biếu cấp phát chia chuyển "
    "nhường dành giúp giữ nộp đóng chi ứng bồi đền tính kê ghi chép in sao phân sắp xếp "
    "chấp_nhận ủy_quyền mai_mối tư_vấn bố_trí dạy thuê chọn mang_đến để_lại"
)
_PHYSICAL_LOCK_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:cửa|tủ|két|xe|phòng|cổng(?:\s+nhà)?|nắp|ổ\s+khóa|van|ốc|bu\s+lông)\b"
)
_PHYSICAL_RIGID_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:ốc\s+vít|bu\s+lông|bê\s+tông|khớp\s+nối|bản\s+lề|trục|vật\s+liệu|nền\s+đất|khung\s+sắt|vách)\b"
)
_CIRCUIT_BREAKER_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:aptomat|rơ-le|cầu\s+dao|tủ\s+điện|nguồn\s+điện|đóng\s+cắt\s+mạch|lưới\s+điện|máy\s+biến\s+áp)\b"
)
_MATERIAL_CURE_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:bê\s+tông|keo|vữa|xi\s+măng|nhựa|nhũ\s+tương|sơn|đông\s+tụ)\b"
)
_IT_POWER_OPS_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:máy\s+chủ|server|thiết\s+bị|hạ\s+tầng|node|rack|ups|hệ\s+điều\s+hành|nguồn\s+vật\s+lý)\b"
)
_CUT_STRAIGHT_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:mặt\s+cắt|tấm\s+thép|đường\s+cắt|góc\s+vuông|đường\s+mổ|khu\s+đất|tuyến\s+đường|tiền\s+lương|lương)\b"
)
_LIGHTNING_RUST_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?i)\bxem\s+sét\s+(?:đánh|gỉ|rỉ)\b")
_MECH_RIGID_TERMS: frozenset[str] = frozenset({"chặn cứng", "gắn cứng", "khóa cứng", "ép cứng", "neo cứng"})
_EXACT_POLYSEMY_EXEMPT: dict[str, stdlib_re.Pattern[str]] = {
    "ngắt cứng": _CIRCUIT_BREAKER_CTX_RE,
    "đóng cứng": _MATERIAL_CURE_CTX_RE,
    "tắt cứng": _IT_POWER_OPS_CTX_RE,
    "cắt thẳng": _CUT_STRAIGHT_CTX_RE,
    "xem sét": _LIGHTNING_RUST_CTX_RE,
    "luật cứng": stdlib_re.compile(
        r"(?i)\b(?:luật\s+quốc\s+tế|điều\s+ước|công\s+ước|basel|wto|an\s+toàn\s+vốn|tính\s+ràng\s+buộc)\b"
    ),
    "rào cứng": stdlib_re.compile(r"(?i)\b(?:công\s+trường|giao\s+thông|chắn\s+đường|bê\s+tông|thép|lắp\s+đặt)\b"),
    "để trắng": stdlib_re.compile(
        r"(?i)\b(?:răng|làn\s+da|vải|áo|tường|màu\s+sơn|nhuộm|nền\s+để\s+trắng|"
        r"trang\s+(?:trắng|cuối|giấy)|mặt\s+sau|tờ\s+khai|ô\s+ghi\s+chú)\b"
    ),
    "bỏ trắng": stdlib_re.compile(r"(?i)\b(?:tờ\s+khai|ô\s+ghi\s+chú|trang\s+(?:cuối|trắng)|mặt\s+sau|biểu\s+mẫu)\b"),
    "chạy khô": stdlib_re.compile(
        r"(?i)\b(?:máy\s+bơm|động\s+cơ|bạc\s+đạn|dầu\s+bôi\s+trơn|khô\s+dầu|không\s+có\s+nước|trục\s+bơm)\b"
    ),
    "gán cứng": stdlib_re.compile(
        r"(?i)\b(?:mã\s+nguồn|source\s+code|hardcode|biến\s+môi\s+trường|api\s+key|mật\s+khẩu|token)\b"
    ),
    "xóa mềm": stdlib_re.compile(r"(?i)\b(?:sql|orm|cơ\s+sở\s+dữ\s+liệu|csdl|deleted_at|is_deleted)\b"),
    "dữ liệu sống": stdlib_re.compile(r"(?i)\b(?:sinh\s+học|tế\s+bào|lâm\s+sàng|bệnh\s+nhân|cảm\s+biến|telemetry)\b"),
    "danh sách trắng": stdlib_re.compile(r"(?i)\b(?:tường\s+lửa|firewall|rfc|tên\s+miền|an\s+ninh\s+mạng|\bip\b)\b"),
}
_BAO_TOAN_VALID_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:định\s+luật\s+bảo\s+toàn|bảo\s+toàn\s+(?:vốn|năng\s+lượng|khối\s+lượng|động\s+lượng|điện\s+tích))\b"
)
_CANH_BAO_RAW = (
    "chính sách,quy định,quy trình,hợp đồng,thuế,kế toán,tín dụng,thanh khoản,ngân sách,"
    "chi phí,nhân sự,chất lượng,tiến độ,dự án,chiến lược,thị trường,hệ thống,dữ liệu,hạ tầng"
)
_CANH_BAO_CLAUSE_NOUNS: frozenset[str] = frozenset(_CANH_BAO_RAW.split(","))
_CANH_BAO_LEAD_WORD_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?i)[a-zà-ỹđ0-9]+\s+$")
_CANH_BAO_NOUN_LEAD_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)(?:^|[\s(\[.,;:!?#\-–—/])"
    r"(?:gửi|phát|nhận|đọc|xem|kèm|có|nêu|đưa\s+ra|ban\s+hành|lập|tạo|mở|bật|tắt|xóa|bỏ|"
    r"gồm|chứa|gắn|đặt|hiển\s+thị|xuất|trả|trích|ghi|viết|dùng|cấm|tránh|mục|bản|phiếu|"
    r"tin|thư|email|hộp|dòng|lời|tín\s+hiệu|hồi\s+chuông|thông\s+báo|thông\s+điệp|"
    r"các|những|một|nhiều|mọi|loại|nhóm|danh\s+sách|về|của|là|như|bằng|qua|theo|và|hoặc|hay|cùng|với)\s+$"
)
_CANH_BAO_PERSON_TAIL_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?i)^\s*(?:trưởng|viên)\b")
_CANH_BAO_CLAUSE_TAIL_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)^\s*(?:[a-zà-ỹđ0-9]+\s+){0,3}"
    r"(?:đã|đang|sẽ|vẫn|chưa|không|cần|phải|có\s+thể|có\s+nguy\s+cơ|có\s+dấu\s+hiệu|"
    r"có\s+lỗi|có\s+điều\s+khoản|bị|được|sắp|còn|vượt|giảm|tăng|thiếu|lệch|chậm|mất|"
    r"gặp|gây|phát\s+sinh|tiềm\s+ẩn|tồn\s+tại|quá\s+tải|hết\s+hạn|lỏng\s+lẻo|cạn|căng\s+thẳng)\b"
)

_TAIL_BG_RAW = (
    "tỷ đồng,triệu đồng,nghìn đồng,ngàn đồng,phần trăm,năm trước,kỳ trước,quý trước,"
    "tháng trước,tuần trước,ngày làm,làm việc,yêu cầu,quy định,hệ thống,dữ liệu,báo cáo,"
    "hồ sơ,đơn vị,giao dịch,khách hàng"
)
_EXEMPT_TAIL_BIGRAMS: frozenset[str] = frozenset(_TAIL_BG_RAW.split(","))
_ECHO_MOD_RAW = (
    "máy móc,vòng vo,rườm rà,sáo rỗng,gượng gạo,cứng nhắc,nặng nề,lủng củng,lửng lơ,"
    "rập khuôn,mơ hồ,chung chung,dài dòng,lan man,rối rắm,chặt chẽ,kỹ lưỡng,mượt mà,"
    "trơn tru,linh hoạt,nhanh chóng,nghiêm trọng,triệt để,đồng bộ,quyết liệt,khách quan,"
    "toàn diện,sâu sắc,rõ rệt,mạnh mẽ,vượt trội,tối ưu,tự nhiên,chuẩn xác,kịp thời,"
    "khẩn trương,cẩn thận,tỉ mỉ,sơ sài,qua loa,tùy tiện,vội vàng"
)
_ECHO_MODIFIER_BIGRAMS: frozenset[str] = frozenset(_ECHO_MOD_RAW.split(","))
_CALQUE_HEADING_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)^(?:"
    r"cách\s+sử\s+dụng(?:\s+(?:dòng\s+lệnh|cli|terminal|công\s+cụ|lệnh|api|thư\s+viện|phần\s+mềm|script|cơ\s+bản|nâng\s+cao))?"
    r"|sử\s+dụng\s+(?:dòng\s+lệnh|cli|terminal|cơ\s+bản|nâng\s+cao)"
    r"|bảng\s+nội\s+dung"
    r"|(?:các\s+)?thực\s+hành\s+tốt\s+nhất"
    r"|(?:các\s+)?vấn\s+đề\s+đã\s+biết"
    r"|tại\s+sao\s+lại\s+là\s+\S.*"
    r"|làm\s+thế\s+nào\s+để\s+\S.*"
    r")$"
)
_MARKDOWN_DECOR_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"[`*_~]+")


def is_lex001_context_exempt(target_text: str, start: int, end: int) -> bool:
    """Kiểm tra ngữ cảnh hợp lệ cho các nhánh biểu thức chính quy của `VIS-LEX-001`."""
    sent = normalize_vi_tone_placement(sentence_around(target_text, start, end))
    low_hit = normalize_vi_tone_placement(" ".join(target_text[start:end].split()).casefold())
    pattern: stdlib_re.Pattern[str] | None = None
    target_win = sent
    if "thực chứng" in low_hit:
        pattern = _THUC_CHUNG_CTX_RE
    elif low_hit.endswith(" cứng") and _CUNG_COMPOUND_TAIL_RE.match(target_text[end : end + 16]):
        return True
    elif low_hit in _MECH_RIGID_TERMS:
        pattern = _PHYSICAL_RIGID_CTX_RE
    elif low_hit == "vào thẳng":
        return bool(_VAO_THANG_PHYS_RE.match(target_text[end : end + 32]))
    elif low_hit.endswith(" thẳng"):
        pattern = _PHYSICAL_STRAIGHT_CTX_RE
        target_win = normalize_vi_tone_placement(clause_around(target_text, start, end))
    elif low_hit in ("khóa chặt", "khoá chặt", "khóa cổng", "khoá cổng"):
        pattern = _PHYSICAL_LOCK_CTX_RE
    elif "bảo toàn" in low_hit:
        pattern = _BAO_TOAN_VALID_CTX_RE
    return bool(pattern.search(target_win)) if pattern is not None else False


def is_trans012_context_exempt(target_text: str, start: int, end: int) -> bool:
    """Miễn trừ cấu trúc tiếng Việt bình thường trong nhánh `cho <đại từ> ...` của `VIS-TRANS-012`."""
    parts = target_text[start:end].casefold().split()
    if len(parts) < 3 or parts[0] != "cho":
        return False
    if parts[2] in _TRANS012_NON_CALQUE_AFTER:
        return True
    if parts[2] == "hỏi" and parts[1] in ("tôi", "em") and not _TRANS012_HOI_OBJ_RE.match(target_text[end : end + 24]):
        sent_start = max((target_text.rfind(ch, 0, start) for ch in ".!?\n"), default=-1)
        if _TRANS012_HOI_LEAD_RE.fullmatch(target_text[sent_start + 1 : start]):
            return True
    m_prev = _TRANS012_PREV_WORDS_RE.search(target_text[max(0, start - 32) : start])
    if m_prev is None:
        return False
    w1 = normalize_vi_tone_placement((m_prev.group(1) or "").casefold())
    w2 = normalize_vi_tone_placement(m_prev.group(2).casefold())
    return w2 in _TRANS012_VN_LEAD_VERBS or (bool(w1) and f"{w1}_{w2}" in _TRANS012_VN_LEAD_VERBS)


def is_trans005_them_exempt(target_text: str, start: int, end: int) -> bool:
    """Miễn trừ `hỗ trợ thêm` trong ngữ cảnh trợ cấp/tiền bạc, giữ nguyên bắt CRUD IT."""
    return bool(
        _HT_THEM_PREV_RE.search(target_text[max(0, start - 20) : start])
        or _HT_THEM_TAIL_RE.match(target_text[end : end + 24])
    )


def is_trans015_context_exempt(target_text: str, start: int, end: int) -> bool:
    """Miễn trừ động từ `cảnh báo` dẫn mệnh đề hoặc chỉ đối tượng người trong `VIS-TRANS-015`."""
    low_hit = " ".join(target_text[start:end].split()).casefold()
    if not low_hit.startswith("cảnh báo "):
        return False
    domain = low_hit.removeprefix("cảnh báo ")
    if domain not in _CANH_BAO_CLAUSE_NOUNS:
        return False
    lead = target_text[max(0, start - 32) : start]
    if not _CANH_BAO_LEAD_WORD_RE.search(lead) or _CANH_BAO_NOUN_LEAD_RE.search(lead):
        return False
    tail = target_text[end : end + 48].split("\n", 1)[0]
    clause_tail = stdlib_re.split(r"[,.;:!?]", tail, maxsplit=1)[0]
    if domain == "kế toán" and _CANH_BAO_PERSON_TAIL_RE.match(clause_tail):
        return True
    return bool(_CANH_BAO_CLAUSE_TAIL_RE.match(clause_tail))


def _is_bad_nha_hit(prose_text: str, start: int, end: int) -> bool:
    tok = prose_text[start:end]
    if _NHA_TAY_BAN_PREV_RE.search(prose_text[max(0, start - 16) : start]) or _NHA_VALID_COMPOUND_RE.match(
        prose_text[end : end + 16]
    ):
        return False
    if tok.islower():
        return True
    if tok.isupper():
        return not any(ch.islower() for ch in sentence_around(prose_text, start, end))
    return bool(_NHA_PUNCT_AFTER_RE.match(prose_text[end : end + 4]))


def _check_simple_homograph(key: str, prose_text: str, start: int, end: int, prof: Profile | None) -> bool | None:
    res: bool | None = None
    if key == "nha":
        res = _is_bad_nha_hit(prose_text, start, end)
    elif key == "ban chỉ":
        res = not bool(_BAN_CHI_EXEMPT_TAIL_RE.match(prose_text[end : end + 12]))
    elif key == "kho mã nguồn":
        res = "thư mục" not in safe_lower_preserve_len(sentence_around(prose_text, start, end))
    elif key in ("khuyến mãi", "khuyến mãi cho người mua lẻ"):
        res = prof is not None and prof.value == "legal"
    return res


def _check_legacy_homograph(key: str, prose_text: str, start: int, end: int, prof: Profile | None) -> bool | None:
    res = _check_simple_homograph(key, prose_text, start, end, prof)
    if res is not None:
        return res
    if key == "góa phụ":
        res = prose_text[max(0, start - 6) : start].casefold().endswith("nam ")
    elif key == "bàng quang":
        res = bool(
            _BANG_QUANG_LEAD_RE.search(prose_text[max(0, start - 15) : start])
            or _BANG_QUANG_TAIL_RE.match(prose_text[end : end + 12])
        )
    elif key == "nhận sẵn sàng":
        res = not bool(_NHAN_PREFIX_RE.search(prose_text[max(0, start - 8) : start]))
    elif key == "yếu điểm":
        res = bool(_YEU_DIEM_BAD_RE.search(sentence_around(prose_text, start, end)))
    return res


def _check_polysemy_term(key: str, sent: str, lead: str, tail: str, prof: Profile | None) -> bool | None:
    res: bool | None = None
    exact_re = _EXACT_POLYSEMY_EXEMPT.get(key)
    if exact_re is not None:
        return not bool(exact_re.search(sent))
    if key == "sồn sã":
        res = not bool(_SON_SA_VALID_CTX_RE.search(sent))
    elif key == "miễn trừ":
        res = (
            False
            if (prof is not None and prof.value == "legal")
            else not bool(_MIEN_TRU_VALID_LEAD_RE.search(lead) or _MIEN_TRU_VALID_TAIL_RE.match(tail))
        )
    elif key == "chuẩn mực":
        res = not bool(_CHUAN_MUC_VALID_TAIL_RE.match(tail))
    elif key == "đòn bẩy":
        res = not bool(_DON_BAY_VALID_LEAD_RE.search(lead) or _DON_BAY_VALID_TAIL_RE.match(tail))
    elif key in _MECH_RIGID_TERMS:
        res = not bool(_PHYSICAL_RIGID_CTX_RE.search(sent))
    return res


def check_contextual_vocab_hit(
    entry: PhraseEntry, prose_text: str, start: int, end: int, prof: Profile | None
) -> bool | None:
    """Lọc ngữ cảnh cho từ đồng hình, từ đa nghĩa pháp lý/kế toán và ẩn dụ sáo rỗng."""
    key = entry.term_key
    legacy = _check_legacy_homograph(key, prose_text, start, end, prof)
    if legacy is not None:
        return legacy
    if key in LITERAL_METAPHOR_CTX:
        return not is_metaphor_literally_exempt(key, prose_text, start, end)
    sent = normalize_vi_tone_placement(sentence_around(prose_text, start, end))
    lead = normalize_vi_tone_placement(prose_text[max(0, start - 28) : start])
    tail = normalize_vi_tone_placement(prose_text[end : end + 38])
    return _check_polysemy_term(key, sent, lead, tail, prof)


def check_calque_heading(rule: RuleDefinition, buf: _ScanBuffer, offset: int, raw_line: str) -> Finding | None:
    """Bắt các tiêu đề Markdown dịch thô từ tài liệu tiếng Anh (`Usage`, `Table of Contents`, `Best Practices`)."""
    stripped = raw_line.strip()
    if not stripped.startswith("#"):
        return None
    title_body = _MARKDOWN_DECOR_RE.sub("", stripped.lstrip("#").strip())
    title_norm = " ".join(title_body.split())
    if not _CALQUE_HEADING_RE.match(title_norm):
        return None
    return make_finding(
        rule,
        buf,
        offset,
        stripped,
        custom_suggestion=(
            "Tiêu đề mục dịch từng chữ từ tài liệu tiếng Anh; "
            "hãy đổi sang cụm động từ hoặc danh từ tự nhiên ('Chạy từ dòng lệnh', 'Mục lục', 'Nguyên tắc thực hành')."
        ),
    )


def _has_numeric_unit_slash(seg_body: str, toks: list[tuple[str, int, int]]) -> bool:
    tail_from = toks[-3][2] if len(toks) >= 3 else toks[-2][2]
    if "/" not in seg_body[tail_from : toks[-1][1]] and "\\" not in seg_body[tail_from : toks[-1][1]]:
        return False
    lead_win = seg_body[max(0, toks[-3][1] - 12) : toks[-1][1]]
    return any(ch.isdigit() for ch in lead_win)


def _find_tail_echo_in_para(p_start: int, para_text: str) -> tuple[int, int, str] | None:
    splits = list(_ECHO_SENT_SPLIT_RE.finditer(para_text))
    if not splits:
        return None
    pos = 0
    prev_tail = ""
    for m_sp in [*splits, None]:
        seg_end = m_sp.start() if m_sp is not None else len(para_text)
        raw_seg = para_text[pos:seg_end]
        m_bul = _BULLET_STRIP_RE.match(raw_seg)
        shift = m_bul.end() if m_bul else 0
        seg_body = raw_seg[shift:]
        toks = [(m.group(0).casefold(), m.start(), m.end()) for m in _PROSE_WORD_RE.finditer(seg_body)]
        if len(toks) >= 4:
            tail = f"{toks[-2][0]} {toks[-1][0]}"
            if (
                not _has_numeric_unit_slash(seg_body, toks)
                and tail == prev_tail
                and _VI_CHAR_RE.search(tail)
                and tail not in _EXEMPT_TAIL_BIGRAMS
                and not any(ch.isdigit() for ch in tail)
            ):
                base = p_start + pos + shift
                return base + toks[-2][1], base + toks[-1][2], tail
            prev_tail = tail
        else:
            prev_tail = ""
        if m_sp is not None:
            pos = m_sp.end()
    return None


def _find_modifier_echo_in_para(p_start: int, para_text: str) -> tuple[int, int, str] | None:
    low = safe_lower_preserve_len(para_text)
    norm_low = low if ("\n" not in low and "  " not in low) else " ".join(low.split())
    if not any(bg in norm_low for bg in _ECHO_MODIFIER_BIGRAMS):
        return None
    toks = [(m.group(0).casefold(), m.start(), m.end()) for m in _PROSE_WORD_RE.finditer(para_text)]
    seen_at: dict[str, tuple[int, int]] = {}
    for idx in range(len(toks) - 1):
        bg = f"{toks[idx][0]} {toks[idx + 1][0]}"
        if bg not in _ECHO_MODIFIER_BIGRAMS:
            continue
        prev = seen_at.get(bg)
        if prev is not None and 2 <= (idx - prev[0]) <= 14:
            between = para_text[prev[1] : toks[idx][1]]
            if not ("\n" in between and _BULLET_STRIP_RE.search(between)) and not _CONTRAST_BRIDGE_RE.search(between):
                return p_start + toks[idx][1], p_start + toks[idx + 1][2], bg
        seen_at[bg] = (idx, toks[idx + 1][2])
    return None


def _extract_table_row_cells(row_offset: int, row_line: str) -> list[tuple[int, str]]:
    cells: list[tuple[int, str]] = []
    c_pos = 0
    for part in row_line.split("|"):
        if part.strip():
            cells.append((row_offset + c_pos, part))
        c_pos += len(part) + 1
    return cells


def _iter_echo_units(buf: _ScanBuffer) -> list[tuple[int, str]]:
    units: list[tuple[int, str]] = []
    for p_start, p_end, _ in buf.para_spans:
        full_para = buf.masked_full[p_start:p_end]
        if full_para.lstrip().startswith("#"):
            continue
        if "|" not in full_para:
            units.append((p_start, full_para))
            continue
        pos = 0
        for ln in full_para.splitlines(keepends=True):
            st = ln.strip()
            if st.startswith("|") and st.endswith("|") and any(c.isalpha() for c in st):
                units.extend(_extract_table_row_cells(p_start + pos, ln))
            pos += len(ln)
    return units


def check_prose_proximity_echo(rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None) -> list[Finding]:
    """Bắt lỗi điệp cụm 2 chữ cuối hai câu liền kề hoặc lặp từ ghép miêu tả trong phạm vi 14 từ (`VIS-STRUCT-002`)."""
    if prof is not None and prof.value == "legal":
        return []
    findings: list[Finding] = []
    for u_start, u_text in _iter_echo_units(buf):
        hit = _find_tail_echo_in_para(u_start, u_text) or _find_modifier_echo_in_para(u_start, u_text)
        if hit is not None:
            abs_start, abs_end, phrase = hit
            findings.append(
                make_finding(
                    rule,
                    buf,
                    abs_start,
                    " ".join(buf.raw_text[abs_start:abs_end].split()),
                    custom_suggestion=(
                        f"Lặp cụm '{phrase}' ở hai vị trí quá gần nhau làm nhịp câu nặng và đơn điệu; "
                        "hãy lược bớt hoặc đổi cấu trúc ở câu sau."
                    ),
                    override_profiles=_NON_LEGAL_PROFILES,
                )
            )
    return findings
