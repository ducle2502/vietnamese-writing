#!/usr/bin/env python3
"""Bộ kiểm thử an toàn dữ kiện, hiệu năng thuật toán, giới hạn độ dài mã nguồn và cấu trúc repo."""

from __future__ import annotations

import contextlib
import csv
import datetime as dt
import hashlib
import io
import json
import re
import sys
import tempfile
import time
import tomllib
import unicodedata
import unittest
import zipfile
from pathlib import Path
from typing import ClassVar

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
SCRIPTS_DIR = ROOT / "scripts"
for _dir in (str(SCRIPTS_DIR), str(TESTS_DIR)):
    if _dir not in sys.path:
        sys.path.insert(0, _dir)

from vi_scanner import (  # noqa: E402
    DEFAULT_GRAMMAR_CSV,
    DEFAULT_VOCAB_CSV,
    SCHEMA_VERSION,
    UNIVERSAL_NATURALIZED_LOANWORDS,
    VERSION,
    WORKPLACE_TECH_LOANWORDS,
    SemanticMasker,
    ViScanner,
    _build_newline_offsets,
    _extract_regex_anchors,
    check_loanwords_maintenance,
    count_vi_syllables,
    extract_docx_text_and_meta,
    main,
    verify_text,
)

_MD_DOCS: tuple[Path, ...] = (
    ROOT / "SKILL.md",
    ROOT / "AGENTS.md",
    ROOT / "README.md",
    ROOT / "CONTRIBUTING.md",
    ROOT / "CHANGELOG.md",
    ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md",
    ROOT / "references" / "rule-catalog.md",
    ROOT / "references" / "voice-and-argument-patterns.md",
    ROOT / "references" / "pattern-bank.md",
    ROOT / "references" / "sentence-craft-and-syntax.md",
)


class TestScannerSafetyAndRepoQuality(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def test_semantic_invariants_and_verify_safety(self) -> None:
        """Mọi ví dụ sửa mẫu trong 59 quy tắc phải giữ nguyên dữ kiện gốc và bắt đúng lỗi mục tiêu."""
        self.assertEqual(len(self.scanner.rules), 59)
        for rule in self.scanner.rules.values():
            if rule.rule_id == "VIS-FMT-005":
                continue
            bad_hits = {f.rule_id for f in self.scanner.scan_text(rule.bad_example, profile="all").findings}
            self.assertIn(rule.rule_id, bad_hits, f"bad_example của {rule.rule_id} không kích hoạt chính nó")
            inv_bad = SemanticMasker.extract_invariants(rule.bad_example)
            inv_better = SemanticMasker.extract_invariants(rule.better_example)
            if not inv_bad["numbers"] and inv_better["numbers"]:
                inv_better = {**inv_better, "numbers": []}
            ok, errs = SemanticMasker.validate_invariants(inv_bad, inv_better, strict_negations_and_modals=False)
            self.assertTrue(ok, f"Rule {rule.rule_id} làm lệch dữ kiện mẫu: {errs}")

        self.assertFalse(
            verify_text(
                "Phương án này có thể giảm 15% thời gian chờ nếu lưu lượng ổn định.",
                "Phương án này giảm 15% thời gian chờ nếu lưu lượng ổn định.",
            )["passed"]
        )
        self.assertFalse(
            verify_text(
                "Chạy lệnh `python scripts/vi_scanner.py scan a.md` ngày 10/11/2026.",
                "Chạy lệnh `python scripts/vi_scanner.py scan b.md` ngày 10/11/2026.",
            )["passed"]
        )

    def test_redos_linear_time_on_210k_chars(self) -> None:
        """Chuỗi tấn công lặp trên 210.000 ký tự phải quét xong dưới 500 ms."""
        adversarial = ("Trong bối cảnh nền kinh tế số " * 7200) + "!"
        self.assertGreater(len(adversarial), 210_000)
        t0 = time.perf_counter()
        _ = self.scanner.scan_text(adversarial)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        self.assertLess(elapsed_ms, 500.0, f"Quét quá chậm ({elapsed_ms:.1f} ms), nghi ngờ ReDoS!")

    def test_maintenance_schedule_and_cli(self) -> None:
        """Kiểm tra cơ chế nhắc rà soát hàng quý/năm cho danh sách từ tiếng Anh quen dùng."""
        self.assertFalse(check_loanwords_maintenance(dt.date(2026, 12, 1))["due_for_quarterly_review"])
        due_q = check_loanwords_maintenance(dt.date(2027, 3, 1))
        self.assertTrue(due_q["due_for_quarterly_review"])
        self.assertFalse(due_q["overdue_annual_review"])
        self.assertTrue(check_loanwords_maintenance(dt.date(2027, 12, 1))["overdue_annual_review"])

        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "clean.md"
            sample.write_text("Doanh thu quý IV đạt 120 tỷ đồng, tăng 10% so với kế hoạch.\n", encoding="utf-8")
            out_json = Path(tmp) / "report.json"
            with contextlib.redirect_stdout(io.StringIO()):
                rc = main(["scan", str(sample), "--json", "--output", str(out_json)])
            self.assertEqual(rc, 0)
            parsed = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual((parsed["profile"], parsed["findings_count"]), ("all", 0))
            self.assertIsNone(parsed["next_step"])

    def test_stakeholder_next_step_trigger_conditions(self) -> None:
        """Nhắc mở vòng đọc soát độc lập subagent khi qua Bước 1 với văn bản >= 300 từ hoặc audit/legal."""
        short_clean = "Đơn vị đã hoàn thành đối chiếu 120 hồ sơ giải ngân đúng hạn ngày 10/11/2026.\n"
        self.assertIsNone(self.scanner.scan_text(short_clean, profile="all").next_step)
        self.assertIsNone(self.scanner.scan_text(short_clean, profile="general").next_step)
        for critical_prof in ("audit_report", "legal"):
            rep_crit = self.scanner.scan_text(short_clean, profile=critical_prof)
            self.assertEqual(rep_crit.findings_count, 0)
            self.assertIsNotNone(rep_crit.next_step)

        long_clean = " ".join([short_clean.strip()] * 22) + "\n"
        rep_long = self.scanner.scan_text(long_clean, profile="all")
        self.assertEqual(rep_long.findings_count, 0)
        self.assertIsNotNone(rep_long.next_step)
        assert rep_long.next_step is not None
        self.assertIn("subagent", rep_long.next_step)
        self.assertIn("4 trục", rep_long.next_step)

        dirty_long = f"Chắc chắn rồi! Dưới đây là phân tích.\n{long_clean}"
        rep_dirty = self.scanner.scan_text(dirty_long, profile="all")
        self.assertGreater(rep_dirty.findings_count, 0)
        self.assertIsNone(rep_dirty.next_step)

        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "long_clean.md"
            sample.write_text(long_clean, encoding="utf-8")
            out_json = Path(tmp) / "long_report.json"
            buf_out = io.StringIO()
            with contextlib.redirect_stdout(buf_out):
                rc = main(["scan", str(sample), "--output", str(out_json)])
            self.assertEqual(rc, 0)
            self.assertIn("BƯỚC 2 (BẮT BUỘC)", buf_out.getvalue())
            parsed = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertIn("4 trục", parsed["next_step"])

    def test_em_dash_and_zero_info_severity_policy(self) -> None:
        """Dấu gạch ngang dài bị chặn mức error trên cả 7 nhóm và không còn quy tắc info nào."""
        self.assertEqual(self.scanner.rules["VIS-FMT-003"].severity.value, "error")
        bad_dashes = (
            "Dự án này — đã duyệt — hoàn tất.",
            "Dự án—đã xong.",
            "Dự án— đã xong.",
            "Dự án —đã xong.",
            "Dự án —, hoàn tất.",
            "Dự án này – vốn đã duyệt – đạt 90%.",
            "| `V` — Vai trò | Người viết |",
        )
        for sample in bad_dashes:
            for prof in ("all", "general", "marketing", "social_media"):
                rep = self.scanner.scan_text(sample, profile=prof)
                self.assertGreaterEqual(rep.error_count, 1, f"Bỏ lọt ({prof}): {sample}")
                self.assertIn("VIS-FMT-003", {f.rule_id for f in rep.findings})

        clean_dashes = (
            "— Tôi không ngờ ông ấy lại rời đi sớm.",
            "Tuyến Bắc – Nam và từ Hán – Việt.",
            "Giai đoạn 2025–2026 có 7–10 nhóm.",
            "Thủ kho lập phiếu nhập – xuất đúng hạn.",
        )
        for sample in clean_dashes:
            self.assertEqual(self.scanner.scan_text(sample, profile="all").findings_count, 0, sample)

        with tempfile.TemporaryDirectory() as tmp:
            for idx, txt in enumerate(
                ("Dự án — đã xong.", "Nàng đích biểu tình.", "Dùng phôi mẫu cũ.", "Chi phí thấp. Kết quả? Đạt chuẩn.")
            ):
                p = Path(tmp) / f"err_{idx}.md"
                p.write_text(txt + "\n", encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["scan", str(p), "--fail-on", "error"]), 1, txt)

    def test_algorithms_data_structures_and_docx_xml_safety(self) -> None:
        """Kiểm tra tìm kiếm nhị phân dòng/cột, cửa sổ trượt MATTR, bộ lọc neo regex và chặn XML XXE."""
        self.assertEqual((len(UNIVERSAL_NATURALIZED_LOANWORDS), len(WORKPLACE_TECH_LOANWORDS)), (63, 115))

        multi_line = "Báo cáo quý I\n\nĐoạn tiếng Việt có dấu: 59,92% — đạt yêu cầu.\nDòng cuối"
        nl_offsets = _build_newline_offsets(multi_line)
        for off in range(len(multi_line) + 1):
            last_nl = multi_line.rfind("\n", 0, off)
            exp_col = off + 1 if last_nl == -1 else off - last_nl
            self.assertEqual(
                ViScanner._offset_to_line_col(multi_line, off, nl_offsets),
                (multi_line.count("\n", 0, off) + 1, exp_col),
            )
            nl_pos = multi_line.find("\n", off)
            self.assertEqual(
                ViScanner._line_end_offset(multi_line, off, nl_offsets),
                len(multi_line) if nl_pos == -1 else nl_pos,
            )

        self.assertEqual(count_vi_syllables("Báo cáo tái-cơ-cấu ngày 01/11/2026 đạt 92,5%."), 9)
        nfc_txt = unicodedata.normalize("NFC", "Báo cáo hòa đồng ngày 01/11/2026.")
        self.assertEqual(count_vi_syllables(unicodedata.normalize("NFD", nfc_txt)), count_vi_syllables(nfc_txt))
        self.assertTrue(verify_text(unicodedata.normalize("NFD", nfc_txt), nfc_txt)["passed"])

        unanchored = ViScanner()
        unanchored._rule_anchors.clear()
        for rid, rule in self.scanner.rules.items():
            if not rule.regex_or_algorithm.startswith("ALGO:") and rule.regex_or_algorithm != "VOCAB":
                self.assertTrue(_extract_regex_anchors(rule.regex_or_algorithm), f"Rule {rid} thiếu neo literal")
            r_fast = self.scanner.scan_text(rule.bad_example, profile="all")
            r_raw = unanchored.scan_text(rule.bad_example, profile="all")
            self.assertEqual(
                [(f.rule_id, f.line, f.col) for f in r_fast.findings],
                [(f.rule_id, f.line, f.col) for f in r_raw.findings],
            )

        with tempfile.TemporaryDirectory() as tmp:
            bad_docx = Path(tmp) / "xxe_attempt.docx"
            xxe_xml = (
                '<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE foo [<!ENTITY xxe "secret">]>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                "<w:body><w:p><w:r><w:t>Nội dung</w:t></w:r></w:p></w:body></w:document>"
            )
            with zipfile.ZipFile(bad_docx, "w") as zf:
                zf.writestr("word/document.xml", xxe_xml)
            with self.assertRaises(ValueError):
                extract_docx_text_and_meta(bad_docx)

    def test_skill_repo_structure_manifests_and_self_lint(self) -> None:
        """Kiểm tra cấu trúc chuẩn Skill repo, liên kết nội bộ và tự quét sạch toàn bộ tài liệu."""
        for req_rel in (
            "SKILL.md",
            "LICENSE",
            "AGENTS.md",
            "pyproject.toml",
            "data/vocab.csv",
            "data/grammar.csv",
            "data/heading_rules.json",
            "scripts/vi_scanner.py",
            "tests/test_code_limits.py",
            "references/rule-catalog.md",
            "references/pattern-bank.md",
            "references/sentence-craft-and-syntax.md",
            "assets/banner-dark.svg",
            "assets/banner-light.svg",
            ".github/workflows/ci.yml",
            ".github/PULL_REQUEST_TEMPLATE.md",
        ):
            self.assertTrue((ROOT / req_rel).exists(), f"Thiếu {req_rel}")

        fm_match = re.match(r"\A---\n([\s\S]+?)\n---\n", (ROOT / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(fm_match)
        for manifest_rel in (
            "package.json",
            ".claude-plugin/plugin.json",
            ".claude-plugin/marketplace.json",
            ".cursor-plugin/plugin.json",
        ):
            self.assertEqual(
                json.loads((ROOT / manifest_rel).read_text(encoding="utf-8"))["name"], "vietnamese-writing"
            )
        link_re = re.compile(r"\[[^\]]+\]\(([^)#\s]+)")
        doc_rule_ids = set(self.scanner.rules) - {"VIS-HEAD-001", "VIS-HEAD-002", "VIS-HEAD-003"}
        for doc_path in _MD_DOCS:
            txt = doc_path.read_text(encoding="utf-8")
            for m in link_re.finditer(txt):
                target = m.group(1)
                if "://" not in target and not target.startswith("mailto:"):
                    self.assertTrue((doc_path.parent / target).resolve().exists(), f"Hỏng link {target}")
            rep = self.scanner.scan_text(txt, profile="all", active_rule_ids=doc_rule_ids)
            self.assertEqual(rep.findings_count, 0, f"{doc_path.name}: {rep.findings}")
            self.assertEqual(rep.stylometry.get("canh_bao", []), [], f"{doc_path.name}: {rep.stylometry}")

        for rule in self.scanner.rules.values():
            self.assertEqual(self.scanner.scan_text(rule.better_example, profile="all").findings_count, 0, rule.rule_id)

        vap_txt = (ROOT / "references" / "voice-and-argument-patterns.md").read_text(encoding="utf-8")
        for ln in vap_txt.splitlines():
            if ln.startswith('| "'):
                for cell in [c.strip().strip('"') for c in ln.strip().strip("|").split("|")[1:]]:
                    self.assertEqual(self.scanner.scan_text(cell, profile="all").findings_count, 0, cell)

    def test_zero_hardcoded_project_leaks_in_repo(self) -> None:
        """Đảm bảo không còn mã băm hay số liệu nội bộ cũ rò rỉ trong bất kỳ tệp nào của repo."""
        forbidden_sha256 = {
            "de5361d8112f0dde7953be6b17d6b77a3b045f4cc4c7de3b3f4795c0804c4972",
            "c46de749138d2338c289accea4b71af71cce21ca378e42cf73273c1a1fb00e7b",
            "55b3da6b0f5d7a66861544492455a146aac5c3f2bd6810969bad7756d43c9a99",
            "bd3dcf25ed023afb49c1ad1f154f4eeb7d8e51087718fc5cbc284ba556683280",
            "d9947bbf8f34c7bd1f3739112048993f8253f1cabe6f8441736d6ca2e78d9252",
            "3ec20fe6b71dc063cbbd7c283c606c30fe10577857c34d2563f61400b49078ad",
        }
        for csv_path in (DEFAULT_VOCAB_CSV, DEFAULT_GRAMMAR_CSV):
            self.assertTrue(csv_path.read_bytes().startswith(b"\xef\xbb\xbf"), f"{csv_path.name} thiếu UTF-8 BOM")
        tracked = [
            *_MD_DOCS,
            ROOT / "pyproject.toml",
            *[p for p in (ROOT / "data").iterdir() if p.is_file()],
            *SCRIPTS_DIR.glob("*.py"),
            *TESTS_DIR.glob("*.py"),
        ]
        for fpath in tracked:
            content = fpath.read_text(encoding="utf-8-sig")
            for tok in set(re.findall(r"[A-Za-z0-9_./-]+", content)):
                self.assertNotIn(hashlib.sha256(tok.lower().encode("utf-8")).hexdigest(), forbidden_sha256, fpath.name)
            self.assertNotRegex(content, r"\b212\s+đơn vị kinh doanh\b|\b226\s+đơn vị\b")


class TestCsvCrudAndRowInvariants(unittest.TestCase):
    def test_excel_csv_crud_vocab_and_grammar(self) -> None:
        """Kiểm tra thêm/sửa/tắt/xóa quy tắc trên CSV kiểu Excel (BOM, dấu `;`, số thập phân `,`)."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            vocab_csv = tmp_dir / "vocab.csv"
            grammar_csv = tmp_dir / "grammar.csv"
            vocab_csv.write_text(
                "term;kind;rule_id;replacement_hint;status;note\n"
                "duckdb;loanword_universal;VIS-LEX-002;;active;Cho phép toàn cục\n"
                "cơ sở dữ liệu con vịt;reverse_calque;VIS-LEX-002;DuckDB;TRUE;Dịch ngược\n"
                "siêu phẩm tối thượng;banned_phrase;VIS-CUSTOM-001;Bỏ từ tán dương;1;Cụm mới\n"
                "cụm đã tắt;banned_phrase;VIS-CUSTOM-001;;FALSE;Đã tắt\n",
                encoding="utf-8-sig",
            )
            grammar_csv.write_text(
                "rule_id;status;category;pattern_type;regex_or_algo;severity;weight;profiles;"
                "threshold;exceptions;description_vi;bad_example;better_example;source_url;"
                "evidence_strength;source_status\n"
                "VIS-LEX-002;active;VOICE_AND_STRUCTURE;morphological_lexical;"
                "ALGO:LOANWORD_AND_FOREIGN_TOKEN_CHECK;info;0,45;all;1/doc;none;Từ mượn;;;;medium;missing\n"
                "VIS-CUSTOM-001;active;CUSTOM;dictionary;VOCAB;warning;0,85;audit_report|general;"
                "1/doc;none;Cấm từ phóng đại nội bộ;;;;custom;missing\n"
                "VIS-DISABLED-001;0;CUSTOM;regex;(?i)\\bcấm\\b;error;1,0;all;1/doc;none;Đã tắt;;;;custom;missing\n",
                encoding="utf-8-sig",
            )
            custom_scanner = ViScanner(vocab_path=vocab_csv, grammar_path=grammar_csv)
            self.assertEqual(set(custom_scanner.rules), {"VIS-LEX-002", "VIS-CUSTOM-001"})
            rep = custom_scanner.scan_text(
                "Báo cáo lưu trên duckdb, tránh gọi cơ sở dữ liệu con vịt hay siêu phẩm tối thượng hoặc cụm đã tắt.",
                profile="audit_report",
            )
            by_id = {f.rule_id: f for f in rep.findings}
            self.assertEqual(set(by_id), {"VIS-LEX-002", "VIS-CUSTOM-001"})
            self.assertIn("DuckDB", by_id["VIS-LEX-002"].suggestion_vi)
            self.assertEqual(by_id["VIS-CUSTOM-001"].suggestion_vi, "Bỏ từ tán dương")
            self.assertAlmostEqual(by_id["VIS-CUSTOM-001"].weight, 0.85)

            bad_vocab = tmp_dir / "bad_vocab.csv"
            bad_vocab.write_text(
                "term,kind,rule_id,replacement_hint,status,note\n"
                "siêu phẩm tối thượng,banned_phrase,VIS-CUSTOM-001,,active,\n"
                "x,banned_phrase,VIS-MISSING,,active,\n",
                encoding="utf-8-sig",
            )
            with self.assertRaisesRegex(ValueError, "VIS-MISSING"):
                ViScanner(vocab_path=bad_vocab, grammar_path=grammar_csv)

    def test_vocab_and_grammar_csv_row_count_and_hint_coherence(self) -> None:
        """Giữ nguyên vẹn 2.600 dòng `vocab.csv`, 59 quy tắc `grammar.csv`, chuẩn NFC và chất lượng gợi ý."""
        vocab_raw = DEFAULT_VOCAB_CSV.read_text(encoding="utf-8-sig")
        self.assertEqual(len(vocab_raw.splitlines()), 2601)
        vocab_rows = list(csv.DictReader(io.StringIO(vocab_raw)))
        self.assertEqual(len(vocab_rows), 2600)
        self.assertEqual(vocab_raw, unicodedata.normalize("NFC", vocab_raw))

        grammar_raw = DEFAULT_GRAMMAR_CSV.read_text(encoding="utf-8-sig")
        self.assertEqual(grammar_raw, unicodedata.normalize("NFC", grammar_raw))
        grammar_rows = list(csv.DictReader(io.StringIO(grammar_raw)))
        self.assertEqual(len(grammar_rows), 59)
        self.assertTrue(all(r["status"] == "active" for r in grammar_rows))
        self.assertTrue(all(r["source_status"] in {"verified", "missing", "internal"} for r in grammar_rows))
        sev = [r["severity"] for r in grammar_rows]
        self.assertEqual((sev.count("error"), sev.count("warning"), sev.count("info")), (18, 41, 0))

        seen_terms: set[str] = set()
        bad_meta_re = re.compile(r":\s|[()+]|[\u4e00-\u9fff]|[\u0400-\u04ff]")
        legacy_note_re = re.compile(r"tài liệu nguồn|[KG]\d+|nhóm \d+|ngành ngân hàng", re.IGNORECASE)
        trailing_fn_re = re.compile(r"[A-Za-zÀ-ỹĐđ.!?]\s*\d{1,3}$")
        for row in vocab_rows:
            self.assertEqual(row["status"], "active")
            self.assertIsNone(legacy_note_re.search(row["note"]), f"Còn nhãn nội bộ cũ: {row['note']}")
            t_key = " ".join(row["term"].split()).casefold()
            self.assertNotIn(t_key, seen_terms, f"Trùng term_key: {t_key}")
            seen_terms.add(t_key)
            self.assertIsNone(bad_meta_re.search(row["term"]), f"Term lẫn chú thích: {row['term']}")
            if row["kind"] in ("banned_phrase", "reverse_calque"):
                hint = row["replacement_hint"].strip()
                self.assertTrue(hint, f"Thiếu replacement_hint cho: {row['term']}")
                self.assertNotEqual(t_key, hint.casefold(), f"Hint trùng term: {row['term']}")
                self.assertIsNone(trailing_fn_re.search(hint), f"Dính số chân trang PDF: {hint}")

    def test_heading_rules_json_schema_and_nfc(self) -> None:
        """Kiểm tra tệp `data/heading_rules.json` chuẩn UTF-8 NFC và đủ khóa cấu hình."""
        hdr_path = ROOT / "data" / "heading_rules.json"
        raw = hdr_path.read_text(encoding="utf-8")
        self.assertEqual(raw, unicodedata.normalize("NFC", raw))
        data = json.loads(raw)
        req_keys = {
            "warn_max_tokens",
            "error_max_tokens",
            "forbidden_actions",
            "shell_nouns",
            "nominalizer_allowlist",
            "allowlist",
            "connector_allowlist",
            "compound_connectors",
            "proper_noun_and_allowlist",
        }
        self.assertTrue(req_keys.issubset(data), f"Thiếu khóa: {req_keys - set(data)}")


class TestReleaseParity(unittest.TestCase):
    def test_release_version_and_license_parity(self) -> None:
        """Đồng bộ phiên bản `3.2.0` và giấy phép `PolyForm-Noncommercial-1.0.0` trên mọi manifest và SVG."""
        lic_id, expected_ver, author_id = "PolyForm-Noncommercial-1.0.0", "3.2.0", "Duc Le (ducle2502)"
        self.assertEqual(VERSION, expected_ver)
        self.assertEqual(SCHEMA_VERSION, expected_ver)
        self.assertEqual(ViScanner().scan_text("Mẫu kiểm thử ngắn gọn.").schema_version, expected_ver)
        self.assertIn(f"## [{expected_ver}]", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        pyproj = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        self.assertEqual(
            (pyproj["version"], pyproj["license"], pyproj["license-files"], pyproj["authors"]),
            (expected_ver, lic_id, ["LICENSE", "NOTICE"], [{"name": author_id}]),
        )
        self.assertTrue(
            (ROOT / "NOTICE")
            .read_text(encoding="utf-8")
            .strip()
            .startswith(f"Required Notice: Copyright 2026 {author_id}")
        )
        self.assertTrue(
            (ROOT / "LICENSE").read_text(encoding="utf-8").startswith("# PolyForm Noncommercial License 1.0.0")
        )

        fm_match = re.match(r"\A---\n([\s\S]+?)\n---\n", (ROOT / "SKILL.md").read_text(encoding="utf-8"))
        assert fm_match is not None
        fm = fm_match.group(1)
        self.assertIn(f"license: {lic_id}", fm)
        self.assertIn(f'version: "{expected_ver}"', fm)

        for rel in ("package.json", ".cursor-plugin/plugin.json", ".claude-plugin/plugin.json"):
            data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
            self.assertEqual((data["version"], data["license"]), (expected_ver, lic_id), rel)
        mkt_root = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(mkt_root["owner"]["name"], author_id)
        self.assertEqual((mkt_root["plugins"][0]["version"], mkt_root["plugins"][0]["license"]), (expected_ver, lic_id))
        for svg_rel in ("assets/banner-dark.svg", "assets/banner-light.svg"):
            svg_txt = (ROOT / svg_rel).read_text(encoding="utf-8")
            self.assertIn(f"v{expected_ver}", svg_txt)
            self.assertIn(lic_id, svg_txt)
        readme_txt = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("vocab-2.600%20terms", readme_txt)
        self.assertNotIn("2.326", readme_txt)


if __name__ == "__main__":
    unittest.main()
