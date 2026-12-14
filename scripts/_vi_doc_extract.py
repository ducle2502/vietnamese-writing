"""Chuyển đổi tệp đầu vào (`.docx`, `.pptx`, `.xlsx`, `.html`, `.pdf`) sang văn bản thô giữ cấu trúc tiêu đề."""

from __future__ import annotations

import codecs
import html.parser
import importlib
import posixpath
import re as stdlib_re
import unicodedata
import zipfile
from pathlib import Path
from typing import TYPE_CHECKING, Any

from _vi_docx_dhdna import _safe_parse_docx_xml, extract_docx_text_and_meta, read_utf8
from _vi_masker import filter_markdown_table_columns
from _vi_text_norm import normalize_presentation_chars

if TYPE_CHECKING:
    from collections.abc import Iterator
    from xml.etree.ElementTree import Element

    from _vi_types import DocxMetadata

_SLIDE_NUM_RE = stdlib_re.compile(r"ppt/slides/slide(\d+)\.xml$")
_SHEET_NUM_RE = stdlib_re.compile(r"xl/worksheets/sheet(\d+)\.xml$")
_META_CHARSET_RE = stdlib_re.compile(rb"(?i)<meta[^>]+charset=['\"]?([a-z0-9._-]+)")
_SKIP_HTML_TAGS = frozenset({"script", "style", "noscript", "template", "head", "title", "svg", "math"})
_BLOCK_HTML_TAGS = frozenset({"p", "div", "li", "blockquote", "section", "article", "header", "footer"})


def _format_md_table(rows: list[list[str]]) -> list[str]:
    if not rows:
        return []
    width = max(len(r) for r in rows)
    padded = [[*r, *([""] * (width - len(r)))] for r in rows]
    lines = ["| " + " | ".join(padded[0]) + " |", "| " + " | ".join("---" for _ in range(width)) + " |"]
    lines.extend("| " + " | ".join(r) + " |" for r in padded[1:])
    return ["\n".join(lines)]


def _norm_zip_target(base_dir: str, raw_target: str) -> str:
    clean = raw_target.replace("\\", "/").strip()
    if clean.startswith("/"):
        return posixpath.normpath(clean.lstrip("/"))
    return posixpath.normpath(f"{base_dir}/{clean}") if base_dir else posixpath.normpath(clean)


def _xml_local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _iter_no_fallback(node: Element) -> Iterator[Element]:
    yield node
    for child in node:
        if _xml_local(child.tag) == "Fallback":
            continue
        yield from _iter_no_fallback(child)


class _HtmlTextExtractor(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._heading_lvl = 0
        self._heading_buf: list[str] = []
        self._line_buf: list[str] = []
        self._blocks: list[str] = []
        self._in_cell = False
        self._cur_cell: list[str] = []
        self._cur_row: list[str] = []
        self._table_rows: list[list[str]] = []

    def _flush_line(self) -> None:
        txt = " ".join("".join(self._line_buf).split())
        self._line_buf.clear()
        if txt:
            self._blocks.append(txt)

    def _flush_table(self) -> None:
        if self._cur_row and any(self._cur_row):
            self._table_rows.append(list(self._cur_row))
        self._cur_row.clear()
        if self._table_rows:
            self._blocks.extend(_format_md_table(self._table_rows))
        self._table_rows.clear()
        self._in_cell = False
        self._cur_cell.clear()

    def _start_table_tag(self, t: str) -> None:
        if t == "table":
            self._flush_line()
            self._flush_table()
        elif t == "tr":
            self._cur_row.clear()
            self._in_cell = False
        elif t in ("td", "th"):
            self._in_cell = True
            self._cur_cell.clear()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        _ = attrs
        t = tag.lower()
        if t in _SKIP_HTML_TAGS:
            self._skip_depth += 1
        elif self._skip_depth > 0:
            return
        elif len(t) == 2 and t[0] == "h" and "1" <= t[1] <= "6":
            self._flush_line()
            self._heading_lvl, self._heading_buf = int(t[1]), []
        elif t in ("table", "tr", "td", "th"):
            self._start_table_tag(t)
        elif self._in_cell and t in ("p", "div", "br", "li"):
            self._cur_cell.append(" ")
        elif t in _BLOCK_HTML_TAGS:
            self._flush_line()
        elif t == "br":
            self._line_buf.append(" ")

    def _end_table_tag(self, t: str) -> None:
        if t in ("td", "th") and self._in_cell:
            self._cur_row.append(" ".join("".join(self._cur_cell).split()))
            self._cur_cell.clear()
            self._in_cell = False
        elif t == "tr":
            if any(self._cur_row):
                self._table_rows.append(list(self._cur_row))
            self._cur_row.clear()
        elif t == "table":
            self._flush_table()

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in _SKIP_HTML_TAGS:
            self._skip_depth = max(0, self._skip_depth - 1)
        elif self._skip_depth > 0:
            return
        elif len(t) == 2 and t[0] == "h" and "1" <= t[1] <= "6" and self._heading_lvl > 0:
            if txt := " ".join("".join(self._heading_buf).split()):
                self._blocks.append(f"{'#' * self._heading_lvl} {txt}")
            self._heading_lvl = 0
            self._heading_buf.clear()
        elif t in ("table", "tr", "td", "th"):
            self._end_table_tag(t)
        elif self._in_cell and t in ("p", "div", "li"):
            self._cur_cell.append(" ")
        elif t in _BLOCK_HTML_TAGS:
            self._flush_line()

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return
        if self._heading_lvl > 0:
            self._heading_buf.append(data)
        elif self._in_cell:
            self._cur_cell.append(data)
        else:
            self._line_buf.append(data)

    def result(self) -> str:
        self._flush_table()
        self._flush_line()
        return "\n\n".join(self._blocks)


def _decode_html_bytes(raw_bytes: bytes) -> str:
    try:
        return raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        enc = "cp1258"
        if m := _META_CHARSET_RE.search(raw_bytes[:4096]):
            cand = m.group(1).decode("ascii", errors="ignore")
            try:
                codecs.lookup(cand)
                enc = cand
            except LookupError:
                enc = "cp1258"
        return raw_bytes.decode(enc, errors="replace")


def extract_html_text(path: Path) -> str:
    """Chuyển đổi `.html`/`.htm` sang văn bản thô, giữ `<h1>`..`<h6>` thành `#` và bỏ `<script>/<style>`."""
    raw = _decode_html_bytes(path.read_bytes())
    parser = _HtmlTextExtractor()
    parser.feed(raw)
    parser.close()
    return unicodedata.normalize("NFC", parser.result())


def _extract_pptx_shape_blocks(elem: Element) -> list[str]:
    ph_elem = next((sub for sub in _iter_no_fallback(elem) if _xml_local(sub.tag) == "ph"), None)
    ph_type = str(ph_elem.attrib.get("type", "")).lower() if ph_elem is not None else ""
    nv_name = next(
        (str(sub.attrib.get("name", "")).lower() for sub in _iter_no_fallback(elem) if _xml_local(sub.tag) == "cNvPr"),
        "",
    )
    paras = [
        txt
        for p_node in _iter_no_fallback(elem)
        if _xml_local(p_node.tag) == "p"
        and (
            txt := " ".join(
                "".join(t.text or "" for t in _iter_no_fallback(p_node) if _xml_local(t.tag) == "t").split()
            )
        )
    ]
    if not paras:
        return []
    joined = " ".join(paras)
    if ph_type in ("title", "ctrtitle") or (ph_elem is not None and not ph_type and "title" in nv_name):
        return [f"## {joined}"]
    if ph_type == "subtitle":
        return [f"### {joined}"]
    return paras


def _extract_pptx_cell_text(tc: Element) -> str:
    p_texts = [
        txt
        for p_node in _iter_no_fallback(tc)
        if _xml_local(p_node.tag) == "p"
        and (
            txt := " ".join(
                "".join(t.text or "" for t in _iter_no_fallback(p_node) if _xml_local(t.tag) == "t").split()
            )
        )
    ]
    return " ".join(p_texts)


def _extract_pptx_table_blocks(tbl: Element) -> list[str]:
    rows: list[list[str]] = []
    for tr in tbl:
        if _xml_local(tr.tag) != "tr":
            continue
        cells = [_extract_pptx_cell_text(tc) for tc in tr if _xml_local(tc.tag) == "tc"]
        if any(cells):
            rows.append(cells)
    return _format_md_table(rows)


def _extract_pptx_slide_blocks(slide_root: Element) -> list[str]:
    blocks: list[str] = []
    for elem in _iter_no_fallback(slide_root):
        tag = _xml_local(elem.tag)
        if tag == "sp":
            blocks.extend(_extract_pptx_shape_blocks(elem))
        elif tag == "tbl":
            blocks.extend(_extract_pptx_table_blocks(elem))
    return blocks


def _get_rel_id(elem: Element) -> str:
    return next((v for k, v in elem.attrib.items() if k.endswith("}id")), str(elem.attrib.get("id", "")))


def _resolve_pptx_slides(zf: zipfile.ZipFile) -> list[str]:
    names = set(zf.namelist())
    if "ppt/presentation.xml" in names and "ppt/_rels/presentation.xml.rels" in names:
        pres_root = _safe_parse_docx_xml(zf, "ppt/presentation.xml")
        rels_root = _safe_parse_docx_xml(zf, "ppt/_rels/presentation.xml.rels")
        rid_to_target = {
            str(rel.attrib.get("Id", "")): _norm_zip_target("ppt", str(rel.attrib.get("Target", "")))
            for rel in rels_root
        }
        ordered = [
            target
            for elem in pres_root.iter()
            if _xml_local(elem.tag) == "sldId"
            and (rid := _get_rel_id(elem))
            and (target := rid_to_target.get(rid, "")) in names
        ]
        if ordered:
            return ordered
    fallback = sorted(
        ((int(m.group(1)), n) for n in names if (m := _SLIDE_NUM_RE.match(n))),
        key=lambda item: item[0],
    )
    return [name for _, name in fallback]


def extract_pptx_text(path: Path) -> str:
    """Trích xuất văn bản từ `.pptx` qua thư viện chuẩn và giữ khung tiêu đề slide thành `##`."""
    blocks: list[str] = []
    with zipfile.ZipFile(path, "r") as zf:
        for slide_name in _resolve_pptx_slides(zf):
            root = _safe_parse_docx_xml(zf, slide_name)
            if root.attrib.get("show") == "0":
                continue
            blocks.extend(_extract_pptx_slide_blocks(root))
    return "\n\n".join(blocks)


def _read_xlsx_shared_strings(zf: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    root = _safe_parse_docx_xml(zf, "xl/sharedStrings.xml")
    strings: list[str] = []
    for si in root:
        if _xml_local(si.tag) != "si":
            continue
        parts: list[str] = []
        for ch in si:
            loc = _xml_local(ch.tag)
            if loc == "t":
                parts.append(ch.text or "")
            elif loc == "r":
                parts.extend(sub.text or "" for sub in ch if _xml_local(sub.tag) == "t")
        strings.append(" ".join("".join(parts).split()))
    return strings


def _resolve_xlsx_sheets(zf: zipfile.ZipFile) -> list[tuple[str, str]]:
    names = set(zf.namelist())
    if "xl/workbook.xml" in names and "xl/_rels/workbook.xml.rels" in names:
        wb_root = _safe_parse_docx_xml(zf, "xl/workbook.xml")
        rels_root = _safe_parse_docx_xml(zf, "xl/_rels/workbook.xml.rels")
        rid_to_target = {
            str(rel.attrib.get("Id", "")): _norm_zip_target("xl", str(rel.attrib.get("Target", "")))
            for rel in rels_root
        }
        sheets: list[tuple[str, str]] = []
        for elem in wb_root.iter():
            if _xml_local(elem.tag) != "sheet":
                continue
            title = str(elem.attrib.get("name", "Sheet")).strip() or "Sheet"
            rid = _get_rel_id(elem)
            target = rid_to_target.get(rid, "")
            if target in names:
                sheets.append((title, target))
        if sheets:
            return sheets
    fallback = sorted(
        ((int(m.group(1)), n) for n in names if (m := _SHEET_NUM_RE.match(n))),
        key=lambda item: item[0],
    )
    return [(f"Sheet {idx}", n) for idx, n in fallback]


def _extract_xlsx_cell_value(cell: Element, shared: list[str]) -> str:
    ctype = str(cell.attrib.get("t", ""))
    if ctype == "inlineStr":
        return " ".join("".join(t.text or "" for t in cell.iter() if _xml_local(t.tag) == "t").split())
    val = next((" ".join((ch.text or "").split()) for ch in cell if _xml_local(ch.tag) == "v"), "")
    if ctype == "b":
        return "TRUE" if val == "1" else ("FALSE" if val else "")
    if ctype == "s" and val.isdigit():
        idx = int(val)
        return shared[idx] if 0 <= idx < len(shared) else val
    return val


def _xlsx_col_index(ref: str) -> int:
    col = 0
    found = False
    for ch in ref:
        if "A" <= ch.upper() <= "Z":
            col = col * 26 + (ord(ch.upper()) - ord("A") + 1)
            found = True
        else:
            break
    return col - 1 if found else -1


def _extract_xlsx_row_cells(row: Element, shared: list[str]) -> list[str]:
    cells: list[str] = []
    for c in row:
        if _xml_local(c.tag) != "c":
            continue
        val = _extract_xlsx_cell_value(c, shared)
        col_idx = _xlsx_col_index(str(c.attrib.get("r", "")))
        if col_idx >= 0:
            while len(cells) <= col_idx:
                cells.append("")
            cells[col_idx] = val
        else:
            cells.append(val)
    return cells


def extract_xlsx_text(path: Path) -> str:
    """Trích xuất văn bản từng trang tính trong `.xlsx` bằng thư viện chuẩn Python."""
    sections: list[str] = []
    with zipfile.ZipFile(path, "r") as zf:
        shared = _read_xlsx_shared_strings(zf)
        for title, sheet_member in _resolve_xlsx_sheets(zf):
            root = _safe_parse_docx_xml(zf, sheet_member)
            rows = [
                cells
                for row in root.iter()
                if _xml_local(row.tag) == "row" and any(cells := _extract_xlsx_row_cells(row, shared))
            ]
            if rows:
                sections.append(f"[Bảng tính: {title}]\n{_format_md_table(rows)[0]}")
    return "\n\n".join(sections)


def _extract_pdf_raw(mod_name: str, mod: Any, path: Path) -> str:
    if mod_name == "pypdf":
        reader = mod.PdfReader(str(path))
        if getattr(reader, "is_encrypted", False):
            reader.decrypt("")
        return "\n\n".join(p.extract_text() or "" for p in reader.pages).strip()
    if mod_name == "pdfplumber":
        with mod.open(path) as pdf:
            return "\n\n".join(p.extract_text() or "" for p in pdf.pages).strip()
    with mod.open(path) as doc:
        return "\n\n".join(page.get_text() for page in doc).strip()


def _read_pdf_with_module(mod_name: str, mod: Any, path: Path) -> str:
    try:
        return _extract_pdf_raw(mod_name, mod, path)
    except Exception as exc:
        msg = f"Không thể đọc nội dung PDF '{path.name}' ({exc}). Hãy kiểm tra tệp hoặc chuyển sang .txt/.md."
        raise RuntimeError(msg) from exc


def extract_pdf_text(path: Path) -> str:
    """Đọc thô tệp `.pdf` qua thư viện có sẵn (`pypdf`/`pdfplumber`/`fitz`), không đoán tiêu đề."""
    for mod_name in ("pypdf", "pdfplumber", "fitz"):
        try:
            mod: Any = importlib.import_module(mod_name)
        except ImportError:
            continue
        text = _read_pdf_with_module(mod_name, mod, path)
        if not text:
            msg = (
                f"Tệp PDF '{path.name}' không có lớp văn bản (có thể là bản quét ảnh). "
                "Không được coi là đạt 0 lỗi; hãy chuyển sang nhánh vision hoặc OCR trước khi quét."
            )
            raise RuntimeError(msg)
        return text
    msg = (
        f"Không đọc được '{path.name}' vì thiếu thư viện PDF (pypdf, pdfplumber hoặc pymupdf). "
        "Hãy cài 'python -m pip install pypdf' hoặc chuyển tệp PDF bằng pdftotext sang .txt/.md trước khi quét."
    )
    raise RuntimeError(msg)


def extract_input_text_and_meta(
    path: Path | str,
    ignore_cols: set[int] | None = None,
) -> tuple[str, DocxMetadata | dict[str, Any]]:
    """Đọc an toàn tệp đầu vào (`.docx`, `.pptx`, `.xlsx`, `.html`, `.pdf`, `.md`, `.txt`) sang văn bản thô."""
    if str(path) == "-":
        return read_utf8(path, ignore_cols=ignore_cols), {}
    p = Path(path)
    ext = p.suffix.lower()
    if ext == ".docx":
        return extract_docx_text_and_meta(p, ignore_cols=ignore_cols)
    if ext == ".pptx":
        raw = extract_pptx_text(p)
    elif ext in (".html", ".htm"):
        raw = extract_html_text(p)
    elif ext == ".xlsx":
        raw = extract_xlsx_text(p)
    elif ext == ".pdf":
        raw = extract_pdf_text(p)
    else:
        return read_utf8(p, ignore_cols=ignore_cols), {}
    norm = normalize_presentation_chars(raw)
    if ignore_cols:
        norm = filter_markdown_table_columns(norm, ignore_cols)
    return norm, {}


def extract_input_text(path: Path | str, ignore_cols: set[int] | None = None) -> str:
    """Đọc văn bản thô chuẩn hóa từ tệp bất kỳ mà không sửa đổi tệp gốc."""
    return extract_input_text_and_meta(path, ignore_cols=ignore_cols)[0]
