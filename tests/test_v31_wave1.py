"""Kiểm thử hồi quy đầy đủ cho Wave 1 (`vocab`, `grammar` regex, chuẩn hóa và RE2/ReDoS)."""

from __future__ import annotations

import csv
import re
import sys
import time
import unittest
from pathlib import Path
from typing import ClassVar

_ROOT = Path(__file__).resolve().parent.parent
_SCRIPTS_DIR = _ROOT / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _vi_docx_dhdna import _sentence_length_stats  # noqa: E402
from _vi_hygiene_rules import _VI_HYGIENE_CHECKS  # noqa: E402
from _vi_norm_checks import _WAVE1_HINT_TABLE  # noqa: E402
from _vi_regex_anchors import (  # noqa: E402
    _LEX001_SUBSTR_HINTS,
    _RULE_FALLBACK_SUGGESTIONS,
    _TONE002_SUBSTR_HINTS,
    _TRANS005_PREFIX_HINTS,
)
from _vi_scanner_core import ViScanner  # noqa: E402
from _vi_types import LOANWORDS_REVIEW_META, compile_rule_regex  # noqa: E402

_WAVE15_BAD_TERMS: tuple[str, ...] = (
    "chốt cứng",
    "gán cứng",
    "hạn cứng",
    "luật cứng",
    "mốc cứng",
    "rào cứng",
    "đóng trắng",
    "xóa trắng",
    "để trắng",
    "bỏ trắng",
    "gỡ trắng",
    "quét trắng",
    "dọn trắng",
    "chạy trắng",
    "danh sách trắng",
    "xóa mềm",
    "khóa mềm",
    "hạn mềm",
    "dừng mềm",
    "cảnh báo mềm",
    "khóa chết",
    "kẹt chết",
    "hạn chết",
    "số trần",
    "phần trăm trần",
    "đọc lạnh",
    "chạy khô",
    "dữ liệu sống",
    "vấn đề lõi",
    "lỗi lõi",
    "luật lõi",
    "siết gắt",
    "chặn gắt",
    "lọc gắt",
    "đánh gắt",
)


class TestWave1VocabAndGuards(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def _rids(self, text: str, profile: str = "general") -> set[str]:
        return {f.rule_id for f in self.scanner.scan_text(text, profile=profile).findings}

    def test_r009_to_r017_harsh_modifiers_and_exemptions(self) -> None:
        self.assertIn("VIS-LEX-001", self._rids("Quy trình yêu cầu tắt cứng chức năng báo cáo cũ."))
        self.assertNotIn("VIS-LEX-001", self._rids("Kỹ thuật viên tắt cứng máy chủ khi nâng cấp UPS."))

        self.assertIn("VIS-LEX-001", self._rids("Hệ thống tự động ngắt cứng phiên làm việc của khách hàng."))
        self.assertNotIn("VIS-LEX-001", self._rids("Thợ điện kiểm tra aptomat ngắt cứng khi quá tải."))
        self.assertIn("VIS-LEX-001", self._rids("Quản trị viên ngắt cứng máy chủ đang chạy dịch vụ."))

        self.assertIn("VIS-LEX-001", self._rids("Đơn vị đóng cứng danh mục phê duyệt trước quý 4."))
        self.assertNotIn("VIS-LEX-001", self._rids("Lớp keo đông tụ đóng cứng sau 4 giờ thi công bê tông."))

        self.assertIn("VIS-LEX-001", self._rids("Quy định cho phép cắt thẳng khoản phụ cấp chưa đạt chuẩn."))
        for ok_sent in (
            "Đoạn mặt cắt thẳng cho thấy lõi tấm thép đạt chuẩn.",
            "Công ty khấu trừ bằng cách cắt thẳng vào tiền lương tháng.",
            "Tuyến đường mới cắt thẳng qua khu đất quy hoạch.",
        ):
            self.assertNotIn("VIS-LEX-001", self._rids(ok_sent), ok_sent)

        self.assertIn(
            "VIS-LEX-001", self._rids("Bản nháp xóa thẳng lịch sử, dừng sạch dịch vụ, chặn sạch và gỡ sạch lỗi.")
        )

    def test_r032_r034_r036_r039_r042_r043_vocab(self) -> None:
        self.assertIn("VIS-CLICHE-003", self._rids("Đây là phương án tối ưu nhất để tái lập lại hệ thống."))
        self.assertIn("VIS-AI-004", self._rids("Cần chỉ ra rằng 14 hồ sơ còn thiếu chữ ký."))
        self.assertIn("VIS-AI-004", self._rids("Điều quan trọng là phải rà soát đủ số liệu."))
        self.assertNotIn("VIS-AI-004", self._rids("Báo cáo ghi nhận điều quan trọng là cần đối chiếu lại số dư."))

        self.assertIn("VIS-LEX-001", self._rids("Đề xuất xem sét lại hồ sơ có kết quả xuất xắc."))
        self.assertNotIn("VIS-LEX-001", self._rids("Kỹ thuật viên kiểm tra hiện trường xem sét đánh và xem sét gỉ."))

        self.assertIn("VIS-LEX-001", self._rids("Lãnh đạo phải làm một quyết định vượt qua hàng rào vô hình."))
        self.assertNotIn("VIS-RHET-002", self._rids("Hệ thống là một phần không thể thiếu trong kế hoạch."))
        dense = (
            "Hệ thống là một phần không thể thiếu và chìa khóa thành công của đơn vị. "
            "Giải pháp này mang lại nhiều lợi ích và mở ra nhiều cơ hội mới."
        )
        self.assertIn("VIS-RHET-002", self._rids(dense))
        self.assertIn("VIS-LEX-001", self._rids("Quy định đóng trắng bảng và xóa trắng dữ liệu cũ."))
        self.assertNotIn("VIS-LEX-001", self._rids("Nông dân mất trắng sau bão, trắng tay rời quê."))
        self.assertNotIn("VIS-LEX-001", self._rids("Quy trình chống tẩy trắng tiền và giấy trắng mực đen."))
        self.assertNotIn("VIS-LEX-001", self._rids("Bản cứng lưu tủ, ổ cứng sao lưu trên nền trắng màn hình trắng."))
        self.assertIn("VIS-TONE-001", self._rids("Đáng nhẽ phải rà lại, túm lại là chưa đạt.", profile="audit_report"))

    def test_wave15_physical_modifiers_and_exemptions(self) -> None:
        for term in _WAVE15_BAD_TERMS:
            self.assertIn("VIS-LEX-001", self._rids(f"Đơn vị áp dụng {term} trong kỳ báo cáo."), term)
        self.assertIn("VIS-LEX-001", self._rids("Nhà thầu giữ hạn cứng ngày 15/12 để đổ bê tông."))
        self.assertIn("VIS-LEX-001", self._rids("Cần chống tẩy trắng tiền và không để trắng lý do."))

        clean_cases = (
            "Người dân mất trắng tài sản và trắng tay sau đợt lũ.",
            "Cơ quan chức năng kiểm tra hành vi tẩy trắng nguồn tiền phi pháp.",
            "Hai bên lập hợp đồng giấy trắng mực đen trước công chứng viên.",
            "Thiết bị hiển thị màn hình trắng hoặc trang trắng ở trang cuối.",
            "Nhân viên mặc áo trắng trên nền trắng có gắn màu trắng đồng bộ.",
            "Kỹ sư thay ổ cứng máy chủ, giữ bản cứng và kiểm tra phần cứng lẫn phần mềm.",
            "Ngân hàng áp dụng giá trần, lãi suất trần và số tiền trần dưới trần nhà mới.",
            "Công ty giữ nguyên giá trị cốt lõi, đóng băng tuyển dụng và làm sạch dữ liệu.",
            "Chuẩn mực Basel III trở thành luật cứng về tỷ lệ an toàn vốn tại nhiều quốc gia.",
            "Đội thi công lắp đặt rào cứng bê tông quanh công trường giao thông.",
            "Người dùng bỏ trắng ô ghi chú hoặc để trắng trang cuối của tờ khai.",
            "Thiết bị chạy khô dầu hoặc máy bơm chạy khô sẽ hỏng bạc đạn.",
            "Không gán cứng mật khẩu trong mã nguồn hay để lộ token.",
            "Cơ sở dữ liệu dùng trường deleted_at để xóa mềm bản ghi SQL.",
            "Cảm biến truyền dữ liệu sống từ buồng nuôi cấy tế bào.",
            "Tường lửa áp dụng danh sách trắng IP đúng chuẩn an ninh mạng.",
        )
        for txt in clean_cases:
            self.assertEqual(self._rids(txt), set(), txt)

    def test_hints_and_descriptions_self_lint_clean(self) -> None:
        bad: list[tuple[str, list[tuple[str, str]]]] = []
        sq_re = re.compile(r"'[^']{1,120}'")
        samples: list[tuple[str, str]] = [
            ("META:note", LOANWORDS_REVIEW_META["note"]),
            *(("HYGIENE", item[1]) for item in _VI_HYGIENE_CHECKS),
            *(("STYLO", w) for w in _sentence_length_stats([5, 5, 5, 40], max_table_sent=40)[2]),
            *(("FALLBACK:" + k, v) for k, v in _RULE_FALLBACK_SUGGESTIONS.items()),
            *(("LEX001", v) for _, v in _LEX001_SUBSTR_HINTS),
            *(("TRANS005", v) for _, v in _TRANS005_PREFIX_HINTS),
            *(("TONE002", v) for _, v in _TONE002_SUBSTR_HINTS),
            *(("WAVE1:" + rk, v) for rk, _, v in _WAVE1_HINT_TABLE),
        ]
        with (_ROOT / "data" / "vocab.csv").open(encoding="utf-8-sig", newline="") as f:
            samples.extend(
                (f"vocab:{r['term']}", r["replacement_hint"]) for r in csv.DictReader(f) if r["replacement_hint"]
            )
        with (_ROOT / "data" / "grammar.csv").open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                samples.append((f"gram:{r['rule_id']}:desc", r["description_vi"]))
                hits_ex = [(fn.rule_id, fn.matched_text) for fn in self.scanner.scan_text(r["better_example"]).findings]
                if hits_ex:
                    bad.append((f"gram:{r['rule_id']}:better", hits_ex))
        for loc, msg in samples:
            hits = [(fn.rule_id, fn.matched_text) for fn in self.scanner.scan_text(sq_re.sub('""', msg)).findings]
            if hits:
                bad.append((loc, hits))
        self.assertEqual(bad, [])


class TestWave1GrammarAndNorms(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def _rids(self, text: str, profile: str = "general") -> set[str]:
        return {f.rule_id for f in self.scanner.scan_text(text, profile=profile).findings}

    def test_r021_r023_r028_r033_r035(self) -> None:
        tbl = "| Mục | Nội dung |\n|---|---|\n| 1 | Các vấn đề trên cần xử lý ngay. |"
        hits_tbl = [f for f in self.scanner.scan_text(tbl).findings if f.rule_id == "VIS-STRUCT-001"]
        self.assertTrue(hits_tbl and not hits_tbl[0].matched_text.startswith("|"))
        self.assertIn("VIS-STRUCT-001", self._rids("Các nội dung nêu trên đã gửi tới bảng bên dưới."))
        self.assertNotIn("VIS-STRUCT-001", self._rids("Nơi nhận:\n- Như trên;\n- Lưu VT."))

        self.assertIn("VIS-AI-002", self._rids("Cần bổ sung số liệu TODO trước khi gửi."))
        self.assertNotIn("VIS-AI-002", self._rids("Giá trị TBC đạt 12,5 triệu đồng mỗi tháng."))

        self.assertIn("VIS-STRUCT-005", self._rids("Theo Điểm a, khoản 2 Điều 15 (Khoản 2 Điều 5).", profile="legal"))
        self.assertNotIn(
            "VIS-STRUCT-005",
            self._rids("Điểm a, khoản 2 Điều 15 quy định.\n- Khoản 2 Điều 5 áp dụng.", profile="legal"),
        )

        self.assertIn("VIS-CLICHE-003", self._rids("Đây là phương án rất tối ưu và cực kỳ tuyệt đối."))
        self.assertNotIn("VIS-CLICHE-003", self._rids("Quyền lực tối ưu quá trình kiểm soát định kỳ."))

        self.assertIn("VIS-LEX-001", self._rids("Biện pháp cứu cánh giúp giải quyết thiếu hụt vốn."))

    def test_r037_r038_r040_r041(self) -> None:
        self.assertIn("VIS-TRANS-001", self._rids("Báo cáo đã được lập và đối soát bởi Phòng Kế toán."))
        self.assertIn("VIS-TRANS-004", self._rids("Việc này xử lý một cách kịp thời và công bố một cách minh bạch."))
        self.assertNotIn("VIS-TRANS-004", self._rids("Đây là một cách kịp thời để giảm sai sót."))
        self.assertNotIn("VIS-TRANS-004", self._rids("Cổ đông tham gia một cách trực tiếp hoặc gián tiếp tại đại hội."))

        self.assertIn("VIS-TRANS-008", self._rids("Chuyên gia đến từ Phòng Rủi ro đề xuất điều chỉnh."))
        self.assertNotIn("VIS-TRANS-008", self._rids("Tham dự buổi họp có chuyên gia đến từ Phòng Rủi ro."))

        self.assertIn("VIS-TRANS-005", self._rids("Từ dữ liệu năm 2025 đã cho thấy sai sót trong khâu đối soát."))
        self.assertNotIn(
            "VIS-TRANS-005", self._rids("Qua báo cáo đã phản ánh ở Mục 1, đơn vị đề xuất điều chỉnh quy trình.")
        )

    def test_r026_r027_r029_r030_r031_norms(self) -> None:
        self.assertIn("VIS-STRUCT-002", self._rids("Hoạt động hòa giải giúp hoà nhập nhanh."))
        self.assertNotIn("VIS-STRUCT-002", self._rids("Công ty TNHH Hòa Bình gửi báo cáo hoà giải."))

        self.assertIn("VIS-STRUCT-002", self._rids("Hà Nội, ngày 5 tháng 2 năm 2026\nNội dung chính.", profile="legal"))
        self.assertNotIn(
            "VIS-STRUCT-002", self._rids("Hà Nội, ngày 05 tháng 02 năm 2026\nNội dung chính.", profile="legal")
        )

        self.assertIn("VIS-STRUCT-002", self._rids("Tổng thu 1.230,5 tỷ đồng nhưng chi 1,250.5 tỷ đồng."))
        self.assertNotIn("VIS-STRUCT-002", self._rids("Tổng thu 1.230,5 tỷ đồng và thanh toán 1,250.5 USD."))
        self.assertIn("VIS-STRUCT-002", self._rids("Trọng lượng đạt 10kg với tỷ lệ 52 %."))
        self.assertNotIn("VIS-STRUCT-002", self._rids("Chạy bộ 21km không bị chuột rút.", profile="social_media"))
        self.assertNotIn("VIS-STRUCT-002", self._rids("Trạm 110kV trễ 500ms trên mặt bằng 100m2 với bộ nhớ 16GB."))

        self.assertIn("VIS-STRUCT-002", self._rids("Chỉ số K.P.I. tăng trưởng ổn định."))
        self.assertIn("VIS-STRUCT-002", self._rids("Nhóm ABCD chưa gửi hồ sơ kiểm toán.", profile="audit_report"))
        self.assertNotIn("VIS-STRUCT-002", self._rids("Nhóm HĐQT gửi QPS qua API cho CNTT.", profile="audit_report"))

        self.assertIn("VIS-FMT-002", self._rids("Tóm lại, cần rà lại quy trình. Tóm lại, nên đóng sớm."))
        self.assertIn("VIS-FMT-002", self._rids("Tóm lại, cần rà lại quy trình.\r\nTóm lại, nên đóng sớm."))
        self.assertNotIn(
            "VIS-FMT-002",
            self._rids("Tóm lại, cần rà lại quy trình. Đội kiểm toán đã gửi biên bản. Tóm lại, nên đóng sớm."),
        )
        rep = self._rids("Chúng tôi kiểm tra sổ quỹ. Chúng tôi đối chiếu chứng từ. Chúng tôi lập biên bản.")
        self.assertIn("VIS-FMT-005", rep)

    def test_adversarial_regressions(self) -> None:
        self.assertIn("VIS-STRUCT-005", self._rids("Theo điểm a, Khoản 2 Điều 15 Luật Đầu tư.", profile="legal"))
        self.assertNotIn(
            "VIS-TRANS-005",
            self._rids("Đoàn đã kiểm tra 50 hồ sơ. Qua kết quả kiểm tra đã cho thấy, đơn vị còn thiếu 5 chứng từ."),
        )
        self.assertIn("VIS-TRANS-005", self._rids("Qua số liệu đã cho thấy tỷ lệ lỗi tăng 12,5% trong quý III."))
        hints = [
            f.suggestion_vi
            for f in self.scanner.scan_text("Đúc kết từ thực tế cho thấy quy trình còn chậm 5 ngày.").findings
            if f.rule_id == "VIS-TRANS-005"
        ]
        self.assertTrue(hints and "chủ thể rõ ràng" in hints[0])
        self.assertIn("VIS-TRANS-008", self._rids("Đề xuất đến từ nhóm vận hành về quy trình kiểm soát đã duyệt."))
        self.assertNotIn("VIS-TRANS-008", self._rids("Đại diện đến từ Sở Tài chính phát biểu tại hội nghị."))
        self.assertIn("VIS-STRUCT-002", self._rids("Hà Nội, ngày 5 tháng 2 năm 2026\nNội dung chính.", profile="all"))
        self.assertIn("VIS-STRUCT-002", self._rids("**Hà Nội, ngày 5 tháng 2 năm 2026**\nNội dung.", profile="legal"))
        self.assertNotIn(
            "VIS-STRUCT-002", self._rids("Theo báo cáo, ngày 5 tháng 3 năm 2026 đơn vị mới nộp.", profile="legal")
        )
        self.assertNotIn("VIS-STRUCT-002", self._rids("| Tổng giao dịch | 100 | % đạt chuẩn |"))
        self.assertNotIn("VIS-STRUCT-002", self._rids("## BÁO CÁO NGHIÊN CỨU DOANH NGHIỆP", profile="audit_report"))
        self.assertIn("VIS-STRUCT-002", self._rids("Nhóm ABCD chưa gửi hồ sơ kiểm toán.", profile="all"))
        self.assertNotIn(
            "VIS-FMT-005",
            self._rids(
                "Nội dung gồm ba mục: 1. Nhóm thứ nhất rất dài. 2. Nhóm thứ nhất rất dài. 3. Nhóm thứ nhất rất dài."
            ),
        )
        self.assertIsNotNone(self.scanner.scan_text("`a\u2028b` — test.", profile="all"))
        self.assertEqual(self._rids("Dự án xong (giai đoạn 1; giai đoạn 2) đúng hạn."), set())
        self.assertIn("VIS-FMT-003", self._rids("Dự án xong; chờ duyệt."))

    def test_wave1_re2_compatibility_and_redos_speed(self) -> None:
        adv_short = ("Trong bối cảnh nền kinh tế số " * 1800) + "!"
        adv_long = ("Trong bối cảnh nền kinh tế số " * 7200) + "!"
        unsafe = re.compile(r"\(\?[=!<]|\\[1-9]")
        for rid, rule in self.scanner.rules.items():
            pat = rule.regex_or_algorithm
            if pat == "VOCAB" or pat.startswith("ALGO:"):
                continue
            self.assertIsNone(unsafe.search(pat), f"{rid} vi phạm RE2")
            rx = compile_rule_regex(pat)
            t0 = time.perf_counter()
            list(rx.finditer(adv_short))
            ms_short = (time.perf_counter() - t0) * 1000
            t1 = time.perf_counter()
            list(rx.finditer(adv_long))
            ms_long = (time.perf_counter() - t1) * 1000
            self.assertLess(ms_long, 500.0, rid)
            self.assertLessEqual(ms_long, max(ms_short * 8.0, 120.0), rid)
