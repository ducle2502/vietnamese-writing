"""Bộ kiểm tra động từ rút gọn, ghép tắt kiểu sổ tay và khẩu ngữ công sở (`VIS-TONE-001`)."""

from __future__ import annotations

import re as stdlib_re
from typing import TYPE_CHECKING

from _vi_masker import line_end_offset
from _vi_text_norm import clause_around
from _vi_types import Profile, Severity, compile_rule_regex

if TYPE_CHECKING:
    from collections.abc import Callable

    from _vi_types import Finding, RuleDefinition, _CompiledRegex, _ScanBuffer

_MAX_HITS_PER_LINE = 12
_SHORTHAND_PROFILE_VALUES = ("general", "audit_report", "academic", "legal", "translation")
_SHORTHAND_PROFILES = frozenset(Profile(p) for p in _SHORTHAND_PROFILE_VALUES)


def _wset(raw: str) -> frozenset[str]:
    return frozenset(raw.split())


_CHECK_SHORTHAND_PATTERN = (
    r"(?i)(?:kiểm[ \t]+(?:xét|chéo|lại|số[ \t]+liệu|hồ[ \t]+sơ|bản[ \t]+ghép|lỗi)|đối[ \t]+khớp|"
    r"dò[ \t]+(?:lỗi|số[ \t]+liệu|bảng|hồ[ \t]+sơ|chứng[ \t]+từ|lại|từng[ \t]+dòng)|"
    r"soi[ \t]+(?:lỗi|kỹ|hồ[ \t]+sơ|số[ \t]+liệu|chứng[ \t]+từ|báo[ \t]+cáo|bảng|từng[ \t]+dòng|gắt|sạn)|"
    r"khớp[ \t]+(?:số[ \t]+liệu|số|sổ|bảng|chứng[ \t]+từ|hồ[ \t]+sơ|dữ[ \t]+liệu|hai[ \t]+bảng|lại)|"
    r"so[ \t]+(?:hai[ \t]+bảng|các[ \t]+bảng|số[ \t]+liệu|hai[ \t]+bản|lại))"
)
_BAO_PATTERN = (
    r"(?i)báo[ \t]+(?:lại|lãnh[ \t]+đạo|sếp|ban[ \t]+giám[ \t]+đốc|hđqt|bks|"
    r"phòng|đơn[ \t]+vị|khách[ \t]+hàng|đối[ \t]+tác|sớm|gấp|trước)"
)
_XET_PATTERN = (
    r"(?i)xét[ \t]+(?:lại|đề[ \t]+xuất|phương[ \t]+án|hồ[ \t]+sơ|kế[ \t]+hoạch|hạn[ \t]+mức|đơn|kiến[ \t]+nghị)"
)
_THAM_PATTERN = (
    r"(?i)thẩm[ \t]+(?:hồ[ \t]+sơ|phương[ \t]+án|dự[ \t]+án|báo[ \t]+cáo|tài[ \t]+sản|giá|lại|kỹ|"
    r"hạn[ \t]+mức|tín[ \t]+dụng|khoản[ \t]+vay)"
)
_DUYET_PATTERN = (
    r"(?i)duyệt[ \t]+(?:lại|hồ[ \t]+sơ|chi|ngân[ \t]+sách|hạn[ \t]+mức|báo[ \t]+cáo|tờ[ \t]+trình|"
    r"phương[ \t]+án|kế[ \t]+hoạch|đề[ \t]+xuất|dự[ \t]+toán|chuyển|dừng|cấp|tăng|giảm|"
    r"bổ[ \t]+sung|gia[ \t]+hạn|miễn|khoản[ \t]+vay|giao[ \t]+dịch|đơn|hợp[ \t]+đồng|chứng[ \t]+từ)"
)
_TRINH_DUYET_PATTERN = r"(?i)trình[ \t]+duyệt"
_CHOT_PATTERN = (
    r"(?i)chốt[ \t]+(?:lại|hạ|số[ \t]+liệu|số|báo[ \t]+cáo|hồ[ \t]+sơ|nội[ \t]+dung|kết[ \t]+luận|tỷ[ \t]+lệ|"
    r"lịch[ \t]+trình|lịch|thời[ \t]+hạn|mốc|tiến[ \t]+độ|ngân[ \t]+sách|đánh[ \t]+giá|một[ \t]+đầu[ \t]+mối|"
    r"đầu[ \t]+mối|phạm[ \t]+vi|phương[ \t]+án|kế[ \t]+hoạch|danh[ \t]+sách|hạn[ \t]+mức|đơn[ \t]+giá|giá|"
    r"hợp[ \t]+đồng|phương[ \t]+hướng|hạng[ \t]+mục|nhân[ \t]+sự|ngày|giờ|doanh[ \t]+thu)"
)
_VUONG_PATTERN = (
    r"(?i)vướng[ \t]+(?:tiến[ \t]+độ|hồ[ \t]+sơ|khâu|chỗ|khoản|điều|luật|nghị[ \t]+định|thông[ \t]+tư|"
    r"quy[ \t]+định|thẩm[ \t]+quyền|thu[ \t]+nợ|pháp[ \t]+lý|thủ[ \t]+tục|ngân[ \t]+sách|kỹ[ \t]+thuật|"
    r"nhân[ \t]+sự|cơ[ \t]+chế|chính[ \t]+sách|quy[ \t]+trình|giấy[ \t]+tờ|ở)"
)
_CAP_SO_PATTERN = (
    r"(?i)cấp[ \t]+số[ \t]+(?:cho|tài[ \t]+chính|báo[ \t]+cáo|ngân[ \t]+sách|doanh[ \t]+thu|chi[ \t]+phí|"
    r"dư[ \t]+nợ|liệu|sang|lên|về|kế[ \t]+toán)"
)
_SEP_PATTERN = r"(?i)(?:trình|xin|báo|gửi|hỏi)[ \t]+sếp"
_COLLOQUIAL_VERB_PATTERN = (
    r"(?i)(?:gọt[ \t]+(?:câu|chữ|văn|lại|bài|đoạn|ngắn)|nhặt[ \t]+(?:lỗi|sạn)|bắt[ \t]+(?:lỗi|sạn)|"
    r"chạy[ \t]+lại[ \t]+(?:số[ \t]+liệu|báo[ \t]+cáo|bảng)|kéo[ \t]+(?:số[ \t]+liệu|dữ[ \t]+liệu|báo[ \t]+cáo)|"
    r"đổ[ \t]+(?:dữ[ \t]+liệu|số[ \t]+liệu)|gom[ \t]+(?:số[ \t]+liệu|dữ[ \t]+liệu|hồ[ \t]+sơ|báo[ \t]+cáo)|"
    r"đẩy[ \t]+(?:tiến[ \t]+độ|hồ[ \t]+sơ|việc|công[ \t]+việc)|(?:vá|bịt)[ \t]+lỗ[ \t]+hổng|"
    r"ép[ \t]+(?:tiến[ \t]+độ|thời[ \t]+hạn|hạn|chỉ[ \t]+tiêu|doanh[ \t]+số)|"
    r"gài[ \t]+(?:điều[ \t]+khoản|ràng[ \t]+buộc|bẫy|câu[ \t]+chữ))"
)

_GON_VERBS = (
    r"xử[ \t]+l[ýí]|trình[ \t]+bày|chuẩn[ \t]+h[oó][aá]|tối[ \t]+ưu[ \t]+h[oó][aá]|đơn[ \t]+giản[ \t]+h[oó][aá]|"
    r"số[ \t]+h[oó][aá]|hệ[ \t]+thống[ \t]+h[oó][aá]|tổng[ \t]+hợp|cập[ \t]+nhật|chỉnh[ \t]+sửa|biên[ \t]+tập|"
    r"diễn[ \t]+đạt|kết[ \t]+luận|phân[ \t]+tích|giải[ \t]+thích|kiểm[ \t]+tra|rà[ \t]+soát|đối[ \t]+chiếu|"
    r"đối[ \t]+soát|triển[ \t]+khai|hoàn[ \t]+thiện|khắc[ \t]+phục|giải[ \t]+quyết|sắp[ \t]+xếp|thu[ \t]+xếp|"
    r"bố[ \t]+trí|thiết[ \t]+kế|cấu[ \t]+trúc|mô[ \t]+tả|liệt[ \t]+kê|báo[ \t]+cáo|ghi[ \t]+nhận|ghi[ \t]+chú|"
    r"đánh[ \t]+giá|tối[ \t]+ưu|chuyển[ \t]+đổi|quy[ \t]+hoạch|kết[ \t]+nối|tích[ \t]+hợp|phân[ \t]+loại|"
    r"phân[ \t]+nhóm|phân[ \t]+tách|khái[ \t]+quát|tóm[ \t]+tắt|lược[ \t]+bỏ|cắt[ \t]+bỏ|cắt[ \t]+giảm|"
    r"thu[ \t]+hẹp|cô[ \t]+đọng|đóng[ \t]+gói|gom[ \t]+nhóm|chấm[ \t]+dứt|dứt[ \t]+điểm|giải[ \t]+trình|"
    r"tổ[ \t]+chức|vận[ \t]+hành|quản[ \t]+l[ýí]|điều[ \t]+hành|thực[ \t]+hiện|tiến[ \t]+hành|xây[ \t]+dựng|"
    r"cắt|viết|chốt|gom|tóm|gói|gộp|ghi|giữ|sửa|nằm|lọc|tách|nén|siết|kh[oó][aá]|báo|đóng|chạy|bóp|vẽ|"
    r"kết|chặn|đổi|xoay|chia|đặt|bó|dọn|xếp|xén|tỉa|gọt|kê|đánh|lập|làm|đưa|ép|dồn|bọc|quấn|kéo|nhét|"
    r"lược|chuyển|trích|nói|nêu|chỉnh|rà|soát|kể|đọc|x[oó][aá]|gỡ|bỏ|cất|gấp|cuộn|ghép|nối|dựng|bày|"
    r"xây|giải|xử|trình|duyệt|nhóm|chọn|ôm|hốt|nuốt|túm|cô|khép|dẹp|quét|gắn|kết[ \t]+thúc|ghim|nắm|"
    r"tinh[ \t]+giản|sáp[ \t]+nhập|đúc[ \t]+kết|chắt[ \t]+lọc"
)
_VERB_GON_PATTERN = (
    rf"(?i)(?:(?:{_GON_VERBS})(?:[ \t]+(?:lại|bớt))?(?:[ \t]+(?:cho|chặt))?"
    r"(?:[ \t]+(?:rất|khá|thật|tương[ \t]+đối))?|cho(?:[ \t]+(?:rất|thật|khá))?)[ \t]+gọn"
)
SHORTHAND_PATTERNS: tuple[str, ...] = (
    r"(?i)soát",
    r"(?i)rà",
    r"(?i)chỉnh",
    _CHECK_SHORTHAND_PATTERN,
    _BAO_PATTERN,
    _XET_PATTERN,
    _THAM_PATTERN,
    _DUYET_PATTERN,
    _TRINH_DUYET_PATTERN,
    _CHOT_PATTERN,
    _VUONG_PATTERN,
    _CAP_SO_PATTERN,
    _SEP_PATTERN,
    _COLLOQUIAL_VERB_PATTERN,
    _VERB_GON_PATTERN,
)


def _expand_char_classes(word: str) -> list[str]:
    out = [""]
    idx = 0
    while idx < len(word):
        if word[idx] == "[":
            close = word.index("]", idx)
            opts = word[idx + 1 : close]
            out = [prefix + ch for prefix in out for ch in opts]
            idx = close + 1
        else:
            out = [prefix + word[idx] for prefix in out]
            idx += 1
    return out


def _build_gon_valid_prev_words() -> frozenset[str]:
    words: set[str] = {"lại", "bớt", "cho", "chặt", "rất", "khá", "thật", "đối"}
    for alt in _GON_VERBS.split("|"):
        words.update(w.casefold() for w in _expand_char_classes(alt.split(r"[ \t]+")[-1]))
    return frozenset(words)


_VERB_GON_END_RE = compile_rule_regex(rf"{_VERB_GON_PATTERN}$")
_GON_VALID_PREV_WORDS = _build_gon_valid_prev_words()
_CHOT_MARKET_CTX_RE = stdlib_re.compile(
    r"(?i)(?:\b(?:vàng|dầu|xăng|cổ\s+phiếu|chứng\s+khoán|hợp\s+đồng\s+giao|phiên\s+(?:khớp\s+lệnh|giao\s+dịch)|"
    r"sàn\s+(?:hose|hnx|upcom|new\s+york|london|giao\s+dịch\s+hàng\s+hóa)|usd/(?:ounce|thùng|tấn|kg)|ounce)\b|"
    r"đồng/(?:lít|kg|tấn|cái))"
)
_GON_ARREST_CTX_RE = stdlib_re.compile(
    r"(?i)\b(?:công\s+an|cảnh\s+sát|trinh\s+sát|cơ\s+quan\s+điều\s+tra|biên\s+phòng|băng\s+(?:trộm|cướp|nhóm|đảng)|"
    r"tên\s+(?:trộm|cướp)|tội\s+phạm|nghi\s+phạm|hung\s+thủ|kẻ\s+(?:trộm|cướp|gian)|ma\s+túy|buôn\s+lậu|truy\s+nã|"
    r"ổ\s+nhóm|đường\s+dây\s+(?:ma\s+túy|buôn\s+lậu|cá\s+độ|lừa\s+đảo|tội\s+phạm|trộm|cướp))\b"
)
_GON_NEXT_ADJS = _wset("gàng nhẹ gẽ ghẽ")
_GON_PHYS_VERB_PREFIXES: tuple[str, ...] = tuple(
    f"{v} " for v in (*_wset("xếp dọn dẹp gấp cuộn cất bó kê dựng quấn bọc nằm tỉa xén gọt"), "sắp xếp", "thu xếp")
)
_GON_PHYS_VERB_RE = stdlib_re.compile(
    r"(?i)\b(?:xếp|dọn|dẹp|gấp|cuộn|cất|bó|kê|dựng|quấn|bọc|tỉa|xén|nhặt|cắt[ \t]+tóc|sắp[ \t]+xếp|thu[ \t]+xếp)\b"
)
_GON_PHYS_OBJ_RE = stdlib_re.compile(
    r"(?i)\b(?:bàn[ \t]+(?:ghế|làm[ \t]+việc|học|ăn|họp|trà|gỗ)|kho[ \t]+(?:bãi|hàng|vật[ \t]+tư)|vật[ \t]+tư|"
    r"hàng[ \t]+h[oó][aá]|phòng[ \t]+(?:họp|làm[ \t]+việc|ngủ|khách|kho)|nhà[ \t]+(?:cửa|kho|xưởng)|tủ|kệ|"
    r"giấy[ \t]+tờ|hồ[ \t]+sơ[ \t]+giấy|quần[ \t]+áo|dây[ \t]+(?:cáp|điện|mạng)|thiết[ \t]+bị|ghế|"
    r"xe[ \t]+(?:đạp|đẩy|máy)|đồ[ \t]+(?:dùng|đạc|chơi)|dụng[ \t]+cụ|máy[ \t]+móc|bạt|lều|sân[ \t]+bãi|xưởng|"
    r"giường|chăn[ \t]+màn|tóc|cành|cỏ|râu|móng|thùng|túi[ \t]+(?:áo|quần|xách)|lòng[ \t]+bàn[ \t]+tay|ba[ \t]+lô|"
    r"vali|giỏ|rổ|phong[ \t]+bì|lá[ \t]+thư|bó[ \t]+rau|rau|tường|bao[ \t]+tải)\b"
)
_GON_ABS_VETO_RE = stdlib_re.compile(
    r"(?i)\b(?:dữ[ \t]+liệu|báo[ \t]+cáo|văn[ \t]+bản|quy[ \t]+trình|ý[ \t]+tưởng|nội[ \t]+dung|thông[ \t]+tin|"
    r"chiến[ \t]+lược|kế[ \t]+hoạch|câu[ \t]+chữ|đoạn[ \t]+(?:văn|mở[ \t]+đầu)|mã[ \t]+nguồn|hạng[ \t]+mục|"
    r"mục[ \t]+tiêu|nhiệm[ \t]+vụ|tài[ \t]+liệu|thủ[ \t]+tục|nhân[ \t]+sự|chế[ \t]+độ|khiếu[ \t]+nại|quy[ \t]+chế|"
    r"họp[ \t]+báo|phương[ \t]+án|phụ[ \t]+lục|chương[ \t]+trình|tất[ \t]+cả|toàn[ \t]+bộ|chi[ \t]+phí|ngân[ \t]+sách|"
    r"hạn[ \t]+mức|khối[ \t]+lượng|phạm[ \t]+vi|tiến[ \t]+độ|kiểm[ \t]+toán|phê[ \t]+duyệt|sơ[ \t]+đồ|chứng[ \t]+từ|"
    r"tài[ \t]+khoản|danh[ \t]+mục|khoản[ \t]+mục)\b"
)
_GON_NOUN_VERBS = frozenset({"báo cáo", "cấu trúc", "kết luận", "phân tích", "thiết kế", "tổ chức"})
_GON_NOUN_DETS = frozenset({"bản", "bài", "bộ", "một", "các", "những", "của", "phần", "có"})

_SOAT_EX_PREV = _wset("rà kiểm đối tra")
_SOAT_BAD_PREV = _wset("đọc xem truy")
_SOAT_EX_NEXT = _wset("vé thẻ")
_RA_EX_PREV = _wset("rườm lề la cà lờ mò")
_RA_EX_NEXT = _wset("soát phá")
_CHINH_EX_PREV = _wset("điều chấn căn cân hiệu tinh hoàn nghiêm tề cải tu chuẩn bộ nút phím")
_CHINH_EX_NEXT = _wset("sửa đốn trang lý hình hợp lưu chu tề thể thức nha âm độ")
_KHOP_EX_PREV = _wset("lệ độ mức sự tính")
_DOI_EX_PREV = _wset("tuyệt tương cân")
_SOI_EX_PREV = _wset("nội kính máy")
_BAO_EX_PREV = _wset("thông cảnh khai dự tờ nhà mặt trang tòa bài chủ biên tin")
_XET_EX_PREV = _wset("xem nhận phán kiểm soát xử đánh tuyển truy phúc tái")
_THAM_EX_PREV = _wset("sơ phúc tái giám chánh hội")
_DUYET_EX_PREV = _wset("phê xét kiểm ký thẩm tái tiền hậu chuẩn nhất trình")
_CHOT_EX_PREV = _wset("then mấu chủ ngày điểm ổ khóa khoá cửa bản")
_CAP_SO_EX_PREV = _wset("cung phân nâng thăng truy")
_VA_EX_NEXT = _wset("bảo an phần mạng cve hệ")
_BROWSER_NEXT = _wset("web chrome edge firefox safari cốc opera brave mặc di ẩn trên của")
_BROWSER_PREV = _wset("mở dùng cài tải trên qua từ bằng cửa tab giao phía nhiều các một bộ loại")
_TRINH_DUYET_TRIG_PREV = _wset("bước đang đã sẽ chưa cần phải khi để được mang gửi chuyển xin chờ khâu vòng")
_TRINH_DUYET_TRIG_NEXT = _wset("hồ tờ báo phương kế ngân dự chủ quy văn ban hđqt hđtv lên lãnh sếp cấp đề hạn chứng")

_HINT_SOAT = "Thay bằng 'rà soát', 'kiểm tra' hoặc 'đối soát' thay vì dùng từ rút gọn hay ghép tắt."
_HINT_RA = "Mở rộng thành 'rà soát' hoặc 'kiểm tra' thay vì viết tắt một tiếng."
_HINT_CHINH = "Viết đầy đủ là 'chỉnh sửa' hoặc 'điều chỉnh' thay vì cắt còn một tiếng."
_HINT_CHECK = "Dùng động từ đầy đủ như 'kiểm tra', 'rà soát', 'đối chiếu' hoặc 'so sánh'."
_HINT_WORK_VERB = (
    "Mở rộng động từ rút gọn thành cụm đầy đủ như 'báo cáo', 'xem xét', 'thẩm định' hoặc 'phê duyệt'. "
    "Có thể viết 'thống nhất', 'gặp vướng mắc' hoặc 'cung cấp số liệu'."
)
_HINT_COLLOQUIAL = (
    "Đổi động từ khẩu ngữ sang diễn đạt trang trọng như 'biên tập', 'phát hiện lỗi' hoặc 'tính lại số liệu'. "
    "Có thể viết 'trích xuất', 'tổng hợp', 'khắc phục thiếu sót' hoặc 'bổ sung điều khoản'."
)
_HINT_VERB_GON = (
    "Tránh ghép đuôi 'gọn' sau động từ, hãy đổi sang 'rút gọn', 'thu gọn', 'ngắn gọn' hoặc nêu thao tác cụ thể."
)
SHORTHAND_HINTS: tuple[str, ...] = (
    _HINT_SOAT,
    _HINT_RA,
    _HINT_CHINH,
    _HINT_CHECK,
    _HINT_WORK_VERB,
    _HINT_COLLOQUIAL,
    _HINT_VERB_GON,
)


def _is_word_boundary(text: str, start: int, end: int) -> bool:
    left_ok = start == 0 or not (text[start - 1].isalnum() or text[start - 1] == "_")
    right_ok = end >= len(text) or not (text[end].isalnum() or text[end] == "_")
    return left_ok and right_ok


def _prev_word(text: str, start: int) -> tuple[str, int]:
    i = start
    while i > 0 and text[i - 1] in " \t":
        i -= 1
    if i in (0, start):
        return ("", start)
    end = i
    while i > 0 and (text[i - 1].isalnum() or text[i - 1] == "_"):
        i -= 1
    return (text[i:end].casefold(), i) if i < end else ("", start)


def _next_word(text: str, end: int) -> tuple[str, int]:
    i, n = end, len(text)
    while i < n and text[i] in " \t":
        i += 1
    if i in (end, n):
        return ("", end)
    start = i
    while i < n and (text[i].isalnum() or text[i] == "_"):
        i += 1
    return (text[start:i].casefold(), i) if i > start else ("", end)


def _emit_tone_warning(
    rule: RuleDefinition,
    buf: _ScanBuffer,
    mk_fn: Callable[..., Finding],
    span: tuple[int, int],
    hint: str,
) -> Finding:
    pos, end = span
    finding = mk_fn(
        rule, buf, pos, buf.raw_text[pos:end], custom_suggestion=hint, override_profiles=_SHORTHAND_PROFILE_VALUES
    )
    finding.severity = Severity.WARNING.value
    return finding


def _collect_spans(
    rx: _CompiledRegex,
    buf: _ScanBuffer,
    resolve_span: Callable[[str, int, int], tuple[int, int] | None],
) -> list[tuple[int, int]]:
    text = buf.masked_full
    text_len, spans, cur_end, cur_hits = len(text), [], -1, 0
    for m in rx.finditer(text):
        s, e = m.start(), m.end()
        if not _is_word_boundary(text, s, e):
            continue
        adj = resolve_span(text, s, e)
        if adj is None:
            continue
        as_, ae = adj
        if as_ <= cur_end and cur_hits >= _MAX_HITS_PER_LINE:
            if cur_end >= text_len - 1:
                break
            continue
        if as_ > cur_end:
            cur_end, cur_hits = line_end_offset(text, as_, buf.nl_offsets), 1
        else:
            cur_hits += 1
        spans.append((as_, ae))
    return spans


def _resolve_soat(text: str, s: int, e: int) -> tuple[int, int] | None:
    pw, pw_start = _prev_word(text, s)
    nw, nw_end = _next_word(text, e)
    if nw == "xét":
        return (s, nw_end)
    if pw in _SOAT_BAD_PREV:
        return (pw_start, e)
    if pw in _SOAT_EX_PREV or nw in _SOAT_EX_NEXT:
        return None
    return (s, e)


def _resolve_ra(text: str, s: int, e: int) -> tuple[int, int] | None:
    nw, nw_end = _next_word(text, e)
    if nw == "kiểm":
        return (s, nw_end)
    if nw in _RA_EX_NEXT or _prev_word(text, s)[0] in _RA_EX_PREV:
        return None
    return (s, e)


def _resolve_chinh(text: str, s: int, e: int) -> tuple[int, int] | None:
    if _next_word(text, e)[0] in _CHINH_EX_NEXT or _prev_word(text, s)[0] in _CHINH_EX_PREV:
        return None
    return (s, e)


def _resolve_check_shorthand(text: str, s: int, e: int) -> tuple[int, int] | None:
    low = text[s:e].casefold()
    pw, _ = _prev_word(text, s)
    if low.startswith("đối ") and pw in _DOI_EX_PREV:
        return None
    if low.startswith("khớp ") and pw in _KHOP_EX_PREV:
        return None
    if low.startswith("kiểm ") and pw == "bảng":
        return None
    if low.startswith("soi ") and pw in _SOI_EX_PREV:
        return None
    return (s, e)


def _resolve_trinh_duyet(text: str, s: int, e: int) -> tuple[int, int] | None:
    nw, _ = _next_word(text, e)
    if nw in _BROWSER_NEXT:
        return None
    pw, _ = _prev_word(text, s)
    if pw in _BROWSER_PREV:
        return None
    if pw in _TRINH_DUYET_TRIG_PREV or nw in _TRINH_DUYET_TRIG_NEXT:
        return (s, e)
    return None


def _resolve_colloquial(text: str, s: int, e: int) -> tuple[int, int] | None:
    if text[s:e].casefold().startswith("vá ") and _next_word(text, e)[0] in _VA_EX_NEXT:
        return None
    return (s, e)


def _resolve_chot(text: str, s: int, e: int) -> tuple[int, int] | None:
    if _prev_word(text, s)[0] in _CHOT_EX_PREV:
        return None
    if " ".join(text[s:e].split()).casefold() == "chốt giá" and _CHOT_MARKET_CTX_RE.search(clause_around(text, s, e)):
        return None
    return (s, e)


def _make_prev_exempt_resolver(ex_prev: frozenset[str]) -> Callable[[str, int, int], tuple[int, int] | None]:
    def _resolve(text: str, s: int, e: int) -> tuple[int, int] | None:
        return None if ex_prev and _prev_word(text, s)[0] in ex_prev else (s, e)

    return _resolve


_SHORTHAND_SPECS: tuple[
    tuple[tuple[str, ...], _CompiledRegex, Callable[[str, int, int], tuple[int, int] | None], str], ...
] = (
    (("soát",), compile_rule_regex(r"(?i)soát"), _resolve_soat, _HINT_SOAT),
    (("rà",), compile_rule_regex(r"(?i)rà"), _resolve_ra, _HINT_RA),
    (("chỉnh",), compile_rule_regex(r"(?i)chỉnh"), _resolve_chinh, _HINT_CHINH),
    (
        ("kiểm", "khớp", "dò", "soi", "so ", "so\t"),
        compile_rule_regex(_CHECK_SHORTHAND_PATTERN),
        _resolve_check_shorthand,
        _HINT_CHECK,
    ),
    (("báo",), compile_rule_regex(_BAO_PATTERN), _make_prev_exempt_resolver(_BAO_EX_PREV), _HINT_WORK_VERB),
    (("xét",), compile_rule_regex(_XET_PATTERN), _make_prev_exempt_resolver(_XET_EX_PREV), _HINT_WORK_VERB),
    (("thẩm",), compile_rule_regex(_THAM_PATTERN), _make_prev_exempt_resolver(_THAM_EX_PREV), _HINT_WORK_VERB),
    (("duyệt",), compile_rule_regex(_DUYET_PATTERN), _make_prev_exempt_resolver(_DUYET_EX_PREV), _HINT_WORK_VERB),
    (("duyệt",), compile_rule_regex(_TRINH_DUYET_PATTERN), _resolve_trinh_duyet, _HINT_WORK_VERB),
    (("chốt",), compile_rule_regex(_CHOT_PATTERN), _resolve_chot, _HINT_WORK_VERB),
    (("vướng",), compile_rule_regex(_VUONG_PATTERN), _make_prev_exempt_resolver(frozenset()), _HINT_WORK_VERB),
    (("cấp",), compile_rule_regex(_CAP_SO_PATTERN), _make_prev_exempt_resolver(_CAP_SO_EX_PREV), _HINT_WORK_VERB),
    (("sếp",), compile_rule_regex(_SEP_PATTERN), _make_prev_exempt_resolver(frozenset()), _HINT_WORK_VERB),
    (
        ("gọt", "nhặt", "bắt", "chạy", "kéo", "đổ ", "đổ\t", "gom", "đẩy", "ép ", "ép\t", "hổng", "gài"),
        compile_rule_regex(_COLLOQUIAL_VERB_PATTERN),
        _resolve_colloquial,
        _HINT_COLLOQUIAL,
    ),
)


def run_shorthand_checks(
    rules: dict[str, RuleDefinition],
    buf: _ScanBuffer,
    prof: Profile | None,
    active_rule_ids: set[str] | None,
    mk_fn: Callable[..., Finding],
) -> list[Finding]:
    """Chạy kiểm tra động từ rút gọn, ghép tắt kiểu sổ tay và khẩu ngữ công sở (`VIS-TONE-001`)."""
    t1 = rules.get("VIS-TONE-001")
    if (
        t1 is None
        or (active_rule_ids is not None and "VIS-TONE-001" not in active_rule_ids)
        or (prof is not None and prof not in _SHORTHAND_PROFILES)
    ):
        return []
    lower = buf.masked_prose_lower
    findings: list[Finding] = []
    for gates, rx, resolver, hint in _SHORTHAND_SPECS:
        if gates and not any(g in lower for g in gates):
            continue
        findings.extend(_emit_tone_warning(t1, buf, mk_fn, sp, hint) for sp in _collect_spans(rx, buf, resolver))
    return findings


def _resolve_verb_gon(text: str, s: int, e: int) -> tuple[int, int] | None:
    if _next_word(text, e)[0] in _GON_NEXT_ADJS:
        return None
    matched = " ".join(text[s:e].split()).casefold()
    base = matched[:-4].strip() if matched.endswith(" gọn") else matched
    if (base in _GON_NOUN_VERBS and _prev_word(text, s)[0] in _GON_NOUN_DETS) or (
        matched == "cấu trúc gọn" and s == 0 and _next_word(text, e)[0] in {"giúp", "làm", "sẽ", "thường", "hơn"}
    ):
        return None
    clause = clause_around(text, s, e).casefold()
    if matched in {"tóm gọn", "hốt gọn"} and _GON_ARREST_CTX_RE.search(clause) and not _GON_ABS_VETO_RE.search(clause):
        return None
    is_phys_verb = any(matched.startswith(v) for v in _GON_PHYS_VERB_PREFIXES)
    tail18 = text[e : e + 18].casefold()
    tail_phys = is_phys_verb and bool(_GON_PHYS_OBJ_RE.search(tail18)) and not _GON_ABS_VETO_RE.search(tail18)
    verb_ok = is_phys_verb or (matched.startswith("cho ") and bool(_GON_PHYS_VERB_RE.search(clause)))
    clause_phys = verb_ok and bool(_GON_PHYS_OBJ_RE.search(clause)) and not _GON_ABS_VETO_RE.search(clause)
    return None if (tail_phys or clause_phys) else (s, e)


def _verb_gon_window_start(text: str, idx: int) -> int:
    win_start = idx
    i = idx
    for _ in range(7):
        ws_end = i
        while i > 0 and text[i - 1] in " \t":
            i -= 1
        if i in (0, ws_end) or not (text[i - 1].isalnum() or text[i - 1] == "_"):
            break
        while i > 0 and (text[i - 1].isalnum() or text[i - 1] == "_"):
            i -= 1
        win_start = i
    return win_start


def _match_verb_gon_at(text: str, idx: int, end: int) -> tuple[int, int] | None:
    if not _is_word_boundary(text, idx, end) or _prev_word(text, idx)[0] not in _GON_VALID_PREV_WORDS:
        return None
    win_start = _verb_gon_window_start(text, idx)
    m = next(_VERB_GON_END_RE.finditer(text[win_start:end]), None)
    if m is None:
        return None
    s = win_start + m.start()
    return _resolve_verb_gon(text, s, end) if _is_word_boundary(text, s, end) else None


def _collect_verb_gon_spans(buf: _ScanBuffer) -> list[tuple[int, int]]:
    text, lower = buf.masked_full, buf.masked_prose_lower
    text_len, spans, cur_end, cur_hits, pos = len(text), [], -1, 0, 0
    while (idx := lower.find("gọn", pos)) != -1:
        end = idx + 3
        pos = end
        adj = _match_verb_gon_at(text, idx, end)
        if adj is None:
            continue
        as_, ae = adj
        if as_ <= cur_end and cur_hits >= _MAX_HITS_PER_LINE:
            if cur_end >= text_len - 1:
                break
            continue
        if as_ > cur_end:
            cur_end, cur_hits = line_end_offset(text, as_, buf.nl_offsets), 1
        else:
            cur_hits += 1
        spans.append((as_, ae))
    return spans


def scan_verb_gon(rule: RuleDefinition, buf: _ScanBuffer, mk_fn: Callable[..., Finding]) -> list[Finding]:
    """Bắt cấu trúc `động từ + gọn` ngoài từ ghép chuẩn (`rút gọn`, `thu gọn`) và thao tác vật lý."""
    if "gọn" not in buf.masked_prose_lower:
        return []
    return [
        mk_fn(rule, buf, pos, buf.raw_text[pos:end], custom_suggestion=_HINT_VERB_GON)
        for pos, end in _collect_verb_gon_spans(buf)
        if "`" not in buf.raw_text[pos:end]
    ]
