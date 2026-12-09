"""Chuẩn hóa ký tự từ Word/PDF, kiểm tra mã nội bộ mặc định chặn, vết gạch bỏ nháp và tách ô bảng."""

from __future__ import annotations

import bisect
import re as stdlib_re
import unicodedata
from typing import TYPE_CHECKING

from _vi_types import OPAQUE_PUBLIC_PREFIXES, CodeAllowlist, compile_rule_regex

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from _vi_types import Finding, RuleDefinition, _ScanBuffer

_FRONTMATTER_RE = stdlib_re.compile(r"\A---\s*\n[\s\S]*?\n---\s*(?:\n|$)")
_FENCE_LINE_RE = stdlib_re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_INLINE_ANY_RE = stdlib_re.compile(r"(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)")
_PRESERVE_INLINE_RE = stdlib_re.compile(
    r"(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)|(?i:<(?:code|kbd)\b[^>]*>[^<\n]*</(?:code|kbd)>)"
    r"|\]\([^)\n]+\)|(?i:https?|file)://[^\s)\">]+"
)
_PRESENTATION_TRIGGERS: tuple[str, ...] = ("\xa0", "\u2010", "\u2011", "\u202f", "\u2018", "\u2019")
_PRESENTATION_TABLE: dict[int, str] = str.maketrans(
    {"\xa0": " ", "\u2010": "-", "\u2011": "-", "\u202f": " ", "\u2018": "'", "\u2019": "'"}
)
_VI_TONE_OLD_TO_NEW: dict[str, str] = {
    "oá": "óa",
    "oà": "òa",
    "oả": "ỏa",
    "oã": "õa",
    "oạ": "ọa",
    "oé": "óe",
    "oè": "òe",
    "oẻ": "ỏe",
    "oẽ": "õe",
    "oẹ": "ọe",
    "uý": "úy",
    "uỳ": "ùy",
    "uỷ": "ủy",
    "uỹ": "ũy",
    "uỵ": "ụy",
    "kỉ": "kỷ",
    "kĩ": "kỹ",
    "lí": "lý",
    "mĩ": "mỹ",
    "quì": "quỳ",
    "quí": "quý",
    "quỉ": "quỷ",
    "quĩ": "quỹ",
    "quị": "quỵ",
    "tỉ": "tỷ",
}
_VI_TONE_NORM_RE = stdlib_re.compile(
    r"(?i)(?:(?<![a-zà-ỹđ])(?:k[ỉĩ]|lí|mĩ|qu[íìỉĩị]|tỉ)(?![a-zà-ỹđ])|(?:o[áàảãạéèẻẽẹ]|(?<![qQ])u[ýỳỷỹỵ])(?![a-zà-ỹđ]))"
)
_SENT_ABBR_TAIL_RE = stdlib_re.compile(r"(?:^|[^A-Za-zÀ-ỹĐđ])(?:TP|BS|TS|PGS|ThS|GS|KS|DS|CN)$", stdlib_re.IGNORECASE)
_CLAUSE_PREP_HEAD_RE = stdlib_re.compile(
    r"^\s*(?:tại|trong|ở|trên|dưới|về|theo|từ|sau|trước|giữa|nhờ|khi)\b", stdlib_re.IGNORECASE
)
_MAX_HITS_PER_LINE = 12
_LINK_URL_STRIKE_RE = stdlib_re.compile(r"\]\([^)\n]+\)|(?<!~~)(?:https?|file)://[^\s)\">]*~~[^\s)\">~][^\s)\">]*")
_STRIKETHROUGH_RE = stdlib_re.compile(r"(?<!~)~~(?![~\s])(?:[^\n~]|(?<!~)~(?!~))+?(?<![~\s])~~(?!~)")
_VI_UPPER = "A-ZĐĂÂÊÔƠƯÀÁÃẠẢẤẦẨẪẬẮẰẲẴẶÈÉẸẺẼẾỀỂỄỆÌÍĨỈỊÒÓÕỌỎỐỒỔỖỘỚỜỞỠỢÙÚŨỤỦỨỪỬỮỰỲÝỴỶỸ"
_OPAQUE_TOKEN_RE = compile_rule_regex(
    f"[{_VI_UPPER}]{{2,8}}(?:[-_][{_VI_UPPER}]{{1,6}}){{0,2}}[-_]\\d{{1,6}}(?:[-_][{_VI_UPPER}0-9]{{1,6}}){{0,2}}[A-Za-zĐ]?"
    f"|[{_VI_UPPER}]{{2,5}}0\\d{{1,4}}"
)
_ALPHA_PREFIX_RE = stdlib_re.compile(f"^[{_VI_UPPER}]+")
_STRUCT004_CODE_RE = stdlib_re.compile(r"^(?:EV|WP|CL|GAP)-\d{1,4}$")
_PERIOD_CODE_RE = stdlib_re.compile(
    r"^(?:(?:FY|CY)[-_](?:19|20)\d{2}(?:[-_](?:(?:19|20)\d{2}|Q[1-4]|H[12]))?|"
    r"(?:YTD|MTD|QTD|Q[1-4]|H[12]|T(?:0?[1-9]|1[0-2])|W\d{1,2}|M(?:0?[1-9]|1[0-2]))[-_](?:19|20)\d{2})$"
)
_STATUTORY_TAIL_RE = stdlib_re.compile(
    r"^/(?:(?:19|20)\d{2}/(?:[A-ZĐ]{2,8}(?:-[A-ZĐ]{2,8})?|QH\d+)|"
    r"(?:NĐ-CP|TT-[A-ZĐ]+|QĐ-[A-ZĐ]+|NQ-[A-ZĐ]+|QH\d+))\b",
    stdlib_re.IGNORECASE,
)
_YEAR_TAIL_RE = stdlib_re.compile(r"^/(?:19|20)\d{2}(?![A-Za-z0-9_/-]|\.[a-z0-9])", stdlib_re.IGNORECASE)
_LOWER_PATH_TAIL_RE = stdlib_re.compile(r"^/[a-z_][a-z0-9_.-]*")
_STATUTORY_FORM_BEFORE_RE = stdlib_re.compile(r"(?i)\bmẫu\s+(?:số\s+(?:\d{1,3}[-/])?|\d{1,3}[-/])$")
_FILE_EXT_RE = stdlib_re.compile(
    r"^\.(?:md|txt|pdf|docx?|xlsx?|pptx?|csv|json|ya?ml|xml|html?|py|js|tsx?|jsx|css|svg|"
    r"png|jpe?g|webp|zip|tar|gz|log|sql|sh|ps1|ini|cfg|toml|lock|rst|tex)(?![a-z0-9])",
    stdlib_re.IGNORECASE,
)
_TAG_PAIR_SPECS: tuple[tuple[stdlib_re.Pattern[str], stdlib_re.Pattern[str], bool, bool], ...] = (
    (stdlib_re.compile(r"<!--"), stdlib_re.compile(r"-->"), False, True),
    (stdlib_re.compile(r"(?i)<pre(?:\s[^>\n]*)?>"), stdlib_re.compile(r"(?i)</pre>"), False, False),
    (stdlib_re.compile(r"(?i)<code(?:\s[^>\n]*)?>"), stdlib_re.compile(r"(?i)</code>"), True, True),
    (stdlib_re.compile(r"(?i)<kbd(?:\s[^>\n]*)?>"), stdlib_re.compile(r"(?i)</kbd>"), True, True),
)


def _normalize_inline_line(line: str) -> str:
    if not any(tok in line for tok in ("`", "://", "](", "<")):
        return line.translate(_PRESENTATION_TABLE)
    out: list[str] = []
    pos = 0
    for m in _PRESERVE_INLINE_RE.finditer(line):
        out.extend((line[pos : m.start()].translate(_PRESENTATION_TABLE), m.group(0)))
        pos = m.end()
    out.append(line[pos:].translate(_PRESENTATION_TABLE))
    return "".join(out)


def normalize_presentation_chars(text: str) -> str:
    r"""Chuẩn hóa NFC và đổi `\xa0`, `\u202f`, `\u2010`, `\u2011`, nháy đơn cong ngoài frontmatter, URL và mã."""
    nfc = unicodedata.normalize("NFC", text)
    if not any(ch in nfc for ch in _PRESENTATION_TRIGGERS):
        return nfc
    m_fm = _FRONTMATTER_RE.match(nfc) if nfc.startswith("---") else None
    fm, body = (m_fm.group(0), nfc[m_fm.end() :]) if m_fm is not None else ("", nfc)
    out: list[str] = []
    fc, fl = "", 0
    for ln in body.splitlines(keepends=True):
        m_f = _FENCE_LINE_RE.match(ln.rstrip("\r\n"))
        if not fc and m_f and not (m_f.group(1).startswith("`") and "`" in m_f.group(2)):
            fc, fl = m_f.group(1)[0], len(m_f.group(1))
            out.append(ln)
        elif fc and m_f and m_f.group(1)[0] == fc and len(m_f.group(1)) >= fl and not m_f.group(2).strip():
            fc, fl = "", 0
            out.append(ln)
        else:
            out.append(ln if fc else _normalize_inline_line(ln))
    return fm + "".join(out)


def _replace_vi_tone_match(m: stdlib_re.Match[str]) -> str:
    raw = m.group(0)
    mapped = _VI_TONE_OLD_TO_NEW.get(raw.lower())
    if mapped is None:
        return raw
    if raw.isupper():
        return mapped.upper()
    if raw[0].isupper():
        return mapped[0].upper() + mapped[1:]
    return mapped


def normalize_vi_tone_placement(text: str) -> str:
    """Chuẩn hóa dấu thanh tiếng Việt âm tiết mở kiểu cũ sang mới và cặp i/y, bảo toàn 100% độ dài."""
    low = text if text.islower() else text.lower()
    if not any(k in low for k in _VI_TONE_OLD_TO_NEW):
        return text
    return _VI_TONE_NORM_RE.sub(_replace_vi_tone_match, text)


def _is_sentence_dot(text: str, pos: int) -> bool:
    if pos > 0 and pos + 1 < len(text) and text[pos - 1].isdigit() and text[pos + 1].isdigit():
        return False
    if pos + 1 < len(text) and not (text[pos + 1].isspace() or text[pos + 1] in "\"”'’)]"):
        return False
    return not _SENT_ABBR_TAIL_RE.search(text[max(0, pos - 6) : pos])


def sentence_around(text: str, start: int, end: int) -> str:
    """Trích câu bao quanh `[start, end]`, bảo toàn số thập phân/nghìn, viết tắt và cắt cứng tại `|`, `?`, `!`, `…`."""
    n = len(text)
    left = max(0, start)
    while left > 0:
        ch = text[left - 1]
        if ch in "\n|?!…" or (ch == "." and _is_sentence_dot(text, left - 1)):
            break
        left -= 1
    right = min(n, end)
    while right < n:
        ch = text[right]
        if ch in "\n|?!…" or (ch == "." and _is_sentence_dot(text, right)):
            break
        right += 1
    return text[left:right]


def _is_clause_comma(text: str, pos: int, paren_depth: int) -> bool:
    if paren_depth != 0:
        return False
    return not (pos > 0 and pos + 1 < len(text) and text[pos - 1].isdigit() and text[pos + 1].isdigit())


def _scan_clause_left(text: str, start: int, *, allow_prep_head: bool) -> int:
    left = max(0, start)
    depth = 0
    while left > 0:
        ch = text[left - 1]
        if ch in "\n|?!…;" or (ch == "." and _is_sentence_dot(text, left - 1)):
            break
        if ch == ")":
            depth += 1
        elif ch == "(" and depth > 0:
            depth -= 1
        elif ch == "," and _is_clause_comma(text, left - 1, depth):
            if allow_prep_head:
                prev_head = clause_around(text, left - 1, left - 1)
                if _CLAUSE_PREP_HEAD_RE.match(prev_head) and len(prev_head) <= 45:
                    left -= 1
                    continue
            break
        left -= 1
    return left


def _scan_clause_right(text: str, end: int) -> int:
    n = len(text)
    right = min(n, end)
    depth = 0
    while right < n:
        ch = text[right]
        if ch in "\n|?!…;" or (ch == "." and _is_sentence_dot(text, right)):
            break
        if ch == "(":
            depth += 1
        elif ch == ")" and depth > 0:
            depth -= 1
        elif ch == "," and _is_clause_comma(text, right, depth):
            break
        right += 1
    return right


def clause_around(text: str, start: int, end: int, *, allow_prep_head: bool = False) -> str:
    """Trích mệnh đề cục bộ chứa `[start, end]`, cắt thêm tại `;` và `,` ngoài ngoặc đơn/số thập phân."""
    return text[_scan_clause_left(text, start, allow_prep_head=allow_prep_head) : _scan_clause_right(text, end)]


def offset_to_line_col(text: str, offset: int, nl_offsets: Sequence[int] | None = None) -> tuple[int, int]:
    if nl_offsets is not None:
        idx = bisect.bisect_left(nl_offsets, offset)
        return idx + 1, (offset + 1) if idx == 0 else (offset - nl_offsets[idx - 1])
    last_nl = text.rfind("\n", 0, offset)
    return text.count("\n", 0, offset) + 1, (offset + 1) if last_nl == -1 else (offset - last_nl)


def blank_span(raw: str) -> str:
    return "".join("\n" if ch == "\n" else " " for ch in raw)


def row_cell_spans(raw: str) -> list[tuple[int, int]]:
    """Tách vị trí từng ô bảng Markdown trong O(N), bỏ qua `|` trong backtick và `\\|` thoát."""
    inlines = [(m.start(), m.end()) for m in _INLINE_ANY_RE.finditer(raw)] if "`" in raw else []
    pipes: list[int] = []
    bs, inl_idx, n_inl = 0, 0, len(inlines)
    for i, ch in enumerate(raw):
        while inl_idx < n_inl and inlines[inl_idx][1] <= i:
            inl_idx += 1
        in_code = inl_idx < n_inl and inlines[inl_idx][0] <= i < inlines[inl_idx][1]
        if ch == "|" and bs % 2 == 0 and not in_code:
            pipes.append(i)
        bs = bs + 1 if ch == "\\" and not in_code else 0
    if not pipes:
        return []
    lead = pipes[0] == len(raw) - len(raw.lstrip())
    ends = list(pipes) if lead else [-1, *pipes]
    if pipes[-1] != len(raw.rstrip()) - 1 or not raw.strip().endswith("|"):
        ends.append(len(raw))
    return [(ends[k] + 1, ends[k + 1]) for k in range(len(ends) - 1)]


def _mask_tag_pairs(
    surface: str, open_rx: stdlib_re.Pattern[str], close_rx: stdlib_re.Pattern[str], *, tilda_sub: bool
) -> str:
    out: list[str] = []
    cur = 0
    while (m_o := open_rx.search(surface, cur)) is not None and (
        m_c := close_rx.search(surface, m_o.end())
    ) is not None:
        out.append(surface[cur : m_o.start()])
        seg = surface[m_o.start() : m_c.end()]
        out.append(seg.replace("~", "x") if tilda_sub else blank_span(seg))
        cur = m_c.end()
    out.append(surface[cur:])
    return "".join(out)


def mask_html_spans(text: str, *, tilda_sub: bool = False, include_pre: bool = False) -> str:
    """Che vùng comment và thẻ mã HTML theo thời gian tuyến tính O(N)."""
    if "<" not in text:
        return text
    for open_rx, close_rx, is_inline, in_masker in _TAG_PAIR_SPECS:
        if not include_pre and not in_masker:
            continue
        text = _mask_tag_pairs(text, open_rx, close_rx, tilda_sub=(tilda_sub and is_inline))
    return text


def _overlaps_inline_endpoint(s: int, e: int, inlines: Sequence[tuple[int, int]], inl_starts: Sequence[int]) -> bool:
    if not inlines:
        return False
    i = bisect.bisect_right(inl_starts, s) - 1
    if i >= 0 and s < inlines[i][1]:
        return True
    j = bisect.bisect_left(inl_starts, e) - 1
    return j >= 0 and e <= inlines[j][1]


def check_strikethrough_drafts(
    rule: RuleDefinition, buf: _ScanBuffer, mk_fn: Callable[..., Finding], *, mask_fences_fn: Callable[[str], str]
) -> list[Finding]:
    """Gắn cờ vết chữ gạch bỏ `~~...~~` còn sót ngoài vùng mã nguồn dưới mã `VIS-STRUCT-004`."""
    if "~~" not in buf.raw_text:
        return []
    surface = mask_html_spans(mask_fences_fn(buf.raw_text), tilda_sub=True, include_pre=True)
    if "](" in surface or "://" in surface:
        surface = _LINK_URL_STRIKE_RE.sub(lambda m: m.group(0).replace("~", "x"), surface)
    inlines = [(m.start(), m.end()) for m in _INLINE_ANY_RE.finditer(surface)] if "`" in surface else []
    inl_starts = [cs for cs, _ in inlines]
    findings: list[Finding] = []
    line_hits: dict[int, int] = {}
    hint = "Xóa đoạn chữ gạch bỏ `~~...~~` còn sót từ bản nháp trước khi phát hành."
    for m in _STRIKETHROUGH_RE.finditer(surface):
        s, e = m.start(), m.end()
        ln_no, _ = offset_to_line_col(buf.raw_text, s, buf.nl_offsets)
        if line_hits.get(ln_no, 0) >= _MAX_HITS_PER_LINE or _overlaps_inline_endpoint(s, e, inlines, inl_starts):
            continue
        line_hits[ln_no] = line_hits.get(ln_no, 0) + 1
        findings.append(mk_fn(rule, buf, s, buf.raw_text[s:e], custom_suggestion=hint))
    return findings


def _is_path_or_bad_boundary(text: str, s: int, e: int, pref: str) -> bool:
    if s > 0 and (text[s - 1].isalnum() or text[s - 1] in "_-/\\"):
        return True
    if (e < len(text) and (text[e].isalnum() or text[e] in "_-")) or _FILE_EXT_RE.match(text[e : e + 10]):
        return True
    if e >= len(text) or text[e] != "/":
        return False
    tail = text[e : e + 28]
    return bool(_STATUTORY_TAIL_RE.match(tail) or _LOWER_PATH_TAIL_RE.match(tail)) or (
        pref in {"NĐ", "ND", "TT", "QĐ", "QD", "NQ"} and bool(_YEAR_TAIL_RE.match(tail))
    )


def is_user_allowed_code(tok: str, allowlist: CodeAllowlist | None) -> bool:
    """Kiểm tra mã hoặc tiền tố đã được người dùng cho phép tường minh."""
    if allowlist is None:
        return False
    tok_u = tok.upper()
    if tok_u in allowlist.codes:
        return True
    return any(
        tok_u.startswith((f"{p}-", f"{p}_"))
        or (tok_u.startswith(p) and len(tok_u) > len(p) and tok_u[len(p)].isdigit())
        for p in allowlist.prefixes
    )


def _is_exempt_opaque(text: str, span: tuple[int, int], tok: str, allowlist: CodeAllowlist | None) -> bool:
    s, e = span
    m_pref = _ALPHA_PREFIX_RE.match(tok)
    pref = m_pref.group(0) if m_pref else ""
    if _is_path_or_bad_boundary(text, s, e, pref) or _STRUCT004_CODE_RE.match(tok) or _PERIOD_CODE_RE.match(tok):
        return True
    if pref in OPAQUE_PUBLIC_PREFIXES or _STATUTORY_FORM_BEFORE_RE.search(text[max(0, s - 24) : s]):
        return True
    return is_user_allowed_code(tok, allowlist)


def check_opaque_internal_codes(
    rule: RuleDefinition,
    buf: _ScanBuffer,
    mk_fn: Callable[..., Finding],
    *,
    mode: str,
    allowlist: CodeAllowlist | None = None,
) -> list[Finding]:
    """Chặn mặc định mã theo dõi nội bộ (trừ quy chuẩn công khai hoặc mã được người dùng cho phép)."""
    text = buf.masked_full
    if "-" not in text and "_" not in text and "0" not in text:
        return []
    inlines = [(m.start(), m.end()) for m in _INLINE_ANY_RE.finditer(text)] if "`" in text else []
    hint = (
        "Phát hiện mã nội bộ chưa được chấp thuận. Hãy gỡ mã và nêu tên hồ sơ bằng tiếng Việt (bỏ hẳn nếu gửi ngoài), "
        "hoặc hỏi người dùng trước khi cho phép qua --allow-codes/--allow-code-prefixes hoặc --ignore-table-cols."
        if mode == "public"
        else "Phát hiện mã nội bộ chưa được chấp thuận. Hãy thay bằng tên hồ sơ tiếng Việt (gỡ bỏ nếu gửi ngoài), "
        "hoặc hỏi người dùng trước khi cho phép qua --allow-codes/--allow-code-prefixes hay --ignore-table-cols."
    )
    findings: list[Finding] = []
    seen: set[tuple[int, str]] = set()
    line_hits: dict[int, int] = {}
    inl_idx, n_inl = 0, len(inlines)
    for m in _OPAQUE_TOKEN_RE.finditer(text):
        s, e = m.start(), m.end()
        while inl_idx < n_inl and inlines[inl_idx][1] <= s:
            inl_idx += 1
        tok = text[s:e]
        ln_no, _ = offset_to_line_col(buf.raw_text, s, buf.nl_offsets)
        in_code = inl_idx < n_inl and inlines[inl_idx][0] <= s and e <= inlines[inl_idx][1]
        if (
            in_code
            or (ln_no, tok) in seen
            or line_hits.get(ln_no, 0) >= _MAX_HITS_PER_LINE
            or _is_exempt_opaque(text, (s, e), tok, allowlist)
        ):
            continue
        seen.add((ln_no, tok))
        line_hits[ln_no] = line_hits.get(ln_no, 0) + 1
        ov = ("general",) if mode == "public" else ("audit_report",)
        findings.append(mk_fn(rule, buf, s, buf.raw_text[s:e], custom_suggestion=hint, override_profiles=ov))
    return findings
