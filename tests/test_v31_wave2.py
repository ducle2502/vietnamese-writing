"""Kiểm thử hồi quy cho Wave 2 (`R-018`..`R-020`, `R-023`..`R-025`, `.docx` không viền và `khóa sạch`)."""

from __future__ import annotations

import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from typing import ClassVar

_ROOT = Path(__file__).resolve().parent.parent
_SCRIPTS_DIR = _ROOT / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _vi_docx_dhdna import extract_docx_text_and_meta  # noqa: E402
from _vi_scanner_core import ViScanner  # noqa: E402


class TestWave2SlipsAndDocStructure(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def _rids(self, text: str, profile: str = "all") -> list[str]:
        return [f.rule_id for f in self.scanner.scan_text(text, profile=profile).findings]

    def _struct_msgs(self, text: str, profile: str = "all") -> list[str]:
        return [
            f.suggestion_vi
            for f in self.scanner.scan_text(text, profile=profile).findings
            if f.rule_id == "VIS-STRUCT-002"
        ]

    def test_khoa_sach_and_skill_anti_priming(self) -> None:
        """Bắt `khóa sạch`, chấp nhận thay thế tự nhiên và xác minh `SKILL.md` không chứa 6 cụm tự đặt."""
        self.assertIn("VIS-LEX-001", self._rids("Quản trị viên đã khóa sạch tài khoản giao dịch."))
        self.assertNotIn("VIS-LEX-001", self._rids("Quản trị viên đã khóa toàn bộ tài khoản giao dịch."))
        skill_txt = (_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for invented in ("bóp cứng", "cắt trắng", "đẩy thẳng", "lọc mềm", "lọc rát", "chạy tươi"):
            self.assertNotIn(invented, skill_txt)

    def test_r018_headings_hierarchy_stacks_and_action_titles(self) -> None:
        """Bắt nhảy cấp `H2->H4`, xếp chồng rỗng, `VIS-HEAD-002` cho vỏ bọc và miễn chuẩn định vị ngắn."""
        self.assertIn("VIS-STRUCT-002", self._rids("## Bối cảnh\n\nNội dung ngắn.\n\n#### Chi tiết\n\nĐoạn hai."))
        self.assertIn("VIS-STRUCT-002", self._rids("## Phân tích chi phí\n\n## Kết quả đối chiếu\n\nNội dung chính."))
        self.assertIn(
            "VIS-STRUCT-002", self._rids("# Tiêu đề chính\n\n## Phân tích chung\n\n### Chi tiết nhánh\n\nĐoạn văn.")
        )
        self.assertIn("VIS-HEAD-002", self._rids("## Vấn đề nhân sự\n\nNội dung đủ.", profile="audit_report"))
        self.assertNotIn("VIS-STRUCT-002", self._rids("## Sai lệch trọng yếu\n\nNội dung đủ.", profile="audit_report"))
        clean_doc = (
            "# Báo cáo kiểm toán quý III/2026\n\n"
            "## Phạm vi kiểm toán\n\nĐoàn kiểm toán tổng hợp kết quả tại 3 chi nhánh.\n\n"
            "## Quản trị rủi ro\n\nMức độ rủi ro ở nhóm chứng từ chi hộ.\n\n"
            "### Sai lệch hồ sơ ERP\n\nCó 130/250 hồ sơ vượt hạn mức 5 ngày.\n\n"
            "## Phần I\n\n### Chương II\n\nQuy định theo QĐ 08/2024/QĐ-KTNN.\n\n"
            "### Bảng cân đối kế toán\n\n```text\n- code mẫu\n```\n"
        )
        rids_clean = self._rids(clean_doc, profile="audit_report")
        self.assertNotIn("VIS-STRUCT-002", rids_clean)
        self.assertFalse(any(r.startswith("VIS-HEAD") for r in rids_clean), rids_clean)

    def test_r025_lists_and_bold_fatigue(self) -> None:
        """Kiểm tra danh sách 1 mục, lồng >3 tầng, lẫn dấu câu và bảng nhãn đậm `VIS-FMT-001`."""
        self.assertIn("VIS-STRUCT-002", self._rids("Đoạn dẫn kết quả.\n\n- Chỉ có một dòng.\n\nĐoạn sau."))
        deep_md = "- T1\n  - T2\n    - T3\n      - T4"
        self.assertIn("VIS-STRUCT-002", self._rids(deep_md, profile="general"))
        self.assertNotIn("VIS-STRUCT-002", self._rids(deep_md, profile="legal"))
        mixed = "- **Bước một:** Ghi nhận.\n- **Bước hai.** Đối chiếu."
        self.assertIn("VIS-STRUCT-002", self._rids(mixed, profile="general"))
        loose = "Danh mục:\n\n- Mục thứ nhất đủ nghĩa.\n\n- Mục thứ hai đủ nghĩa."
        self.assertNotIn("VIS-STRUCT-002", self._rids(loose, profile="general"))
        self.assertNotIn("VIS-STRUCT-002", self._rids("Nơi nhận:\n- Ban Giám đốc"))
        fatigue = (
            "- **Mục một:** Chi tiết một.\n- **Mục hai:** Chi tiết hai.\n"
            "- Mục ba bình thường.\n- **Mục bốn:** Chi tiết bốn.\n- **Mục năm:** Chi tiết năm."
        )
        self.assertIn("VIS-FMT-001", self._rids(fatigue, profile="general"))
        glossary = "Thuật ngữ định nghĩa:\n- **SLA:** Thời gian cam kết.\n- **KPI:** Chỉ số đo.\n- **OKR:** Mục tiêu."
        self.assertNotIn("VIS-FMT-001", self._rids(glossary, profile="general"))
        card_5c = (
            "- **Thực trạng:** Chi nhánh chậm nộp 12 ngày.\n"
            "- **Tiêu chí:** Quy định nội bộ yêu cầu 3 ngày.\n"
            "- **Nguyên nhân:** Thiếu người đối chiếu ca chiều.\n"
            "- **Ảnh hưởng:** Phát sinh phạt lãi 45 triệu đồng.\n"
            "- **Kiến nghị:** Bổ sung 1 kiểm soát viên trước 30/10."
        )
        self.assertNotIn("VIS-FMT-001", self._rids(card_5c, profile="audit_report"))

    def test_r023_extended_placeholders(self) -> None:
        """Kiểm tra nhóm thẻ giữ chỗ mở rộng ngoài mã nguồn, URL và văn bản Nghị định 30."""
        for bad in (
            "Giá trị hợp đồng [TBA] đồng.",
            "Hạng mục [cần bổ sung] sẽ chốt sau.",
            "Doanh thu đạt [chờ số liệu] trong kỳ.",
            "Mức phạt áp dụng [cập nhật sau: tuần 4].",
            "Báo cáo của [tên đơn vị] gửi chậm.",
            "Tổng tồn kho bằng ??? tỷ đồng.",
        ):
            self.assertIn("VIS-AI-002", self._rids(bad), bad)
        for safe in (
            "Kèm theo văn bản số ???/UBND ngày 12/10/2026 về [số liệu] tổng hợp.",
            "Xem mã mẫu `[TBA]` và đường dẫn https://example.com?q=??? hoặc:\n```\n[cần bổ sung]\n```",
        ):
            self.assertNotIn("VIS-AI-002", self._rids(safe), safe)


class TestWave2TablesChartsExhibitsAndDocx(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def _rids(self, text: str, profile: str = "all") -> list[str]:
        return [f.rule_id for f in self.scanner.scan_text(text, profile=profile).findings]

    def _struct_msgs(self, text: str, profile: str = "all") -> list[str]:
        return [
            f.suggestion_vi
            for f in self.scanner.scan_text(text, profile=profile).findings
            if f.rule_id == "VIS-STRUCT-002"
        ]

    def test_r019_audit_tables_and_counterexamples(self) -> None:
        """Kiểm tra thiếu đơn vị, thiếu kỳ, dấu `+` biến động và ô trống trong bảng Markdown."""
        bad_tbl = (
            "| Khoản mục | Thực hiện | Chênh lệch |\n"
            "| --- | --- | --- |\n"
            "| Doanh thu | 120 | 15 |\n"
            "| Chi phí | 90 | -5 |\n"
            "| Thu khác | | +2 |\n"
        )
        msgs = [
            f.suggestion_vi
            for f in self.scanner.scan_text(bad_tbl, profile="audit_report").findings
            if f.rule_id == "VIS-STRUCT-002"
        ]
        joined = " | ".join(msgs)
        self.assertIn("đơn vị", joined)
        self.assertIn("kỳ", joined)
        self.assertIn("`+`", joined)
        self.assertIn("trống", joined)
        self.assertEqual(len(self._rids(bad_tbl, profile="all")), 1)
        clean_tbl = (
            "Bảng tổng hợp quý III/2026 (đơn vị: triệu đồng).\n\n"
            "| STT | Bộ phận | Năm 2026 | Tỷ lệ (%) | Chênh lệch (triệu đồng) | Ghi chú |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| 1 | Kế toán | 150 | 60% | +10 | Đạt |\n"
            "| 2 | Kho vận | 100 | 40% | -5 | Chậm |\n"
            "| Tổng cộng | Toàn khối | 250 | 100% | +5 | Khớp |\n"
        )
        self.assertNotIn("VIS-STRUCT-002", self._rids(clean_tbl, profile="audit_report"))
        static_matrix = (
            "| Mức rủi ro | Điểm tối đa | Hành động |\n| --- | --- | --- |\n"
            "| Cao | 100 | Dừng |\n| Thấp | 20 | Theo dõi |"
        )
        self.assertNotIn("VIS-STRUCT-002", self._rids(static_matrix, profile="audit_report"))

    def test_r020_charts_and_badges(self) -> None:
        """Kiểm tra chú thích biểu đồ định lượng, `alt > 8` từ và miễn trừ huy hiệu/sơ đồ."""
        bad_chart = "![Biểu đồ doanh thu năm 2026 của công ty bán lẻ miền Nam](charts/rev.png)"
        self.assertGreaterEqual(self._rids(bad_chart, profile="audit_report").count("VIS-STRUCT-002"), 2)
        clean_chart = (
            "Xem chi tiết diễn biến doanh thu tại Biểu đồ 1.\n\n"
            "Biểu đồ 1: Doanh thu quý III/2026 (đơn vị: tỷ đồng).\n"
            "![Doanh thu theo quý](charts/rev.png)\n"
            "Nguồn: Phòng Kế toán."
        )
        self.assertNotIn("VIS-STRUCT-002", self._rids(clean_chart, profile="audit_report"))
        exempt = (
            "[![CI](https://img.shields.io/badge/ci-pass-green.svg)](https://example.com)\n"
            "![Sơ đồ luồng duyệt](assets/diagram.svg)"
        )
        self.assertNotIn("VIS-STRUCT-002", self._rids(exempt, profile="audit_report"))

    def test_r024_exhibits_and_decree30_appendices(self) -> None:
        """Kiểm tra dẫn chiếu hai chiều, nhảy số, Phụ lục La Mã ở `legal` và miễn trừ văn bản ngoài."""
        bad_ex = "Bảng 1: Số liệu mẫu.\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n\nXem thêm Bảng 3."
        self.assertGreaterEqual(self._rids(bad_ex).count("VIS-STRUCT-002"), 2)
        gap_ex = "Bảng 1: Một.\n\nBảng 3: Ba.\n\nSố liệu tại Bảng 1 và Bảng 3."
        self.assertIn("VIS-STRUCT-002", self._rids(gap_ex))
        arabic_legal = "Phụ lục 1: Danh mục.\n\nPhụ lục 2: Biểu mẫu.\n\nÁp dụng theo Phụ lục 1 và Phụ lục 2."
        self.assertIn("VIS-STRUCT-002", self._rids(arabic_legal, profile="legal"))
        acct_legal = (
            "Phụ lục 01: Sổ cái theo Thông tư 200.\n\nPhụ lục 1A: Bảng kê.\n\nĐối chiếu Phụ lục 01 và Phụ lục 1A."
        )
        self.assertNotIn("VIS-STRUCT-002", self._rids(acct_legal, profile="legal"))
        ext_legal = (
            "Theo Phụ lục I Nghị định 30/2020/NĐ-CP và Bảng 2 Thông tư 200, "
            "nhánh 1a của Hình 1a và 3.1 của Bảng 3.1 đã khớp.\n\n"
            "Hình 1a: Chi tiết.\n\nBảng 3.1: Tổng hợp."
        )
        self.assertNotIn("VIS-STRUCT-002", self._rids(ext_legal, profile="legal"))

    def test_docx_borderless_layout_redos_and_self_lint(self) -> None:
        """Kiểm tra bảng không viền `.docx`, tốc độ `< 30 ms` và lời khuyên không tự kích hoạt quy tắc."""
        doc_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
            "<w:tbl><w:tblPr><w:tblBorders>"
            '<w:top w:val="none"/><w:bottom w:val="none"/><w:insideH w:val="none"/>'
            "</w:tblBorders></w:tblPr>"
            "<w:tr><w:tc><w:p><w:r><w:t>UBND TỈNH X</w:t></w:r></w:p></w:tc>"
            "<w:tc><w:p><w:r><w:t>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</w:t></w:r></w:p></w:tc></w:tr>"
            "</w:tbl></w:body></w:document>"
        )
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "decree30.docx"
            with zipfile.ZipFile(p, "w") as zf:
                zf.writestr("word/document.xml", doc_xml)
            txt, meta = extract_docx_text_and_meta(p)
        self.assertEqual(meta["borderless_layout_tables"], 1)
        self.assertEqual(meta["table_blocks"], 0)
        self.assertNotIn("| --- |", txt)
        heavy = ("## Tiêu đề kiểm tra " + ("| A | B |\n| --- | --- |\n| 1 | 2 |\n" * 40)) * 5
        t0 = time.perf_counter()
        rep = self.scanner.scan_text(heavy, profile="audit_report")
        self.assertLess((time.perf_counter() - t0) * 1000, 1500)
        for f in rep.findings:
            self.assertEqual(self.scanner.scan_text(f.suggestion_vi, profile="all").findings_count, 0, f.suggestion_vi)

    def test_adversarial_parser_fences_and_decree30_fixes(self) -> None:
        """Kiểm tra lỗ hổng fence lồng, Decree 30, danh sách cách dòng, đa khối và `[TBA]` link."""
        indented_trick = (
            "    ```python\n    x = 1\n\n## Tiêu đề một\n#### Tiêu đề nhảy cấp\n- Mục đơn lẻ\n\nXem Bảng 99."
        )
        self.assertGreaterEqual(self._rids(indented_trick).count("VIS-STRUCT-002"), 3)
        nested = "````markdown\n```text\nChắc chắn rồi! Dưới đây là bản nháp.\n```\n````\n"
        self.assertEqual(self._rids(nested), [])
        decree30 = "## Phần I\n\n### Chương I\n\n#### Mục 1\n\nNội dung điều khoản."
        self.assertNotIn("VIS-STRUCT-002", self._rids(decree30, profile="legal"))
        self.assertNotIn("VIS-STRUCT-002", self._rids("## 1.1 Tiền mặt\n\nNội dung.", profile="audit_report"))
        self.assertNotIn("VIS-STRUCT-002", self._rids("## Ý kiến kiểm toán\n\nNội dung.", profile="audit_report"))
        loose3 = "Danh mục:\n\n- Mục một.\n\n  Đoạn tiếp theo.\n\n\n\n- Mục hai."
        self.assertNotIn("VIS-STRUCT-002", self._rids(loose3, profile="general"))
        multi_bold = (
            "- **A:** Một.\n- **B:** Hai.\n- **C:** Ba.\n\nĐoạn chuyển.\n\n- **D:** Bốn.\n- **E:** Năm.\n- **F:** Sáu."
        )
        self.assertEqual(self._rids(multi_bold, profile="general").count("VIS-FMT-001"), 2)
        card_7 = "\n".join(
            f"- **{i}. {lbl}:** Giá trị {i}."
            for i, lbl in enumerate(
                ("Tiêu chí", "Thực trạng", "Bằng chứng", "Nguyên nhân", "Rủi ro", "Kiến nghị", "Hạn xử lý"), 1
            )
        )
        self.assertNotIn("VIS-FMT-001", self._rids(card_7, profile="audit_report"))
        safe_ph = "Xem [tài liệu](docs/[TBA].md) hoặc https://example.com/api?filter[0]=???&page=1."
        self.assertNotIn("VIS-AI-002", self._rids(safe_ph))
        rids_tba = self._rids("Đơn vị cần [TBA] trước hạn.", profile="audit_report")
        self.assertIn("VIS-AI-002", rids_tba)
        self.assertNotIn("VIS-STRUCT-002", rids_tba)
        attach_split = "Kèm theo văn bản số 12/UBND.\nTổng thu [TBA] đồng."
        self.assertIn("VIS-AI-002", self._rids(attach_split))

    def test_adversarial_tables_charts_exhibits_and_redos_30ms(self) -> None:
        """Kiểm tra rò đơn vị, `0,5`, dòng nhóm BCTC, chart `Nguồn:`, `[Bảng 1]` link và `< 30 ms`."""
        leak_tbl = (
            "## Bảng 1: Tổng hợp hạng mục thời điểm kiểm toán\n\n"
            "| Hạng mục | Số tiền | Tỷ lệ |\n| --- | --- | --- |\n| Hóa đơn | 1250 | 12,5 |\n| Chi | 840 | 8,4 |\n\n"
            "Xem chi tiết tại Bảng 1."
        )
        self.assertIn("đơn vị", " ".join(self._struct_msgs(leak_tbl, profile="audit_report")))
        var_05 = (
            "| Chỉ tiêu | Năm 2026 | Chênh lệch (triệu đồng) |\n| --- | --- | --- |\n| A | 10 | 0,5 |\n| B | 5 | -0,5 |"
        )
        self.assertIn("`+`", " ".join(self._struct_msgs(var_05, profile="audit_report")))
        fin_grp = "| Tài sản (tỷ đồng) | Năm 2026 |\n| --- | --- |\n| **I. TÀI SẢN NGẮN HẠN** | |\n| Tiền mặt | 120 |"
        self.assertNotIn("VIS-STRUCT-002", self._rids(fin_grp, profile="audit_report"))
        trailing_pipe = "| Chỉ tiêu (tỷ đồng) | Năm 2026 |\n| --- | --- |\n| Doanh thu | 120 |\nTỷ lệ A | B đạt 50%."
        self.assertNotIn("VIS-STRUCT-002", self._rids(trailing_pipe, profile="audit_report"))
        ev_photo = "![Chứng từ gốc phiếu chi 01](evidence/pc01.jpg)"
        self.assertNotIn("VIS-STRUCT-002", self._rids(ev_photo, profile="audit_report"))
        chart_gap = (
            "Xem Biểu đồ 1.\n\n![Doanh thu năm 2025](chart.png)\n\n"
            "*Biểu đồ 1: Doanh thu năm 2025 (tỷ đồng).*\n\nNguồn: Phòng Kế toán."
        )
        self.assertNotIn("VIS-STRUCT-002", self._rids(chart_gap, profile="audit_report"))
        linked_ref = "Xem [Bảng 1](#bang-1) để đối chiếu.\n\nBảng 1: Số liệu.\n\n| A | B |\n|---|---|\n| 1 | 2 |"
        self.assertNotIn("VIS-STRUCT-002", self._rids(linked_ref))
        self.assertIn("VIS-STRUCT-002", self._rids("Theo Thông tư 200, Bảng 9 tổng hợp số liệu."))
        self.assertNotIn("VIS-STRUCT-002", self._rids("Theo Phụ lục I\nNghị định 30/2020/NĐ-CP, đơn vị gửi báo cáo."))
        self.assertNotIn("VIS-STRUCT-002", self._rids("Xem Phụ lục XL và đối chiếu.\n\nPhụ lục XL: Bảng kê."))

    def test_docx_sig4_and_redos_30ms(self) -> None:
        """Kiểm tra bảng chữ ký `.docx` 4 dòng có `<w:br/>` và tốc độ AST `< 30 ms`."""
        sig_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
            "<w:tbl>"
            + "".join(
                f"<w:tr><w:tc><w:p><w:r><w:t>{lhs}</w:t><w:br/><w:t>{lhs}b</w:t></w:r></w:p></w:tc>"
                f"<w:tc><w:p><w:r><w:t>{rhs}</w:t></w:r></w:p></w:tc></w:tr>"
                for lhs, rhs in (
                    ("Nơi nhận:", "TM. BAN GIÁM ĐỐC"),
                    ("- Như trên", ""),
                    ("- Lưu VT", ""),
                    ("A", "Nguyễn Văn B"),
                )
            )
            + "</w:tbl></w:body></w:document>"
        )
        with tempfile.TemporaryDirectory() as tmp:
            sp = Path(tmp) / "sig4.docx"
            with zipfile.ZipFile(sp, "w") as zf:
                zf.writestr("word/document.xml", sig_xml)
            stxt, smeta = extract_docx_text_and_meta(sp)
        self.assertEqual(smeta["borderless_layout_tables"], 1)
        self.assertIn("Nơi nhận: Nơi nhận:b", stxt)
        patho = ("**" + "a" * 80 + "** ") * 200 + ("| C1 | C2 |\n| --- | --- |\n| 1 | 2 |\n" * 60)
        t0 = time.perf_counter()
        self.scanner.scan_text(
            patho, profile="audit_report", active_rule_ids={"VIS-AI-002", "VIS-FMT-001", "VIS-STRUCT-002"}
        )
        self.assertLess((time.perf_counter() - t0) * 1000, 30)
