"""Hàm kiểm tra ngoại lệ ngữ cảnh hẹp cho `VIS-TRANS-007`, `VIS-CLICHE-003` và bảng veto `VIS-RHET-003`."""

from __future__ import annotations

import re as stdlib_re
import unicodedata

from _vi_text_norm import normalize_vi_tone_placement

_TRANS007_TUY_NHIEN_RE = stdlib_re.compile(r"^tuy nhiên\b")
_TRANS007_INNER_TUY_RE = stdlib_re.compile(r"\b(?:mặc dù|tuy)\b")
_TRANS007_VI_VAY_RE = stdlib_re.compile(r"^vì (?:vậy|thế|lẽ đó)\b")
_TRANS007_INNER_VI_RE = stdlib_re.compile(r"\b(?:bởi )?vì\b")
_TRANS007_NON_CONJ_NEN_PREV_RE = stdlib_re.compile(r"\b(?:không|chẳng|chả|tạo|làm|gây|hình thành|nảy sinh)$")
_TRANS007_STANDALONE_NEN_RE = stdlib_re.compile(r"\bnên\b")
_TRANS007_OUTER_CONSEQ_RE = stdlib_re.compile(r"(?i)\b(?:nên|do\s+đó)\b")
_TRANS007_SENT_END_RE = stdlib_re.compile(r"[.!?\n]")

_CHO_BEFORE_RE = stdlib_re.compile(r"(?i)(?:^|[^\w])cho(?:[ \t]|\r?\n(?!\r?\n))+$")
_TU_TIME_AFTER_RE = stdlib_re.compile(
    r"(?i)^(?:[ \t]|\r?\n(?!\r?\n))+từ(?:[ \t]|\r?\n(?!\r?\n))+"
    r"(?:(?:tháng|ngày|quý|đợt|mùa|khi|lúc)\b|"
    r"năm(?:\s+(?:\d{4}|nay|ngoái|trước|sau|đầu|tài\s+chính)\b|\s*[.,;]|$)|"
    r"\d{1,2}[/-]\d{1,2}|\d{4}\b)"
)


def _has_outer_consequence_after(target_text: str, start: int, end: int) -> bool:
    tail = _TRANS007_SENT_END_RE.split(target_text[end : min(len(target_text), start + 115)], maxsplit=1)[0]
    for m in _TRANS007_OUTER_CONSEQ_RE.finditer(tail):
        if m.group(0).casefold() != "nên":
            return True
        prev = " ".join(tail[: m.start()].split()).casefold()
        if not _TRANS007_NON_CONJ_NEN_PREV_RE.search(prev):
            return True
    return False


def is_trans007_context_exempt(target_text: str, start: int, end: int) -> bool:
    """Miễn trừ `tuy nhiên`, `vì vậy/vì thế/vì lẽ đó` đơn và động từ/phủ định + `nên` trong `VIS-TRANS-007`."""
    low = unicodedata.normalize("NFC", " ".join(target_text[start:end].split())).casefold()
    if (m_tuy := _TRANS007_TUY_NHIEN_RE.match(low)) is not None:
        return not bool(_TRANS007_INNER_TUY_RE.search(low[m_tuy.end() :]))
    if (m_vi := _TRANS007_VI_VAY_RE.match(low)) is not None:
        return not low.endswith(" do đó") and not bool(_TRANS007_INNER_VI_RE.search(low[m_vi.end() :]))
    if low.endswith(" nên"):
        prefix = low[:-4]
        return (
            bool(_TRANS007_NON_CONJ_NEN_PREV_RE.search(prefix))
            and not bool(_TRANS007_STANDALONE_NEN_RE.search(prefix))
            and not _has_outer_consequence_after(target_text, start, end)
        )
    return False


def is_cho_biet_ngay_tu_exempt(text: str, start: int, end: int, matched_low: str) -> bool:
    """Miễn trừ riêng `cho biết ngay từ <mốc thời gian>` cho `VIS-CLICHE-003`."""
    if matched_low != "biết ngay":
        return False
    if not _CHO_BEFORE_RE.search(text[max(0, start - 24) : start]):
        return False
    tail = normalize_vi_tone_placement(text[end : end + 36])
    return bool(_TU_TIME_AFTER_RE.match(tail))


_OPT_V = r"quy\s+trình|chi\s+phí|vận\s+hành|trải\s+nghiệm|hiệu\s+suất|doanh\s+thu|lợi\s+nhuận|nguồn\s+lực|năng\s+suất"
_HEALTH_V = r"hệ\s+thống|tài\s+chính|doanh\s+nghiệp|ngân\s+hàng|quy\s+trình|máy\s+chủ|dự\s+án|thương\s+hiệu"
METAPHOR_VETO_SPECS: tuple[tuple[str, str], ...] = (
    ("tối ưu hóa", _OPT_V),
    (
        "tinh vi",
        r"tiếp\s+thị|bán\s+hàng|quảng\s+cáo|tối\s+ưu|sản\s+phẩm|thương\s+hiệu|"
        r"thuật\s+toán|hệ\s+thống|phần\s+mềm|công\s+cụ|nền\s+tảng|giải\s+pháp|mô\s+hình",
    ),
    ("bản đồ", r"quyền\s+lực|lộ\s+trình|thị\s+trường|rủi\s+ro\s+chiến\s+lược"),
    ("dòng chảy", r"dòng\s+tiền|tiền\s+tệ|vốn|giao\s+dịch|aml|xu\s+hướng|thông\s+tin|dữ\s+liệu"),
    ("vùng trắng", r"tín\s+dụng|bảo\s+hiểm|thị\s+trường|pháp\s+lý|dữ\s+liệu|kiểm\s+soát"),
    ("hiệu ứng domino", r"tài\s+chính|ngân\s+hàng|thị\s+trường|kinh\s+tế|lây\s+lan|vỡ\s+nợ|thanh\s+khoản"),
    ("bước ngoặt", r"doanh\s+nghiệp|thương\s+hiệu|sản\s+phẩm|kinh\s+doanh"),
    ("báo cáo sức khỏe", _HEALTH_V),
    ("kiểm tra sức khỏe", _HEALTH_V),
)
