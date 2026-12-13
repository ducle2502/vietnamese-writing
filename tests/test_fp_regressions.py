#!/usr/bin/env python3
"""Kiểm thử hồi quy hai chiều cho các lỗi báo động giả đã sửa từ benchmark 500 bài báo."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from typing import ClassVar

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
SCRIPTS_DIR = ROOT / "scripts"
for _dir in (str(SCRIPTS_DIR), str(TESTS_DIR)):
    if _dir not in sys.path:
        sys.path.insert(0, _dir)

from vi_scanner import ViScanner  # noqa: E402


class TestFalsePositiveRegressions(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def _rule_hits(self, text: str, rule_id: str, profile: str = "audit_report") -> list[tuple[str, str]]:
        rep = self.scanner.scan_text(text, profile=profile, active_rule_ids={rule_id})
        return [(f.severity, f.matched_text) for f in rep.findings]

    def test_vocab_nha_vang_traitim_exemptions_and_hits(self) -> None:
        """Miễn tên riêng `Nha Trang`/`Tây Ban Nha`, `vắng nhà`, `trái tim` hình khối nhưng giữ bắt lỗi thật."""
        for sent in (
            "Các điểm du lịch như Đà Lạt, Nha Trang, Phan Thiết thu hút du khách.",
            "Đức thu hút vốn ngang với Hà Lan và Tây Ban Nha.",
            "Phòng khám nha khoa mở cửa lúc 8 giờ.",
        ):
            self.assertEqual(self._rule_hits(sent, "VIS-LEX-001"), [], sent)
        for bad_nha in (
            "Báo cáo này viết hơi dài nha bạn.",
            "Nha, đừng làm vậy.",
            "BÁO CÁO NÀY VIẾT HƠI DÀI NHA BẠN.",
        ):
            self.assertTrue(self._rule_hits(bad_nha, "VIS-LEX-001"), bad_nha)

        self.assertEqual(self._rule_hits("Chồng vắng nhà, người vợ liên hệ tổ dân phố.", "VIS-RHET-003"), [])
        self.assertTrue(self._rule_hits("Hồ sơ vẫn vắng chữ ký phê duyệt.", "VIS-RHET-003"))

        for sent in (
            "Khổ qua hình trái tim dài khoảng 60cm.",
            "Không gian đỏ rực những trái tim Valentine.",
            "Bác sĩ đo huyết áp, siêu âm tim kiểm tra trái tim bệnh nhân.",
        ):
            self.assertEqual(self._rule_hits(sent, "VIS-RHET-003"), [], sent)
        for bad_heart in (
            "Văn hóa doanh nghiệp là trái tim của tổ chức.",
            "Khoản hoa hồng môi giới là trái tim của vụ sai phạm tài chính.",
            "Cửa hàng bánh ngọt tọa lạc tại trái tim quận 1.",
            "Sản phẩm bánh ngọt này là trái tim của hệ thống vận hành.",
        ):
            hits_heart = self._rule_hits(bad_heart, "VIS-RHET-003")
            self.assertTrue(any(sev == "error" for sev, _ in hits_heart), bad_heart)

    def test_rhet003_domain_exemptions_preserve_hard_ban(self) -> None:
        """Mở rộng miễn trừ nghiệp vụ hẹp cho `toàn diện`, `tinh vi`, `chuẩn hóa`, `phân định`, `tối ưu hóa`."""
        clean_cases = (
            "Thanh tra toàn diện Công an Đồng Nai hoàn tất hồ sơ.",
            "Đối tượng dùng thủ đoạn làm giả chứng từ tinh vi.",
            "Việc chuẩn hóa vàng theo tiêu chuẩn quốc tế giúp thuận lợi thanh toán.",
            "Luật mới phân định thẩm quyền rõ ràng giữa các cơ quan.",
            "Thuật toán tối ưu hóa độ phức tạp bộ nhớ.",
            "Sớm mở cây cầu nối quận 9 với Nhơn Trạch để giảm ùn tắc.",
        )
        for sent in clean_cases:
            self.assertEqual(self._rule_hits(sent, "VIS-RHET-003"), [], sent)

        true_positives = (
            "Hãy có cái nhìn toàn diện về thị trường.",
            "Giải pháp tinh vi này giúp thu hút người dùng.",
            "Công ty tung chiêu thức tiếp thị tinh vi.",
            "Đội dự án đang chuẩn hóa quy trình nội bộ.",
            "Nhóm dự án tiêu chuẩn hóa quy trình vận hành.",
            "Luật Doanh nghiệp phân định rõ tư cách pháp nhân.",
            "Hội đồng phân định trách nhiệm giữa hai bộ phận.",
            "Đội dự án tối ưu hóa quy trình vận hành.",
        )
        for sent in true_positives:
            hits = self._rule_hits(sent, "VIS-RHET-003", profile="all")
            self.assertTrue(any(sev == "error" for sev, _ in hits), f"Lọt lỗi thật: {sent}")

    def test_trans012_and_trans005_exemptions_and_hits(self) -> None:
        """Không bắt nhầm `cho <đại từ>` thuần Việt và `hỗ trợ thêm` tiền/trợ cấp."""
        for sent in (
            "Khách hàng đưa cho cô bán hàng sợi dây chuyền.",
            "Cán bộ làm cho anh giấy chứng nhận đăng ký đầu tư.",
            "Trinh sát không cho cô ta báo tin cho chồng.",
            "Chủ tịch tỉnh không chấp nhận cho cô kết hôn.",
            "Làm giấy ủy quyền cho mẹ bạn được toàn quyền định đoạt căn nhà.",
            "Ông chủ mai mối cô cho bố của mình.",
        ):
            self.assertEqual(self._rule_hits(sent, "VIS-TRANS-012"), [], sent)
        for bad_t12 in (
            "Tôi cho bạn nộp học phí.",
            "Tôi sẽ cho bạn nộp học phí.",
            "Tôi cho bạn ăn cơm rồi.",
            "Cậu cho tôi xem một chút.",
            "Việc học đối với cậu ta mà nói rất quan trọng.",
        ):
            self.assertTrue(self._rule_hits(bad_t12, "VIS-TRANS-012"), bad_t12)

        self.assertEqual(
            self._rule_hits("Các hộ di dời sớm được hỗ trợ thêm 10 triệu đồng.", "VIS-TRANS-005"),
            [],
        )
        self.assertTrue(self._rule_hits("Dự thảo có nội dung, điều mà nhà đầu tư lo ngại.", "VIS-TRANS-005"))
        self.assertTrue(self._rule_hits("Hệ thống hỗ trợ lọc và hỗ trợ thêm mới bản ghi.", "VIS-TRANS-005"))
        self.assertTrue(self._rule_hits("Hệ thống mới hỗ trợ thêm khách hàng vào danh sách.", "VIS-TRANS-005"))

    def test_cliche003_rhet003_gon_and_tone001_exemptions(self) -> None:
        """Miễn `bám chặt`, `tóm gọn/hốt gọn` tội phạm, `chốt giá` thị trường; giữ nguyên `siết chặt`, `duyệt hồ sơ`."""
        self.assertEqual(self._rule_hits("Nhân viên bám chặt quy định kỹ thuật hiện hành.", "VIS-CLICHE-003"), [])
        self.assertTrue(self._rule_hits("Công ty cam kết bám chặt mục tiêu tăng trưởng.", "VIS-CLICHE-003"))
        self.assertTrue(self._rule_hits("Đơn vị siết chặt điều kiện nghiệm thu trong kỳ này.", "VIS-CLICHE-003"))

        self.assertEqual(
            self._rule_hits("Công an quận Đống Đa vừa tóm gọn 12 tên trong băng trộm.", "VIS-RHET-003"),
            [],
        )
        self.assertEqual(self._rule_hits("Cảnh sát hốt gọn băng trộm lớn tại TP.HCM.", "VIS-RHET-003"), [])
        self.assertEqual(self._rule_hits("Con chó bị tóm nằm gọn trong bao tải.", "VIS-RHET-003"), [])
        self.assertTrue(self._rule_hits("Báo cáo tóm gọn nguyên nhân trong ba gạch đầu dòng.", "VIS-RHET-003"))
        self.assertTrue(self._rule_hits("Nhóm kiểm toán tóm gọn các đối tượng cần kiểm tra.", "VIS-RHET-003"))
        self.assertTrue(self._rule_hits("Sơ đồ tóm gọn đường dây phê duyệt gồm 4 cấp.", "VIS-RHET-003"))

        self.assertEqual(
            self._rule_hits("Hợp đồng giao vàng trên sàn New York chốt giá 671,8 USD/ounce.", "VIS-TONE-001"),
            [],
        )
        self.assertTrue(
            self._rule_hits(
                "Ban điều hành chốt giá hợp đồng dịch vụ theo giao dịch thị trường.",
                "VIS-TONE-001",
            )
        )
        self.assertTrue(self._rule_hits("Phòng Kế hoạch chốt báo cáo và duyệt hồ sơ vay vốn.", "VIS-TONE-001"))

    def test_lex001_compounds_and_struct002_slash_units(self) -> None:
        """Không cắt ngang `quy định cứng nhắc`, miễn `vào thẳng` địa điểm và đơn vị có `/` trong `VIS-STRUCT-002`."""
        for sent in (
            "Cần tránh quy định cứng nhắc gây khó cho doanh nghiệp.",
            "Nhân viên đi vào thẳng nhà riêng ông A.",
            "Đạo tặc cắt khoá cổng rồi bỏ trốn.",
        ):
            self.assertEqual(self._rule_hits(sent, "VIS-LEX-001"), [], sent)
        self.assertTrue(self._rule_hits("Không nên quy định cứng mức phạt ở phụ lục.", "VIS-LEX-001"))
        self.assertTrue(self._rule_hits("Báo cáo nói thẳng ba tồn tại và vào thẳng kết luận.", "VIS-LEX-001"))
        self.assertTrue(self._rule_hits("Báo cáo đi vào thẳng văn phòng ban giám đốc.", "VIS-LEX-001"))
        self.assertTrue(self._rule_hits("Báo cáo nói thẳng 5 lỗi và yêu cầu vào thẳng nhà riêng.", "VIS-LEX-001"))

        self.assertEqual(
            self._rule_hits(
                "Xăng tăng 1.000 đồng/lít; dầu tăng 400 đồng/lít. Vàng giữ mức 670 USD/ounce; bạc đạt 30 USD/ounce.",
                "VIS-STRUCT-002",
            ),
            [],
        )
        self.assertTrue(self._rule_hits("Đơn vị hoàn thành đúng hạn. Kết quả đạt đúng hạn.", "VIS-STRUCT-002"))
        self.assertTrue(self._rule_hits("Chi nhánh đặt tại Quận/Huyện. Báo cáo gửi về Quận/Huyện.", "VIS-STRUCT-002"))


if __name__ == "__main__":
    unittest.main()
