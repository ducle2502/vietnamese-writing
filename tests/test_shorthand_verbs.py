#!/usr/bin/env python3
"""Kiểm thử 4 nhóm động từ rút gọn, ghép tắt kiểu sổ tay và khẩu ngữ công sở (`VIS-TONE-001`)."""

from __future__ import annotations

import csv
import io
import re
import sys
import time
import unittest
from pathlib import Path
from typing import ClassVar

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
SCRIPTS_DIR = ROOT / "scripts"
for _dir in (str(SCRIPTS_DIR), str(TESTS_DIR)):
    if _dir not in sys.path:
        sys.path.insert(0, _dir)

from _vi_masker import build_scan_buffer, make_finding  # noqa: E402
from _vi_rules_data import DEFAULT_GRAMMAR_CSV, DEFAULT_VOCAB_CSV, build_default_rules  # noqa: E402
from _vi_shorthand_checks import SHORTHAND_HINTS, SHORTHAND_PATTERNS, run_shorthand_checks  # noqa: E402
from vi_scanner import ViScanner  # noqa: E402

_RE2_UNSAFE_RE = re.compile(r"\(\?[=!<]|\\[1-9]")
_EXPECTED_PROFILES = ["general", "audit_report", "academic", "legal", "translation"]

_GROUP1_AND_2_SAMPLES: tuple[str, ...] = (
    "Phòng Kế toán soát lỗi trong báo cáo tài chính.",
    "Nhóm kiểm toán soát xét hồ sơ định kỳ.",
    "Tác giả đọc soát bản thảo trước khi nộp.",
    "Bộ phận nghiệp vụ xem soát lại toàn bộ phụ lục.",
    "Phòng Kiểm toán truy soát nguồn gốc giao dịch.",
    "Nhân viên dò lỗi trước khi gửi khách hàng.",
    "Cán bộ soi lỗi trong báo cáo tài chính.",
    "Kiểm toán viên soi kỹ bảng số liệu quý III.",
    "Phòng Kế toán kiểm lại số liệu quý III.",
    "Đoàn kiểm tra kiểm chéo hai bảng số liệu.",
    "Phòng Pháp chế kiểm xét hồ sơ thanh toán.",
    "Nhóm dự án rà kiểm danh sách chi nhánh.",
    "Kế toán khớp số giữa hai báo cáo.",
    "Đơn vị đối khớp chứng từ kế toán.",
    "Chuyên viên so hai bảng số liệu của hai quý.",
    "Nhóm biên tập chỉnh lại câu chữ trong báo cáo.",
    "Phòng Tài chính chỉnh số liệu trước khi trình.",
    "Tác giả chỉnh nhẹ phần mở bài cho gọn.",
    "Trưởng phòng báo lãnh đạo trước thứ Sáu.",
    "Chi nhánh báo lại kết quả cho phòng Kế toán.",
    "Hội đồng xét lại đề xuất của chi nhánh.",
    "Phòng Nghiệp vụ thẩm hồ sơ vay vốn.",
    "Chuyên viên trình sếp ký trước 17 giờ.",
)

_GROUP3_AND_4_SAMPLES: tuple[str, ...] = (
    "Phòng Kế toán rà lỗi trong báo cáo.",
    "Đội dự án rà lại bảng số liệu quý III.",
    "Phòng Kế hoạch chốt báo cáo cuối tuần.",
    "Cuộc họp chốt lại danh sách hạng mục.",
    "Ban lãnh đạo chốt hạ phương án cuối cùng.",
    "Đoàn kiểm toán chốt kết luận sau đối chiếu.",
    "Ban Giám đốc duyệt lại hạn mức chi tiêu.",
    "Hội đồng duyệt hồ sơ vay vốn trong tuần này.",
    "Dự án đang vướng tiến độ ở khâu nghiệm thu.",
    "Đơn vị vướng hồ sơ chứng từ từ đầu tháng.",
    "Phòng Tài chính cấp số cho ban giám đốc.",
    "Hồ sơ đang ở bước trình duyệt cuối cùng.",
    "Biên tập viên gọt câu cho ngắn hơn.",
    "Nhóm kiểm tra nhặt lỗi chính tả trước khi in.",
    "Công cụ bắt lỗi câu dài trong văn bản.",
    "Nhóm biên tập bắt sạn trong bản thảo.",
    "Phòng Tài chính chạy lại số liệu quý IV.",
    "Nhân viên kéo số liệu từ hệ thống kế toán.",
    "Kỹ thuật viên đổ dữ liệu sang máy chủ mới.",
    "Phòng Tổng hợp gom số liệu từ năm chi nhánh.",
    "Ban quản lý đẩy tiến độ thi công.",
    "Phòng Kế hoạch đẩy hồ sơ sang bộ phận pháp chế.",
    "Lãnh đạo ép tiến độ bàn giao dự án.",
    "Đội vận hành vá lỗ hổng trong quy trình phê duyệt.",
    "Đơn vị bịt lỗ hổng trong khâu đối chiếu.",
    "Hợp đồng gài điều khoản phạt chậm thanh toán.",
)

_CLEAN_LEXICAL_SAMPLES: tuple[str, ...] = (
    "Đoàn kiểm tra rà soát, kiểm soát và đối soát chứng từ định kỳ.",
    "Ngân hàng tra soát giao dịch chuyển khoản còn nhân viên soát vé làm việc bình thường.",
    "Uy tín cần kiểm chứng từ người dùng và kiểm chứng từ nhiều nguồn trước khi công bố.",
    "Câu văn còn rườm rà nên đội công binh phải rà phá bom mìn đúng quy trình.",
    "Đơn vị chỉnh sửa, điều chỉnh, cân chỉnh, chấn chỉnh, hiệu chỉnh và hoàn chỉnh tài liệu nghiêm chỉnh.",
    "Bộ phận thông báo lại, cảnh báo sớm và dự báo trước rủi ro vận hành.",
    "Hội đồng xem xét lại, phê duyệt hồ sơ, xét duyệt chứng từ, ký duyệt báo cáo và thẩm định dự án.",
    "Kiểm toán viên mở trình duyệt web để đối chiếu dữ liệu công khai.",
    "Phòng Tài chính cung cấp số liệu, cung cấp số tài chính và cấp số công văn nội bộ.",
    "Tỷ lệ khớp dữ liệu đạt chuẩn còn chứng từ đã khớp hoàn toàn và khớp lệnh thành công.",
    "So với năm trước và khi so sánh hai bảng, phương án giúp dò tìm nguyên nhân chính xác.",
    "Bệnh viện nội soi tiêu hóa còn sân bay dùng máy soi chiếu hành lý.",
    "Thủ tục còn vướng mắc là điểm then chốt tại chốt phiên giao dịch và ngày chốt danh sách cổ đông.",
    "Hệ thống thắt chốt an toàn và kịp thời vá lỗ hổng bảo mật CVE trước giờ vận hành.",
)

_CLEAN_MASKING_SAMPLES: tuple[str, ...] = (
    'Biên bản ghi nguyên văn: "soát lỗi, rà lại số liệu, chốt báo cáo, gọt câu".',
    "Mã cấu hình `soát lỗi` nằm trong khối:\n```text\nsoát xét, đẩy tiến độ, vá lỗ hổng\n```",
)


class TestShorthandVerbChecks(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def _assert_tone_hits(self, samples: tuple[str, ...]) -> None:
        for sent in samples:
            for prof in ("general", "audit_report", "all"):
                rep = self.scanner.scan_text(sent, profile=prof)
                hits = [f for f in rep.findings if f.rule_id == "VIS-TONE-001" and f.severity == "warning"]
                self.assertTrue(hits, f"Bỏ sót VIS-TONE-001 ({prof}): {sent}")
                self.assertEqual(hits[0].applicable_profiles, _EXPECTED_PROFILES)

    def test_four_shorthand_groups_detected(self) -> None:
        """Cả 4 nhóm động từ rút gọn và khẩu ngữ công sở kích hoạt `VIS-TONE-001` ở mức `warning`."""
        self._assert_tone_hits(_GROUP1_AND_2_SAMPLES)
        self._assert_tone_hits(_GROUP3_AND_4_SAMPLES)
        self._assert_tone_hits(
            (
                "CHUYÊN VIÊN SO\tSỐ LIỆU HAI QUÝ.",
                "KỸ THUẬT VIÊN ĐỔ\tDỮ LIỆU SANG MÁY CHỦ.",
                "LÃNH ĐẠO ÉP\tTIẾN ĐỘ BÀN GIAO.",
                "ĐƠN VỊ VÁ LỖ HỔNG QUY TRÌNH.",
            )
        )

    def test_profile_and_linguistic_exemptions(self) -> None:
        """Nhóm `marketing`/`social_media`, từ ghép chuẩn và ngoặc kép/mã nguồn không báo nhầm."""
        for sent in (*_GROUP1_AND_2_SAMPLES[:4], *_GROUP3_AND_4_SAMPLES[:4]):
            for prof in ("marketing", "social_media"):
                rep = self.scanner.scan_text(sent, profile=prof, active_rule_ids={"VIS-TONE-001"})
                self.assertEqual(rep.findings, [], f"Không miễn trừ profile {prof}: {sent}")
        for sent in (*_CLEAN_LEXICAL_SAMPLES, *_CLEAN_MASKING_SAMPLES):
            rep = self.scanner.scan_text(sent, profile="all", active_rule_ids={"VIS-TONE-001"})
            self.assertEqual(rep.findings, [], f"Dương tính giả trên: {sent} -> {rep.findings}")

    def test_re2_safety_speed_and_hint_self_lint(self) -> None:
        """Biểu thức sạch lookaround/backref, chạy <30 ms và toàn bộ gợi ý đạt 0 lỗi."""
        for pat in SHORTHAND_PATTERNS:
            self.assertIsNone(_RE2_UNSAFE_RE.search(pat), f"Không tương thích RE2: {pat}")
            if any(flag in pat for flag in ("(?=", "(?!", "(?<=", "(?<!")):
                self.fail(f"Lookaround bị cấm: {pat}")

        rules = {r.rule_id: r for r in build_default_rules()}
        payloads = (
            "soát lỗi và chỉnh số liệu khi đẩy tiến độ " * 1000,
            "rà soát và chỉnh sửa tài liệu khi cung cấp số liệu " * 1000,
        )
        for text in payloads:
            buf = build_scan_buffer(text)
            t0 = time.perf_counter()
            hits = run_shorthand_checks(rules, buf, None, None, make_finding)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            self.assertLess(elapsed_ms, 30.0, f"Quá chậm ({elapsed_ms:.1f} ms)")
            self.assertIsInstance(hits, list)

        for hint in SHORTHAND_HINTS:
            self.assertEqual(self.scanner.scan_text(hint, profile="all").findings, [], f"Hint tự kích hoạt: {hint}")

    def test_vocab_and_grammar_examples_zero_shorthand(self) -> None:
        """Toàn bộ gợi ý trong `vocab.csv` và `better_example` của `grammar.csv` sạch từ rút gọn."""
        rules = {r.rule_id: r for r in build_default_rules()}
        for row in csv.DictReader(io.StringIO(DEFAULT_VOCAB_CSV.read_text(encoding="utf-8-sig"))):
            hint = row["replacement_hint"].strip()
            if hint:
                fs = run_shorthand_checks(rules, build_scan_buffer(hint), None, None, make_finding)
                self.assertEqual(fs, [], f"Gợi ý vocab dính shorthand [{row['term']}]: {hint} -> {fs}")
        for row in csv.DictReader(io.StringIO(DEFAULT_GRAMMAR_CSV.read_text(encoding="utf-8-sig"))):
            ex = row["better_example"].strip()
            if ex:
                fs = run_shorthand_checks(rules, build_scan_buffer(ex), None, None, make_finding)
                self.assertEqual(fs, [], f"better_example dính shorthand [{row['rule_id']}]: {ex} -> {fs}")


if __name__ == "__main__":
    unittest.main()
