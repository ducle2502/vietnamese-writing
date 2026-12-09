"""Kiểm thử 2 chiều cho luật cấm `động từ + gọn` và `vắng` / `vắng mặt` / `vắng bóng` (`VIS-RHET-003`)."""

from __future__ import annotations

import re
import sys
import time
import unittest
from pathlib import Path
from typing import ClassVar

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from _vi_masker import build_scan_buffer, make_finding  # noqa: E402
from _vi_metaphor_ctx import _VANG_ABS_NOUNS, _VANG_ABSTRACT_VETO_RE, LITERAL_METAPHOR_CTX  # noqa: E402
from _vi_report_score import score_text  # noqa: E402
from _vi_scanner_core import ViScanner  # noqa: E402
from _vi_shorthand_checks import (  # noqa: E402
    _GON_ABS_VETO_RE,
    _GON_PHYS_OBJ_RE,
    _GON_PHYS_VERB_RE,
    _VERB_GON_PATTERN,
    SHORTHAND_PATTERNS,
    scan_verb_gon,
)

_RE2_UNSAFE_RE = re.compile(r"\(\?[=!<]|\\[1-9]")

_VERB_GON_POSITIVE: tuple[str, ...] = (
    "Biên tập viên cắt gọn đoạn mở đầu còn hai câu.",
    "Tác giả viết gọn phần tóm tắt xuống 80 từ.",
    "Trưởng phòng chốt gọn phương án trước 16 giờ.",
    "Nhóm phân tích gom gọn dữ liệu về một bảng.",
    "Báo cáo tóm gọn nguyên nhân trong ba gạch đầu dòng.",
    "Đơn vị xử lý gọn các hồ sơ tồn đọng từ quý trước.",
    "Tài liệu gói gọn toàn bộ quy trình vào một trang.",
    "Kỹ sư gộp gọn hai bảng đối chiếu thành một.",
    "Nhân viên ghi gọn kết quả vào cột ghi chú.",
    "Nhóm dự án giữ gọn phạm vi triển khai trong quý này.",
    "Biên tập viên sửa gọn câu văn dài hơn 40 từ.",
    "Chi phí vận hành nằm gọn trong mức 150 triệu đồng.",
    "Bộ phận kỹ thuật lọc gọn danh sách khách hàng trùng lặp.",
    "Báo cáo tách gọn phần số liệu riêng khỏi nhận xét.",
    "Hệ thống nén gọn tệp đính kèm trước khi gửi.",
    "Ban điều hành siết gọn thủ tục duyệt chi.",
    "Nhóm phát triển khóa gọn quyền truy cập vào cuối ngày.",
    "Quản trị viên khoá gọn tài khoản tạm thời.",
    "Trưởng ca báo gọn tình hình trực về phòng điều hành.",
    "Bộ phận giao nhận đóng gọn lô hàng trong buổi sáng.",
    "Nhà thầu ôm gọn toàn bộ gói việc phụ trợ.",
    "Đoạn văn nuốt gọn các ý phụ khiến người đọc khó theo dõi.",
    "Tác giả túm gọn lập luận vào hai dòng cuối.",
    "Nhân sự trình bày gọn nội dung thay đổi theo từng mục.",
    "Nhóm kiểm toán tổng hợp gọn các sai sót trọng yếu.",
    "Biên tập viên viết lại gọn phần kết luận báo cáo.",
    "Tác giả sửa bài cho gọn trước khi gửi bản in.",
    "Nhân viên cắt bớt cho gọn phần phụ lục trùng lặp.",
    "Nhóm thực hiện xếp gọn báo cáo thành một bộ hồ sơ.",
    "Quản lý dọn gọn quy trình làm việc còn bốn bước.",
    "Thủ tục dọn gọn bàn giao giữa hai ca trực chưa có biên bản.",
    "Đơn vị xếp gọn tài sản vô hình vào một khoản mục chung.",
    "Biên tập viên viết lại cho thật gọn phần mở đầu.",
    "Nhóm phân tích tóm tương đối gọn các nguyên nhân.",
    "Tác giả viết rất gọn phần kết luận.",
    "Đơn vị nắm gọn quy trình xử lý khiếu nại.",
    "Ban giám đốc thu xếp gọn nhân sự phòng họp báo.",
    "Phòng làm việc sắp xếp gọn thủ tục thanh toán.",
    "Nhóm đã khóa chặt gọn phạm vi dự án.",
    "Nhân viên dọn cho gọn báo cáo trong phòng làm việc.",
)

_VANG_POSITIVE: tuple[str, ...] = (
    "Các dấu hiệu cảnh báo sớm gần như vắng bóng trong báo cáo.",
    "Cuộc họp cổ đông năm nay vắng bóng các câu hỏi phản biện.",
    "Sự vắng mặt của quy định kiểm soát làm tăng tỷ lệ sai sót.",
    "Phiên tòa xem xét sự vắng mặt của bằng chứng giao nhận hàng.",
    "Trong cuộc họp, sự vắng mặt của kế hoạch dự phòng khiến đội ngũ bị động.",
    "Sự vắng mặt của niềm tin khiến tiến độ phối hợp bị chậm.",
    "Sự vắng mặt của giải trình chi phí tại đại hội gây nhiều thắc mắc.",
    "Yếu tố minh bạch hoàn toàn vắng mặt trong hội nghị lần này.",
    "Kiểm soát nội bộ vắng mặt trong báo cáo quý của đơn vị.",
    "Báo cáo tài chính kỳ này vắng số liệu đối chiếu ngân hàng.",
    "Hồ sơ thanh toán gửi lên phòng kế toán vẫn vắng chữ ký phê duyệt.",
    "Tài liệu trình duyệt còn vắng bằng chứng kiểm tra chéo.",
    "Dữ liệu giao dịch lại đi vắng trong bảng tổng hợp tuần.",
    "Chỉ tiêu năng suất lao động vắng mặt trong báo cáo tháng 10.",
    "Hợp đồng dịch vụ vắng điều khoản chế tài khi chậm bàn giao.",
    "Bảng tổng hợp công nợ vắng mẫu số để tính tỷ lệ thu hồi.",
    "Thị trường trái phiếu doanh nghiệp tháng 9 khá vắng vẻ dòng vốn.",
    "Cuộc họp hôm nay vắng mặt những ý tưởng mới.",
    "Hội nghị vắng mặt tinh thần phản biện.",
    "Phiên tòa vắng mặt sự công tâm.",
    "Trách nhiệm giải trình vẫn đi vắng trong dự thảo.",
    "Bức tranh kinh tế quý II vắng lặng tín hiệu phục hồi.",
    "Mảng bán lẻ trực tuyến năm nay khá vắng khách.",
)

_GON_LITERAL_CLEAN: tuple[str, ...] = (
    "Nhân viên rút gọn biểu mẫu đăng ký trước khi gửi khách hàng.",
    "Công ty thu gọn quy mô chi nhánh từ ngày 01/06.",
    "Báo cáo trình bày ngắn gọn trong hai trang A4.",
    "Thiết bị đo có kích thước nhỏ gọn, nặng 200 gam.",
    "Bộ máy điều hành tinh gọn gồm 12 nhân sự.",
    "Nhân viên sắp xếp hồ sơ gọn gàng trên giá.",
    "Hành lý mang theo cần gọn nhẹ để tiện di chuyển.",
    "Bàn làm việc được thu dọn gọn gẽ trước giờ tan ca.",
    "Đoạn văn dùng liên từ gọn và giữ đúng chủ ngữ.",
    "Kỹ thuật viên xếp gọn bàn ghế sau buổi đào tạo.",
    "Thủ kho sắp xếp gọn kho bãi để xe nâng ra vào.",
    "Gia đình thu xếp gọn nhà cửa trước khi sửa mái.",
    "Khách hàng gấp gọn xe đạp để vừa cốp ô tô.",
    "Trực nhật dọn bàn ghế cho gọn sau cuộc họp.",
    "Nhân viên dẹp gọn sân bãi trước 17 giờ hằng ngày.",
    "Hàng hóa gọn trên kệ giúp thủ kho kiểm đếm nhanh.",
    "Ngọn hải đăng trên đảo dẫn hướng cho tàu thuyền ban đêm.",
    "Nhân viên cắt tóc cho gọn trước ngày chụp ảnh thẻ.",
    "Nhân viên cất đồ chơi vào thùng cho gọn.",
    "Bản báo cáo gọn hơn bản nháp trước rất nhiều.",
    "Cấu trúc gọn giúp người đọc theo dõi nhanh.",
    "Chiếc điện thoại nằm gọn trong túi áo.",
    "Công an bắt gọn nhóm đối tượng gây rối.",
    "Tủ kê gọn sát tường để chừa lối đi.",
    "Cô ấy gấp gọn lá thư rồi bỏ vào phong bì.",
    "Bà nội trợ bó gọn bó rau trước khi bán.",
    "Nhân viên xếp gọn bàn ghế và tài liệu lên kệ.",
    "Nhân viên xử lý `payload` gọn trước khi gửi.",
)

_VANG_LITERAL_CLEAN: tuple[str, ...] = (
    "Theo Điều 227 Bộ luật Tố tụng dân sự, tòa án xét xử vắng mặt bị đơn.",
    "Hồ sơ xét xử vắng mặt bị cáo tại phiên tòa sáng nay.",
    "Báo cáo chấm công ghi nhận 02 nhân viên vắng mặt có phép.",
    "Phòng nhân sự ghi nhận 02 nhân viên vắng mặt có phép.",
    "Lãnh đạo vắng mặt tại cuộc họp giao ban đầu tuần.",
    "Ban lãnh đạo ủy quyền khi vắng mặt theo quy chế.",
    "Cử tri bỏ phiếu vắng mặt theo hướng dẫn của ủy ban bầu cử.",
    "Hội đồng xét xử ghi nhận sự vắng mặt của nhân chứng.",
    "Ứng viên vắng mặt tại buổi phỏng vấn lúc 9 giờ.",
    "Lớp học vắng 2 học sinh có phép do ốm.",
    "Quán cà phê kinh doanh ế ẩm, rất vắng khách.",
    "Đường phố buổi trưa vắng vẻ hơn thường ngày.",
    "Khu phố vắng người qua lại từ sau 22 giờ.",
    "Ngôi nhà vắng chủ nhiều tháng liền.",
    "Khuôn viên chùa sáng sớm thanh vắng.",
    "Ông Minh đi vắng từ sáng đến chiều.",
    "Tại phiên tòa sơ thẩm, bị hại vắng mặt.",
    "Thí sinh vắng mặt quá 15 phút sẽ bị hủy kết quả.",
    "Nhân viên thường xuyên vắng mặt không rõ lý do.",
    "Ông Nam vắng mặt ở công ty cả tuần.",
    "Hôm nay lớp học vắng hai học sinh.",
    "Cuộc họp hôm nay rất vắng.",
    "Cửa hàng hôm nay rất vắng.",
    "Vắng mẹ, đứa trẻ khóc suốt buổi chiều.",
    "Sinh viên vắng mặt trong danh sách điểm danh tuần này.",
    "Kỹ sư vắng mặt tại dự án từ thứ Hai.",
    "Bị cáo vắng mặt trong hồ sơ xét xử sơ thẩm.",
)


class TestVerbGonAndVangHardBan(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def _rhet003_hits(self, text: str, profile: str = "all") -> list[tuple[str, str, str]]:
        return [
            (f.rule_id, f.severity, f.matched_text.casefold())
            for f in self.scanner.scan_text(text, profile=profile).findings
            if f.rule_id == "VIS-RHET-003"
        ]

    def test_verb_gon_positive_recall_all_profiles(self) -> None:
        """Chiều 1a: bắt 100% cấu trúc `động từ + gọn` mức `error` trên cả 7 nhóm."""
        profiles = ("general", "audit_report", "academic", "legal", "marketing", "social_media", "translation")
        for sent in _VERB_GON_POSITIVE:
            with self.subTest(sent=sent):
                hits = self._rhet003_hits(sent, "all")
                self.assertTrue(any("gọn" in m for _, _, m in hits), f"Lọt cụm động từ + gọn: {sent} -> {hits}")
                self.assertTrue(all(sev == "error" for _, sev, _ in hits), f"Mức lỗi sai: {hits}")
        for idx in (0, 26, -1):
            res = score_text(_VERB_GON_POSITIVE[idx], audience="general")
            self.assertFalse(res["scan_gate"]["passed"], f"Không chặn scan_gate: {_VERB_GON_POSITIVE[idx]}")
        for prof in profiles:
            self.assertTrue(self._rhet003_hits(_VERB_GON_POSITIVE[0], prof), f"Lọt ở profile={prof}")
        self.assertTrue(self._rhet003_hits("Đơn vị đơn giản hóa lại cho tương đối gọn báo cáo.", "all"))
        capped = scan_verb_gon(
            self.scanner.rules["VIS-RHET-003"],
            build_scan_buffer("viết gọn " * 20),
            make_finding,
        )
        self.assertEqual(len(capped), 12)

    def test_vang_positive_recall_and_idiom_compat(self) -> None:
        """Chiều 1b: bắt 100% `vắng bóng` và `vắng` trừu tượng trên cả 7 nhóm, giữ nguyên `VIS-LEX-001`."""
        profiles = ("general", "audit_report", "academic", "legal", "marketing", "social_media", "translation")
        for sent in _VANG_POSITIVE:
            with self.subTest(sent=sent):
                hits = self._rhet003_hits(sent, "all")
                self.assertTrue(any("vắng" in m for _, _, m in hits), f"Lọt cụm vắng: {sent} -> {hits}")
                self.assertTrue(all(sev == "error" for _, sev, _ in hits), f"Mức lỗi sai: {hits}")
        for prof in profiles:
            self.assertTrue(self._rhet003_hits(_VANG_POSITIVE[0], prof), f"vắng bóng lọt profile={prof}")
            self.assertTrue(self._rhet003_hits(_VANG_POSITIVE[2], prof), f"vắng mặt lọt profile={prof}")
        for idx in (0, 2, 9):
            res = score_text(_VANG_POSITIVE[idx], audience="general")
            self.assertFalse(res["scan_gate"]["passed"], f"Không chặn scan_gate: {_VANG_POSITIVE[idx]}")
        lex_hits = [
            f.rule_id
            for f in self.scanner.scan_text("Mèo đi vắng chuột mở tiệc trong nhà kho.", profile="all").findings
        ]
        self.assertIn("VIS-LEX-001", lex_hits)

    def test_literal_and_standard_false_positive_zero(self) -> None:
        """Chiều 2: không báo nhầm từ ghép chuẩn, thao tác vật lý và `vắng` người hoặc không gian."""
        for sent in _GON_LITERAL_CLEAN + _VANG_LITERAL_CLEAN:
            with self.subTest(sent=sent):
                hits = self._rhet003_hits(sent, "all")
                self.assertEqual(hits, [], f"Báo nhầm câu hợp lệ: {sent} -> {hits}")
        self.assertEqual(self._rhet003_hits("| viết | gọn |", "all"), [])

    def test_re2_safety_and_scan_speed(self) -> None:
        """Chiều 3: mọi biểu thức sạch lookaround/backref và chạy dưới 250 ms trên văn bản lặp lớn."""
        pats = (
            *SHORTHAND_PATTERNS,
            _GON_PHYS_VERB_RE.pattern,
            _GON_PHYS_OBJ_RE.pattern,
            _GON_ABS_VETO_RE.pattern,
            LITERAL_METAPHOR_CTX["vắng"].pattern,
            LITERAL_METAPHOR_CTX["vắng mặt"].pattern,
            _VANG_ABSTRACT_VETO_RE.pattern,
            _VANG_ABS_NOUNS,
        )
        for pat in pats:
            self.assertIsNone(_RE2_UNSAFE_RE.search(pat), f"Vi phạm RE2: {pat}")
        self.assertIn(_VERB_GON_PATTERN, SHORTHAND_PATTERNS)

        r3 = self.scanner.rules["VIS-RHET-003"]
        prose_buf = build_scan_buffer(("Báo cáo trình bày ngắn gọn trong hai trang A4 và đủ số liệu. " * 2500).strip())
        t0 = time.perf_counter()
        _ = scan_verb_gon(r3, prose_buf, make_finding)
        prose_ms = (time.perf_counter() - t0) * 1000.0
        self.assertLess(prose_ms, 250.0, f"scan_verb_gon văn xuôi quá chậm: {prose_ms:.1f} ms")


if __name__ == "__main__":
    unittest.main()
