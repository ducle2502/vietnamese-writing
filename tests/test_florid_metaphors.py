#!/usr/bin/env python3
"""Kiểm thử 51 ẩn dụ hoa mỹ AI mới + `xương sống` (`VIS-RHET-003`) và ngoại lệ nghĩa đen."""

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

_FLORID_METAPHOR_TERMS: tuple[str, ...] = (
    "ranh giới",
    "lằn ranh",
    "đường gân",
    "đường ngăn",
    "đường ranh",
    "đường biên",
    "vùng xám",
    "hố sâu",
    "vực thẳm",
    "vết nứt",
    "điểm mù",
    "vòng xoáy",
    "bức tường vô hình",
    "cạm bẫy",
    "cái bẫy",
    "chiếc bẫy",
    "bẫy tư duy",
    "mê cung",
    "mê lộ",
    "mớ bòng bong",
    "ngã rẽ",
    "cú hích",
    "phao cứu sinh",
    "mạch máu",
    "la bàn",
    "hành trang",
    "tâm bão",
    "cơn bão",
    "cửa ải",
    "hé mở cánh cửa",
    "soi rọi",
    "góc khuất",
    "thanh gươm hai lưỡi",
    "kẽ hở chết người",
    "pháo đài",
    "đi trên dây",
    "đòn chí mạng",
    "vòng kim cô",
    "cánh tay nối dài",
    "mỏ vàng",
    "chiếc áo mới",
    "sợi chỉ đỏ",
    "lưỡi hái",
    "bóng ma",
    "lăng kính",
    "vén màn",
    "xé toạc",
    "cơn khát",
    "sân chơi bình đẳng",
    "cuộc đua song mã",
    "mắt xích yếu nhất",
    "xương sống",
)

_LITERAL_EXEMPT_SAMPLES: tuple[str, ...] = (
    "Đoàn đo đạc xác định ranh giới thửa đất và đường ranh hành chính tỉnh.",
    "Trọng tài theo dõi bóng lăn qua đường biên dọc trên sân bóng đá.",
    "Kỹ thuật viên kiểm tra đường gân lá cây và tấm tôn dập gân tại xưởng thép.",
    "Thợ xây dựng lắp đặt tường và đường ngăn giữa hai phòng học.",
    "Công trường đang đào hố sâu ba mét ở sườn núi gần vực thẳm.",
    "Kỹ sư kiểm tra vết nứt trên tường bê tông và kết cấu cầu.",
    "Xe tải lớn cần gương chiếu hậu góc rộng để giảm điểm mù khi lái xe.",
    "Thuyền nhỏ tránh dòng xoáy và vòng xoáy nước mạnh trên sông.",
    "Nông dân đặt chiếc bẫy và cái bẫy chuột ngoài ruộng lúa.",
    "Trò chơi giải đố trong công viên có đường đi giống mê cung.",
    "Xe rẽ phải tại ngã rẽ trên quốc lộ cách giao lộ hai km.",
    "Tàu biển trang bị đủ áo phao và phao cứu sinh theo quy định.",
    "Bác sĩ kiểm tra mạch máu, huyết áp và cột sống cùng xương sống bệnh nhân.",
    "Đoàn tàu dùng kim la bàn xác định hướng bắc theo từ trường.",
    "Cơn bão số 3 với tâm bão cấp 10 dự kiến đổ bộ vào miền Trung.",
    "Khách tham quan di tích pháo đài lịch sử và vùng biên ải cửa ải xưa.",
    "Góc camera gắn trên cột giúp quan sát rõ góc khuất cổng nhà kho.",
    "Nghệ sĩ xiếc biểu diễn đi trên dây trước khán giả tại rạp xiếc.",
    "Công ty địa chất khảo sát trữ lượng khoáng sản tại mỏ vàng mới.",
    "Cửa hàng thời trang nhập lô áo vải mới và chiếc áo mới màu xanh.",
    "Phòng thí nghiệm đo khúc xạ ánh sáng qua lăng kính quang học.",
    "Công nhân uống đủ nước lọc để giải cơn khát khi làm việc dưới nắng nóng.",
)


_NON_EXEMPT_TRAPS: tuple[str, ...] = (
    "Mặc dù chi phí tăng, ứng dụng vẫn khoác chiếc áo mới.",
    "Trước mắt, quy trình kiểm soát vẫn còn điểm mù về rủi ro.",
    "Tầm nhìn chiến lược 2030 chưa đề cập góc khuất chi phí.",
    "Cần phân định ranh giới giữa xử lý hành chính và hình sự.",
    "Ranh giới giữa quy định quốc gia và thông lệ quốc tế còn mờ.",
    "Phòng Kế toán lập đường ngăn trách nhiệm giữa hai bộ phận.",
    "Yêu cầu kiểm toán phát hiện vết nứt trong quy trình kiểm soát.",
)


class TestFloridMetaphors(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def test_all_52_florid_terms_trigger_immediately(self) -> None:
        """Cả 51 ẩn dụ mới và `xương sống` kích hoạt `VIS-RHET-003` ngay ở lần đầu trên `general` và `all`."""
        self.assertEqual(len(_FLORID_METAPHOR_TERMS), 52)
        for term in _FLORID_METAPHOR_TERMS:
            sent = f"Tài liệu quản trị nêu rõ {term} trong quy trình vận hành."
            for prof in ("general", "all"):
                rep = self.scanner.scan_text(sent, profile=prof)
                hits = [f for f in rep.findings if f.rule_id == "VIS-RHET-003" and f.severity == "warning"]
                self.assertTrue(hits, f"Bỏ sót VIS-RHET-003 ({prof}) cho '{term}': {sent}")
        for sent in _NON_EXEMPT_TRAPS:
            hits = [f for f in self.scanner.scan_text(sent, profile="all").findings if f.rule_id == "VIS-RHET-003"]
            self.assertTrue(hits, f"Lọc quá rộng đã bỏ lọt VIS-RHET-003 trên: {sent}")

    def test_literal_physical_contexts_exempt(self) -> None:
        """Ngữ cảnh địa lý, vật lý, y tế, giao thông và thời tiết thực tế không bị bắt nhầm."""
        for sent in _LITERAL_EXEMPT_SAMPLES:
            rep = self.scanner.scan_text(sent, profile="all", active_rule_ids={"VIS-RHET-003"})
            self.assertEqual(rep.findings, [], f"Dương tính giả VIS-RHET-003 trên: {sent} -> {rep.findings}")


if __name__ == "__main__":
    unittest.main()
