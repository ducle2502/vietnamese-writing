#!/usr/bin/env python3
"""Kiểm thử phát hành v3.2.0: đuôi tăng cường (`ngay`, `gắt`, `chặt`, `triệt để`, `quyết liệt`) và tự quét gợi ý."""

from __future__ import annotations

import ast
import csv
import io
import json
import re
import sys
import time
import unicodedata
import unittest
from pathlib import Path
from typing import ClassVar

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
SCRIPTS_DIR = ROOT / "scripts"
for _dir in (str(SCRIPTS_DIR), str(TESTS_DIR)):
    if _dir not in sys.path:
        sys.path.insert(0, _dir)

from _vi_booster_checks import BOOSTER_HINTS, BOOSTER_PATTERNS, run_booster_checks  # noqa: E402
from _vi_masker import build_scan_buffer, make_finding  # noqa: E402
from _vi_rules_data import DEFAULT_GRAMMAR_CSV, DEFAULT_VOCAB_CSV, build_default_rules  # noqa: E402
from vi_scanner import SCHEMA_VERSION, VERSION, ViScanner, score_text  # noqa: E402

_RE2_UNSAFE_RE = re.compile(r"\(\?[=!<]|\\[1-9]")


class TestV320BoosterPositivesAndExemptions(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def test_urgency_scope_tone_positive_hits_and_warning_severity(self) -> None:
        """Nhóm đuôi thúc giục, mồi + ngay, vị trí thừa và phạm vi rỗng phải kích hoạt mức `warning`."""
        cliche_cases = (
            "Đơn vị phải khắc phục ngay các tồn đọng kỹ thuật.",
            "Phòng Vận hành cần khắc phục ngay trước ngày 15/12.",
            "Hệ thống phải buộc tắt ngay dịch vụ dự phòng.",
            "Đơn vị chấn chỉnh quyết liệt quy trình phòng chống cháy nổ.",
            "Đơn vị xử lý ngay trên giấy thay vì thực địa.",
            "Người đọc có thể thấy ngay kết quả đối chiếu.",
            "Thông tin này xuất hiện ngay tại tiêu đề của bảng.",
            "Nhóm kỹ thuật phải xử lý triệt để lỗi đồng bộ dữ liệu.",
            "Lãnh đạo yêu cầu chấn chỉnh quyết liệt quy trình kiểm tra.",
            "Tổ kiểm toán đề nghị xử lý dứt điểm và sửa tận gốc sai sót.",
            "Cơ quan quản lý xử lý mạnh tay các hồ sơ chậm trễ.",
            "Người xem kiểm chứng ngay và nắm rõ ngay trong báo cáo này.",
        )
        for sent in cliche_cases:
            rep = self.scanner.scan_text(sent, profile="all")
            c3 = [f for f in rep.findings if f.rule_id == "VIS-CLICHE-003" and f.severity == "warning"]
            self.assertTrue(c3, f"Không bắt VIS-CLICHE-003 warning: {sent}")
        full_hype = self.scanner.scan_text("Người đọc nhận ra ngay lập tức kết luận chính.", profile="all").findings
        self.assertEqual([f.matched_text for f in full_hype if f.rule_id == "VIS-CLICHE-003"], ["nhận ra ngay lập tức"])
        sc = score_text("Đơn vị khắc phục ngay trước ngày 15/12 và xử lý triệt để.", audience="executive")
        self.assertTrue(sc["scan_gate"]["passed"])
        self.assertGreaterEqual(sc["scan_gate"]["warning_count"], 2)

    def test_standalone_gat_and_chat_positive_hits(self) -> None:
        """Chữ `gắt` đứng lẻ, `chặt` đứng lẻ và rò rỉ ngữ nghĩa phải bị gắn cờ `warning`."""
        for sent in (
            "Đơn vị phản ứng gắt khi rà soát.",
            "Các tiêu chí khá gắt so với quý trước.",
            "Chính sách mới làm gắt hơn.",
            "Dự án điện gió bị kiểm toán soi gắt.",
            "Chính sách kiểm soát trà sữa bị làm gắt.",
        ):
            rep = self.scanner.scan_text(sent, profile="general")
            gat_hits = [f for f in rep.findings if f.rule_id == "VIS-TONE-001" and f.severity == "warning"]
            self.assertTrue(gat_hits, f"Không bắt gắt đứng lẻ: {sent}")
            self.assertEqual(
                gat_hits[0].applicable_profiles, ["general", "audit_report", "academic", "legal", "translation"]
            )
        rep_siet = self.scanner.scan_text("Đơn vị siết gắt đầu vào từ tháng 10.", profile="general")
        self.assertTrue(any(f.severity == "warning" and "gắt" in f.matched_text for f in rep_siet.findings))
        self.assertEqual(self.scanner.scan_text("Đơn vị phản ứng gắt.", profile="marketing").findings_count, 0)

        chat_cases = (
            "Đội kiểm soát phải kiểm soát chặt các giao dịch.",
            "Đơn vị siết chặt điều kiện nghiệm thu trong kỳ này.",
            "Quy trình cần thắt chặt quy trình và quản lý chặt dữ liệu.",
            "Hệ thống giám sát chặt, làm chặt và áp dụng luật chặt hơn.",
            "Dự án đặt điều kiện chặt trên dây chuyền sản xuất siết chặt quy trình.",
            "Tài liệu thiết kế chặt hơn so với bản trước.",
            "Quy định mới buộc chặt trách nhiệm, trói chặt ngân sách và khép chặt quy trình.",
            "| gay | gắt |\n| chặt | cây |\n",
        )
        for sent in chat_cases:
            rep = self.scanner.scan_text(sent, profile="all")
            self.assertTrue(any(f.severity == "warning" for f in rep.findings), f"Không bắt lỗi trên: {sent}")
        rep_lock = self.scanner.scan_text("Hồ sơ bị khóa chặt để tránh rò rỉ.", profile="all")
        self.assertTrue(
            any(f.severity == "warning" and f.rule_id in {"VIS-CLICHE-003", "VIS-LEX-001"} for f in rep_lock.findings)
        )

    def test_exact_exemptions_and_quotes_code_masking(self) -> None:
        """Mọi ngoại lệ hợp lệ, bảng khác ô, vĩ mô, ngoặc kép và vùng mã không phát sinh dương tính giả."""
        clean_all = (
            "Hệ thống khóa phiên ngay khi sai mật khẩu 5 lần.",
            "Ghi chú đặt ngay dưới biểu đồ số 2.",
            "Người thứ ba ngay tình được pháp luật bảo vệ quyền lợi.",
            "Đơn vị không biết ngay cả tên quy trình và cần sửa ngay từ đầu.",
            "Hệ thống lõi không thể tắt ngay trong giờ giao dịch và chưa thể khắc phục ngay.",
            "Người dùng nhấn phím tắt ngay trước khi lưu tài liệu.",
            "Kỹ thuật viên ngắt điện ngay khi rò rỉ điện và cắt ngay nguồn điện dự phòng.",
            "Khẩn cấp sơ tán và ngắt ngay cầu dao tổng khi xảy ra cháy nổ.",
            "Cần giải nghĩa chữ viết tắt ngay ở phần mở đầu báo cáo.",
            "| Hành động | Thời điểm |\n| --- | --- |\n| xử lý | ngay |\n",
            "Ánh nắng mặt trời buổi trưa trên mái tôn rất gắt còn đợt rét gắt và cua gắt vẫn an toàn.",
            "Cuộc cạnh tranh gay gắt, quy định gắt gao, dưa chua gắt, gắt ngủ và vị chát gắt.",
            "Vị trí này nắng gắt nên cần che chắn thiết bị.",
            "Ngân hàng Nhà nước giữ chính sách tiền tệ thắt chặt, "
            "chính sách tài khóa thắt chặt và thắt chặt thanh khoản.",
            "Tổ chức tín dụng thắt chặt tiền tệ, thắt chặt tín dụng, thắt chặt định lượng và thắt chặt room tín dụng.",
            "Thợ vặn chặt ốc, khóa chặt ổ khóa, khóa chặt xe công vụ, khóa chặt nắp bể chứa và chặt đứt dây cáp.",
            "Bị cáo chặt đứt cành cây và đội thi công chặt hạ cây xanh bị đổ.",
            'Biên bản ghi nguyên văn: "khắc phục ngay, xử lý triệt để, siết gắt, kiểm soát chặt".',
            "Biến cấu hình `buộc tắt ngay` nằm trong khối:\n```text\nkiểm soát chặt và xử lý triệt để\n```",
        )
        for sent in clean_all:
            rep = self.scanner.scan_text(
                sent, profile="all", active_rule_ids={"VIS-CLICHE-003", "VIS-TONE-001", "VIS-LEX-001"}
            )
            self.assertEqual(rep.findings, [], f"Dương tính giả trên: {sent} -> {rep.findings}")
        legal_ok = "Quyết định có hiệu lực thi hành ngay; cơ quan thu hồi ngay khi áp dụng biện pháp khẩn cấp tạm thời."
        self.assertEqual(
            self.scanner.scan_text(
                legal_ok, profile="legal", active_rule_ids={"VIS-CLICHE-003", "VIS-TONE-001"}
            ).findings,
            [],
        )


class TestV320SelfLintRedosAndParity(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def test_re2_safety_and_linear_time_bound(self) -> None:
        """Biểu thức sạch khỏi lookaround/backref `google-re2` và chạy tuyến tính <30 ms."""
        for pat in BOOSTER_PATTERNS:
            self.assertIsNone(_RE2_UNSAFE_RE.search(pat), f"Không tương thích RE2: {pat}")
            if any(flag in pat for flag in ("(?=", "(?!", "(?<=", "(?<!")):
                self.fail(f"Lookaround bị cấm: {pat}")

        rules = {r.rule_id: r for r in build_default_rules()}
        payloads = (
            ("xử lý ngay khi " * 2000, 30.0),
            ("gay gắt " * 2000, 30.0),
            ("thắt chặt tiền tệ " * 2000, 30.0),
            ("xử lý ngay khi " * 6000, 100.0),
        )
        for p, bound_ms in payloads:
            buf = build_scan_buffer(p)
            t0 = time.perf_counter()
            hits = run_booster_checks(rules, buf, None, None, make_finding)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            self.assertLess(elapsed_ms, bound_ms, f"Quá chậm ({elapsed_ms:.1f} ms)")
            self.assertIsInstance(hits, list)

    def test_vocab_grammar_and_cli_strings_zero_booster_residue(self) -> None:
        """Toàn bộ gợi ý trong `vocab.csv`, `grammar.csv` và thông báo CLI không sót đuôi tăng cường."""
        rules = {r.rule_id: r for r in build_default_rules()}
        raw_v = DEFAULT_VOCAB_CSV.read_text(encoding="utf-8-sig")
        self.assertEqual(DEFAULT_VOCAB_CSV.read_bytes()[:3], b"\xef\xbb\xbf")
        self.assertEqual(raw_v, unicodedata.normalize("NFC", raw_v))
        v_rows = list(csv.DictReader(io.StringIO(raw_v)))
        self.assertEqual(len(v_rows), 2378)
        for row in v_rows:
            hint = row["replacement_hint"].strip()
            if not hint:
                continue
            fs = run_booster_checks(rules, build_scan_buffer(hint), None, None, make_finding)
            self.assertEqual(fs, [], f"Gợi ý vocab dính booster [{row['term']}]: {hint} -> {fs}")

        raw_g = DEFAULT_GRAMMAR_CSV.read_text(encoding="utf-8-sig")
        self.assertEqual(DEFAULT_GRAMMAR_CSV.read_bytes()[:3], b"\xef\xbb\xbf")
        self.assertEqual(raw_g, unicodedata.normalize("NFC", raw_g))
        g_rows = list(csv.DictReader(io.StringIO(raw_g)))
        self.assertEqual(len(g_rows), 56)
        for row in g_rows:
            for col in ("description_vi", "better_example"):
                txt = row[col].strip()
                if txt:
                    self.assertEqual(run_booster_checks(rules, build_scan_buffer(txt), None, None, make_finding), [])

        cli_probe = "Giải nghĩa chữ viết tắt 'KTNB' ở lần đầu. Căn cứ tiêu chuẩn 85-100: Đạt chuẩn phát hành."
        self.assertEqual(run_booster_checks(rules, build_scan_buffer(cli_probe), None, None, make_finding), [])
        for hint in BOOSTER_HINTS:
            self.assertEqual(self.scanner.scan_text(hint, profile="all").findings, [], f"Hint tự kích hoạt: {hint}")
        for rel, banned_snips in (
            ("scripts/_vi_norm_checks.py", ("ngay lần đầu xuất hiện",)),
            ("scripts/_vi_regex_anchors.py", ("báo lỗi ngay", "từ chối ngay")),
            ("scripts/_vi_extra_rules.py", ("ngay trong câu",)),
            ("scripts/_vi_report_score.py", ("ngay trong câu", "Chuẩn phát hành ngay")),
        ):
            src = (ROOT / rel).read_text(encoding="utf-8")
            for snip in banned_snips:
                self.assertNotIn(snip, src, f"{rel} còn sót '{snip}'")

    def test_v320_parity_and_headroom_caps(self) -> None:
        """Khớp phiên bản 3.2.0, giữ trần <=500 dòng mọi tệp và SemanticMasker <=15 phương thức."""
        self.assertEqual((VERSION, SCHEMA_VERSION), ("3.2.0", "3.2.0"))
        self.assertIn("## [3.2.0]", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"], "3.2.0")
        self.assertLessEqual(len((SCRIPTS_DIR / "_vi_booster_checks.py").read_text(encoding="utf-8").splitlines()), 320)
        self.assertLessEqual(len((TESTS_DIR / "test_v320.py").read_text(encoding="utf-8").splitlines()), 380)
        for folder in (SCRIPTS_DIR, TESTS_DIR):
            for py_p in folder.glob("*.py"):
                self.assertLessEqual(len(py_p.read_text(encoding="utf-8").splitlines()), 500, py_p.name)
        tree = ast.parse((SCRIPTS_DIR / "_vi_masker.py").read_text(encoding="utf-8"))
        cls_node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "SemanticMasker")
        self.assertLessEqual(len([n for n in cls_node.body if isinstance(n, ast.FunctionDef)]), 15)


if __name__ == "__main__":
    unittest.main()
