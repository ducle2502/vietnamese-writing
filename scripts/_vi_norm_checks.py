"""Các kiểm tra chuẩn hóa văn bản, trích dẫn miễn trừ và lặp mở câu cho Wave 1."""

from __future__ import annotations

import re as stdlib_re
from typing import TYPE_CHECKING, Any

from _vi_types import Finding, Profile, RuleDefinition, _RegexMatch, _ScanBuffer

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

_ARRIVAL_CTX_RE = stdlib_re.compile(
    r"(?i)\b(?:tham\s+dự|có\s+mặt|tới\s+dự|đến\s+họp|cử|phát\s+biểu|trình\s+bày|"
    r"làm\s+việc|khảo\s+sát|giao\s+hàng|vận\s+chuyển|chuyển\s+phát|nhập\s+khẩu|xuất\s+phát)\b"
)
_NOI_NHAN_RE = stdlib_re.compile(r"(?i)nơi\s+nhận\s*:")
_ALPHA_WORD_RE = stdlib_re.compile(r"[A-Za-zÀ-ỹĐđ]{2,}")
_CLAUSE_END_RE = stdlib_re.compile(r"[.!?\n]")

_OLD_OPEN_TONE_RE = stdlib_re.compile(
    r"\b(?:[bcdfghklmnprstvwxzđ]|ch|gh|kh|ng|ngh|nh|ph|th|tr)?"
    r"(?:óa|òa|ỏa|õa|ọa|óe|òe|ỏe|õe|ọe|úy|ùy|ủy|ũy|ụy)\b",
    stdlib_re.IGNORECASE,
)
_NEW_OPEN_TONE_RE = stdlib_re.compile(
    r"\b(?:[bcdfghklmnprstvwxzđ]|ch|gh|kh|ng|ngh|nh|ph|th|tr)?"
    r"(?:oá|oà|oả|oã|oạ|oé|oè|oẻ|oẽ|oẹ|uý|uỳ|uỷ|uỹ|uỵ)\b",
    stdlib_re.IGNORECASE,
)
_OLD_TONE_SEQS = ("óa", "òa", "ỏa", "õa", "ọa", "óe", "òe", "ỏe", "õe", "ọe", "úy", "ùy", "ủy", "ũy", "ụy")
_NEW_TONE_SEQS = ("oá", "oà", "oả", "oã", "oạ", "oé", "oè", "oẻ", "oẽ", "oẹ", "uý", "uỳ", "uỷ", "uỹ", "uỵ")

_DECREE30_HEADER_DATE_RE = stdlib_re.compile(
    r"^[ \t*_]*([A-ZÀ-ỸĐ][A-Za-zÀ-ỹĐđ.-]*(?:[ \t]+[A-Za-zÀ-ỹĐđ.-]+){0,4}),[ \t]+"
    r"([Nn][Gg][Àà][Yy][ \t]+(?:[1-9][ \t]+[Tt][Hh][Áá][Nn][Gg][ \t]+(?:0?[1-9]|1[0-2])|"
    r"(?:0?[1-9]|[12]\d|3[01])[ \t]+[Tt][Hh][Áá][Nn][Gg][ \t]+[12])[ \t]+[Nn][Ăă][Mm][ \t]+\d{4})[ \t*_.]*$"
)
_DECREE30_PROSE_LEAD: frozenset[str] = frozenset(
    {"theo", "sau", "tính", "tại", "kể", "trong", "đến", "ngày", "từ", "qua", "khi", "nếu"}
)
_VI_DEC_RE = stdlib_re.compile(r"(?<![\d.])\d{1,3}(?:\.\d{3})+,\d+(?!\d)")
_EN_DEC_RE = stdlib_re.compile(r"(?<![\d,])\d{1,3}(?:,\d{3})+\.\d+(?!\d)")
_FX_SUFFIX_RE = stdlib_re.compile(r"^\s*(?:USD|EUR|GBP|JPY|SGD|AUD|CAD|CHF|CNY)\b")
_PCT_SPACE_RE = stdlib_re.compile(r"\b\d+[ \t]+[%‰]")
_SI_NO_SPACE_RE = stdlib_re.compile(r"(?:^|[ \t(])(\d+(?:[.,]\d+)?(?:kg|km|kWh|MWh|lít))(?:$|[ \t,.;:)])")

_DOTTED_ACR_RE = stdlib_re.compile(r"(?:^|[ \t(])((?:[A-ZĐ]\.){3,})")
_DOTTED_EXEMPT: frozenset[str] = frozenset({"T.N.H.H.", "H.Đ.Q.T.", "X.H.C.N.", "U.S.A.", "PH.D."})
_PLAIN_ACR_RE = stdlib_re.compile(r"(?<![A-ZÀ-ỸĐ./-])([A-ZĐ]{3,8})(?![A-ZÀ-ỸĐ./-])")
_ROMAN_NUM_RE = stdlib_re.compile(r"^[IVXLCDM]+$")
_NON_DECIMAL_COMMA_RE = stdlib_re.compile(r",(?!\d)")
_NUMBERED_ITEM_RE = stdlib_re.compile(r"^\s*\d+[.)]\s")
_VI_UPPER_WORDS: frozenset[str] = frozenset(
    {
        "BAN",
        "CAC",
        "CHO",
        "CHUNG",
        "CONG",
        "DAN",
        "DOANH",
        "HIEP",
        "HOI",
        "KHI",
        "NAM",
        "NAY",
        "NHAN",
        "PHONG",
        "QUA",
        "QUAN",
        "QUOC",
        "SAU",
        "TAM",
        "THANH",
        "THEO",
        "TRI",
        "TRONG",
        "TRUNG",
        "TUY",
        "VOI",
    }
)

_ACR_ALLOW_TECH: frozenset[str] = frozenset(
    {
        "API",
        "BOM",
        "CLI",
        "CNC",
        "CPU",
        "CRM",
        "CSV",
        "DOCX",
        "ERP",
        "GPU",
        "HTML",
        "HTTP",
        "HTTPS",
        "IDE",
        "ISO",
        "JSON",
        "KPI",
        "LLM",
        "NFC",
        "NLP",
        "OCR",
        "PDF",
        "PNG",
        "POS",
        "QPS",
        "RAM",
        "REST",
        "ROI",
        "SEO",
        "SLA",
        "SOV",
        "SQL",
        "SSD",
        "STT",
        "SVG",
        "URL",
        "UTF",
        "VND",
        "USD",
        "EUR",
        "XML",
        "YAML",
    }
)
_ACR_ALLOW_FIN_LEGAL: frozenset[str] = frozenset(
    {
        "BĐH",
        "BGĐ",
        "BHXH",
        "BHYT",
        "BKS",
        "BLUF",
        "BTC",
        "CNTT",
        "COSO",
        "CPI",
        "CSKH",
        "CTCP",
        "GDP",
        "GTGT",
        "HCM",
        "HĐQT",
        "IFRS",
        "IIA",
        "KTNB",
        "KTNN",
        "KTTT",
        "NHNN",
        "NPL",
        "ROA",
        "ROE",
        "TCVN",
        "TGĐ",
        "TNDN",
        "TNHH",
        "TSCĐ",
        "UBND",
        "VAS",
        "VCSH",
        "VAT",
        "VSA",
    }
)
_ACR_ALLOW_ALL: frozenset[str] = _ACR_ALLOW_TECH | _ACR_ALLOW_FIN_LEGAL | _VI_UPPER_WORDS

_SENT_BREAK_RE = stdlib_re.compile(r"[.!?…]+\s+")
_TWO_WORD_EXEMPT: frozenset[str] = frozenset(
    {
        "đơn vị",
        "hồ sơ",
        "bên a",
        "bên b",
        "báo cáo",
        "hệ thống",
        "công ty",
        "ban giám",
        "phòng kiểm",
        "kiểm toán",
        "ngân hàng",
        "đối với",
        "tài sản",
        "nhân sự",
        "khách hàng",
        "dự án",
        "kết quả",
        "số liệu",
        "chi nhánh",
        "giai đoạn",
        "quy định",
        "nghị định",
        "thông tư",
    }
)

_WAVE1_HINT_TABLE: tuple[tuple[str, tuple[str, ...], str], ...] = (
    (
        "VIS-CLICHE-003",
        ("rất", "quá", "hết sức", "cực kỳ", "vô cùng", "khá", "hơi"),
        "Bỏ phó từ chỉ mức độ đứng trước tính từ chỉ mức tuyệt đối (dùng trực tiếp 'tối ưu', 'tuyệt đối', 'duy nhất').",
    ),
    (
        "VIS-LEX-001",
        ("cứu cánh",),
        "Thay 'cứu cánh' bằng 'biện pháp tháo gỡ' hoặc 'lối thoát'. Từ 'cứu cánh' chỉ nghĩa mục đích cuối cùng.",
    ),
    (
        "VIS-TRANS-005",
        ("qua ", "với ", "bằng ", "từ "),
        "Bỏ giới từ đầu câu ('Qua', 'Với', 'Bằng', 'Từ') hoặc bổ sung chủ thể thực hiện cho vế chính.",
    ),
    (
        "VIS-TRANS-008",
        ("chuyên gia", "nhân sự", "cán bộ", "đại diện", "kiểm toán", "nhân viên", "trưởng phòng", "giám đốc"),
        "Thay 'đến từ + đơn vị' bằng 'thuộc' hoặc 'của' (ví dụ: 'chuyên gia thuộc Phòng Rủi ro').",
    ),
    (
        "VIS-STRUCT-001",
        ("trên", "dưới"),
        "Thay cụm chỉ vị trí mơ hồ ('ở trên', 'bên dưới') bằng số hiệu bảng, mục hoặc tên đối tượng cụ thể.",
    ),
)


def _local_sentence_around(text: str, start: int, end: int) -> str:
    left = max(
        text.rfind(".", 0, start), text.rfind("!", 0, start), text.rfind("?", 0, start), text.rfind("\n", 0, start)
    )
    right_cands = [
        i for i in (text.find(".", end), text.find("!", end), text.find("?", end), text.find("\n", end)) if i != -1
    ]
    right = min(right_cands) if right_cands else len(text)
    return text[left + 1 : right]


def is_r021_exempt(target_text: str, start: int, _end: int) -> bool:
    """Loại trừ phần 'Nơi nhận:' nối 'Như trên' theo Nghị định 30/2020."""
    return bool(_NOI_NHAN_RE.search(target_text[max(0, start - 90) : start]))


def is_r038_exempt(target_text: str, start: int, end: int) -> bool:
    """Loại trừ 'là/có một cách ...' đơn lẻ và cụm luật định 'trực tiếp hoặc gián tiếp'."""
    lead = target_text[max(0, start - 14) : start].rstrip().casefold()
    if stdlib_re.search(r"(?:^|\s)(?:là|có)$", lead):
        return True
    tail = target_text[end : end + 28].casefold()
    return "gián tiếp" in tail


def is_r040_exempt(target_text: str, start: int, end: int) -> bool:
    """Thực thi ngoại lệ 'literal_arrival_or_delivery' cho 'VIS-TRANS-008'."""
    if "đến từ" not in target_text[start:end].casefold():
        return False
    sent = _local_sentence_around(target_text, start, end)
    return bool(_ARRIVAL_CTX_RE.search(sent))


def is_r041_exempt(target_text: str, start: int, end: int) -> bool:
    """Miễn trừ câu 'qua/với/bằng/từ...' có mệnh đề chính đầy đủ sau dấu phẩy cùng câu."""
    chunk = target_text[start:end].casefold().lstrip(" \t\r\n.!?…")
    if not chunk.startswith(("qua ", "với ", "bằng ", "từ ")):
        return False
    scan_from = max(start, end - 1) if target_text[max(0, end - 1) : end] == "," else end
    tail = _CLAUSE_END_RE.split(target_text[scan_from : end + 180], maxsplit=1)[0]
    parts = _NON_DECIMAL_COMMA_RE.split(tail, maxsplit=1)
    return len(parts) == 2 and len(_ALPHA_WORD_RE.findall(parts[1])) >= 2


def resolve_wave1_regex_hint(rid: str, low: str) -> str | None:
    """Trả về gợi ý sửa chuẩn cho các nhánh regex Wave 1."""
    for rule_key, keys, msg in _WAVE1_HINT_TABLE:
        if rid != rule_key:
            continue
        matched = low.startswith(keys) if rule_key == "VIS-TRANS-005" else any(k in low for k in keys)
        if matched:
            return msg
    return None


def filter_rhet002_distinct_cluster(
    short_hits: Sequence[Any], raw_text: str, span_cls: type[Any], *, min_cluster: int = 3
) -> list[_RegexMatch]:
    """Cụm 'VIS-RHET-002' mật độ chỉ kích hoạt khi có >= 3 cụm khác nhau trong <= 500 âm tiết."""
    if len(short_hits) < min_cluster:
        return []
    n = len(short_hits)
    for i in range(n):
        seen: dict[str, Any] = {short_hits[i].entry.term_key: short_hits[i]}
        end_pos = short_hits[i].end_pos
        for j in range(i + 1, n):
            span_txt = raw_text[short_hits[i].pos : short_hits[j].end_pos] if raw_text else ""
            if raw_text and len(span_txt.split()) > 500:
                break
            seen.setdefault(short_hits[j].entry.term_key, short_hits[j])
            end_pos = short_hits[j].end_pos
            if len(seen) >= min_cluster:
                top = list(seen.values())[:min_cluster]
                disp = (
                    " ... ".join(" ".join(raw_text[h.pos : h.end_pos].split()) for h in top)
                    if raw_text
                    else short_hits[i].entry.term_key
                )
                hint = f"Tránh dồn nhiều sáo ngữ trong phạm vi ngắn ({disp}); hãy thay bằng số liệu cụ thể."
                return [span_cls(short_hits[i].pos, end_pos, disp, hint)]
    return []


def _first_open_tone(rx: stdlib_re.Pattern[str], text: str) -> stdlib_re.Match[str] | None:
    for m in rx.finditer(text):
        tok = m.group(0)
        if not tok[0].isupper() and not tok.casefold().startswith("qu"):
            return m
    return None


def _check_tone_mark_consistency(rule: RuleDefinition, buf: _ScanBuffer, mk_fn: Any) -> list[Finding]:
    low = buf.masked_prose_lower
    if not (any(s in low for s in _OLD_TONE_SEQS) and any(s in low for s in _NEW_TONE_SEQS)):
        return []
    old_hit = _first_open_tone(_OLD_OPEN_TONE_RE, buf.masked_prose)
    new_hit = _first_open_tone(_NEW_OPEN_TONE_RE, buf.masked_prose) if old_hit is not None else None
    if old_hit is None or new_hit is None:
        return []
    sample = f"{old_hit.group(0)} / {new_hit.group(0)}"
    msg = "Thống nhất một kiểu đặt dấu thanh trên toàn tài liệu (kiểu cũ 'hòa, thủy' hoặc kiểu mới 'hoà, thuỷ')."
    return [mk_fn(rule, buf, new_hit.start(), sample, custom_suggestion=msg)]


def _check_decree30_header_dateline(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    if prof not in (None, Profile.LEGAL, Profile.AUDIT_REPORT):
        return []
    offset = 0
    for ln in buf.masked_full.splitlines(keepends=True)[:15]:
        m = _DECREE30_HEADER_DATE_RE.match(ln.rstrip("\r\n"))
        if m and m.group(1).split()[0].casefold() not in _DECREE30_PROSE_LEAD:
            msg = "Theo Nghị định 30/2020, ngày nhỏ hơn 10 và tháng 1, 2 ở dòng ban hành phải có số 0 đứng trước."
            return [
                mk_fn(
                    rule,
                    buf,
                    offset + m.start(2),
                    m.group(2),
                    custom_suggestion=msg,
                    override_profiles=("legal", "audit_report"),
                )
            ]
        offset += len(ln)
    return []


def _check_number_separators_and_si(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    txt = buf.masked_prose
    if not any(d in txt for d in "0123456789"):
        return []
    findings: list[Finding] = []
    vi_m = _VI_DEC_RE.search(txt)
    en_hits = [m for m in _EN_DEC_RE.finditer(txt) if not _FX_SUFFIX_RE.match(txt[m.end() : m.end() + 12])]
    if vi_m and en_hits:
        msg = "Thống nhất một chuẩn dấu tách thập phân và hàng nghìn trong cùng báo cáo (Việt: 1.230,5)."
        findings.append(
            mk_fn(rule, buf, en_hits[0].start(), f"{vi_m.group(0)} / {en_hits[0].group(0)}", custom_suggestion=msg)
        )
    m_pct = _PCT_SPACE_RE.search(buf.masked_full) if "%" in txt or "‰" in txt else None
    if m_pct:
        msg_pct = "Viết liền ký hiệu '%' hoặc '‰' với chữ số đứng trước (52%)."
        findings.append(mk_fn(rule, buf, m_pct.start(), m_pct.group(0), custom_suggestion=msg_pct))
    m_si = _SI_NO_SPACE_RE.search(txt) if prof != Profile.SOCIAL_MEDIA else None
    if m_si:
        msg_si = "Chèn một khoảng trắng giữa chữ số và đơn vị đo (10 kg, 50 kWh)."
        non_social = ("general", "audit_report", "academic", "legal", "marketing", "translation")
        findings.append(
            mk_fn(rule, buf, m_si.start(1), m_si.group(1), custom_suggestion=msg_si, override_profiles=non_social)
        )
    return findings


def _check_acronyms(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    findings: list[Finding] = []
    for m_dot in _DOTTED_ACR_RE.finditer(buf.masked_prose) if "." in buf.masked_prose else ():
        tok = m_dot.group(1)
        if tok not in _DOTTED_EXEMPT:
            msg_dot = "Không chèn dấu chấm giữa các chữ viết tắt tiếng Anh (viết 'KPI' thay cho 'K.P.I.')."
            findings.append(mk_fn(rule, buf, m_dot.start(1), tok, custom_suggestion=msg_dot))
    if prof not in (None, Profile.AUDIT_REPORT):
        return findings
    txt = buf.masked_prose
    seen_plain: set[str] = set()
    for m_acr in _PLAIN_ACR_RE.finditer(txt):
        acr = m_acr.group(1)
        ln_start = txt.rfind("\n", 0, m_acr.start()) + 1
        if (
            acr in seen_plain
            or acr in _ACR_ALLOW_ALL
            or _ROMAN_NUM_RE.match(acr)
            or buf.masked_full[ln_start : ln_start + 12].lstrip().startswith("#")
        ):
            continue
        if txt[m_acr.start() - 1 : m_acr.start()] == "[" and txt[m_acr.end() : m_acr.end() + 1] == "]":
            continue
        if txt[max(0, m_acr.start() - 60) : m_acr.start()].rstrip().endswith("(") or txt[
            m_acr.end() : m_acr.end() + 20
        ].lstrip().startswith("("):
            continue
        if not stdlib_re.search(
            rf"(?:\([^()\n]{{0,45}}\b{acr}\b[^()\n]{{0,15}}\)|\b{acr}\s*\()", txt[: m_acr.start() + 30]
        ):
            seen_plain.add(acr)
            msg_acr = f"Giải nghĩa chữ viết tắt '{acr}' ở lần đầu xuất hiện trong báo cáo kiểm toán."
            findings.append(
                mk_fn(rule, buf, m_acr.start(), acr, custom_suggestion=msg_acr, override_profiles=("audit_report",))
            )
    return findings


def check_norm_hygiene(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    """Chạy các kiểm tra chuẩn hóa nhẹ (`R-026`, `R-027`, `R-029`, `R-030`) dưới `VIS-STRUCT-002`."""
    out: list[Finding] = []
    out.extend(_check_tone_mark_consistency(rule, buf, mk_fn))
    out.extend(_check_decree30_header_dateline(rule, buf, prof, mk_fn))
    out.extend(_check_number_separators_and_si(rule, buf, prof, mk_fn))
    out.extend(_check_acronyms(rule, buf, prof, mk_fn))
    return out


def select_fmt002_consecutive_hits(valid_matches: Sequence[_RegexMatch], raw_text: str) -> list[_RegexMatch]:
    """Phát hiện 2 câu liền kề lặp cùng một từ nối chuyển đoạn cho `VIS-FMT-002`."""
    if len(valid_matches) < 2 or not raw_text:
        return []
    hits: list[_RegexMatch] = []
    added: set[int] = set()
    for i in range(len(valid_matches) - 1):
        m1, m2 = valid_matches[i], valid_matches[i + 1]
        k1 = raw_text[m1.start() : m1.end()].strip(" .!?…,:;\r\t\n").casefold()
        raw_m2 = raw_text[m2.start() : m2.end()]
        stripped_m2 = raw_m2.lstrip(" .!?…,:;\r\t\n")
        k2 = stripped_m2.rstrip(" .!?…,:;\r\t\n").casefold()
        real_gap = raw_text[m1.end() : m2.start() + (len(raw_m2) - len(stripped_m2))]
        if (
            k1 == k2
            and "\n\n" not in real_gap
            and "\r\n\r\n" not in real_gap
            and len(_SENT_BREAK_RE.findall(real_gap)) <= 1
        ):
            for idx, m in ((i, m1), (i + 1, m2)):
                if idx not in added:
                    added.add(idx)
                    hits.append(m)
    return hits


_PAREN_SEMI_RE = stdlib_re.compile(r"\([^(\n]*;[^(\n]*\)")


def prepare_fmt003_target(raw_text: str, target_text: str) -> str:
    """Che dấu ';' trong ngoặc đơn và dòng lời thoại '—' để quét `VIS-FMT-003` tương thích RE2."""
    out = _PAREN_SEMI_RE.sub(lambda m: m.group(0).replace(";", " "), target_text) if ";" in target_text else target_text
    if "—" not in out:
        return out
    lines = [
        (" " * len(ln.rstrip("\r"))) + ln[len(ln.rstrip("\r")) :] if r.lstrip().startswith("—") else ln
        for r, ln in zip(raw_text.split("\n"), out.split("\n"), strict=True)
    ]
    return "\n".join(lines)


def check_inline_two_word_openers(
    rule: RuleDefinition, buf: _ScanBuffer, mk_fn: Callable[..., Finding]
) -> Finding | None:
    """Bắt 3 câu liên tiếp trong cùng đoạn văn mở đầu trùng 2 âm tiết (loại trừ chủ thể lặp hợp lệ)."""
    for p_start, p_end, p_txt in buf.para_spans:
        raw_head = buf.masked_full[p_start:p_end].lstrip()
        if raw_head.startswith(("#", "|", "-", "*", "•")) or _NUMBERED_ITEM_RE.match(p_txt):
            continue
        sents = [s.strip() for s in _SENT_BREAK_RE.split(p_txt) if s.strip()]
        if len(sents) < 3:
            continue
        pairs: list[str] = []
        for s in sents:
            w = _ALPHA_WORD_RE.findall(s) if len(s.split()) >= 4 and not _NUMBERED_ITEM_RE.match(s) else []
            pairs.append(f"{w[0].casefold()} {w[1].casefold()}" if len(w) >= 2 else "")
        for i in range(len(pairs) - 2):
            p0 = pairs[i]
            if p0 and p0 == pairs[i + 1] == pairs[i + 2] and p0 not in _TWO_WORD_EXEMPT:
                msg = "Đổi cấu trúc mở đầu câu thay vì lặp cùng cụm 2 chữ ở 3 câu liên tiếp trong đoạn."
                return mk_fn(rule, buf, p_start, f"Lặp mở đầu x3: '{p0}'", custom_suggestion=msg)
    return None
