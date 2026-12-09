"""Kiểm tra tiêu đề, danh sách, bảng bố cục `.docx` và thẻ giữ chỗ cho Wave 2."""

from __future__ import annotations

import re as stdlib_re
from typing import TYPE_CHECKING, Any

from _vi_masker import SemanticMasker
from _vi_types import Finding, Profile, RuleDefinition, _ScanBuffer

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

_FENCE_OPEN_RE = stdlib_re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_MD_HEADING_RE = stdlib_re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$")
_LIST_ITEM_RE = stdlib_re.compile(r"^([ \t]*)(?:([-*+•◦])|(\d+[.)]))[ \t]+(.*)$")
_MD_LINK_RE = stdlib_re.compile(r"\[([^\]\n]+)\]\([^)\n]+\)")
_DECREE30_CONTAINER_RE = stdlib_re.compile(
    r"(?i)^(?:phần|chương|mục|tiểu\s+mục)(?:\s+(?:[IVXLCDM]+|\d+(?:\.\d+)*|thứ\s+\S+)(?:\s|$|:|\.)|$)"
)
_HEADING_NUM_PREFIX_RE = stdlib_re.compile(
    r"^(?:(?:phần|chương|mục|tiểu\s+mục|điều)\s+(?:[IVXLCDM]+|\d+(?:\.\d+)*)[.:)]?\s*|"
    r"(?:\d+(?:\.\d+)+[.:)]?|(?:[IVXLCDM]+|\d+|[a-zA-Z])[.)])\s+)+",
    stdlib_re.IGNORECASE,
)
_METRIC_RE = stdlib_re.compile(r"(?:\d|%)")
_ACTION_CUE_RE = stdlib_re.compile(
    r"(?i)\b(?:tăng|giảm|vượt|thiếu|chênh\s+lệch|quá\s+hạn|chậm|lỗ|lãi|đạt|chưa\s+đạt|"
    r"sai\s+sót|vi\s+phạm|ngừng|đóng|cắt|thu\s+hồi|khắc\s+phục|bổ\s+sung|đề\s+xuất|"
    r"phê\s+duyệt|triển\s+khai|cần|không\s+khớp|tồn\s+đọng|trễ|hụt|mất)\b"
)
_EXEMPT_AUDIT_HEADINGS: frozenset[str] = frozenset(
    {
        "tổng quan",
        "đánh giá rủi ro",
        "tóm tắt",
        "tóm tắt điều hành",
        "kết luận",
        "kết luận kiểm toán",
        "ý kiến kiểm toán",
        "cơ sở của ý kiến",
        "vấn đề cần nhấn mạnh",
        "các vấn đề kiểm toán trọng yếu",
        "trách nhiệm của ban giám đốc",
        "trách nhiệm của kiểm toán viên",
        "kiến nghị",
        "kiến nghị kiểm toán",
        "khuyến nghị kiểm toán",
        "phạm vi",
        "phạm vi kiểm toán",
        "mục tiêu",
        "mục tiêu kiểm toán",
        "phương pháp",
        "phương pháp kiểm toán",
        "cơ sở pháp lý",
        "căn cứ pháp lý",
        "phụ lục",
        "phụ lục đính kèm",
        "bối cảnh",
        "ý kiến đơn vị",
        "giải trình đơn vị",
        "theo dõi kiến nghị",
        "bảng cân đối kế toán",
        "báo cáo tình hình tài chính",
        "báo cáo kết quả kinh doanh",
        "báo cáo lưu chuyển tiền tệ",
        "thuyết minh báo cáo tài chính",
        "tình hình tài chính",
        "kết quả kiểm toán",
        "đánh giá chung",
        "tổ chức thực hiện",
        "hiệu lực thi hành",
        "nơi nhận",
        "thuật ngữ",
        "định nghĩa",
        "danh mục viết tắt",
        "quy ước ký hiệu",
        "danh mục mã",
        "chú giải mã",
        "bảng ký hiệu",
        "mục lục",
        "tài liệu tham khảo",
    }
)
_EXEMPT_HEADING_PREFIX_RE = stdlib_re.compile(r"(?i)^(?:phụ\s+lục|phần|chương|mục|tiểu\s+mục|điều|08/2024/qđ-ktnn)\b")
_TASK_CHECKBOX_RE = stdlib_re.compile(r"^\[[ xX]\]\s+")
_SINGLE_LIST_EXEMPT_RE = stdlib_re.compile(
    r"(?i)\b(?:nơi\s+nhận|thuật\s+ngữ|định\s+nghĩa|giải\s+thích\s+từ\s+ngữ|chú\s+giải|"
    r"danh\s+mục\s+viết\s+tắt|added|changed|fixed|removed|deprecated|security|"
    r"thêm\s+mới|thay\s+đổi|sửa\s+lỗi|gỡ\s+bỏ|đã\s+xóa|nguồn|ghi\s+chú|lưu\s+ý|"
    r"phạm\s+vi|kết\s+luận|kiến\s+nghị|cơ\s+sở\s+pháp\s+lý|căn\s+cứ|mục\s+tiêu|"
    r"phụ\s+lục|hạn\s+xử\s+lý|đầu\s+mối|ý\s+kiến\s+đơn\s+vị|người\s+lập|người\s+duyệt)\b"
)
_GLOSSARY_CTX_RE = stdlib_re.compile(
    r"(?i)\b(?:thuật\s+ngữ|định\s+nghĩa|giải\s+thích\s+từ\s+ngữ|chú\s+giải|ký\s+hiệu|từ\s+viết\s+tắt|bên\s+[ab])\b"
)
_BOLD_LEADIN_MATCH_RE = stdlib_re.compile(
    r"^\*\*([^*:\n]{1,85}?)([:.!?]|[-–])\*\*(?:\s|$)|"
    r"^\*\*([^*\n]{1,85}?)\*\*[ \t]*([:.!?]|[-–](?=\s))"
)
_PLAIN_LEADIN_PUNCT_RE = stdlib_re.compile(r"^([A-ZÀ-ỸĐ][^\n:.\-]{1,28}?):[ \t]")
_CARD_NUM_PREFIX_RE = stdlib_re.compile(r"^\d+\.\s*")
_AUDIT_CARD_FIELDS: frozenset[str] = frozenset(
    {
        "thực trạng",
        "hiện trạng",
        "bằng chứng",
        "tiêu chí",
        "chuẩn mực",
        "nguyên nhân",
        "tác động",
        "ảnh hưởng",
        "rủi ro",
        "kiến nghị",
        "khuyến nghị",
        "đề xuất",
        "phản hồi",
        "ý kiến đơn vị",
        "giải trình",
        "hạn xử lý",
        "thời hạn",
        "đầu mối",
        "trách nhiệm",
        "phạm vi",
        "mức độ",
        "xếp hạng",
        "trạng thái",
    }
)
_EXT_PLACEHOLDER_RE = stdlib_re.compile(
    r"(?i)(?:\[(?:tba|cần\s+bổ\s+sung|chờ\s+số\s+liệu|cập\s+nhật\s+sau|tên\s+đơn\s+vị|số\s+liệu)"
    r"(?:[\s:–-][^\]\n]{1,40})?\]|\?{3,})"
)
_DECREE30_ATTACH_RE = stdlib_re.compile(
    r"(?i)kèm\s+theo\s+(?:văn\s+bản|công\s+văn|quyết\s+định|nghị\s+định|thông\s+tư|tờ\s+trình|báo\s+cáo)\s+số\b"
)
_DOCX_W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_DECREE30_LAYOUT_CUE_RE = stdlib_re.compile(
    r"(?i)(?:cộng\s+hòa\s+xã\s+hội\s+chủ\s+nghĩa\s+việt\s+nam|độc\s+lập\s*-\s*tự\s+do|"
    r"nơi\s+nhận\s*:|\bTM\.|\bKT\.|ngày\s+\d+\s+tháng\s+\d+\s+năm)"
)
_LAYOUT_NUM_CELL_RE = stdlib_re.compile(r"^[+-−]?\(?\d+(?:[.,]\d+)*\)?(?:[ \t]*[%‰])?$")


def mask_doc_surfaces_keep_fences(raw_text: str) -> str:
    """Che YAML frontmatter, phần `<a id="english">` và chú thích HTML mà vẫn giữ ranh giới khối mã nguồn."""
    masked = SemanticMasker.mask_frontmatter_and_english(raw_text)
    if "<!--" in masked:
        masked = SemanticMasker.HTML_COMMENT_RE.sub(
            lambda m: "".join("\n" if c == "\n" else " " for c in m.group(0)), masked
        )
    return masked


def iter_unmasked_lines(raw_text: str) -> list[tuple[int, str, bool]]:
    """Tách từng dòng kèm offset thực và cờ cho biết dòng có nằm trong hàng rào mã nguồn hay không."""
    out: list[tuple[int, str, bool]] = []
    fence_char, fence_len, offset = "", 0, 0
    for ln in raw_text.splitlines(keepends=True):
        m_fence = _FENCE_OPEN_RE.match(ln.rstrip("\r\n"))
        if not fence_char and m_fence:
            marker = m_fence.group(1)
            if not (marker.startswith("`") and "`" in m_fence.group(2)):
                fence_char, fence_len = marker[0], len(marker)
                out.append((offset, ln, True))
                offset += len(ln)
                continue
        elif fence_char and m_fence:
            marker = m_fence.group(1)
            if marker[0] == fence_char and len(marker) >= fence_len and not m_fence.group(2).strip():
                out.append((offset, ln, True))
                fence_char, fence_len = "", 0
                offset += len(ln)
                continue
        out.append((offset, ln, bool(fence_char)))
        offset += len(ln)
    return out


def _sanitize_snippet(text: str, limit: int = 80) -> str:
    return " ".join(_MD_LINK_RE.sub(r"\1", text).split())[:limit]


def _clean_heading_text(raw_title: str) -> str:
    return " ".join(_MD_LINK_RE.sub(r"\1", raw_title).strip().strip("*_`").split())


def _is_short_topic_violation(lvl: int, title: str, prof: Profile | None) -> bool:
    if prof != Profile.AUDIT_REPORT or lvl not in (2, 3):
        return False
    clean = _clean_heading_text(title)
    if not clean or "qđ-ktnn" in clean.casefold() or _EXEMPT_HEADING_PREFIX_RE.match(clean):
        return False
    stripped = _HEADING_NUM_PREFIX_RE.sub("", clean).strip()
    if not stripped or stripped.rstrip(":.").casefold() in _EXEMPT_AUDIT_HEADINGS:
        return False
    words = [w for w in stripped.split() if any(ch.isalnum() for ch in w)]
    return 1 <= len(words) <= 4 and not (_METRIC_RE.search(stripped) or _ACTION_CUE_RE.search(stripped))


def _check_heading_pair(
    prev: tuple[int, int, str],
    curr: tuple[int, int, str],
    ctx: tuple[RuleDefinition, _ScanBuffer, Callable[..., Finding]],
    *,
    has_body: bool,
    empty_chain: int,
) -> tuple[Finding | None, int]:
    """Kiểm tra nhảy cấp tiêu đề và tiêu đề rỗng xếp chồng giữa hai tiêu đề kề nhau."""
    rule, buf, mk_fn = ctx
    prev_off, prev_lvl, prev_title = prev
    off, lvl, title = curr
    if lvl > prev_lvl + 1:
        msg = (
            f"Tiêu đề '{_clean_heading_text(title)}' nhảy từ cấp H{prev_lvl} sang H{lvl}, hãy giữ thứ tự cấp liên tiếp."
        )
        return mk_fn(rule, buf, off, _sanitize_snippet(title), custom_suggestion=msg), 0
    if has_body:
        return None, 0
    new_chain = empty_chain + 1
    p_raw, c_raw = _clean_heading_text(prev_title), _clean_heading_text(title)
    if _DECREE30_CONTAINER_RE.match(p_raw) or _DECREE30_CONTAINER_RE.match(c_raw):
        return None, 0
    if lvl <= prev_lvl or new_chain >= 2:
        msg = f"Tiêu đề '{p_raw}' không có nội dung bên dưới hoặc bị xếp chồng rỗng."
        return mk_fn(rule, buf, prev_off, _sanitize_snippet(prev_title), custom_suggestion=msg), new_chain
    return None, new_chain


def check_heading_structure(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    """Kiểm tra nhảy cấp H2->H4, tiêu đề rỗng xếp chồng và nhãn chủ đề ngắn trong báo cáo kiểm toán (`R-018`)."""
    findings: list[Finding] = []
    prev: tuple[int, int, str] | None = None
    has_body, empty_chain = False, 0
    raw_no_fm = SemanticMasker.mask_frontmatter_and_english(buf.raw_text).splitlines(keepends=True)
    for idx, (off, ln, in_fence) in enumerate(iter_unmasked_lines(mask_doc_surfaces_keep_fences(buf.raw_text))):
        m_h = None if in_fence else _MD_HEADING_RE.match(ln)
        if not m_h:
            if ln.strip() or (idx < len(raw_no_fm) and raw_no_fm[idx].strip()):
                has_body = True
            continue
        lvl, title = len(m_h.group(1)), m_h.group(2)
        if prev is not None:
            f_pair, empty_chain = _check_heading_pair(
                prev, (off, lvl, title), (rule, buf, mk_fn), has_body=has_body, empty_chain=empty_chain
            )
            if f_pair is not None:
                findings.append(f_pair)
        if _is_short_topic_violation(lvl, title, prof):
            msg = (
                f"Đổi tiêu đề nhãn ngắn '{_clean_heading_text(title)}' thành tiêu đề nêu kết quả và phạm vi, "
                "ví dụ 'Quá hạn 52% hồ sơ hệ thống ERP'."
            )
            findings.append(mk_fn(rule, buf, off, _sanitize_snippet(title), custom_suggestion=msg))
        prev, has_body = (off, lvl, title), False
    return findings


def _next_is_list_item(lines: Sequence[tuple[int, str, bool]], idx: int) -> bool:
    for nxt_idx in range(idx + 1, len(lines)):
        _, n_ln, n_f = lines[nxt_idx]
        if n_f:
            return False
        if not n_ln.strip():
            continue
        if _LIST_ITEM_RE.match(n_ln.rstrip("\r\n")):
            return True
        if n_ln[0] in (" ", "\t"):
            continue
        return False
    return False


def _extract_list_blocks(raw_text: str) -> list[tuple[str, str, list[tuple[int, int, str, str]]]]:
    """Gom các khối danh sách Markdown ngoài hàng rào mã kèm tiêu đề và dòng dẫn ngay trước khối."""
    blocks: list[tuple[str, str, list[tuple[int, int, str, str]]]] = []
    lines = iter_unmasked_lines(raw_text)
    curr_h, prev_non_blank, curr_head, curr_prev = "", "", "", ""
    curr_items: list[tuple[int, int, str, str]] = []
    for idx, (off, ln, in_fence) in enumerate(lines):
        stripped = "" if in_fence else ln.strip()
        m_h = _MD_HEADING_RE.match(ln) if stripped else None
        m_it = _LIST_ITEM_RE.match(ln.rstrip("\r\n")) if (stripped and not m_h) else None
        if m_it:
            if not curr_items:
                curr_head, curr_prev = curr_h, prev_non_blank
            curr_items.append(
                (off, len(m_it.group(1).expandtabs(2)), m_it.group(2) or m_it.group(3) or "-", m_it.group(4))
            )
            prev_non_blank = stripped
            continue
        if curr_items and not stripped and not in_fence and _next_is_list_item(lines, idx):
            continue
        if curr_items and stripped and ln[0] in (" ", "\t"):
            prev_non_blank = stripped
            continue
        if curr_items:
            blocks.append((curr_head, curr_prev, curr_items))
            curr_items = []
        if m_h:
            curr_h = _clean_heading_text(m_h.group(2))
            prev_non_blank = curr_h
        elif stripped:
            prev_non_blank = stripped
    if curr_items:
        blocks.append((curr_head, curr_prev, curr_items))
    return blocks


def _run_in_punct_kind(body: str) -> str:
    m_b = _BOLD_LEADIN_MATCH_RE.match(body.strip())
    if m_b:
        sep = m_b.group(2) or m_b.group(4) or ""
        return "-" if sep in ("-", "–") else (":" if sep == ":" else ".")
    if _PLAIN_LEADIN_PUNCT_RE.match(body.strip()):
        return ":"
    return ""


def _check_mixed_sibling_punct(
    rule: RuleDefinition,
    buf: _ScanBuffer,
    items: Sequence[tuple[int, int, str, str]],
    mk_fn: Callable[..., Finding],
) -> Finding | None:
    by_indent: dict[int, list[tuple[int, str, str]]] = {}
    for off, indent, _, body in items:
        by_indent.setdefault(indent, []).append((off, body, _run_in_punct_kind(body)))
    for grp in by_indent.values():
        if len(grp) >= 2 and len({kind for _, _, kind in grp if kind}) >= 2:
            first_off, first_body, _ = grp[0]
            msg = "Thống nhất một kiểu dấu câu dẫn đầu mục cho các dòng cùng cấp trong danh sách."
            return mk_fn(rule, buf, first_off, _sanitize_snippet(first_body), custom_suggestion=msg)
    return None


def check_list_structure(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    """Kiểm tra danh sách chỉ 1 mục, lồng quá 3 tầng ngoài văn bản pháp lý và lẫn dấu câu mở mục (`R-025`)."""
    findings: list[Finding] = []
    for head, prev_line, items in _extract_list_blocks(mask_doc_surfaces_keep_fences(buf.raw_text)):
        first_off, _, _, first_body = items[0]
        if len(items) == 1:
            exempt = bool(_TASK_CHECKBOX_RE.match(first_body)) or bool(
                _SINGLE_LIST_EXEMPT_RE.search(f"{head} {prev_line} {first_body}")
            )
            if not exempt:
                msg = "Danh sách chỉ có một mục đơn lẻ, nên viết thành câu văn xuôi bình thường."
                findings.append(mk_fn(rule, buf, first_off, _sanitize_snippet(first_body), custom_suggestion=msg))
        distinct_levels = len({ind for _, ind, _, _ in items})
        if distinct_levels > 3 and prof != Profile.LEGAL:
            msg = f"Danh sách lồng {distinct_levels} tầng gây rối mắt, giữ tối đa 3 tầng hoặc tách mục con."
            findings.append(mk_fn(rule, buf, first_off, _sanitize_snippet(first_body), custom_suggestion=msg))
        f_mix = _check_mixed_sibling_punct(rule, buf, items, mk_fn)
        if f_mix is not None:
            findings.append(f_mix)
    return findings


def _has_three_consecutive_bold(items: Sequence[tuple[int, int, str, str]]) -> int | None:
    streak, streak_off = 0, 0
    for off, _, _, body in items:
        if _BOLD_LEADIN_MATCH_RE.match(body.strip()):
            if streak == 0:
                streak_off = off
            streak += 1
            if streak == 3:
                return streak_off
        else:
            streak = 0
    return None


def _is_audit_finding_card(labels: Sequence[str], total_items: int) -> bool:
    if not (3 <= total_items <= 7) or len(labels) < 3:
        return False
    cleaned = [_CARD_NUM_PREFIX_RE.sub("", lbl).strip() for lbl in labels]
    hits = sum(1 for lbl in cleaned if any(lbl == f or lbl.startswith(f"{f} ") for f in _AUDIT_CARD_FIELDS))
    return hits / len(cleaned) >= 0.6


def check_bold_leadin_lists(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    """Kiểm tra chuỗi nhãn in đậm đầu dòng và mật độ nhãn in đậm cao (`VIS-FMT-001` / `R-025`)."""
    del prof
    findings: list[Finding] = []
    for head, prev_line, items in _extract_list_blocks(buf.masked_prose):
        if _GLOSSARY_CTX_RE.search(f"{head}\n{prev_line}"):
            continue
        labels = [
            (m.group(1) or m.group(3) or "").strip().casefold()
            for _, _, _, body in items
            if (m := _BOLD_LEADIN_MATCH_RE.match(body.strip()))
        ]
        if _is_audit_finding_card(labels, len(items)) or any("bên a" in lbl or "bên b" in lbl for lbl in labels):
            continue
        streak_off = _has_three_consecutive_bold(items)
        high_density = len(items) >= 5 and (len(labels) / len(items)) >= 0.8
        if streak_off is not None or high_density:
            hit_off = streak_off if streak_off is not None else items[0][0]
            eol = buf.raw_text.find("\n", hit_off)
            raw_ln = buf.raw_text[hit_off : (len(buf.raw_text) if eol == -1 else eol)]
            msg = "Bỏ nhãn in đậm đầu dòng và viết thành câu hoàn chỉnh mở đầu bằng chủ ngữ cụ thể."
            findings.append(mk_fn(rule, buf, hit_off, _sanitize_snippet(raw_ln), custom_suggestion=msg))
    return findings


def check_extended_placeholders(
    rule: RuleDefinition,
    buf: _ScanBuffer,
    mk_fn: Callable[..., Finding],
    existing_spans: Sequence[tuple[int, int]],
) -> list[Finding]:
    """Bắt thẻ giữ chỗ mở rộng (`[TBA]`, `[cần bổ sung]`, `[chờ số liệu]`, `???`) ngoài mã nguồn và URL (`R-023`)."""
    masked = buf.masked_full
    if "[" not in masked and "???" not in masked:
        return []
    findings: list[Finding] = []
    lines_with_nl = masked.splitlines(keepends=True)
    line_starts: list[int] = []
    pos = 0
    for ln in lines_with_nl:
        line_starts.append(pos)
        pos += len(ln)
    for m in _EXT_PLACEHOLDER_RE.finditer(masked):
        s, e = m.start(), m.end()
        if any(not (e <= es or s >= ee) for es, ee in existing_spans):
            continue
        line_idx = max((i for i, ls in enumerate(line_starts) if ls <= s), default=0)
        cur_ln = lines_with_nl[line_idx] if lines_with_nl else ""
        prev_ln = lines_with_nl[line_idx - 1] if line_idx > 0 else ""
        if _DECREE30_ATTACH_RE.search(cur_ln) or (
            not prev_ln.rstrip().endswith((".", "!")) and _DECREE30_ATTACH_RE.search(prev_ln)
        ):
            continue
        msg = "Điền đầy đủ số liệu hoặc tên đơn vị thay cho thẻ giữ chỗ trước khi phát hành."
        findings.append(mk_fn(rule, buf, s, buf.raw_text[s:e], custom_suggestion=msg))
    return findings


def _docx_cell_para_text(p_elem: Any, ns_w: str) -> str:
    parts: list[str] = []
    for el in p_elem.iter():
        if el.tag == f"{ns_w}t" and el.text:
            parts.append(el.text)
        elif el.tag in (f"{ns_w}tab", f"{ns_w}br"):
            parts.append(" ")
    return " ".join("".join(parts).split())


def extract_docx_borderless_layout_lines(tbl_elem: Any) -> list[str] | None:
    """Chuyển bảng bố cục không viền Nghị định 30 trong `.docx` thành dòng văn bản thay vì bảng Markdown giả."""
    ns_w = f"{{{_DOCX_W_NS}}}"
    tbl_pr = tbl_elem.find(f"{ns_w}tblPr")
    borders = tbl_pr.find(f"{ns_w}tblBorders") if tbl_pr is not None else None
    all_rows = tbl_elem.findall(f"{ns_w}tr")
    row_lines: list[str] = []
    numeric_cells = 0
    for tr in all_rows:
        cells = [
            t for tc in tr.findall(f"{ns_w}tc") for p in tc.findall(f"{ns_w}p") if (t := _docx_cell_para_text(p, ns_w))
        ]
        numeric_cells += sum(1 for c in cells if _LAYOUT_NUM_CELL_RE.match(c))
        joined = " ".join(cells).strip()
        if joined:
            row_lines.append(joined)
    if not row_lines or not all_rows:
        return None
    col_count = len(all_rows[0].findall(f"{ns_w}tc"))
    has_cue = bool(_DECREE30_LAYOUT_CUE_RE.search("\n".join(row_lines)))
    if borders is not None:
        vals = [c.attrib.get(f"{ns_w}val", "").lower() for c in borders]
        if vals and all(v in {"none", "nil"} for v in vals) and (has_cue or (len(all_rows) <= 6 and numeric_cells < 2)):
            return row_lines
    if len(all_rows) <= 6 and col_count == 2 and borders is None and has_cue:
        return row_lines
    return None


def run_doc_structure_checks(
    rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None, mk_fn: Callable[..., Finding]
) -> list[Finding]:
    """Chạy kiểm tra cấu trúc tiêu đề (`R-018`) và cấu trúc danh sách (`R-025`) cho `VIS-STRUCT-002`."""
    findings = check_heading_structure(rule, buf, prof, mk_fn)
    findings.extend(check_list_structure(rule, buf, prof, mk_fn))
    return findings
