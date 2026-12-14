#!/usr/bin/env python3
"""Kiểm thử bộ quét tiêu đề xác định (`VIS-HEAD-001..003`) và trích xuất đầu vào đa định dạng."""

from __future__ import annotations

import importlib
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from typing import ClassVar
from unittest import mock

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
SCRIPTS_DIR = ROOT / "scripts"
for _dir in (str(SCRIPTS_DIR), str(TESTS_DIR)):
    if _dir not in sys.path:
        sys.path.insert(0, _dir)

from vi_scanner import ViScanner, extract_input_text, main, score_text  # noqa: E402


def _make_docx_bytes(heading_style: str, heading_text: str, body_text: str) -> bytes:
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
        f'<w:p><w:pPr><w:pStyle w:val="{heading_style}"/></w:pPr><w:r><w:t>{heading_text}</w:t></w:r></w:p>'
        f"<w:p><w:r><w:t>{body_text}</w:t></w:r></w:p>"
        "</w:body></w:document>"
    )
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "sample.docx"
        with zipfile.ZipFile(p, "w") as zf:
            zf.writestr("word/document.xml", doc_xml)
        return p.read_bytes()


def _make_pptx_bytes(slide_title: str, body_text: str) -> bytes:
    slide_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        "<p:cSld><p:spTree>"
        '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title"/><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr>'
        f"<p:txBody><a:p><a:r><a:t>{slide_title}</a:t></a:r></a:p></p:txBody></p:sp>"
        '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Body"/><p:nvPr/></p:nvSpPr>'
        f"<p:txBody><a:p><a:r><a:t>{body_text}</a:t></a:r></a:p></p:txBody></p:sp>"
        "</p:spTree></p:cSld></p:sld>"
    )
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "sample.pptx"
        with zipfile.ZipFile(p, "w") as zf:
            zf.writestr("ppt/slides/slide1.xml", slide_xml)
        return p.read_bytes()


def _make_pptx_complex_bytes() -> bytes:
    pres = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<p:sldIdLst><p:sldId id="256" r:id="rId2"/><p:sldId id="257" r:id="rId1"/></p:sldIdLst></p:presentation>'
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Target="/ppt/slides/slide1.xml"/>'
        '<Relationship Id="rId2" Target="slides/slide2.xml"/></Relationships>'
    )
    s2 = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">'
        "<p:cSld><p:spTree><mc:AlternateContent><mc:Choice>"
        '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title 1"/><p:nvPr><p:ph/></p:nvPr></p:nvSpPr>'
        "<p:txBody><a:p><a:r><a:t>Chỉ tiêu mở đầu</a:t></a:r></a:p></p:txBody></p:sp>"
        "</mc:Choice><mc:Fallback>"
        '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Title 1"/><p:nvPr><p:ph/></p:nvPr></p:nvSpPr>'
        "<p:txBody><a:p><a:r><a:t>Bản fallback phải bỏ</a:t></a:r></a:p></p:txBody></p:sp>"
        "</mc:Fallback></mc:AlternateContent>"
        "<p:tbl><a:tbl><a:tr>"
        "<a:tc><a:txBody><a:p><a:r><a:t>Dòng</a:t></a:r></a:p><a:p><a:r><a:t>một</a:t></a:r></a:p></a:txBody></a:tc>"
        "<a:tc><a:txBody><a:p/></a:txBody></a:tc>"
        "<a:tc><a:txBody><a:p><a:r><a:t>Cột ba</a:t></a:r></a:p></a:txBody></a:tc>"
        "</a:tr></a:tbl></p:tbl></p:spTree></p:cSld></p:sld>"
    )
    s1 = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld><p:spTree>'
        '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Body"/><p:nvPr/></p:nvSpPr>'
        "<p:txBody><a:p><a:r><a:t>Slide đứng sau</a:t></a:r></a:p></p:txBody></p:sp>"
        "</p:spTree></p:cSld></p:sld>"
    )
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "complex.pptx"
        with zipfile.ZipFile(p, "w") as zf:
            zf.writestr("ppt/presentation.xml", pres)
            zf.writestr("ppt/_rels/presentation.xml.rels", rels)
            zf.writestr("ppt/slides/slide1.xml", s1)
            zf.writestr("ppt/slides/slide2.xml", s2)
        return p.read_bytes()


def _make_xlsx_bytes(sheet_name: str, shared_label: str, inline_val: str, target_attr: str) -> bytes:
    wb = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<sheets><sheet name="{sheet_name}" sheetId="1" r:id="rId1"/></sheets></workbook>'
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Target="{target_attr}"/></Relationships>'
    )
    sst = f'<?xml version="1.0" encoding="UTF-8"?><sst><si><t>{shared_label}</t><rPh><t>ruby_skip</t></rPh></si></sst>'
    sheet = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<worksheet><sheetData><row r="1">'
        '<c r="A1" t="s"><v>0</v></c>'
        '<c r="C1" t="b"><v>1</v></c>'
        f'<c r="D1" t="inlineStr"><is><t>{inline_val}</t></is></c>'
        "</row></sheetData></worksheet>"
    )
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "sample.xlsx"
        with zipfile.ZipFile(p, "w") as zf:
            zf.writestr("xl/workbook.xml", wb)
            zf.writestr("xl/_rels/workbook.xml.rels", rels)
            zf.writestr("xl/sharedStrings.xml", sst)
            zf.writestr("xl/worksheets/sheet1.xml", sheet)
        return p.read_bytes()


class TestHeadingRulesAndInputExtraction(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def _head_hits(self, text: str, profile: str = "all") -> dict[str, str]:
        rep = self.scanner.scan_text(text, profile=profile)
        return {f.rule_id: f.severity for f in rep.findings if f.rule_id.startswith("VIS-HEAD-")}

    def test_required_bad_headings_trigger_expected_rules(self) -> None:
        """5 tiêu đề sai chuẩn trong đặc tả phải bị bắt đúng mã lỗi và mức độ."""
        cases = (
            (
                "## Tổng hợp kiến trúc kế hoạch và đối chiếu chỉ tiêu nền ngày 10/12/2026",
                {"VIS-HEAD-001": "error", "VIS-HEAD-002": "warning", "VIS-HEAD-003": "warning"},
            ),
            (
                "## Sai lệch kiểm soát và phân tích nguyên nhân trên thiết kế kế hoạch",
                {"VIS-HEAD-001": "error", "VIS-HEAD-002": "warning", "VIS-HEAD-003": "warning"},
            ),
            (
                "### Kết quả kiểm tra và sai lệch trọng yếu",
                {"VIS-HEAD-001": "error", "VIS-HEAD-002": "warning", "VIS-HEAD-003": "warning"},
            ),
            (
                "## Trí tuệ nhân tạo trong tài chính: Một cái nhìn toàn diện về cơ hội và thách thức",
                {"VIS-HEAD-001": "error", "VIS-HEAD-002": "warning", "VIS-HEAD-003": "warning"},
            ),
            (
                "## Chi phí nhân sự, hạ tầng máy chủ, bản quyền phần mềm quý 4",
                {"VIS-HEAD-001": "error", "VIS-HEAD-003": "warning"},
            ),
        )
        for heading, expected in cases:
            doc = f"{heading}\n\nĐoạn nội dung kiểm thử đạt chuẩn."
            with self.subTest(heading=heading):
                self.assertEqual(self._head_hits(doc, profile="audit_report"), expected)
                self.assertEqual(self._head_hits(doc, profile="all"), expected)
                rep = self.scanner.scan_text(doc, profile="all")
                for f in rep.findings:
                    if f.rule_id.startswith("VIS-HEAD-"):
                        self.assertEqual(self.scanner.scan_text(f.suggestion_vi, profile="all").findings, [])

        warn_len = self._head_hits("## Bảy từ ghép thành tiêu đề dài\n\nNội dung.")
        self.assertEqual(warn_len.get("VIS-HEAD-001"), "warning")

    def test_required_good_headings_proper_nouns_fences_and_profiles(self) -> None:
        """5 tiêu đề chuẩn, tên riêng, mã văn bản, code fence, văn xuôi thường và marketing không báo nhầm."""
        clean_headings = (
            "## Chỉ tiêu 10/12/2026",
            "## Sai lệch của kế hoạch",
            "## Sai lệch trọng yếu",
            "### 2.1. Kiểm soát nội bộ",
            "## Bộ Kế hoạch và Đầu tư",
            "## Phần 1: Chỉ tiêu 83/2025/TT-NHNN",
            "## **Rủi ro** [`ERP`](docs/erp.md)",
        )
        for heading in clean_headings:
            with self.subTest(heading=heading):
                self.assertEqual(self._head_hits(f"{heading}\n\nĐoạn nội dung sạch.", profile="all"), {})
                self.assertEqual(self._head_hits(f"{heading}\n\nĐoạn nội dung sạch.", profile="audit_report"), {})

        fenced_doc = (
            "```python\n# Tổng hợp kiến trúc kế hoạch và đối chiếu chỉ tiêu nền ngày 10/12/2026\nx = 1\n```\n\n"
            "~~~bash\n# Chi phí nhân sự, hạ tầng máy chủ, bản quyền phần mềm quý 4\n~~~\n"
        )
        self.assertEqual(self._head_hits(fenced_doc, profile="all"), {})
        prose = "Báo cáo tổng hợp kết quả kiểm tra và đối chiếu số liệu ngày 10/12/2026 tại chi nhánh."
        self.assertEqual(self._head_hits(prose, profile="all"), {})

        how_to = "## Hướng dẫn kiểm tra và tối ưu hóa máy chủ nội bộ trong năm 2026\n\nNội dung bài viết."
        for prof in ("marketing", "social_media", "translation"):
            self.assertEqual(self._head_hits(how_to, profile=prof), {})

    def test_adversarial_heading_unicode_bypasses_and_fps(self) -> None:
        """Khử mọi đường lách Unicode/HTML/số đếm và chặn báo động giả từ phản biện."""
        must_hit = (
            ("## Tối ưu hoá hệ thống", "VIS-HEAD-002"),
            ("## Chuẩn hoá quy trình", "VIS-HEAD-002"),
            ("## Tổng\u200bhợp số liệu", "VIS-HEAD-002"),
            ("## <span>Tổng</span> hợp số liệu", "VIS-HEAD-002"),
            ("## Thu/Chi/Vay/Trả/Lãi/Lỗ/Nợ/Quỹ", "VIS-HEAD-001"),
            ("## 7 bước kiểm soát nội bộ mới", "VIS-HEAD-001"),
            ("## 2026: Mục tiêu quý 4", "VIS-HEAD-003"),
            ("## Viện A1 và B1 khi cần", "VIS-HEAD-003"),
            ("## Bộ Tiêu chí và Đánh giá nội bộ", "VIS-HEAD-003"),
        )
        for heading, code in must_hit:
            with self.subTest(bad=heading):
                self.assertIn(code, self._head_hits(f"{heading}\n\nNội dung.", profile="all"))

        must_pass = (
            "## Chương 1 — Quy định chung",
            "## Điều vi phạm",
            "## Tự do thương mại",
            "## Lý do từ chối",
            "## Hỏi và đáp",
            "## Cơ chế xử lý sự cố",
            "## 10:30 Họp giao ban",
            "## Tỷ lệ 1:2",
            "## Tham số `--do` trong CLI",
            "## Ký hiệu `:` trong YAML",
            "## Hàm `tổng hợp` trong SQL",
            "## [Hàm `foo`](https://example.com/a(b)/tổng-hợp-và-phân-tích)",
        )
        for heading in must_pass:
            with self.subTest(clean=heading):
                self.assertEqual(self._head_hits(f"{heading}\n\nNội dung sạch.", profile="all"), {})

        t0 = time.perf_counter()
        self.assertEqual(self._head_hits("## Chỉ tiêu 2026\n\n" + ("Đơn vị đạt 95% kế hoạch. " * 9000)), {})
        self.assertLess(time.perf_counter() - t0, 1.0)


class TestInputDocExtraction(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def _head_hits(self, text: str, profile: str = "all") -> dict[str, str]:
        rep = self.scanner.scan_text(text, profile=profile)
        return {f.rule_id: f.severity for f in rep.findings if f.rule_id.startswith("VIS-HEAD-")}

    def test_docx_and_pptx_extraction(self) -> None:
        """Bộ trích xuất giữ cấu trúc `#`, thứ tự slide, bảng và bỏ fallback `<mc:AlternateContent>`."""
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            docx_bad = tdir / "bad.docx"
            raw_docx = _make_docx_bytes(
                "Heading2",
                "Tổng hợp kiến trúc kế hoạch và đối chiếu chỉ tiêu nền ngày 10/12/2026",
                "Chi nhánh đã đối chiếu 120 chứng từ.",
            )
            docx_bad.write_bytes(raw_docx)
            extracted_docx = extract_input_text(docx_bad)
            self.assertEqual(
                self._head_hits(extracted_docx, profile="all"),
                {"VIS-HEAD-001": "error", "VIS-HEAD-002": "warning", "VIS-HEAD-003": "warning"},
            )
            self.assertEqual(docx_bad.read_bytes(), raw_docx)

            docx_title = tdir / "title.docx"
            docx_title.write_bytes(_make_docx_bytes("Title", "Chỉ tiêu 10/12/2026", "Nội dung ngắn gọn."))
            self.assertTrue(extract_input_text(docx_title).startswith("# Chỉ tiêu 10/12/2026"))

            pptx_p = tdir / "deck.pptx"
            pptx_p.write_bytes(_make_pptx_bytes("Kết quả kiểm tra và sai lệch trọng yếu", "Số liệu quý IV."))
            self.assertIn("VIS-HEAD-001", self._head_hits(extract_input_text(pptx_p), profile="all"))

            pptx_complex = tdir / "complex.pptx"
            pptx_complex.write_bytes(_make_pptx_complex_bytes())
            ext_complex = extract_input_text(pptx_complex)
            self.assertTrue(ext_complex.startswith("## Chỉ tiêu mở đầu"))
            self.assertNotIn("fallback", ext_complex)
            self.assertIn("| Dòng một |  | Cột ba |", ext_complex)
            self.assertLess(ext_complex.index("Chỉ tiêu mở đầu"), ext_complex.index("Slide đứng sau"))

    def test_xlsx_html_and_xml_safety_extraction(self) -> None:
        """Bộ trích xuất xử lý `.xlsx`/`.html` đúng bảng/encoding và chặn XXE hoặc XML hỏng."""
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            xlsx_p = tdir / "sheet.xlsx"
            xlsx_p.write_bytes(
                _make_xlsx_bytes("Chỉ tiêu 2026", "Phân tích và tổng hợp", "120", "/xl/worksheets/sheet1.xml")
            )
            ext_xlsx = extract_input_text(xlsx_p)
            self.assertIn("[Bảng tính: Chỉ tiêu 2026]", ext_xlsx)
            self.assertNotIn("ruby_skip", ext_xlsx)
            self.assertIn("| Phân tích và tổng hợp |  | TRUE | 120 |", ext_xlsx)
            self.assertEqual(self._head_hits(ext_xlsx, profile="all"), {})

            html_p = tdir / "clean.html"
            html_p.write_bytes(
                (
                    '<html><head><meta charset="windows-1258">'
                    "<title>Tiêu \u0111ê\u0300 bo\u0309 qua</title></head><body>"
                    "<script><h2>Tô\u0309ng hơ\u0323p</h2></script><svg><text>SVG</text></svg>"
                    "<h2>Chi\u0309 tiêu 10/12/2026</h2>"
                    "<table><tr><td><p>Cô\u0323t 1</p></td><td>Cô\u0323t 2</td></tr></table></body></html>"
                ).encode("cp1258")
            )
            ext_html = extract_input_text(html_p)
            self.assertNotIn("Tiêu đề bỏ qua", ext_html)
            self.assertNotIn("SVG", ext_html)
            self.assertIn("| Cột 1 | Cột 2 |", ext_html)
            self.assertEqual(self._head_hits(ext_html, profile="all"), {})

            bad_pptx = tdir / "xxe.pptx"
            with zipfile.ZipFile(bad_pptx, "w") as zf:
                zf.writestr("ppt/slides/slide1.xml", '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY x "1">]><a/>')
            with self.assertRaises(ValueError):
                extract_input_text(bad_pptx)

            corrupt_pptx = tdir / "corrupt.pptx"
            with zipfile.ZipFile(corrupt_pptx, "w") as zf:
                zf.writestr("ppt/slides/slide1.xml", "<broken>")
            self.assertEqual(main(["scan", str(corrupt_pptx)]), 2)

    def test_pdf_edges_cli_default_and_score_c7_isolation(self) -> None:
        """PDF thiếu thư viện/rỗng/lỗi đều trả mã 2; CLI mặc định bắt `VIS-HEAD-*`; C7 không tính `VIS-HEAD-*`."""
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            pdf_p = tdir / "sample.pdf"
            pdf_p.write_bytes(b"%PDF-1.4\n")
            orig_import = importlib.import_module

            def _blocked(name: str) -> object:
                if name in ("pypdf", "pdfplumber", "fitz"):
                    raise ModuleNotFoundError(name)
                return orig_import(name)

            with mock.patch("importlib.import_module", side_effect=_blocked):
                with self.assertRaisesRegex(RuntimeError, "pypdf"):
                    extract_input_text(pdf_p)
                self.assertEqual(main(["scan", str(pdf_p)]), 2)

            fake_mod = mock.Mock()
            fake_reader = mock.Mock(is_encrypted=False, pages=[mock.Mock(extract_text=mock.Mock(return_value=""))])
            fake_mod.PdfReader.return_value = fake_reader
            with mock.patch(
                "importlib.import_module", side_effect=lambda n: fake_mod if n == "pypdf" else orig_import(n)
            ):
                with self.assertRaisesRegex(RuntimeError, "vision"):
                    extract_input_text(pdf_p)
                self.assertEqual(main(["scan", str(pdf_p)]), 2)

            fake_mod.PdfReader.side_effect = OSError("bad pdf")
            with mock.patch(
                "importlib.import_module", side_effect=lambda n: fake_mod if n == "pypdf" else orig_import(n)
            ):
                self.assertEqual(main(["scan", str(pdf_p)]), 2)

            md_bad = tdir / "bad.md"
            md_bad.write_text("## Kết quả kiểm tra và sai lệch trọng yếu\n\nNội dung đạt chuẩn.", encoding="utf-8")
            self.assertEqual(main(["scan", str(md_bad), "--fail-on", "error"]), 1)

        sc = score_text(
            "## Kết quả kiểm tra và sai lệch trọng yếu\n\nDoanh thu đạt 120 tỷ đồng ngày 10/12/2026.",
            audience="executive",
        )
        c7 = next(item for item in sc["criteria"] if item["id"] == "C7")
        self.assertIn("(0 lỗi)", c7["measured"])

    def test_nominalizer_su_viec_and_c4a_score_penalty(self) -> None:
        """Chỉ bắt `sự`/`việc` ở vị trí danh từ hóa và trừ điểm `VIS-HEAD-*` cảnh báo vào `C4a`."""
        clean_su_viec = (
            "## Báo cáo thời sự",
            "## Chương trình nghị sự",
            "## Lịch sử quân sự",
            "## Quản lý sự vụ",
            "## Hồ sơ dân sự",
            "## Vụ án hình sự",
            "## Tiến độ công việc",
            "## Chi phí sự kiện",
            "## Sự cố hệ thống",
            "## Việc làm thời vụ",
        )
        for h in clean_su_viec:
            with self.subTest(clean=h):
                self.assertEqual(self._head_hits(f"{h}\n\nĐơn vị ghi nhận 10 hồ sơ.", profile="all"), {})

        bad_su_viec = (
            "## Việc triển khai hệ thống",
            "## Sự biến động tỷ giá",
            "## Về việc điều chỉnh hạn mức",
            "## Quy định đối với việc cấp phép",
            "## Tác động của sự chậm trễ",
        )
        for h in bad_su_viec:
            with self.subTest(bad=h):
                self.assertIn("VIS-HEAD-002", self._head_hits(f"{h}\n\nNội dung.", profile="all"))

        doc = "## Phân tích và đánh giá\n\nĐơn vị kiểm tra 120 hồ sơ trong quý IV năm 2026 và ghi nhận 3 ngoại lệ."
        sc = score_text(doc, audience="general")
        self.assertTrue(sc["scan_gate"]["passed"])
        c4a = next(item for item in sc["criteria"] if item["id"] == "C4a")
        c7 = next(item for item in sc["criteria"] if item["id"] == "C7")
        self.assertIsNotNone(c4a["ratio"])
        assert c4a["ratio"] is not None
        self.assertLess(c4a["ratio"], 1.0)
        self.assertIn("VIS-HEAD-*", " ".join(c4a["notes"]))
        self.assertIn("lỗi tiêu đề", c4a["measured"])
        self.assertLess(sc["auto_score"]["earned"], sc["auto_score"]["max_possible"])
        self.assertIn("(0 lỗi)", c7["measured"])

    def test_docx_custom_styles_and_outline_lvl(self) -> None:
        """Trích xuất `.docx` nhận diện style tùy biến kế thừa `Heading1`, chống vòng lặp và đọc `outlineLvl`."""
        styles_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:style w:type="paragraph" w:styleId="TieuDeChinh">'
            '<w:name w:val="Tiêu đề chính"/><w:basedOn w:val="Heading1"/></w:style>'
            '<w:style w:type="paragraph" w:styleId="TieuDeCapMot">'
            '<w:name w:val="Cấp một nội bộ"/><w:basedOn w:val="TieuDeChinh"/></w:style>'
            '<w:style w:type="paragraph" w:styleId="LoopA"><w:basedOn w:val="LoopB"/></w:style>'
            '<w:style w:type="paragraph" w:styleId="LoopB"><w:basedOn w:val="LoopA"/></w:style>'
            "</w:styles>"
        )
        doc_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
            '<w:p><w:pPr><w:pStyle w:val="TieuDeCapMot"/></w:pPr>'
            "<w:r><w:t>Tổng hợp kiến trúc kế hoạch và đối chiếu chỉ tiêu nền ngày 10/12/2026</w:t></w:r></w:p>"
            '<w:p><w:pPr><w:pStyle w:val="VanBanThuong"/><w:outlineLvl w:val="1"/></w:pPr>'
            "<w:r><w:t>Sai lệch kiểm soát và phân tích nguyên nhân trên thiết kế kế hoạch</w:t></w:r></w:p>"
            '<w:p><w:pPr><w:pStyle w:val="LoopA"/></w:pPr><w:r><w:t>Đoạn vòng lặp bình thường.</w:t></w:r></w:p>'
            '<w:p><w:pPr><w:outlineLvl w:val="9"/></w:pPr><w:r><w:t>Đoạn cấp chín.</w:t></w:r></w:p>'
            "</w:body></w:document>"
        )
        with tempfile.TemporaryDirectory() as tmp:
            docx_p = Path(tmp) / "custom_styles.docx"
            with zipfile.ZipFile(docx_p, "w") as zf:
                zf.writestr("word/styles.xml", styles_xml)
                zf.writestr("word/document.xml", doc_xml)
            text = extract_input_text(docx_p)
            self.assertIn("# Tổng hợp kiến trúc kế hoạch", text)
            self.assertIn("## Sai lệch kiểm soát", text)
            self.assertIn("\n\nĐoạn vòng lặp bình thường.\n\nĐoạn cấp chín.", text)
            self.assertEqual(
                self._head_hits(text, profile="all"),
                {"VIS-HEAD-001": "error", "VIS-HEAD-002": "warning", "VIS-HEAD-003": "warning"},
            )


if __name__ == "__main__":
    unittest.main()
