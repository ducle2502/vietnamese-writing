"""Bộ kiểm tra động từ rút gọn, ghép tắt kiểu sổ tay và khẩu ngữ công sở (`VIS-TONE-001`)."""

from __future__ import annotations

import re as stdlib_re
from typing import TYPE_CHECKING

from _vi_masker import line_end_offset
from _vi_types import Profile, Severity, compile_rule_regex

if TYPE_CHECKING:
    from collections.abc import Callable

    from _vi_types import Finding, RuleDefinition, _CompiledRegex, _ScanBuffer

_MAX_HITS_PER_LINE = 12
_SHORTHAND_PROFILE_VALUES = ("general", "audit_report", "academic", "legal", "translation")
_SHORTHAND_PROFILES = frozenset(Profile(p) for p in _SHORTHAND_PROFILE_VALUES)

_WORD_LEFT_RE = stdlib_re.compile(r"([0-9A-Za-zÀ-ỹĐđ_]+)[ \t]+$")
_WORD_RIGHT_RE = stdlib_re.compile(r"^[ \t]+([0-9A-Za-zÀ-ỹĐđ_]+)")


def _wset(raw: str) -> frozenset[str]:
    return frozenset(raw.split())


_CHECK_SHORTHAND_PATTERN = (
    r"(?i)(?:kiểm[ \t]+(?:xét|chéo|lại|số[ \t]+liệu|hồ[ \t]+sơ|chứng[ \t]+từ|bản[ \t]+ghép|lỗi)|"
    r"đối[ \t]+khớp|"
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
    r"(?i)thẩm[ \t]+(?:hồ[ \t]+sơ|phương[ \t]+án|dự[ \t]+án|báo[ \t]+cáo|"
    r"tài[ \t]+sản|giá|lại|kỹ|hạn[ \t]+mức|tín[ \t]+dụng|khoản[ \t]+vay)"
)
_DUYET_PATTERN = (
    r"(?i)duyệt[ \t]+(?:lại|hồ[ \t]+sơ|chi|ngân[ \t]+sách|hạn[ \t]+mức|báo[ \t]+cáo|"
    r"tờ[ \t]+trình|phương[ \t]+án|kế[ \t]+hoạch|đề[ \t]+xuất|dự[ \t]+toán|chuyển|dừng|"
    r"cấp|tăng|giảm|bổ[ \t]+sung|gia[ \t]+hạn|miễn|khoản[ \t]+vay|giao[ \t]+dịch|đơn|hợp[ \t]+đồng|chứng[ \t]+từ)"
)
_TRINH_DUYET_PATTERN = r"(?i)trình[ \t]+duyệt"
_CHOT_PATTERN = (
    r"(?i)chốt[ \t]+(?:lại|hạ|số[ \t]+liệu|số|báo[ \t]+cáo|hồ[ \t]+sơ|nội[ \t]+dung|"
    r"kết[ \t]+luận|tỷ[ \t]+lệ|lịch[ \t]+trình|lịch|thời[ \t]+hạn|mốc|tiến[ \t]+độ|"
    r"ngân[ \t]+sách|đánh[ \t]+giá|một[ \t]+đầu[ \t]+mối|đầu[ \t]+mối|phạm[ \t]+vi|"
    r"phương[ \t]+án|kế[ \t]+hoạch|danh[ \t]+sách|hạn[ \t]+mức|đơn[ \t]+giá|giá|"
    r"hợp[ \t]+đồng|phương[ \t]+hướng|hạng[ \t]+mục|nhân[ \t]+sự|ngày|giờ|doanh[ \t]+thu)"
)
_VUONG_PATTERN = (
    r"(?i)vướng[ \t]+(?:tiến[ \t]+độ|hồ[ \t]+sơ|khâu|chỗ|khoản|điều|luật|"
    r"nghị[ \t]+định|thông[ \t]+tư|quy[ \t]+định|thẩm[ \t]+quyền|thu[ \t]+nợ|"
    r"pháp[ \t]+lý|thủ[ \t]+tục|ngân[ \t]+sách|kỹ[ \t]+thuật|nhân[ \t]+sự|"
    r"cơ[ \t]+chế|chính[ \t]+sách|quy[ \t]+trình|giấy[ \t]+tờ|ở)"
)
_CAP_SO_PATTERN = (
    r"(?i)cấp[ \t]+số[ \t]+(?:cho|tài[ \t]+chính|báo[ \t]+cáo|ngân[ \t]+sách|"
    r"doanh[ \t]+thu|chi[ \t]+phí|dư[ \t]+nợ|liệu|sang|lên|về|kế[ \t]+toán)"
)
_SEP_PATTERN = r"(?i)(?:trình|xin|báo|gửi|hỏi)[ \t]+sếp"
_COLLOQUIAL_VERB_PATTERN = (
    r"(?i)(?:gọt[ \t]+(?:câu|chữ|văn|lại|bài|đoạn|ngắn)|"
    r"nhặt[ \t]+(?:lỗi|sạn)|bắt[ \t]+(?:lỗi|sạn)|"
    r"chạy[ \t]+lại[ \t]+(?:số[ \t]+liệu|báo[ \t]+cáo|bảng)|"
    r"kéo[ \t]+(?:số[ \t]+liệu|dữ[ \t]+liệu|báo[ \t]+cáo)|"
    r"đổ[ \t]+(?:dữ[ \t]+liệu|số[ \t]+liệu)|"
    r"gom[ \t]+(?:số[ \t]+liệu|dữ[ \t]+liệu|hồ[ \t]+sơ|báo[ \t]+cáo)|"
    r"đẩy[ \t]+(?:tiến[ \t]+độ|hồ[ \t]+sơ|việc|công[ \t]+việc)|"
    r"ép[ \t]+(?:tiến[ \t]+độ|thời[ \t]+hạn|hạn|chỉ[ \t]+tiêu|doanh[ \t]+số)|"
    r"(?:vá|bịt)[ \t]+lỗ[ \t]+hổng|"
    r"gài[ \t]+(?:điều[ \t]+khoản|ràng[ \t]+buộc|bẫy|câu[ \t]+chữ))"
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
)

_SOAT_RE = compile_rule_regex(r"(?i)soát")
_RA_RE = compile_rule_regex(r"(?i)rà")
_CHINH_RE = compile_rule_regex(r"(?i)chỉnh")
_CHECK_SHORTHAND_RE = compile_rule_regex(_CHECK_SHORTHAND_PATTERN)
_BAO_RE = compile_rule_regex(_BAO_PATTERN)
_XET_RE = compile_rule_regex(_XET_PATTERN)
_THAM_RE = compile_rule_regex(_THAM_PATTERN)
_DUYET_RE = compile_rule_regex(_DUYET_PATTERN)
_TRINH_DUYET_RE = compile_rule_regex(_TRINH_DUYET_PATTERN)
_CHOT_RE = compile_rule_regex(_CHOT_PATTERN)
_VUONG_RE = compile_rule_regex(_VUONG_PATTERN)
_CAP_SO_RE = compile_rule_regex(_CAP_SO_PATTERN)
_SEP_RE = compile_rule_regex(_SEP_PATTERN)
_COLLOQUIAL_VERB_RE = compile_rule_regex(_COLLOQUIAL_VERB_PATTERN)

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
SHORTHAND_HINTS: tuple[str, ...] = (
    _HINT_SOAT,
    _HINT_RA,
    _HINT_CHINH,
    _HINT_CHECK,
    _HINT_WORK_VERB,
    _HINT_COLLOQUIAL,
)


def _is_word_boundary(text: str, start: int, end: int) -> bool:
    left_ok = start == 0 or not (text[start - 1].isalnum() or text[start - 1] == "_")
    right_ok = end >= len(text) or not (text[end].isalnum() or text[end] == "_")
    return left_ok and right_ok


def _prev_word(text: str, start: int) -> tuple[str, int]:
    lo = max(0, start - 32)
    m = _WORD_LEFT_RE.search(text[lo:start])
    return (m.group(1).casefold(), lo + m.start(1)) if m is not None else ("", start)


def _next_word(text: str, end: int) -> tuple[str, int]:
    m = _WORD_RIGHT_RE.match(text[end : end + 32])
    return (m.group(1).casefold(), end + m.end(1)) if m is not None else ("", end)


def _emit_tone_warning(
    rule: RuleDefinition,
    buf: _ScanBuffer,
    mk_fn: Callable[..., Finding],
    span: tuple[int, int],
    hint: str,
) -> Finding:
    pos, end = span
    finding = mk_fn(
        rule,
        buf,
        pos,
        buf.raw_text[pos:end],
        custom_suggestion=hint,
        override_profiles=_SHORTHAND_PROFILE_VALUES,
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
    pw, _ = _prev_word(text, s)
    nw, nw_end = _next_word(text, e)
    if nw == "kiểm":
        return (s, nw_end)
    if nw in _RA_EX_NEXT or pw in _RA_EX_PREV:
        return None
    return (s, e)


def _resolve_chinh(text: str, s: int, e: int) -> tuple[int, int] | None:
    pw, _ = _prev_word(text, s)
    nw, _ = _next_word(text, e)
    if pw in _CHINH_EX_PREV or nw in _CHINH_EX_NEXT:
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
    pw, _ = _prev_word(text, s)
    nw, _ = _next_word(text, e)
    if nw in _BROWSER_NEXT or pw in _BROWSER_PREV:
        return None
    if pw in _TRINH_DUYET_TRIG_PREV or nw in _TRINH_DUYET_TRIG_NEXT:
        return (s, e)
    return None


def _resolve_colloquial(text: str, s: int, e: int) -> tuple[int, int] | None:
    if text[s:e].casefold().startswith("vá ") and _next_word(text, e)[0] in _VA_EX_NEXT:
        return None
    return (s, e)


def _make_prev_exempt_resolver(ex_prev: frozenset[str]) -> Callable[[str, int, int], tuple[int, int] | None]:
    def _resolve(text: str, s: int, e: int) -> tuple[int, int] | None:
        return None if ex_prev and _prev_word(text, s)[0] in ex_prev else (s, e)

    return _resolve


_SHORTHAND_SPECS: tuple[tuple[str, _CompiledRegex, Callable[[str, int, int], tuple[int, int] | None], str], ...] = (
    ("soát", _SOAT_RE, _resolve_soat, _HINT_SOAT),
    ("rà", _RA_RE, _resolve_ra, _HINT_RA),
    ("chỉnh", _CHINH_RE, _resolve_chinh, _HINT_CHINH),
    ("", _CHECK_SHORTHAND_RE, _resolve_check_shorthand, _HINT_CHECK),
    ("báo", _BAO_RE, _make_prev_exempt_resolver(_BAO_EX_PREV), _HINT_WORK_VERB),
    ("xét", _XET_RE, _make_prev_exempt_resolver(_XET_EX_PREV), _HINT_WORK_VERB),
    ("thẩm", _THAM_RE, _make_prev_exempt_resolver(_THAM_EX_PREV), _HINT_WORK_VERB),
    ("duyệt", _DUYET_RE, _make_prev_exempt_resolver(_DUYET_EX_PREV), _HINT_WORK_VERB),
    ("trình", _TRINH_DUYET_RE, _resolve_trinh_duyet, _HINT_WORK_VERB),
    ("chốt", _CHOT_RE, _make_prev_exempt_resolver(_CHOT_EX_PREV), _HINT_WORK_VERB),
    ("vướng", _VUONG_RE, _make_prev_exempt_resolver(frozenset()), _HINT_WORK_VERB),
    ("cấp", _CAP_SO_RE, _make_prev_exempt_resolver(_CAP_SO_EX_PREV), _HINT_WORK_VERB),
    ("sếp", _SEP_RE, _make_prev_exempt_resolver(frozenset()), _HINT_WORK_VERB),
    ("", _COLLOQUIAL_VERB_RE, _resolve_colloquial, _HINT_COLLOQUIAL),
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
    for gate, rx, resolver, hint in _SHORTHAND_SPECS:
        if gate and gate not in lower:
            continue
        findings.extend(_emit_tone_warning(t1, buf, mk_fn, sp, hint) for sp in _collect_spans(rx, buf, resolver))
    return findings
