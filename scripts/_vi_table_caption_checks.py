"""Kiểm tra bảng biểu, chú thích biểu đồ và dẫn chiếu chéo hai chiều cho Wave 2 (`VIS-STRUCT-002`)."""

from __future__ import annotations

import itertools
import re as stdlib_re
from typing import TYPE_CHECKING

from _vi_doc_structure import iter_unmasked_lines, mask_doc_surfaces_keep_fences
from _vi_types import Finding, Profile, RuleDefinition, _ScanBuffer

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

_PIPE_SEP_RE = stdlib_re.compile(r"^\|?[ \t]*:?-{3,}:?[ \t]*(?:\|[ \t]*:?-{3,}:?[ \t]*)+\|?$")
_INLINE_CODE_RE = stdlib_re.compile(r"`[^`\n]+`")
_TABLE_NUM_RE = stdlib_re.compile(
    r"^[+-−]?\(?\d+(?:[.,]\d+)*\)?(?:[ \t]*(?:[%‰]|(?:tỷ|triệu|nghìn|ngàn|đồng|vnđ|usd|ngày|giờ|ms|phiếu|lần)\b))?$",
    stdlib_re.IGNORECASE,
)
_THOUSAND_DOTS_ONLY_RE = stdlib_re.compile(r"^[+-]?\d{1,3}(?:\.\d{3})+$")
_ID_COL_HEADER_RE = stdlib_re.compile(
    r"(?i)^(?:số\s*tt|stt|tt|mã(?:\s+số)?|id|năm|kỳ|quý|tháng|ngày|tuần|"
    r"thời\s+gian|giai\s+đoạn|hạng|xếp\s+hạng|cấp|điểm|trọng\s+số|tổng\s+điểm|"
    r"số\s+thứ\s+tự|phiên\s+bản|mục|chương|điều|khoản)$"
)
_PCT_INLINE_RE = stdlib_re.compile(
    r"[%‰]|\b(?:tỷ|triệu|nghìn|ngàn|đồng|vnđ|usd|ngày|giờ|ms|phiếu|hồ\s+sơ)\b", stdlib_re.IGNORECASE
)
_UNIT_CUE_RE = stdlib_re.compile(
    r"(?i)(?:[%‰]|\b(?:đơn\s+vị|đvt|tỷ\s+đồng|triệu\s+đồng|nghìn\s+đồng|ngàn\s+đồng|"
    r"tỷ|triệu|nghìn|ngàn|đồng|vnd|vnđ|usd|eur|đpt|bps|lần|ngày|giờ|phút|giây|ms|"
    r"qps|gb|mb|kb|kg|tấn|m2|m3|km|phiếu|hồ\s+sơ|người|nhân\s+sự|cửa\s+hàng|chi\s+nhánh|"
    r"giao\s+dịch|tài\s+khoản|bản\s+ghi|hợp\s+đồng|vụ|lỗi|phát\s+hiện|kiến\s+nghị|"
    r"số\s+lượng|hệ\s+số)\b)"
)
_SCORE_UNIT_HDR_RE = stdlib_re.compile(r"(?i)\bđiểm\b")
_TIMEFRAME_CUE_RE = stdlib_re.compile(
    r"(?i)\b(?:năm\s+\d{4}|(?:19|20)\d{2}|quý\s*[1-4ivx]+|q[1-4]|tháng\s*\d{1,2}|t\d{1,2}|"
    r"kỳ(?:\s+này|\s+trước|\s+báo\s+cáo|\s+kiểm\s+toán)?|lũy\s+kế|tính\s+đến|"
    r"hiện\s+tại|kế\s+hoạch|cùng\s+kỳ|yoy|mom|qoq|ytd|\d+\s*(?:tháng|quý|năm|tuần|ngày)|"
    r"đầu\s+năm|cuối\s+năm)\b|\d{1,2}/\d{1,2}(?:/\d{2,4})?|\d{1,2}/\d{4}"
)
_STATIC_MATRIX_RE = stdlib_re.compile(
    r"(?i)\b(?:ngưỡng|hạn\s+mức|chính\s+sách|ma\s+trận|tiêu\s+chí|thang\s+điểm|mức\s+rủi\s+ro|"
    r"phân\s+loại|quy\s+định|định\s+mức|khung|thẩm\s+quyền|biểu\s+phí|trọng\s+số|xếp\s+loại|"
    r"mô\s+tả\s+mức|điều\s+kiện\s+áp\s+dụng|sla|cam\s+kết)\b"
)
_VARIANCE_HEADER_RE = stdlib_re.compile(
    r"(?i)(?:chênh\s+lệch|biến\s+động|tăng\s*/?\s*giảm|thay\s+đổi|so\s+với|vượt\s*/?\s*hụt|"
    r"lệch|delta|Δ|variance|yoy|qoq|mom|±|\+/-)"
)
_TOTAL_ROW_RE = stdlib_re.compile(r"(?i)^(?:tổng\s+cộng|tổng\s+số|tổng|cộng|subtotal)\b")
_ZERO_NOTE_RE = stdlib_re.compile(r"(?i)(?:=\s*0|bằng\s+không|không\s+phát\s+sinh)")

_MD_IMAGE_RE = stdlib_re.compile(r"(?<!!)\[?!\[([^\]\n]*)\]\(([^)\n]+)\)")
_BADGE_OR_DECOR_RE = stdlib_re.compile(
    r"(?i)(?:shields\.io|/badge|actions/workflows|\blogo\b|\bbanner\b|\bicon\b|"
    r"\bavatar\b|\bdivider\b|\bspacer\b|\bsignature\b|chữ\s+ký|con\s+dấu)"
)
_NON_QUANT_VISUAL_RE = stdlib_re.compile(
    r"(?i)(?:sơ\s+đồ|ảnh\s+chụp|minh\s+họa|giao\s+diện|kiến\s+trúc|quy\s+trình|lưu\s+đồ|"
    r"screenshot|diagram|flowchart|wireframe|mockup)"
)
_QUANT_CHART_CUE_RE = stdlib_re.compile(
    r"(?i)\b(?:biểu\s+đồ|đồ\s+thị|chart|graph|plot|trend|bar|line|pie|histogram|"
    r"heatmap|doanh\s+thu|chi\s+phí|tỷ\s+lệ|tăng\s+trưởng|biến\s+động|phân\s+bố|thống\s+kê|kpi)\b"
)
_NUMBERED_VISUAL_RE = stdlib_re.compile(r"(?i)\b(?:hình|biểu\s+đồ)[ \t]+(?:[IVXLCDM]+|\d+(?:\.\d+)*[a-zA-Z]?)\b")
_SOURCE_LINE_RE = stdlib_re.compile(r"(?i)\b(?:nguồn|source)[ \t]*:")

_EXHIBIT_TOKEN_RE = stdlib_re.compile(
    r"\b(Bảng|Hình|Biểu[ \t]+đồ|Sơ[ \t]+đồ|Phụ[ \t]+lục)[ \t]+([IVXLCDM]+|\d+(?:\.\d+)*[a-zA-Z]?)\b",
    stdlib_re.IGNORECASE,
)
_DEF_LINE_PREFIX_RE = stdlib_re.compile(
    r"^[ \t>#]*(?:\*{1,3}|_{1,3})?(Bảng|Hình|Biểu[ \t]+đồ|Sơ[ \t]+đồ|Phụ[ \t]+lục)[ \t]+"
    r"([IVXLCDM]+|\d+(?:\.\d+)*[a-zA-Z]?)(?:\*{1,3}|_{1,3})?(?:[ \t]*[:.\-–—]|[ \t]*$)",
    stdlib_re.IGNORECASE,
)
_HEADING_EXHIBIT_RE = stdlib_re.compile(
    r"^[ \t]*#{1,6}[ \t]+[*_`]*?(?:(?:\d+(?:\.\d+)*\.?|[IVXLCDM]+\.?)[ \t]+)?"
    r"(Bảng|Hình|Biểu[ \t]+đồ|Sơ[ \t]+đồ|Phụ[ \t]+lục)[ \t]+([IVXLCDM]+|\d+(?:\.\d+)*[a-zA-Z]?)\b",
    stdlib_re.IGNORECASE,
)
_EXT_DIRECT_RE = stdlib_re.compile(
    r"(?i)(?:bảng|hình|biểu\s+đồ|sơ\s+đồ|phụ\s+lục)[ \t]+(?:[IVXLCDM]+|\d+(?:\.\d+)*[a-zA-Z]?)"
    r"(?:[\s,.:)]*(?:của|kèm\s+theo|thuộc|ban\s+hành\s+kèm\s+theo))?[\s\n]{1,40}"
    r"(?:nghị\s+định|thông\s+tư|quyết\s+định|luật|nghị\s+quyết|thông\s+báo|công\s+văn|"
    r"chỉ\s+thị|quy\s+chuẩn|chuẩn\s+mực|\bvas\b|\bifrs\b|\biso\b|\btcvn\b|\bktnn\b)"
)
_ACCOUNTING_STD_RE = stdlib_re.compile(
    r"(?i)(?:thông\s+tư\s+(?:99|107|133|200)|08/2024/qđ-ktnn|\bktnn\b|báo\s+cáo\s+tài\s+chính|\bvas\b|\bifrs\b)"
)


def _split_pipe_row(line: str) -> list[str]:
    stripped = line.strip().removeprefix("|")
    trailing_bs = len(stripped) - 1 - len(stripped[:-1].rstrip("\\")) if stripped.endswith("|") else 1
    if stripped.endswith("|") and trailing_bs % 2 == 0:
        stripped = stripped[:-1]
    cells, buf = [], []
    in_code, escaped = False, False
    for ch in stripped:
        if escaped:
            buf.append(ch)
            escaped = False
        elif ch == "\\":
            buf.append(ch)
            escaped = True
        elif ch == "`":
            in_code = not in_code
            buf.append(ch)
        elif ch == "|" and not in_code:
            cells.append("".join(buf).strip())
            buf.clear()
        else:
            buf.append(ch)
    cells.append("".join(buf).strip())
    return cells


def _read_table_body(
    lines: Sequence[tuple[int, str, bool]], start: int, col_count: int, *, require_outer_pipe: bool
) -> tuple[list[list[str]], list[int], int]:
    rows, offs, j = [], [], start
    while j < len(lines):
        r_off, r_ln, r_inf = lines[j]
        s = r_ln.strip()
        if r_inf or not s or "|" not in s or (require_outer_pipe and not s.startswith("|")):
            break
        cells = _split_pipe_row(s)
        if not s.startswith("|") and len(cells) != col_count:
            break
        rows.append(cells)
        offs.append(r_off)
        j += 1
    return rows, offs, j


def _parse_md_tables(raw_text: str) -> list[tuple[int, str, str, list[list[str]], list[int]]]:
    """Tách các bảng pipe Markdown hợp lệ kèm ngữ cảnh trên/dưới và bỏ qua khối mã nguồn."""
    lines = iter_unmasked_lines(raw_text)
    tables: list[tuple[int, str, str, list[list[str]], list[int]]] = []
    i = 0
    while i + 2 < len(lines):
        off, ln, in_f = lines[i]
        if in_f or lines[i + 1][2] or "|" not in ln or not _PIPE_SEP_RE.match(lines[i + 1][1].strip()):
            i += 1
            continue
        hdr = _split_pipe_row(ln)
        if len(hdr) < 2 or len(_split_pipe_row(lines[i + 1][1])) != len(hdr):
            i += 1
            continue
        body_rows, body_offs, j = _read_table_body(
            lines, i + 2, len(hdr), require_outer_pipe=ln.lstrip().startswith("|")
        )
        if body_rows:
            above = " ".join(
                lines[k][1].strip() for k in range(max(0, i - 3), i) if not lines[k][2] and lines[k][1].strip()
            )
            below = " ".join(
                lines[k][1].strip() for k in range(j, min(len(lines), j + 2)) if not lines[k][2] and lines[k][1].strip()
            )
            tables.append((off, above, below, [hdr, *body_rows], [off, *body_offs]))
        i = j if body_rows else i + 1
    return tables


def _parse_float_simple(cell: str) -> float:
    cleaned = stdlib_re.sub(r"[a-zA-ZÀ-ỹĐđ%‰\s]+$", "", cell.strip()).replace("(", "-").replace(")", "")
    if _THOUSAND_DOTS_ONLY_RE.match(cleaned):
        cleaned = cleaned.replace(".", "")
    elif "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def _classify_numeric_col(
    headers: Sequence[str], body_rows: Sequence[Sequence[str]], ci: int
) -> tuple[bool, bool, bool]:
    hdr = headers[ci].strip()
    if _ID_COL_HEADER_RE.match(hdr):
        return False, False, False
    cells = [r[ci].strip() if ci < len(r) else "" for r in body_rows]
    non_empty = [c for c in cells if c and c not in {"-", "–", "—", "--"}]
    if len(non_empty) < 2:
        return False, False, False
    num_cells = [c for c in non_empty if _TABLE_NUM_RE.match(c)]
    if len(num_cells) / len(non_empty) < 0.5:
        return False, False, False
    has_inline_unit = sum(1 for c in num_cells if _PCT_INLINE_RE.search(c)) / len(num_cells) >= 0.5
    has_neg = any(c.startswith(("-", "−", "(")) for c in num_cells)
    has_unsig_pos = any(not c.startswith(("+", "-", "−", "(")) and _parse_float_simple(c) > 0 for c in num_cells)
    return True, has_inline_unit, (has_neg and has_unsig_pos)


def _emit(ctx: tuple[RuleDefinition, _ScanBuffer, Callable[..., Finding]], off: int, matched: str, msg: str) -> Finding:
    return ctx[2](ctx[0], ctx[1], off, matched, custom_suggestion=msg)


def _check_ambiguous_cells(
    ctx: tuple[RuleDefinition, _ScanBuffer, Callable[..., Finding]],
    tbl: tuple[int, str, str, list[list[str]], list[int]],
) -> Finding | None:
    _, above, below, rows, row_offs = tbl
    headers, body_rows = rows[0], rows[1:]
    zero_ok = bool(_ZERO_NOTE_RE.search(f"{above} {below}"))
    non_total_idx = [
        idx
        for idx, r in enumerate(body_rows)
        if not _TOTAL_ROW_RE.match(r[0].strip()) and not (r[0].strip() and all(not c.strip() for c in r[1:]))
    ]
    for ci, hdr in enumerate(headers):
        col_vals = [body_rows[ri][ci].strip() if ci < len(body_rows[ri]) else "" for ri in non_total_idx]
        if not any(col_vals):
            continue
        for ri, val in zip(non_total_idx, col_vals, strict=True):
            if val in {"", "—", "--"} or (val in {"-", "–"} and not zero_ok):
                r_off = row_offs[1 + ri]
                eol = ctx[1].raw_text.find("\n", r_off)
                ln_txt = ctx[1].raw_text[r_off : (len(ctx[1].raw_text) if eol == -1 else eol)]
                col_pos = ln_txt.find("|", 1) if ci > 0 else 0
                return _emit(
                    ctx,
                    r_off + max(0, col_pos),
                    f"{hdr}: {val or '(trống)'}",
                    "Tránh để trống hoặc dùng gạch ngang ở ô dữ liệu, hãy ghi '0' hoặc 'Không áp dụng'.",
                )
    return None


def _check_audit_table_metrics(
    ctx: tuple[RuleDefinition, _ScanBuffer, Callable[..., Finding]],
    tbl: tuple[int, str, str, list[list[str]], list[int]],
) -> list[Finding]:
    off, above, below = tbl[0], tbl[1], tbl[2]
    headers, body_rows = tbl[3][0], tbl[3][1:]
    findings: list[Finding] = []
    missing_units: list[str] = []
    has_numeric = False
    for ci, hdr in enumerate(headers):
        is_num, inline_u, var_mismatch = _classify_numeric_col(headers, body_rows, ci)
        if not is_num:
            continue
        has_numeric = True
        has_hdr_unit = bool(_UNIT_CUE_RE.search(hdr) or _SCORE_UNIT_HDR_RE.search(hdr))
        if not inline_u and not has_hdr_unit and not _UNIT_CUE_RE.search(f"{above} {below}"):
            missing_units.append(hdr or f"Cột {ci + 1}")
        if var_mismatch and _VARIANCE_HEADER_RE.search(hdr):
            findings.append(
                _emit(ctx, off, hdr, f"Cột biến động '{hdr}' có giá trị âm nhưng thiếu dấu `+` trước số dương.")
            )
    if missing_units:
        cols_txt = ", ".join(missing_units[:3])
        findings.append(_emit(ctx, off, cols_txt, f"Ghi rõ đơn vị đo ở tiêu đề cột hoặc chú thích bảng ({cols_txt})."))
    time_ctx = f"{above} {' '.join(headers)} {' '.join(r[0] for r in body_rows)} {below}"
    if has_numeric and not _STATIC_MATRIX_RE.search(time_ctx) and not _TIMEFRAME_CUE_RE.search(time_ctx):
        findings.append(_emit(ctx, off, headers[0], "Nêu rõ kỳ dữ liệu hoặc mốc thời gian cho bảng số liệu."))
    return findings


def _check_single_md_image(
    ctx: tuple[RuleDefinition, _ScanBuffer, Callable[..., Finding]],
    lines: Sequence[tuple[int, str, bool]],
    idx: int,
    m: stdlib_re.Match[str],
) -> list[Finding]:
    if m.group(0).startswith("[!["):
        return []
    alt, src = m.group(1).strip(), m.group(2).strip()
    if _BADGE_OR_DECOR_RE.search(src) or (not alt and not _QUANT_CHART_CUE_RE.search(src)):
        return []
    off = lines[idx][0] + m.start()
    findings: list[Finding] = []
    if len(alt.split()) > 8:
        findings.append(
            _emit(ctx, off, alt[:80], "Thuộc tính alt ảnh Markdown vượt 8 từ, hãy rút gọn trong 2–8 từ nêu tên hình.")
        )
    adj = [
        lines[k][1].strip()
        for k in range(max(0, idx - 3), min(len(lines), idx + 6))
        if k != idx and not lines[k][2] and lines[k][1].strip()
    ]
    ctx_txt = f"{alt} {' '.join(adj)}"
    has_chart_cue = bool(_QUANT_CHART_CUE_RE.search(f"{src} {ctx_txt}") or _NUMBERED_VISUAL_RE.search(ctx_txt))
    if not has_chart_cue or (_NON_QUANT_VISUAL_RE.search(f"{src} {alt}") and not _QUANT_CHART_CUE_RE.search(alt)):
        return findings
    missing: list[str] = []
    if not _NUMBERED_VISUAL_RE.search(ctx_txt):
        missing.append("chú thích đánh số (Hình/Biểu đồ)")
    if not (_UNIT_CUE_RE.search(ctx_txt) or _TIMEFRAME_CUE_RE.search(ctx_txt)):
        missing.append("đơn vị hoặc kỳ dữ liệu")
    if not _SOURCE_LINE_RE.search(" ".join(adj)):
        missing.append("dòng Nguồn:")
    if missing:
        findings.append(_emit(ctx, off, alt or src[:60], f"Bổ sung {', '.join(missing)} ngay cạnh biểu đồ định lượng."))
    return findings


def check_chart_captions(rule: RuleDefinition, buf: _ScanBuffer, mk_fn: Callable[..., Finding]) -> list[Finding]:
    """Kiểm tra chú thích đánh số, đơn vị/kỳ, dòng `Nguồn:` và độ dài `alt` cho ảnh Markdown (`R-020`)."""
    findings: list[Finding] = []
    lines = iter_unmasked_lines(mask_doc_surfaces_keep_fences(buf.raw_text))
    for idx, (_, ln, in_f) in enumerate(lines):
        if not in_f and "![" in ln:
            for m in _MD_IMAGE_RE.finditer(ln):
                findings.extend(_check_single_md_image((rule, buf, mk_fn), lines, idx, m))
    return findings


def _parse_roman_val(tok: str) -> int | None:
    if not tok.isupper():
        return None
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    total, prev = 0, 0
    for ch in reversed(tok):
        v = vals.get(ch)
        if v is None:
            return None
        total = total - v if v < prev else total + v
        prev = v
    if not (1 <= total <= 399):
        return None
    h = ("", "C", "CC", "CCC")[total // 100]
    t = ("", "X", "XX", "XXX", "XL", "L", "LX", "LXX", "LXXX", "XC")[(total % 100) // 10]
    o = ("", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX")[total % 10]
    return total if f"{h}{t}{o}" == tok else None


def _norm_exhibit(raw_kind: str, raw_id: str) -> tuple[str, str, int | None, str]:
    kind = " ".join(raw_kind.split()).lower()
    rom = _parse_roman_val(raw_id)
    if rom is not None:
        return kind, raw_id.upper(), rom, "__roman__"
    if "." in raw_id:
        base_str = raw_id.rstrip("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
        parts = base_str.split(".")
        prefix = ".".join(str(int(p)) for p in parts[:-1]) + "."
        suffix = raw_id[len(base_str) :].lower()
        return kind, f"{prefix}{int(parts[-1])}{suffix}", None if suffix else int(parts[-1]), prefix
    digits = "".join(ch for ch in raw_id if ch.isdigit())
    if not digits:
        return kind, raw_id.upper(), None, "__roman__"
    suffix = raw_id[len(digits) :].lower()
    return kind, f"{int(digits)}{suffix}", None if suffix else int(digits), "__arabic__"


def _sentence_and_para_around(text: str, start: int, end: int) -> tuple[str, str]:
    p_lo = text.rfind("\n\n", 0, start)
    p_hi = text.find("\n\n", end)
    para = text[(0 if p_lo == -1 else p_lo + 2) : (len(text) if p_hi == -1 else p_hi)]
    rel_s = start - (0 if p_lo == -1 else p_lo + 2)
    rel_e = end - (0 if p_lo == -1 else p_lo + 2)
    s_lo = max([m.end() for m in stdlib_re.finditer(r"[.!?](?=\s|$)", para[:rel_s])], default=0)
    m_hi = stdlib_re.search(r"[.!?](?=\s|$)", para[rel_e:])
    s_hi = rel_e + m_hi.start() if m_hi else len(para)
    return para[s_lo:s_hi], para


def _is_bracket_workpaper_tag(line: str, pos: int) -> bool:
    open_b = line.rfind("[", 0, pos)
    if open_b == -1 or "]" in line[open_b:pos]:
        return False
    close_b = line.find("]", pos)
    return close_b != -1 and line[close_b + 1 : close_b + 2] != "("


def _collect_exhibits(
    masked_full: str,
) -> tuple[dict[tuple[str, str], tuple[int, str, int | None, str]], list[tuple[str, str, int, str]]]:
    defs: dict[tuple[str, str], tuple[int, str, int | None, str]] = {}
    refs: list[tuple[str, str, int, str]] = []
    for off, ln, in_f in iter_unmasked_lines(masked_full):
        if in_f:
            continue
        clean_ln = _INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), ln)
        m_def = (
            None
            if clean_ln.lstrip().startswith("|")
            else (_HEADING_EXHIBIT_RE.match(clean_ln) or _DEF_LINE_PREFIX_RE.match(clean_ln))
        )
        if m_def and not (m_def.group(2).isalpha() and _parse_roman_val(m_def.group(2)) is None):
            k_norm, id_norm, seq_int, seq_grp = _norm_exhibit(m_def.group(1), m_def.group(2))
            defs.setdefault((k_norm, id_norm), (off + m_def.start(1), m_def.group(0).strip(), seq_int, seq_grp))
            continue
        for m in _EXHIBIT_TOKEN_RE.finditer(clean_ln):
            if (m.group(2).isalpha() and _parse_roman_val(m.group(2)) is None) or _is_bracket_workpaper_tag(
                clean_ln, m.start()
            ):
                continue
            k_norm, id_norm, _, _ = _norm_exhibit(m.group(1), m.group(2))
            refs.append((k_norm, id_norm, off + m.start(), m.group(0)))
    return defs, refs


def _check_exhibit_sequences(
    rule: RuleDefinition,
    buf: _ScanBuffer,
    prof: Profile | None,
    defs: dict[tuple[str, str], tuple[int, str, int | None, str]],
    mk_fn: Callable[..., Finding],
) -> list[Finding]:
    findings: list[Finding] = []
    seq_buckets: dict[tuple[str, str], list[tuple[int, int, str]]] = {}
    for (k_norm, _), (d_off, snippet, seq_int, seq_grp) in defs.items():
        if seq_int is not None:
            seq_buckets.setdefault((k_norm, seq_grp), []).append((seq_int, d_off, snippet))
    for items in seq_buckets.values():
        items.sort(key=lambda x: x[0])
        for prev_it, curr_it in itertools.pairwise(items):
            if curr_it[0] > prev_it[0] + 1:
                msg = f"Thứ tự đánh số '{curr_it[2][:30]}' bị nhảy cóc từ số {prev_it[0]} lên {curr_it[0]}."
                findings.append(mk_fn(rule, buf, curr_it[1], curr_it[2][:60], custom_suggestion=msg))
    appendices = [(id_n, info) for (k, id_n), info in defs.items() if k == "phụ lục"]
    if prof == Profile.LEGAL and len(appendices) >= 2 and not _ACCOUNTING_STD_RE.search(buf.raw_text):
        for _, (d_off, snippet, _, seq_grp) in appendices:
            if seq_grp != "__roman__":
                msg = "Văn bản có từ 2 Phụ lục trở lên cần đánh số bằng chữ số La Mã (Phụ lục I, Phụ lục II)."
                findings.append(mk_fn(rule, buf, d_off, snippet[:60], custom_suggestion=msg))
                break
    return findings


def check_exhibit_cross_references(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    """Đối chiếu hai chiều Bảng, Hình, Biểu đồ, Sơ đồ, Phụ lục và đánh số Phụ lục La Mã (`R-024`)."""
    if not any(k in buf.masked_prose_lower for k in ("bảng", "hình", "biểu", "sơ", "phụ")):
        return []
    defs, refs = _collect_exhibits(buf.masked_full)
    masked_no_inline = (
        _INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), buf.masked_full)
        if refs and "`" in buf.masked_full
        else buf.masked_full
    )
    findings: list[Finding] = []
    ref_keys = {(k, nid) for k, nid, _, _ in refs}
    for (k_norm, id_norm), (d_off, snippet, _, _) in defs.items():
        if (k_norm, id_norm) not in ref_keys:
            findings.append(
                _emit(
                    (rule, buf, mk_fn),
                    d_off,
                    snippet[:60],
                    f"Mục '{snippet[:40]}' chưa được dẫn chiếu trong phần thân bài.",
                )
            )
    for k_norm, id_norm, r_off, raw_tok in refs:
        if (k_norm, id_norm) in defs:
            continue
        sent, para = _sentence_and_para_around(masked_no_inline, r_off, r_off + len(raw_tok))
        if _EXT_DIRECT_RE.search(sent) or _EXT_DIRECT_RE.search(para):
            continue
        findings.append(
            _emit(
                (rule, buf, mk_fn),
                r_off,
                raw_tok,
                f"Dẫn chiếu '{raw_tok}' không tìm thấy mục định nghĩa tương ứng trong tài liệu.",
            )
        )
    findings.extend(_check_exhibit_sequences(rule, buf, prof, defs, mk_fn))
    return findings


def run_table_and_caption_checks(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    """Chạy kiểm tra bảng (`R-019`), biểu đồ (`R-020`) và dẫn chiếu chéo (`R-024`) cho `VIS-STRUCT-002`."""
    findings: list[Finding] = []
    ctx = (rule, buf, mk_fn)
    for tbl in _parse_md_tables(mask_doc_surfaces_keep_fences(buf.raw_text)):
        f_cell = _check_ambiguous_cells(ctx, tbl)
        if f_cell is not None:
            findings.append(f_cell)
        if prof == Profile.AUDIT_REPORT:
            findings.extend(_check_audit_table_metrics(ctx, tbl))
    findings.extend(check_chart_captions(rule, buf, mk_fn))
    findings.extend(check_exhibit_cross_references(rule, buf, prof, mk_fn))
    return findings
