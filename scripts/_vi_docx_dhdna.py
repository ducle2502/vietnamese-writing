"""Đọc an toàn tệp `.docx`, đo 7 chỉ số nhịp câu (`stylometry`) và bằng chứng kiểm chứng (`audit_evidence`)."""

from __future__ import annotations

import collections
import re as stdlib_re
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import TYPE_CHECKING

from _vi_doc_structure import (
    build_docx_heading_style_map,
    extract_docx_borderless_layout_lines,
    resolve_docx_para_heading_level,
)
from _vi_masker import SemanticMasker, filter_markdown_table_columns
from _vi_text_norm import blank_span, normalize_presentation_chars

if TYPE_CHECKING:
    from collections.abc import Sequence

    from _vi_types import DhdnaVoiceMetrics, DocxMetadata, StylometryReport, ThinParagraphItem

_DOCX_NS: dict[str, str] = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "dc": "http://purl.org/dc/elements/1.1/",
    "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
    "dcterms": "http://purl.org/dc/terms/",
}
_DOCX_W_NS = _DOCX_NS["w"]
_DOCX_W_P = f"{{{_DOCX_W_NS}}}p"
_DOCX_W_TBL = f"{{{_DOCX_W_NS}}}tbl"
_DOCX_W_T = f"{{{_DOCX_W_NS}}}t"
_DOCX_W_TAB_OR_BR: frozenset[str] = frozenset({f"{{{_DOCX_W_NS}}}tab", f"{{{_DOCX_W_NS}}}br"})
_DOCX_W_VAL = f"{{{_DOCX_W_NS}}}val"
_DOCX_TITLE_WAVE_RE = stdlib_re.compile(r"(?i)\b(đợt|kỳ|quý|tháng)\s+(\d+|[ivx]+)\b")
_MAX_DOCX_XML_BYTES = 64 * 1024 * 1024
_FORBIDDEN_XML_DECL_RE = stdlib_re.compile(rb"(?i)<!(?:DOCTYPE|ENTITY)\b")

_PARA_BREAK_RE = stdlib_re.compile(r"\n\s*\n")
_SENT_SPLIT_NL_RE = stdlib_re.compile(r"[.!?…]+(?:[*_)\"”’\]])*\s+|\n+")
_SENT_SPLIT_INLINE_RE = stdlib_re.compile(r"[.!?…]+(?:[*_)\"”’\]])*\s+")
_TBL_SENT_SPLIT_RE = stdlib_re.compile(r"[.!?…]+(?:[*_)\"”’\]])*\s+|\||;\s*(?=[•◦*-]|\d+[.)]\s)")
_SENT_WORD_TOKEN_RE = stdlib_re.compile(r"[0-9A-Za-zÀ-ỹĐđ]+(?:[.,/-][0-9A-Za-zÀ-ỹĐđ]+)*")
_VI_DIAC_RE = stdlib_re.compile(r"[à-ỹđÀ-ỸĐ]")

_NUM_TOKEN_RE = stdlib_re.compile(r"\b\d+(?:[.,/]\d+)*%?\b")
_PCT_TOKEN_RE = stdlib_re.compile(r"\b\d+(?:[.,]\d+)?%")
_PCT_PAIRED_RE = stdlib_re.compile(
    r"(?i)\b\d+(?:[.,]\d+)*\s*/\s*\d+(?:[.,]\d+)*\b"
    r"|\b\d+(?:\.\d+)*\s+(?:đơn vị|hồ sơ|mục|nội dung|phiếu|bản ghi|giao dịch|kịch bản|"
    r"hành trình|chỉ đạo|hợp đồng|lượt|mẫu|khách hàng|tài khoản|bút toán|nhiệm vụ|"
    r"văn bản|tờ trình|báo cáo|khoản|tình huống)\b"
)
_DHDNA_EVIDENCE_RE = stdlib_re.compile(
    r"(?i)\b(?:chưa\s+(?:có|đủ|nhận\s+được)\s+(?:bằng\s+chứng|cơ\s+sở|căn\s+cứ|hồ\s+sơ|dữ\s+liệu)|"
    r"tự\s+báo\s+cáo|chưa\s+(?:được\s+)?kiểm\s+(?:tra|chứng|soát)\s+độc\s+lập|"
    r"giả\s+định\s+tạm\s+thời|giới\s+hạn\s+của\s+kết\s+luận|không\s+suy\s+diễn\s+trạng\s+thái)\b"
)
_DHDNA_GATEKEEPING_RE = stdlib_re.compile(
    r"(?i)\b(?:chỉ\s+(?:ghi\s+nhận|xác\s+nhận|phê\s+duyệt|nghiệm\s+thu|đóng\s+lỗi|chấp\s+thuận)\s+khi|"
    r"không\s+được\s+(?:xem|tính|coi)\s+là\s+(?:hoàn\s+thành|kết\s+quả)|"
    r"điều\s+kiện\s+(?:chặn|tiên\s+quyết|bắt\s+buộc)|"
    r"nếu\s+[^.\n]{3,60}\s+chưa\s+đạt[^.\n]{0,40}\s+(?:phải|cần)\s+(?:dời|giảm\s+phạm\s+vi|dừng))\b"
)
_DHDNA_INTERMEDIATE_RE = stdlib_re.compile(
    r"(?i)\b(?:hoạt\s+động\s+trung\s+gian|đầu\s+ra\s+kiểm\s+chứng|"
    r"chỉ\s+phản\s+ánh\s+tiến\s+độ|chưa\s+chứng\s+minh\s+[^.\n]{1,35}\s+sản\s+phẩm\s+cuối\s+cùng)\b"
)
_DHDNA_TEMPORAL_DELAY_RE = stdlib_re.compile(
    r"(?i)\b(?:quá\s+hạn\s+\d+\s+ngày|lùi\s+(?:hạn\s+)?\d+\s+ngày|"
    r"còn\s+\d+\s+ngày\s+đến\s+hạn|kéo\s+dài\s+\d+\s+(?:ngày|giờ)|trước\s+\d+\s+giờ|t-\d+h)\b"
)
_DHDNA_TRIANGULATION_RE = stdlib_re.compile(
    r"(?i)\b(?:trong\s+khi\s+[^.\n]{2,50}\s+ghi\s+nhận|"
    r"so\s+với\s+(?:số\s+liệu|báo\s+cáo)\s+của|"
    r"tuy\s+nhiên\s+(?:nhật\s+ký|thực\s+tế|kết\s+quả\s+đối\s+chiếu)\s+ghi\s+nhận)\b"
)
_TWO_PART_HEADING_RE = stdlib_re.compile(r"(?i),\s*(?:nhưng|tuy\s+nhiên|trong\s+khi)\s+")
_PERIOD_LEADIN_RE = stdlib_re.compile(
    r"(?m)^\s*(?:Cơ\s+sở\s+kết\s+luận|Giới\s+hạn\s+của\s+kết\s+luận|Điều\s+kiện\s+thay\s+đổi\s+ý\s+kiến|"
    r"Thực\s+trạng(?:\s+và\s+bằng\s+chứng)?|Yêu\s+cầu(?:\s+cần\s+đạt)?|Nguyên\s+nhân(?:\s+kiểm\s+soát)?|"
    r"Rủi\s+ro(?:\s+và\s+ảnh\s+hưởng)?|Kiến\s+nghị(?:\s+kiểm\s+toán)?)\.\s+"
)
_SINGLE_CO_THE_RE = stdlib_re.compile(r"(?i)\bcó\s+thể\b")
_STACKED_HEDGING_RE = stdlib_re.compile(
    r"(?i)\b(?:có\s+thể\s+có\s+khả\s+năng|dường\s+như\s+có\s+vẻ|khả\s+năng\s+có\s+thể)\b"
)
_EVIDENCE_LABEL_RE = stdlib_re.compile(r"(?i)\[\s*(?:FACT|CLAIM|INFERENCE|GAP|RISK|DECISION|MÂU\s+THUẪN)\s*\]")
_READER_ROUTING_RE = stdlib_re.compile(
    r"(?i)\b(?:phân\s+(?:luồng|nhóm)\s+người\s+đọc|kết\s+luận\s+cấp\s+[abc]|"
    r"bản\s+(?:hội\s+đồng|ban\s+chỉ\s+đạo|quản\s+trị|kỹ\s+thuật)|"
    r"cấp\s+(?:phê\s+duyệt|điều\s+hành|kỹ\s+thuật))\b"
)
_DENOM_RATIO_RE = stdlib_re.compile(
    r"(?i)\b(\d+(?:[.,]\d+)*)\s*/\s*(\d+(?:[.,]\d+)*)\s+([a-zà-ỹđ]+(?:\s+[a-zà-ỹđ]+)?)\b"
)
_DENOM_HEAD_NOUNS: frozenset[str] = frozenset(
    {"đơn", "nội", "hợp", "chỉ", "hành", "kịch", "phiếu", "mục", "bản", "tình", "khoản"}
)


def _safe_parse_docx_xml(zf: zipfile.ZipFile, member: str) -> ET.Element:
    """Đọc XML từ kho lưu trữ `.docx` với giới hạn kích thước giải nén và chặn khai báo DTD/ENTITY."""
    info = zf.getinfo(member)
    if info.file_size > _MAX_DOCX_XML_BYTES:
        msg = f"Thành phần XML '{member}' vượt ngưỡng an toàn ({info.file_size} byte)."
        raise ValueError(msg)
    raw = zf.read(member)
    if len(raw) > _MAX_DOCX_XML_BYTES or _FORBIDDEN_XML_DECL_RE.search(raw):
        msg = f"Thành phần XML '{member}' chứa khai báo DTD/ENTITY hoặc vượt ngưỡng kích thước."
        raise ValueError(msg)
    # Đã khóa kích thước giải nén và loại trừ hoàn toàn khai báo DOCTYPE/ENTITY trước khi phân tích
    return ET.fromstring(raw)  # noqa: S314


def _read_docx_core_props(zf: zipfile.ZipFile, meta: DocxMetadata) -> None:
    if "docProps/core.xml" not in zf.namelist():
        return
    try:
        core_root = _safe_parse_docx_xml(zf, "docProps/core.xml")
    except ET.ParseError:
        return
    t_el = core_root.find("dc:title", _DOCX_NS)
    c_el = core_root.find("dc:creator", _DOCX_NS)
    m_el = core_root.find("dcterms:modified", _DOCX_NS)
    meta["core_title"] = (t_el.text or "").strip() if t_el is not None else ""
    meta["creator"] = (c_el.text or "").strip() if c_el is not None else ""
    meta["modified"] = (m_el.text or "").strip() if m_el is not None else ""


def _extract_docx_para_text(p_elem: ET.Element, style_levels: dict[str, int] | None = None) -> tuple[str, int]:
    lvl = resolve_docx_para_heading_level(p_elem, style_levels or {})
    chunks: list[str] = []
    for node in p_elem.iter():
        if node.tag == _DOCX_W_T and node.text:
            chunks.append(node.text)
        elif node.tag in _DOCX_W_TAB_OR_BR:
            chunks.append(" ")
    return " ".join("".join(chunks).split()), lvl


def _extract_docx_table_md(tbl_elem: ET.Element, ignore_cols: set[int]) -> str:
    rows_md: list[str] = []
    for tr in tbl_elem.findall("w:tr", _DOCX_NS):
        raw_cells = [
            "; ".join(
                pt.replace("|", "/") for p in tc.findall("w:p", _DOCX_NS) if (pt := _extract_docx_para_text(p)[0])
            )
            for tc in tr.findall("w:tc", _DOCX_NS)
        ]
        if not any(c.strip() for c in raw_cells):
            continue
        cells = ["" if rows_md and ci in ignore_cols else val for ci, val in enumerate(raw_cells, 1)]
        rows_md.append("| " + " | ".join(cells) + " |")
        if len(rows_md) == 1:
            rows_md.append("| " + " | ".join("---" for _ in cells) + " |")
    return "\n".join(rows_md)


def _detect_docx_title_mismatch(core_title: str, blocks: Sequence[str]) -> str | None:
    if not core_title:
        return None
    m_title_wave = _DOCX_TITLE_WAVE_RE.search(core_title)
    if not m_title_wave:
        return None
    unit_name = m_title_wave.group(1).lower()
    title_num = m_title_wave.group(2).upper()
    m_body_wave = stdlib_re.search(rf"(?i)\b{stdlib_re.escape(unit_name)}\s+(\d+|[ivx]+)\b", "\n".join(blocks[:8]))
    if m_body_wave and m_body_wave.group(1).upper() != title_num:
        return (
            f"Thuộc tính Title của tệp .docx ghi '{core_title}' ({unit_name} {title_num}) "
            f"nhưng tiêu đề văn bản là {unit_name} {m_body_wave.group(1).upper()} "
            "(nguy cơ sót số liệu từ tệp mẫu kỳ trước)."
        )
    return None


def extract_docx_text_and_meta(path: Path, ignore_cols: set[int] | None = None) -> tuple[str, DocxMetadata]:
    """Đọc trực tiếp tệp `.docx` bằng thư viện chuẩn và chuyển sang định dạng Markdown chuẩn."""
    meta: DocxMetadata = {
        "core_title": "",
        "creator": "",
        "modified": "",
        "paragraph_blocks": 0,
        "table_blocks": 0,
        "borderless_layout_tables": 0,
        "template_title_mismatch": None,
    }
    ig = ignore_cols or set()
    blocks: list[str] = []
    with zipfile.ZipFile(path, "r") as zf:
        _read_docx_core_props(zf, meta)
        styles_root = _safe_parse_docx_xml(zf, "word/styles.xml") if "word/styles.xml" in zf.namelist() else None
        style_levels = build_docx_heading_style_map(styles_root)
        root = _safe_parse_docx_xml(zf, "word/document.xml")
        body = root.find("w:body", _DOCX_NS)
        if body is None:
            return "", meta
        for child in body:
            if child.tag == _DOCX_W_P:
                txt, lvl = _extract_docx_para_text(child, style_levels)
                if txt:
                    meta["paragraph_blocks"] += 1
                    blocks.append(f"{'#' * lvl} {txt}" if lvl > 0 else txt)
            elif child.tag == _DOCX_W_TBL:
                if (layout_lines := extract_docx_borderless_layout_lines(child)) is not None:
                    meta["borderless_layout_tables"] += 1
                    blocks.extend(layout_lines)
                elif tbl_md := _extract_docx_table_md(child, ig):
                    meta["table_blocks"] += 1
                    blocks.append(tbl_md)
    meta["template_title_mismatch"] = _detect_docx_title_mismatch(meta["core_title"], blocks)
    return "\n\n".join(blocks), meta


def read_utf8(path: Path | str, ignore_cols: set[int] | None = None) -> str:
    if str(path) == "-":
        raw_txt = sys.stdin.read()
        return (
            filter_markdown_table_columns(normalize_presentation_chars(raw_txt), ignore_cols)
            if ignore_cols
            else raw_txt
        )
    p = Path(path)
    if p.suffix.lower() == ".docx":
        return extract_docx_text_and_meta(p, ignore_cols=ignore_cols)[0]
    raw_txt = p.read_text(encoding="utf-8-sig")
    return filter_markdown_table_columns(normalize_presentation_chars(raw_txt), ignore_cols) if ignore_cols else raw_txt


_PCT_COMPARE_ANCHOR_RE = stdlib_re.compile(
    r"(?i)(?:so\s+với|từ\s+\d+(?:[.,]\d+)?%?\s+(?:xuống|lên|còn)|kế\s+hoạch|ngưỡng|trên\s+tổng|"
    r"\b(?:mẫu|cỡ\s+mẫu|tập)\s+\d+|\b\d+(?:[.,]\d+)?\s*(?:nghìn|triệu|tỷ)\b)"
)


_STRUCT_LINE_RE = stdlib_re.compile(r"^\s*(?:[-*•|]|\d+[.)]\s)")
_SYLLABLE_TOKEN_RE = stdlib_re.compile(r"[A-Za-zÀ-ỹĐđ]+(?:\d+(?:[.,]\d+)*)?|\d+(?:[.,:/-]\d+)*%?")
_DATE_FACT_RE = stdlib_re.compile(
    r"(?i)\b(?:ngày\s+\d{1,2}(?:[–/-]\d{1,2}(?:[/-]\d{2,4})?)?|"
    r"\d{1,2}(?:[–-]\d{1,2})?/\d{1,2}(?:/\d{2,4})?|\d{1,2}/\d{4}|"
    r"quý\s+[1-4](?:/\d{4})?|tháng\s+\d{1,2}(?:/\d{4})?|\d{1,2}h\d{2}|năm\s+\d{4})\b"
)
_NUM_UNIT_FACT_RE = stdlib_re.compile(
    r"(?i)(?<![A-Za-z0-9])[+-]?\d+(?:[.,]\d+)*\s*"
    r"(?:%|(?:tỷ\s*đồng|triệu\s*đồng|nghìn\s*đồng|đồng|tỷ|triệu|nghìn|ms|qps|sla|"
    r"giờ|ngày|tuần|tháng|quý|năm|phút|giây|cửa\s+hàng|chi\s+nhánh|phiếu|hồ\s+sơ|"
    r"đơn|người|lần|lượt|truy\s+vấn|điểm\s+phần\s+trăm|mục|hạng\s+mục|bước|công\s+ty)\b)"
    r"|\b\d+(?:[.,]\d+)*\s*/\s*\d+(?:[.,]\d+)*\b"
)
_ACTOR_FACT_RE = stdlib_re.compile(
    r"\b(?:Ban[ \t]+Giám[ \t]+đốc|Hội[ \t]+đồng[ \t]+quản[ \t]+trị|"
    r"Chính[ \t]+phủ|Quốc[ \t]+hội|Ngân[ \t]+hàng[ \t]+Nhà[ \t]+nước|Ủy[ \t]+ban[ \t]+nhân[ \t]+dân|"
    r"(?:Ban|Phòng|Nhóm|Hội[ \t]+đồng|Trưởng[ \t]+ca|Quản[ \t]+lý|Nhân[ \t]+viên|Chi[ \t]+nhánh|Cục|Sở|Bộ|"
    r"Quận|Huyện)[ \t]+(?:(?!(?:KPI|API|PDF|IT|AI|VIP|ROI|SLA)\b)[A-ZÀ-ỸĐ][A-Za-zÀ-ỹĐđ0-9]*|\d+)"
    r"(?:[ \t]+(?:(?!(?:KPI|API|PDF|IT|AI|VIP|ROI|SLA)\b)"
    r"[A-ZÀ-ỸĐ][A-Za-zÀ-ỹĐđ0-9]*|chính|kế[ \t]+toán|tài[ \t]+chính)){0,3}|"
    r"(?:Phòng|Ban)[ \t]+(?:kế[ \t]+toán|tài[ \t]+chính|nhân[ \t]+sự|kinh[ \t]+doanh|kỹ[ \t]+thuật|hành[ \t]+chính))\b"
    r"|\b(?:TP\.HCM|Hà[ \t]+Nội|Đà[ \t]+Nẵng|Cần[ \t]+Thơ|Thủ[ \t]+Đức|Jira|Redis)\b"
)


def count_vi_syllables(text: str) -> int:
    """Đếm số âm tiết tiếng Việt sau khi che mã nguồn/URL và trải bảng Markdown."""
    masked = SemanticMasker.mask_preserve_offsets(normalize_presentation_chars(text), mask_quotes=False)
    cleaned = SemanticMasker.flatten_markdown_tables_preserve_lines(masked)
    return len(_SYLLABLE_TOKEN_RE.findall(cleaned))


def extract_anchored_facts(masked_all_text: str) -> tuple[int, float]:
    """Đếm dữ kiện có căn cứ (ngày tháng, số kèm đơn vị/%, đầu mối) và tỷ lệ dòng cấu trúc bảng/danh sách."""
    spans: list[tuple[int, int]] = []
    for regex in (_DATE_FACT_RE, _NUM_UNIT_FACT_RE, _ACTOR_FACT_RE):
        spans.extend((m.start(), m.end()) for m in regex.finditer(masked_all_text))
    spans.sort()
    merged: list[tuple[int, int]] = []
    for start, end in spans:
        if merged and start < merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    non_empty = [ln for ln in masked_all_text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    struct_count = sum(1 for ln in non_empty if _STRUCT_LINE_RE.match(ln) or len(ln.split()) <= 28)
    return len(merged), struct_count / max(len(non_empty), 1)


def max_table_sentence_words(masked_full: str) -> int:
    """Đo độ dài câu lớn nhất (theo số từ) bên trong các ô bảng Markdown/docx."""
    max_wc = 0
    for ln in masked_full.splitlines():
        st = ln.strip()
        if st.startswith("|") and st.endswith("|") and not SemanticMasker.MD_TABLE_SEP_RE.match(st):
            for seg in _TBL_SENT_SPLIT_RE.split(st):
                if _VI_DIAC_RE.search(seg):
                    max_wc = max(max_wc, len(_SENT_WORD_TOKEN_RE.findall(seg)))
    return max_wc


def _sentence_length_stats(lengths: Sequence[int], *, max_table_sent: int = 0) -> tuple[float, float, list[str]]:
    warnings: list[str] = []
    mean_len = statistics.mean(lengths) if lengths else 0.0
    cv = (statistics.pstdev(lengths) / mean_len) if len(lengths) >= 3 and mean_len else 0.0
    if len(lengths) >= 4 and cv < 0.30:
        warnings.append(f"Độ dài câu quá đều (CV={cv:.2f} < 0.30), thiếu nhịp câu ngắn xen câu dài.")
    if mean_len > 28:
        warnings.append(f"Câu trung bình khá dài ({mean_len:.1f} từ), nên tách bớt mệnh đề phụ.")
    max_len = max(max(lengths, default=0), max_table_sent)
    if max_len > 35:
        warnings.append(f"Có câu dài tới {max_len} từ (> 35 từ), cần tách thành các câu ngắn độc lập.")
    return mean_len, cv, warnings


def compute_stylometry(masked_prose: str, *, max_table_sent: int = 0) -> StylometryReport:
    """Tính 7 chỉ số nhịp câu thiết yếu (`stylometry`) kèm cảnh báo câu quá dài hoặc nhịp đều."""
    sample_prose = masked_prose[:30000]
    prose = "\n".join(ln.strip() for ln in sample_prose.splitlines() if ln.strip() and not ln.lstrip().startswith("#"))
    lengths = [wc for s in _SENT_SPLIT_NL_RE.split(prose) if (wc := len(_SENT_WORD_TOKEN_RE.findall(s))) >= 2]
    paras = [p.strip() for p in _PARA_BREAK_RE.split(sample_prose) if p.strip() and not p.lstrip().startswith("#")]
    para_sent_counts = [
        sum(1 for s in _SENT_SPLIT_INLINE_RE.split(p) if len(_SENT_WORD_TOKEN_RE.findall(s)) >= 2) for p in paras
    ]
    para_w_lens = [len(p.split()) for p in paras if len(p.split()) >= 5]

    mean_len, cv, warnings = _sentence_length_stats(lengths, max_table_sent=max_table_sent)
    para_cv = (
        statistics.pstdev(para_w_lens) / statistics.mean(para_w_lens)
        if len(para_w_lens) >= 3 and statistics.mean(para_w_lens)
        else 0.0
    )

    return {
        "so_cau": len(lengths),
        "so_doan": len(paras),
        "cau_trung_binh_doan": round(statistics.mean(para_sent_counts), 2) if para_sent_counts else 0.0,
        "dai_cau_tb": round(mean_len, 1),
        "bien_dong_do_dai_cau_cv": round(cv, 2),
        "bien_dong_do_dai_doan_cv": round(para_cv, 2),
        "canh_bao": warnings,
    }


def _detect_denominator_drift(masked_all_text: str) -> dict[str, list[str]]:
    denom_map: dict[str, set[str]] = collections.defaultdict(set)
    for m_ratio in _DENOM_RATIO_RE.finditer(masked_all_text):
        denom_val = m_ratio.group(2)
        denom_digits = denom_val.replace(".", "").replace(",", "")
        if not denom_digits.isdigit() or int(denom_digits) < 50:
            continue
        noun_phrase = m_ratio.group(3).lower().strip()
        if noun_phrase.split()[0] in _DENOM_HEAD_NOUNS:
            denom_map[noun_phrase].add(denom_val)
    return {k: sorted(v) for k, v in denom_map.items() if len(v) >= 2}


def compute_audit_evidence(
    masked_full: str, prose_only_text: str, masked_all_text: str, total_wc: int
) -> DhdnaVoiceMetrics:
    """Đo các dấu hiệu chứng cứ kiểm chứng và rào đón để nạp cho `C1` và `audit_evidence`."""
    num_per_1k = round((len(_NUM_TOKEN_RE.findall(masked_all_text)) * 1000.0) / max(total_wc, 1), 1)
    raw_sents = [s.strip() for s in _SENT_SPLIT_NL_RE.split(prose_only_text) if len(s.strip().split()) >= 2]
    pct_sents = [s for s in raw_sents if _PCT_TOKEN_RE.search(s)]
    paired_pct = sum(1 for s in pct_sents if _PCT_PAIRED_RE.search(s))
    anchored_pct = sum(1 for s in pct_sents if _PCT_PAIRED_RE.search(s) or _PCT_COMPARE_ANCHOR_RE.search(s))
    headings = [ln.lstrip("#").strip() for ln in masked_full.splitlines() if ln.lstrip().startswith("#")]
    return {
        "mat_do_so_tren_1000_tu": num_per_1k,
        "tong_so_ty_le_phan_tram": len(pct_sents),
        "ty_le_phan_tram_kem_tu_mau": round(paired_pct / len(pct_sents), 2) if pct_sents else 1.0,
        "so_cau_phan_tram_khong_neo": len(pct_sents) - anchored_pct,
        "ranh_gioi_bang_chung_d12": len(_DHDNA_EVIDENCE_RE.findall(masked_all_text)),
        "cong_chan_dieu_kien_d6": len(_DHDNA_GATEKEEPING_RE.findall(masked_all_text)),
        "tach_hoat_dong_trung_gian_d1": len(_DHDNA_INTERMEDIATE_RE.findall(masked_all_text)),
        "neo_thoi_gian_tre_han_d11": len(_DHDNA_TEMPORAL_DELAY_RE.findall(masked_all_text)),
        "tam_giac_doi_chung_da_nguon": len(_DHDNA_TRIANGULATION_RE.findall(masked_all_text)),
        "tieu_de_hai_ve_doi_sanh": sum(1 for h in headings if ":" in h and _TWO_PART_HEADING_RE.search(h)),
        "nhan_doan_ket_thuc_dau_cham": len(_PERIOD_LEADIN_RE.findall(prose_only_text)),
        "tu_tinh_thai_don_co_the": len(_SINGLE_CO_THE_RE.findall(masked_all_text)),
        "chong_tu_rao_don": len(_STACKED_HEDGING_RE.findall(masked_all_text)),
        "ung_vien_lech_mau_so": _detect_denominator_drift(masked_all_text),
        "nhan_bang_chung": len(_EVIDENCE_LABEL_RE.findall(masked_all_text)),
        "cau_truc_phan_luong_nguoi_doc": len(_READER_ROUTING_RE.findall(masked_all_text)),
    }


THIN_PARA_MIN_SYLLABLES = 50
THIN_PARA_MIN_DENSITY = 1.0
_TILDE_FENCE_RE = stdlib_re.compile(r"~~~[\s\S]*?~~~")
_HTML_TAG_RE = stdlib_re.compile(r"<[A-Za-z/!][^>\n]*>")
_LIST_ITEM_RE = stdlib_re.compile(r"^\s*(?:[-*•+]|\d+[.)])\s+")
_HRULE_RE = stdlib_re.compile(r"^\s*(?:[-*_]\s*){3,}$")
_PARA_NUM_ANCHOR_RE = stdlib_re.compile(r"(?<![A-Za-zÀ-ỹĐđ0-9\[(-])[+-]?\d+(?:[.,:/–]\d+)*(?![A-Za-zÀ-ỹĐđ0-9\]).%])")
_PARA_STD_CODE_RE = stdlib_re.compile(
    r"\b(?:ISO\s*\d[\d:-]*|Nghị\s+định\s+\d+(?:/\d+)?(?:/NĐ-CP)?|Thông\s+tư\s+\d+(?:/\d+)?(?:/TT-[A-ZĐ]+)?|"
    r"Điều\s+\d+|Khoản\s+\d+|NĐ-CP|TT-[A-ZĐ]+|QĐ-[A-ZĐ]+|P(?:50|90|95|99)|v\d+(?:\.\d+)+)\b"
)
_PARA_ANCHOR_RES = (
    _DATE_FACT_RE,
    _NUM_UNIT_FACT_RE,
    _ACTOR_FACT_RE,
    _PARA_NUM_ANCHOR_RE,
    _PARA_STD_CODE_RE,
    _DHDNA_EVIDENCE_RE,
    _DHDNA_GATEKEEPING_RE,
    _DHDNA_INTERMEDIATE_RE,
    _DHDNA_TEMPORAL_DELAY_RE,
    _DHDNA_TRIANGULATION_RE,
    _EVIDENCE_LABEL_RE,
)


def _mask_for_thin_scan(norm_text: str) -> str:
    masked = SemanticMasker.mask_frontmatter_and_english(norm_text)
    for rx, marker in (
        (SemanticMasker.CODE_BLOCK_RE, "```"),
        (_TILDE_FENCE_RE, "~~~"),
        (SemanticMasker.HTML_COMMENT_RE, "<!--"),
        (_HTML_TAG_RE, "<"),
    ):
        if marker in masked:
            masked = rx.sub(lambda m: blank_span(m.group(0)), masked)
    return SemanticMasker.mask_urls_and_links(masked)


def _count_paragraph_anchors(para_masked: str) -> int:
    spans: list[tuple[int, int]] = []
    for rx in _PARA_ANCHOR_RES:
        spans.extend((m.start(), m.end()) for m in rx.finditer(para_masked))
    spans.sort()
    merged: list[tuple[int, int]] = []
    for start, end in spans:
        if merged and start < merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return len(merged)


def _iter_prose_paragraphs(masked_text: str, raw_text: str) -> list[tuple[int, int, str, str]]:
    """Tách các đoạn văn xuôi liên tiếp, bỏ qua tiêu đề, bảng, danh sách và trích dẫn."""
    m_lines, r_lines = masked_text.split("\n"), raw_text.split("\n")
    blocks: list[tuple[int, int, str, str]] = []
    start_idx: int | None = None
    in_list = False
    for idx, (m_ln, r_ln) in enumerate(zip(m_lines, r_lines, strict=True)):
        is_list_item = bool(_LIST_ITEM_RE.match(r_ln))
        stripped = r_ln.lstrip()
        is_bound = (
            is_list_item
            or not stripped
            or not m_ln.strip()
            or stripped.startswith(("#", "|", ">", "```", "~~~"))
            or bool(_HRULE_RE.match(stripped))
        )
        if is_bound:
            if start_idx is not None:
                blocks.append((start_idx + 1, idx, "\n".join(m_lines[start_idx:idx]), " ".join(r_lines[start_idx:idx])))
                start_idx = None
            in_list = is_list_item
        elif not in_list and start_idx is None:
            start_idx = idx
    if start_idx is not None:
        end_ln = len(r_lines)
        rng_m, rng_r = "\n".join(m_lines[start_idx:end_ln]), " ".join(r_lines[start_idx:end_ln])
        blocks.append((start_idx + 1, end_ln, rng_m, rng_r))
    return blocks


def detect_thin_paragraphs(norm_text: str) -> list[ThinParagraphItem]:
    """Phát hiện đoạn văn xuôi dài `>=50` âm tiết nhưng `0` dữ kiện hoặc mật độ `<1,0/100`."""
    clean_text = "\n".join(normalize_presentation_chars(norm_text).splitlines())
    masked = _mask_for_thin_scan(clean_text)
    items: list[ThinParagraphItem] = []
    for pidx, (line, end_line, m_blk, r_blk) in enumerate(_iter_prose_paragraphs(masked, clean_text), 1):
        syls = len(_SYLLABLE_TOKEN_RE.findall(m_blk))
        if syls < THIN_PARA_MIN_SYLLABLES:
            continue
        facts = _count_paragraph_anchors(m_blk)
        density = (facts * 100.0) / syls
        if facts == 0 or density < THIN_PARA_MIN_DENSITY:
            clean_raw = " ".join(r_blk.split())
            excerpt = f"{clean_raw[:77]}..." if len(clean_raw) > 80 else clean_raw
            items.append(
                {
                    "para_id": f"P{pidx}",
                    "line": line,
                    "end_line": end_line,
                    "syllables": syls,
                    "facts_count": facts,
                    "facts_per_100": round(density, 2),
                    "reason": "0 dữ kiện kiểm chứng" if facts == 0 else "mật độ < 1,0 dữ kiện/100 âm tiết",
                    "excerpt": excerpt,
                }
            )
    return items
