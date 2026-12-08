#!/usr/bin/env python3
"""Kiểm thử bản vá v3.1.1: chuẩn hóa ký tự ẩn, mã nội bộ mặc định chặn, vết `~~...~~` và `NOTICE`."""

from __future__ import annotations

import ast
import contextlib
import io
import json
import sys
import tempfile
import time
import tomllib
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from _vi_extra_rules import append_public_opaque_findings  # noqa: E402
from _vi_masker import build_scan_buffer, filter_markdown_table_columns, make_finding  # noqa: E402
from _vi_text_norm import check_opaque_internal_codes, normalize_presentation_chars, row_cell_spans  # noqa: E402
from vi_scanner import (  # noqa: E402
    SemanticMasker,
    ViScanner,
    count_vi_syllables,
    detect_thin_paragraphs,
    main,
    parse_code_allowlist,
    score_text,
    verify_text,
)


class TestV311NormAndDrafts(unittest.TestCase):
    def setUp(self) -> None:
        self.scanner = ViScanner()

    def test_presentation_chars_scan_and_verify(self) -> None:
        """Ký tự ẩn Word/PDF chuẩn hóa đồng bộ ở scan và verify, vẫn bảo toàn vùng mã nguồn."""
        dirty = "Hệ thống chặn\xa0cứng mã WP\u201104 với tỷ lệ 50\xa0% và giữ dấu ’này’."
        hits = {(f.rule_id, f.matched_text) for f in self.scanner.scan_text(dirty, profile="all").findings}
        self.assertIn(("VIS-LEX-001", "chặn cứng"), hits)
        self.assertIn(("VIS-STRUCT-004", "WP-04"), hits)
        self.assertTrue(any(rid == "VIS-STRUCT-002" for rid, _ in hits))

        before = "Phương án này có\xa0thể giảm 15% theo NĐ\u2011CP nếu nhóm l’équipe xử lý đúng hạn."
        after = "Phương án này có thể giảm 15% theo NĐ-CP nếu nhóm l'équipe xử lý đúng hạn."
        self.assertTrue(verify_text(before, after)["passed"])
        ok_safety, errs = SemanticMasker.validate_rewrite_safety(before, after, strict_negations_and_modals=True)
        self.assertTrue(ok_safety, errs)

        code_before = "```python\nx = 'a\xa0b'\n```\nKết luận đạt 15%."
        code_after = "```python\nx = 'a b'\n```\nKết luận đạt 15%."
        rep_code = verify_text(code_before, code_after)
        self.assertFalse(rep_code["passed"])
        self.assertIn("code_blocks", rep_code["changes"])

        inline_before = "Giữ nguyên `a\u2011b` trong mã và xử lý 15% theo NĐ\u2011CP."
        inline_after = "Giữ nguyên `a-b` trong mã và xử lý 15% theo NĐ-CP."
        self.assertFalse(verify_text(inline_before, inline_after)["passed"])

        tilde_before = "~~~\nx\xa0y — l’audit\n~~~\nBáo cáo đạt 15%."
        self.assertEqual(normalize_presentation_chars(tilde_before), tilde_before)
        self.assertFalse(verify_text(tilde_before, tilde_before.replace("\xa0", " "))["passed"])

        fm_doc = "---\ntitle: Báo\xa0cáo\n---\nKết luận đạt 15%."
        self.assertEqual(normalize_presentation_chars(fm_doc), fm_doc)
        self.assertFalse(verify_text(fm_doc, fm_doc.replace("\xa0", " "))["passed"])
        unclosed = "Báo cáo giữ dấu ` và nguyên văn ``a\xa0b`` cùng 15\xa0%."
        self.assertEqual(
            normalize_presentation_chars(unclosed), "Báo cáo giữ dấu ` và nguyên văn ``a\xa0b`` cùng 15 %."
        )
        self.assertEqual(count_vi_syllables("Bản tin 2025\u20112026."), count_vi_syllables("Bản tin 2025-2026."))

    def test_presentation_chars_quotes_thin_and_score(self) -> None:
        """Giữ ngoặc kép cong khi chuẩn hóa (`mask_quotes=True` an toàn) và đồng bộ mật độ dữ kiện."""
        quoted = "Báo cáo ghi “cảnh báo thông minh quá mức” trong biên bản ngày 15/10/2026."
        self.assertEqual(normalize_presentation_chars(quoted), quoted)
        self.assertNotIn("“", SemanticMasker.mask_code_and_quotes(quoted, mask_quotes=True))
        self.assertTrue(verify_text(quoted, quoted)["passed"])
        self.assertEqual(
            [f for f in self.scanner.scan_text(quoted, profile="all").findings if f.rule_id == "VIS-CLICHE-002"], []
        )
        scare_quotes = "Hệ thống gồm “tính năng”, “quy trình”, “công cụ” cần rà soát ngày 15/10/2026."
        self.assertIn(
            "VIS-STRUCT-002", [f.rule_id for f in self.scanner.scan_text(scare_quotes, profile="all").findings]
        )

        para_hidden = (
            "Quý 3/2026, doanh thu đạt 148\xa0tỷ\xa0đồng theo NĐ\u2011CP và tăng 8,2% so với cùng kỳ "
            "nhờ chi nhánh Hà Nội thu hồi công nợ đúng hạn đề ra trước ngày 30/09/2026."
        )
        para_plain = para_hidden.replace("\xa0", " ").replace("\u2011", "-")
        self.assertEqual(detect_thin_paragraphs(para_hidden), detect_thin_paragraphs(para_plain))
        sc_hid = score_text(para_hidden, audience="executive")
        sc_pln = score_text(para_plain, audience="executive")
        self.assertEqual(sc_hid["auto_score"]["facts_count"], sc_pln["auto_score"]["facts_count"])

    def test_strikethrough_draft_detection_and_exclusions(self) -> None:
        """Gắn cờ `~~...~~` trong văn xuôi, không che lỗi bên trong và bỏ qua vùng mã nguồn."""
        draft = "Báo cáo ghi nhận ~~cần chỉnh lại đoạn này~~ và doanh thu đạt 128 tỷ đồng."
        rep_only = self.scanner.scan_text(draft, profile="all", active_rule_ids={"VIS-STRUCT-004"})
        self.assertEqual([f.matched_text for f in rep_only.findings], ["~~cần chỉnh lại đoạn này~~"])

        wrapped = 'Thử nghiệm ~~`old_code`~~, ~~x https://example.com~~ và ~~"trích dẫn dài hơn mười hai ký tự"~~.'
        self.assertEqual(
            len(self.scanner.scan_text(wrapped, profile="all", active_rule_ids={"VIS-STRUCT-004"}).findings), 3
        )

        sc_bypass = score_text("Doanh thu đạt 128 tỷ đồng. ~~Giải pháp — hoàn toàn tuyệt đối.~~", audience="general")
        self.assertFalse(sc_bypass["scan_gate"]["passed"])
        self.assertIn("VIS-FMT-003", sc_bypass["scan_gate"]["error_rule_ids"])
        self.assertIn("VIS-CLICHE-003", sc_bypass["scan_gate"]["error_rule_ids"])

        clean_exclusions = (
            "Số liệu tăng ~15%, giữ nguyên `~~nháp~~`, ``~~kép~~``, `a ~~b` và `c~~ d`, ~~ a ~~, ~~~, ~~~~.\n\n"
            "<!-- ~~comment~~ --> <code>~~code~~</code> <kbd>~~kbd~~</kbd> [tài liệu](https://example.com/~~draft~~) "
            "và https://example.com/~~draft~~.\n\n"
            "```text\n├── docs/  # ~~ghi chú~~\n~~khối mã backtick~~\n```\n\n~~~\n~~khối mã tilde~~\n~~~\n"
        )
        self.assertEqual(
            self.scanner.scan_text(clean_exclusions, profile="all", active_rule_ids={"VIS-STRUCT-004"}).findings, []
        )

        rep_mm = self.scanner.scan_text("Kết luận đạt 15% ngày 01/10/2026.", profile="audit_report")
        rep_mm.next_step = "BƯỚC 2"
        self.scanner.prepend_docx_title_mismatch(rep_mm, "Kết luận đạt 15%.", "Title", "Lệch tiêu đề")
        self.assertIsNone(rep_mm.next_step)


class TestV311OpaqueGuardAndPackaging(unittest.TestCase):
    def setUp(self) -> None:
        self.scanner = ViScanner()

    def test_opaque_codes_fail_closed_and_scopes(self) -> None:
        """Mặc định chặn mọi mã Tier A/B (kể cả chú giải và cột Mã/ID) ở all, audit_report, executive, public."""
        doc = (
            "## Quy ước ký hiệu HS-04\n\n- HS-4: Biên bản kiểm tra.\n\n"
            "Hồ sơ (HS-04) nêu KT_0012, DA-KT-03, YC-12A, HS-04/2026, ĐX-04, API-04, SQL-12, BC02, HS04 "
            "và VIS-STRUCT-002.\n\n"
            "| Mã | ID | Số hiệu | Ký hiệu | Nội dung |\n| --- | --- | --- | --- | --- |\n"
            "| HS-99 | KT-88 | YC_08 | AB09 | Đã xử lý đúng hạn ngày 15/10/2026 |\n"
        )
        expected = {
            w
            for g in (
                "HS-04 HS-4 KT_0012 DA-KT-03 YC-12A ĐX-04 API-04 SQL-12",
                "BC02 HS04 VIS-STRUCT-002 HS-99 KT-88 YC_08 AB09",
            )
            for w in g.split()
        }
        for prof in ("all", "audit_report"):
            rep = self.scanner.scan_text(doc, profile=prof)
            hits = [f for f in rep.findings if f.rule_id == "VIS-STRUCT-002" and f.matched_text in expected]
            self.assertEqual({f.matched_text for f in hits}, expected, prof)
            self.assertTrue(
                all("--allow-codes" in f.suggestion_vi and "--ignore-table-cols" in f.suggestion_vi for f in hits)
            )

        pipeless = "Mã | Nội dung\n--- | ---\nKT-12 | Hoàn tất kiểm tra ngày 15/10/2026.\n"
        self.assertIn("KT-12", {f.matched_text for f in self.scanner.scan_text(pipeless, profile="all").findings})

        for aud in ("executive", "public"):
            self.assertGreaterEqual(
                score_text("Xem hồ sơ (HS-04) và bảng BC02 ngày 15/10/2026.", audience=aud)["scan_gate"][
                    "warning_count"
                ],
                2,
            )
        for quiet_prof in ("general", "academic"):
            self.assertEqual(
                [
                    f
                    for f in self.scanner.scan_text("Xem KT-12 và HS04 ngày 15/10/2026.", profile=quiet_prof).findings
                    if f.rule_id == "VIS-STRUCT-002"
                ],
                [],
            )
        self.assertEqual(
            score_text("Xem KT-12 và BC02 ngày 15/10/2026.", audience="technical")["scan_gate"]["warning_count"], 0
        )
        with self.assertRaises(TypeError):
            score_text("Nội dung đạt 15% ngày 15/10/2026.", unknown_kw=1)

    def test_opaque_codes_allowlist_and_cli_parity(self) -> None:
        """Chỉ miễn khi truyền tường minh --allow-codes/--allow-code-prefixes/--ignore-table-cols trên scan và score."""
        allow = parse_code_allowlist(allow_codes="BC02,KT_0012", allow_code_prefixes="HS,DA-KT")
        mixed = (
            "Hồ sơ HS-04, HS04, DA-KT-03, BC02, KT_0012 đã xử lý, nhưng HSX-04 và XY-99 chưa được phép.\n\n"
            "| Mã | Ghi chú |\n| --- | --- |\n| ZZ-01 | Chậm đối chiếu ngày 15/10/2026 |\n"
        )
        rep = self.scanner.scan_text(mixed, profile="audit_report", ignore_cols={1}, code_allowlist=allow)
        self.assertEqual({f.matched_text for f in rep.findings if f.rule_id == "VIS-STRUCT-002"}, {"HSX-04", "XY-99"})

        pipeless = "Mã | Ghi chú\n--- | ---\nHS-04 | Đã kiểm tra KT-12 ngày 15/10/2026.\n"
        rep_col1 = self.scanner.scan_text(pipeless, profile="all", ignore_cols={1})
        self.assertEqual({f.matched_text for f in rep_col1.findings if f.rule_id == "VIS-STRUCT-002"}, {"KT-12"})

        with tempfile.TemporaryDirectory() as tmp:
            p_md = Path(tmp) / "cli_case.md"
            p_md.write_text(
                "Hồ sơ HS-04 và BC02.\n\n| Mã | Nội dung |\n| --- | --- |\n| KT-12 | Đạt chuẩn ngày 15/10/2026 |\n",
                encoding="utf-8",
            )
            out_scan, out_score = io.StringIO(), io.StringIO()
            args_allow = ["--ignore-table-cols", "1", "--allow-codes", "BC02", "--allow-code-prefixes", "HS", "--json"]
            with contextlib.redirect_stdout(out_scan):
                self.assertEqual(main(["scan", str(p_md), *args_allow]), 0)
            with contextlib.redirect_stdout(out_score):
                self.assertEqual(main(["score", str(p_md), "--audience", "public", "--auto-only", *args_allow]), 0)
            self.assertEqual(json.loads(out_scan.getvalue())["findings_count"], 0)
            self.assertEqual(json.loads(out_score.getvalue())["scan_gate"]["warning_count"], 0)

    def test_opaque_codes_public_standards_and_dedup(self) -> None:
        """Miễn quy chuẩn công khai, mẫu biểu luật định, đường dẫn/mã lệnh và tính lại bộ đếm public."""
        public_ok = (
            "Căn cứ Nghị định 30/2020/NĐ-CP, 15/2026/TT-BTC, 05/2025/TT-NHNN, QĐ-08/2024/QĐ-KTNN, "
            "CV-12/2026/BTC, 01/2026/NQ-CP, Mẫu 01-GTKT và Mẫu số BC-02 ngày 15/10/2026.\n\n"
            "Áp dụng ISO 27001, ISO-27001, TCVN 11930, VSA 700, IAS-16, IFRS-9, CMKTNN-100, NIST-800, OWASP-10, "
            "RFC-9110, CVE-2026-1234, CWE-79, PCI-DSS, SOC-2 trên UTF-8, SHA-256, AES-256, RSA-2048, "
            "TLS-1.3, HTTP-2.\n\n"
            "Giai đoạn COVID-19 kỳ Q3-2026, FY-2026 gồm các chỉ số Q1, H2, S3, M4; "
            "xem [liên kết](https://example.com/HS-04), docs/HS-04.md, PRJ-01/config và mã `HS-04`.\n"
        )
        self.assertEqual(
            [
                f
                for f in self.scanner.scan_text(public_ok, profile="audit_report").findings
                if f.rule_id == "VIS-STRUCT-002"
            ],
            [],
        )
        self.assertEqual(score_text(public_ok, audience="public")["scan_gate"]["warning_count"], 0)
        ev_only = self.scanner.scan_text("Căn cứ WP-04 và EV-12 ngày 15/10/2026.", profile="audit_report")
        self.assertEqual({f.rule_id for f in ev_only.findings}, {"VIS-STRUCT-004"})

        rep_pub = self.scanner.scan_text("Xem HS-04 ngày 15/10/2026.", profile="general")
        rep_pub.next_step = "BƯỚC 2"
        extra_pub = check_opaque_internal_codes(
            self.scanner.rules["VIS-STRUCT-002"],
            build_scan_buffer("Xem HS-04 ngày 15/10/2026."),
            make_finding,
            mode="public",
        )
        append_public_opaque_findings(rep_pub, extra_pub)
        self.assertGreaterEqual(rep_pub.warning_count, 1)
        self.assertEqual(rep_pub.findings_count, len(rep_pub.findings))
        self.assertIsNone(rep_pub.next_step)

    def test_notice_packaging_skill_guard_and_headroom_limits(self) -> None:
        """Đảm bảo NOTICE, license-files, SKILL.md khóa hỏi trước khi cho phép và mọi giới hạn dòng/hàm."""
        notice_txt = (ROOT / "NOTICE").read_text(encoding="utf-8").strip()
        self.assertEqual(
            notice_txt,
            "Required Notice: Copyright 2026 Duc Le (ducle2502) (https://github.com/ducle2502/vietnamese-writing)",
        )
        for rel in (
            "NOTICE",
            "pyproject.toml",
            "package.json",
            ".cursor-plugin/plugin.json",
            ".claude-plugin/plugin.json",
            ".claude-plugin/marketplace.json",
            "SKILL.md",
            "README.md",
            "assets/banner-dark.svg",
            "assets/banner-light.svg",
        ):
            self.assertNotIn("@", (ROOT / rel).read_text(encoding="utf-8"), rel)
        self.assertEqual(
            tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["license-files"],
            ["LICENSE", "NOTICE"],
        )
        skill_txt = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for req_tok in ("--allow-codes", "--allow-code-prefixes", "--ignore-table-cols"):
            self.assertIn(req_tok, skill_txt)
        for primed in ("Anh Minh ơi,", "trực chiến 24/7", "rủi ro sát sườn", "in đúp", "chép thiếu tiền"):
            self.assertNotIn(primed, skill_txt)

        masker_tree = ast.parse((SCRIPTS_DIR / "_vi_masker.py").read_text(encoding="utf-8"))
        masker_cls = next(n for n in masker_tree.body if isinstance(n, ast.ClassDef) and n.name == "SemanticMasker")
        self.assertLessEqual(sum(isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) for x in masker_cls.body), 15)
        self.assertLessEqual(len((SCRIPTS_DIR / "_vi_text_norm.py").read_text(encoding="utf-8").splitlines()), 420)
        self.assertLessEqual(len((TESTS_DIR / "test_v311_patch.py").read_text(encoding="utf-8").splitlines()), 380)
        self.assertTrue((ROOT / "data" / "grammar.csv").read_bytes().startswith(b"\xef\xbb\xbf"))


class TestV311PerformanceAndParity(unittest.TestCase):
    def setUp(self) -> None:
        self.scanner = ViScanner()

    def test_redos_linear_time_and_strikethrough_edge_cases(self) -> None:
        """Đảm bảo thời gian tuyến tính trên đầu vào bệnh lý và giữ `~~...~~` cạnh link/thẻ/lỗi `error`."""
        for payload in (
            "<code>" * 15000 + "~~a~~",
            "`x` " * 8000 + "~~a~~ " * 8000,
            "``x``\n" * 8000 + "HS-01\n" * 8000,
        ):
            t0 = time.perf_counter()
            self.scanner.scan_text(payload, profile="audit_report")
            self.assertLess(time.perf_counter() - t0, 1.5)
        t0 = time.perf_counter()
        self.assertEqual(row_cell_spans("\\|" * 20000), [])
        self.assertLess(time.perf_counter() - t0, 0.25)

        mis = "<code>~~a~~</kbd> và ~~b~~."
        self.assertEqual(
            len(self.scanner.scan_text(mis, profile="all", active_rule_ids={"VIS-STRUCT-004"}).findings), 2
        )
        links = "Xem ~~[nháp](https://example.com)~~ và ~~<code>old</code>~~."
        self.assertEqual(
            len(self.scanner.scan_text(links, profile="all", active_rule_ids={"VIS-STRUCT-004"}).findings), 2
        )
        dedup = "Doanh thu đạt 128 tỷ đồng. ~~Giải pháp — hoàn toàn tuyệt đối.~~"
        self.assertIn(
            "~~Giải pháp — hoàn toàn tuyệt đối.~~",
            [
                f.matched_text
                for f in self.scanner.scan_text(dedup, profile="all").findings
                if f.rule_id == "VIS-STRUCT-004"
            ],
        )

    def test_opaque_regressions_allowlist_struct004_lex002_and_table_parity(self) -> None:
        """Kiểm tra hồi quy dấu chấm/chữ Việt/`/YYYY.`/`chọn mẫu`, `--allow-codes` đa quy tắc và bảng/URL."""
        bad = (
            "Xem HS-04/2026. Tổ kiểm toán chọn mẫu HS-04 và nêu KT-01.1, HS-04.2, PH-02.a, BC02.1, "
            "KẾ-01, ƯT-02, MÃ-04, DA-KT-NB-03, HS-04a, HS-04/HS-05 và BC-02/KTNB ngày 15/10/2026."
        )
        got = {
            f.matched_text
            for f in self.scanner.scan_text(bad, profile="audit_report").findings
            if f.rule_id == "VIS-STRUCT-002"
        }
        for tok in ("HS-04", "KT-01", "PH-02", "BC02", "KẾ-01", "ƯT-02", "MÃ-04", "DA-KT-NB-03", "HS-04a", "BC-02"):
            self.assertIn(tok, got)

        pub_ok = "Theo NĐ-30/2020, TT-200/2014, QĐ-08/2024, SOX-404, BASEL-3, FY-2025-2026 và YTD-2026 ngày 15/10/2026."
        self.assertEqual(
            [
                f
                for f in self.scanner.scan_text(pub_ok, profile="audit_report").findings
                if f.rule_id == "VIS-STRUCT-002"
            ],
            [],
        )
        allow = parse_code_allowlist(allow_codes="WP-04,EV-12,KT_0012,HS\u201104")
        rep_mix = self.scanner.scan_text(
            "Hồ sơ WP-04, EV-12, KT_0012 và HS-04 đã đối chiếu ngày 15/10/2026.",
            profile="audit_report",
            code_allowlist=allow,
        )
        rids = {"VIS-STRUCT-002", "VIS-STRUCT-004", "VIS-LEX-002"}
        self.assertEqual([f for f in rep_mix.findings if f.rule_id in rids], [])
        sc_ok = score_text(
            "Hồ sơ KT_0012 và WP-04 đã xong ngày 15/10/2026.", audience="executive", code_allowlist=allow
        )
        self.assertEqual(sc_ok["scan_gate"]["warning_count"], 0)

        nbsp_tbl = "| Mã | Ghi chú |\n|\xa0---\xa0|\xa0---\xa0|\n| HS-04 | Đạt chuẩn ngày 15/10/2026 |\n"
        self.assertEqual(self.scanner.scan_text(nbsp_tbl, profile="audit_report", ignore_cols={1}).findings, [])
        bt_tbl = "| `a|b` | HS-04 |\n| --- | --- |\n| `c|d` | KT-12 |\n"
        self.assertIn("`c|d`", filter_markdown_table_columns(bt_tbl, {2}))
        self.assertNotIn("KT-12", filter_markdown_table_columns(bt_tbl, {2}))
        esc_tbl = "| Mã | Nội dung |\n| --- | --- |\n| HS-04 | KT-12 \\|\n"
        self.assertIn("HS-04", filter_markdown_table_columns(esc_tbl, {2}))
        self.assertNotIn("KT-12", filter_markdown_table_columns(esc_tbl, {2}))
        fenced = (
            "```md\n| Mã | Nội dung |\n| --- | --- |\n| HS-04 | X |\n```\n"
            "| Mã | Cột |\n| --- | --- |\n| KT-12 | Đạt |\nLưu ý: xem HS-04 | YC-08.\n"
        )
        f_out = filter_markdown_table_columns(fenced, {1})
        self.assertTrue("| HS-04 | X |" in f_out and "| KT-12 |" not in f_out and "Lưu ý: xem HS-04 | YC-08." in f_out)
        url_a, url_b = "Xem https://example.com/file\u20111 và đạt 15%.", "Xem https://example.com/file-1 và đạt 15%."
        self.assertFalse(verify_text(url_a, url_b)["passed"])
