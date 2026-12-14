"""Bộ kiểm tra đuôi động từ tăng cường rỗng nghĩa (`ngay`, `gắt`, `chặt`, `triệt để`, `quyết liệt`) v3.2.0."""

from __future__ import annotations

import re as stdlib_re
from typing import TYPE_CHECKING

from _vi_fp_exemptions import is_cho_biet_ngay_tu_exempt
from _vi_masker import line_end_offset
from _vi_shorthand_checks import scan_verb_gon
from _vi_types import Profile, Severity, compile_rule_regex

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from _vi_types import Finding, RuleDefinition, _CompiledRegex, _ScanBuffer

_MAX_HITS_PER_LINE = 12

_VERB_TAIL_PATTERN = (
    r"(?i)(?:xử[ \t]+l[ýí]|khắc[ \t]+phục|chấn[ \t]+chỉnh|rà[ \t]+soát|bổ[ \t]+sung|cập[ \t]+nhật|"
    r"triển[ \t]+khai|hoàn[ \t]+thiện|buộc[ \t]+tắt|khôi[ \t]+phục|thu[ \t]+hồi|báo[ \t]+cáo|"
    r"sửa|xóa|xoá|dừng|chặn|khóa|khoá|tắt|đóng|gỡ|cắt)[ \t]+"
    r"(?:ngay[ \t]+lập[ \t]+tức|ngay|lập[ \t]+tức|tức[ \t]+thì|triệt[ \t]+để|dứt[ \t]+điểm|"
    r"tận[ \t]+gốc|quyết[ \t]+liệt|mạnh[ \t]+tay)"
)
_HYPE_NGAY_PATTERN = (
    r"(?i)(?:kiểm[ \t]+chứng[ \t]+được|kiểm[ \t]+chứng|nhận[ \t]+ra|"
    r"phát[ \t]+hiện|đạt[ \t]+được|thấy[ \t]+rõ|thấy|rõ|biết)[ \t]+ngay(?:[ \t]+lập[ \t]+tức)?"
)
_LOC_NGAY_PATTERN = (
    r"(?i)ngay[ \t]+(?:tại[ \t]+tiêu[ \t]+đề|ở[ \t]+tiêu[ \t]+đề|từ[ \t]+đầu[ \t]+câu|"
    r"lần[ \t]+đầu[ \t]+tiên|lần[ \t]+đầu[ \t]+xuất[ \t]+hiện|trong[ \t]+báo[ \t]+cáo[ \t]+này)"
)
BOOSTER_PATTERNS = (_VERB_TAIL_PATTERN, _HYPE_NGAY_PATTERN, _LOC_NGAY_PATTERN, r"(?i)gắt", r"(?i)chặt")

_VERB_TAIL_RE = compile_rule_regex(_VERB_TAIL_PATTERN)
_HYPE_NGAY_RE = compile_rule_regex(_HYPE_NGAY_PATTERN)
_LOC_NGAY_RE = compile_rule_regex(_LOC_NGAY_PATTERN)
_GAT_RE = compile_rule_regex(r"(?i)gắt")
_CHAT_RE = compile_rule_regex(r"(?i)chặt")

_WORD_LEFT_RE = stdlib_re.compile(r"([0-9A-Za-zÀ-ỹĐđ_]+)[ \t]+$")
_WORD_RIGHT_RE = stdlib_re.compile(r"^[ \t]+([0-9A-Za-zÀ-ỹĐđ_]+)")
_URGENCY_TAILS: tuple[str, ...] = (" ngay", " ngay lập tức", " lập tức", " tức thì")
_TAT_NOUN_PREVS: frozenset[str] = frozenset({"viết", "phím", "đường", "lối"})
_NEG_BEFORE_RE = stdlib_re.compile(r"(?i)(?:không|chưa)[ \t]+(?:thể|được|dám|kịp)[ \t]*$")
_SAFETY_RE = stdlib_re.compile(
    r"(?i)(?:cấp[ \t]+cứu|cháy[ \t]+nổ|rò[ \t]+rỉ[ \t]+điện|ngắt[ \t]+điện|"
    r"chập[ \t]+điện|cầu[ \t]+dao|nguồn[ \t]+điện|sơ[ \t]+tán)"
)
_LEGAL_STATUTORY_RE = stdlib_re.compile(
    r"(?i)(?:có[ \t]+hiệu[ \t]+lực|thi[ \t]+hành|đình[ \t]+chỉ|phong[ \t]+t[ỏo][ảa]|"
    r"biện[ \t]+pháp[ \t]+khẩn[ \t]+cấp[ \t]+tạm[ \t]+thời)"
)
_NGAY_EXEMPT_AFTER_RE = stdlib_re.compile(
    r"(?i)^[ \t]+(?:sau[ \t]+khi|từ[ \t]+khi|từ[ \t]+đầu|cả|khi|lúc|dưới|trên|cạnh|bên|sau|thẳng|ngắn|tình|"
    r"tại[ \t]+(?:quầy|hiện[ \t]+trường|chi[ \t]+nhánh|cửa[ \t]+khẩu|điểm[ \t]+giao[ \t]+dịch))"
)


def _wset(raw: str) -> frozenset[str]:
    return frozenset(raw.split())


_GAT_PREV_COMPOUNDS = _wset("gay chói nồng hắc đắng chát khô nóng rát buốt cay chua mặn rét hanh cua dốc phanh")
_GAT_NEXT_COMPOUNDS = _wset("gao gỏng ngủ")
_GAT_SENSORY_SUBJ_RE = stdlib_re.compile(
    r"(?i)(?:ánh[ \t]+nắng|ánh[ \t]+sáng|nhiệt[ \t]+độ|thời[ \t]+tiết|cà[ \t]+phê|"
    r"có[ \t]+vị|hậu[ \t]+vị|vị[ \t]+(?:chát|đắng|cay|nồng)|nắng|mùi|giọng|rượu|trà|chè|khói|gió|đèn)"
)
_GAT_FAKE_COMPOUND_RE = stdlib_re.compile(r"(?i)(?:trà[ \t]+sữa|điện[ \t]+gió|đèn[ \t]+đường|quán[ \t]+cà[ \t]+phê)")

_CHAT_CHOP_NEXT = _wset("cây hạ phá chém thịt gỗ cành tre củi đứt đôi xương gà")
_CHAT_UNCOND_PREV = _wset("buộc trói vặn ôm khép bám")
_CHAT_PAIRED_PREV = _wset("đóng nắm kẹp siết khóa khoá đậy cài bịt xiết")
_CHAT_PHYS_OBJ_RE = stdlib_re.compile(
    r"(?i)(?:ốc|bu[- ]?lông|cửa|cổng|nắp|van|dây|tay|vết[ \t]+thương|tủ|két|bản[ \t]+lề|vít|"
    r"xe|phòng|ổ[ \t]+khóa|ổ[ \t]+khoá|chốt|khe[ \t]+hở)"
)
_CHAT_ABSTRACT_AFTER_RE = stdlib_re.compile(
    r"(?i)^[ \t]+(?:trách[ \t]+nhiệm|ngân[ \t]+sách|quy[ \t]+trình|điều[ \t]+kiện|hạn[ \t]+mức|kỷ[ \t]+luật|"
    r"tiêu[ \t]+chí|chính[ \t]+sách|mục[ \t]+tiêu|kế[ \t]+hoạch|tiến[ \t]+độ|lộ[ \t]+trình|chỉ[ \t]+tiêu)"
)
_CHAT_MACRO_AFTER_RE = stdlib_re.compile(
    r"(?i)^[ \t]+(?:chính[ \t]+sách[ \t]+(?:tiền[ \t]+tệ|tài[ \t]+khóa|tài[ \t]+khoá)|"
    r"tiền[ \t]+tệ|tín[ \t]+dụng|tài[ \t]+khóa|tài[ \t]+khoá|thanh[ \t]+khoản|"
    r"định[ \t]+lượng|room[ \t]+tín[ \t]+dụng|chi[ \t]+tiêu[ \t]+công)"
)
_CHAT_MACRO_BEFORE_RE = stdlib_re.compile(
    r"(?i)(?:chính[ \t]+sách[ \t]+)?(?:tiền[ \t]+tệ|tài[ \t]+khóa|tài[ \t]+khoá|tín[ \t]+dụng|thanh[ \t]+khoản)[ \t]*$"
)

_URGENCY_TAIL_KEYS = ("ngay", "lập tức", "tức thì", "triệt để", "dứt điểm", "tận gốc", "quyết liệt", "mạnh tay")
_GAT_PROFILE_VALUES = ("general", "audit_report", "academic", "legal", "translation")
_GAT_PROFILES = frozenset(Profile(p) for p in _GAT_PROFILE_VALUES)
_NON_LEGAL_PROFILES = ("general", "audit_report", "academic", "marketing", "social_media", "translation")

_HINT_URGENCY = "Xóa phó từ tăng cường rỗng hoặc nêu rõ điều kiện kích hoạt, mốc thời hạn cụ thể."
_HINT_LOC = "Xóa chữ thừa rồi nêu trực tiếp vị trí mục hoặc bỏ phần tự dẫn."
_HINT_GAT = "Đổi sang diễn đạt phù hợp như 'nghiêm ngặt', 'nghiêm khắc' hoặc nêu rõ ngưỡng xử lý."
_HINT_CHAT = "Đổi sang 'chặt chẽ', 'nghiêm ngặt' hoặc bỏ chữ thừa khi không chỉ thao tác vật lý."
BOOSTER_HINTS: tuple[str, ...] = (_HINT_URGENCY, _HINT_LOC, _HINT_GAT, _HINT_CHAT)


def _is_vi_word_boundary(text: str, start: int, end: int) -> bool:
    left_ok = start == 0 or not (text[start - 1].isalnum() or text[start - 1] == "_")
    right_ok = end >= len(text) or not (text[end].isalnum() or text[end] == "_")
    return left_ok and right_ok


def _search_boundary(rx: stdlib_re.Pattern[str], window: str) -> bool:
    return any(_is_vi_word_boundary(window, m.start(), m.end()) for m in rx.finditer(window))


def _match_boundary_at_start(rx: stdlib_re.Pattern[str], window: str) -> bool:
    m = rx.match(window)
    return m is not None and _is_vi_word_boundary(window, m.start(), m.end())


def _prev_word(text: str, start: int) -> tuple[str, int]:
    m = _WORD_LEFT_RE.search(text[max(0, start - 32) : start])
    return (m.group(1).casefold(), max(0, start - 32) + m.start(1)) if m is not None else ("", start)


def _next_word(text: str, end: int) -> str:
    m = _WORD_RIGHT_RE.match(text[end : end + 32])
    return m.group(1).casefold() if m is not None else ""


def _clause_slice(text: str, pos: int, span: int, *, backward: bool) -> str:
    win = text[max(0, pos - span) : pos] if backward else text[pos : pos + span]
    for sep in (".", "!", "?", "\n", ";", "|", ",", ":"):
        idx = win.rfind(sep) if backward else win.find(sep)
        if idx != -1:
            win = win[idx + 1 :] if backward else win[:idx]
    return win


def _bounded_sent(text: str, s: int, e: int) -> str:
    lo = max(0, s - 140)
    win = text[lo : min(len(text), e + 140)]
    rs, re_off = s - lo, e - lo
    st = max((win.rfind(ch, 0, rs) for ch in ".!?\n|"), default=-1) + 1
    ends = [p for ch in ".!?\n|" if (p := win.find(ch, re_off)) != -1]
    return win[st : (min(ends) if ends else len(win))]


def _emit_warning(
    rule: RuleDefinition,
    buf: _ScanBuffer,
    mk_fn: Callable[..., Finding],
    span: tuple[int, int],
    hint: str,
    *,
    override_profiles: Sequence[str] | None = None,
) -> Finding:
    pos, end = span
    finding = mk_fn(rule, buf, pos, buf.raw_text[pos:end], custom_suggestion=hint, override_profiles=override_profiles)
    finding.severity = Severity.WARNING.value
    return finding


def _collect_line_capped(
    rx: _CompiledRegex, buf: _ScanBuffer, is_exempt: Callable[[str, int, int], bool]
) -> list[tuple[int, int]]:
    text = buf.masked_full
    text_len, spans, cur_end, cur_hits = len(text), [], -1, 0
    for m in rx.finditer(text):
        s, e = m.start(), m.end()
        if s <= cur_end and cur_hits >= _MAX_HITS_PER_LINE:
            if cur_end >= text_len - 1:
                break
            continue
        if not _is_vi_word_boundary(text, s, e) or is_exempt(text, s, e):
            continue
        if s > cur_end:
            cur_end, cur_hits = line_end_offset(text, s, buf.nl_offsets), 1
        else:
            cur_hits += 1
        spans.append((s, e))
    return spans


def _is_urgency_exempt(text: str, s: int, e: int, prof: Profile | None) -> bool:
    matched_low = " ".join(text[s:e].split()).casefold()
    if (matched_low.startswith("tắt ") and _prev_word(text, s)[0] in _TAT_NOUN_PREVS) or is_cho_biet_ngay_tu_exempt(
        text, s, e, matched_low
    ):
        return True
    if not any(matched_low.endswith(t) for t in _URGENCY_TAILS):
        return False
    after = text[e : e + 42] if matched_low.endswith(" ngay") else ""
    if (
        after
        and _match_boundary_at_start(_NGAY_EXEMPT_AFTER_RE, after)
        and not after.lstrip().casefold().startswith("trên giấy")
    ) or _search_boundary(_NEG_BEFORE_RE, _clause_slice(text, s, 22, backward=True)):
        return True
    sent_low = _bounded_sent(text, s, e).casefold()
    return _search_boundary(_SAFETY_RE, sent_low) or (
        prof == Profile.LEGAL and _search_boundary(_LEGAL_STATUTORY_RE, sent_low)
    )


def _is_gat_exempt(text: str, s: int, e: int) -> bool:
    prev_w, _ = _prev_word(text, s)
    if prev_w in _GAT_PREV_COMPOUNDS or _next_word(text, e) in _GAT_NEXT_COMPOUNDS:
        return True
    return _search_boundary(
        _GAT_SENSORY_SUBJ_RE, _GAT_FAKE_COMPOUND_RE.sub(" ", _clause_slice(text, s, 48, backward=True))
    )


def _has_valid_phys_obj(win: str) -> bool:
    for m in _CHAT_PHYS_OBJ_RE.finditer(win):
        if not _is_vi_word_boundary(win, m.start(), m.end()):
            continue
        tok = m.group(0).casefold()
        tail = win[m.end() :].lstrip().casefold()
        if (tok == "dây" and tail.startswith("chuyền")) or (tok == "cửa" and tail.startswith("ngõ")):
            continue
        return True
    return False


def _is_chat_exempt(text: str, s: int, e: int) -> bool:
    next_w = _next_word(text, e)
    if next_w == "chẽ" or next_w in _CHAT_CHOP_NEXT:
        return True
    prev_w, prev_start = _prev_word(text, s)
    if prev_w in _CHAT_UNCOND_PREV:
        return not (
            prev_w in {"buộc", "trói", "khép", "bám"}
            and _match_boundary_at_start(_CHAT_ABSTRACT_AFTER_RE, _clause_slice(text, e, 28, backward=False))
        )
    if prev_w in _CHAT_PAIRED_PREV and (
        _has_valid_phys_obj(_clause_slice(text, e, 28, backward=False))
        or _has_valid_phys_obj(_clause_slice(text, prev_start, 24, backward=True))
    ):
        return True
    return prev_w == "thắt" and (
        _match_boundary_at_start(_CHAT_MACRO_AFTER_RE, text[e : e + 42])
        or _search_boundary(_CHAT_MACRO_BEFORE_RE, _clause_slice(text, prev_start, 36, backward=True))
    )


def _scan_urgency_boosters(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    lower = buf.masked_prose_lower
    if not any(kw in lower for kw in _URGENCY_TAIL_KEYS):
        return []
    exempt_cb = lambda txt, s, e: _is_urgency_exempt(txt, s, e, prof)  # noqa: E731
    never_exempt = lambda _txt, _s, _e: False  # noqa: E731
    checks = (
        (
            (_VERB_TAIL_RE, exempt_cb, _HINT_URGENCY),
            (_HYPE_NGAY_RE, exempt_cb, _HINT_URGENCY),
            (_LOC_NGAY_RE, never_exempt, _HINT_LOC),
        )
        if "ngay" in lower
        else ((_VERB_TAIL_RE, exempt_cb, _HINT_URGENCY),)
    )
    out: list[Finding] = []
    for rx, cb, hint in checks:
        for sp in _collect_line_capped(rx, buf, cb):
            ov = (
                _NON_LEGAL_PROFILES
                if prof is None
                and _search_boundary(_LEGAL_STATUTORY_RE, _bounded_sent(buf.masked_full, sp[0], sp[1]).casefold())
                else None
            )
            out.append(_emit_warning(rule, buf, mk_fn, sp, hint, override_profiles=ov))
    return out


def _scan_gat_standalone(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    if (prof is not None and prof not in _GAT_PROFILES) or "gắt" not in buf.masked_prose_lower:
        return []
    return [
        _emit_warning(rule, buf, mk_fn, sp, _HINT_GAT, override_profiles=_GAT_PROFILE_VALUES)
        for sp in _collect_line_capped(_GAT_RE, buf, _is_gat_exempt)
    ]


def _scan_chat_standalone(rule: RuleDefinition, buf: _ScanBuffer, mk_fn: Callable[..., Finding]) -> list[Finding]:
    if "chặt" not in buf.masked_prose_lower:
        return []
    return [
        _emit_warning(rule, buf, mk_fn, sp, _HINT_CHAT) for sp in _collect_line_capped(_CHAT_RE, buf, _is_chat_exempt)
    ]


def _active_rule(
    rules: dict[str, RuleDefinition], rid: str, ids: set[str] | None, prof: Profile | None = None
) -> RuleDefinition | None:
    r = rules.get(rid)
    return r if r is not None and (ids is None or rid in ids) and (prof is None or prof in r.profiles) else None


def run_booster_checks(
    rules: dict[str, RuleDefinition],
    buf: _ScanBuffer,
    prof: Profile | None,
    active_rule_ids: set[str] | None,
    mk_fn: Callable[..., Finding],
) -> list[Finding]:
    """Chạy đuôi tăng cường rỗng (`ngay`, `gắt`, `chặt`) và bộ kiểm tra ghép `động từ + gọn`."""
    findings: list[Finding] = []
    if (c3 := _active_rule(rules, "VIS-CLICHE-003", active_rule_ids, prof)) is not None:
        findings.extend(_scan_urgency_boosters(c3, buf, prof, mk_fn))
        findings.extend(_scan_chat_standalone(c3, buf, mk_fn))
    if (r3 := _active_rule(rules, "VIS-RHET-003", active_rule_ids, prof)) is not None:
        findings.extend(scan_verb_gon(r3, buf, mk_fn))
    if (t1 := _active_rule(rules, "VIS-TONE-001", active_rule_ids)) is not None:
        findings.extend(_scan_gat_standalone(t1, buf, prof, mk_fn))
    return findings
