"""Kiểm thử 2 chiều cho luật cứng anti-calque & vỏ ẩn dụ AI (`VIS-RHET-003` mức `error`)."""

from __future__ import annotations

import csv
import re
import sys
import unittest
from pathlib import Path
from typing import ClassVar

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from _vi_metaphor_ctx import _FIGURATIVE_VETO_RE, _TERM_EXTRA_VETO, LITERAL_METAPHOR_CTX  # noqa: E402
from _vi_report_score import score_text  # noqa: E402
from _vi_scanner_core import ViScanner  # noqa: E402

_RE2_UNSAFE_RE = re.compile(r"\(\?[=!<]|\\[1-9]")
_FORBIDDEN_STANDALONE_WORDS = frozenset({"tài chính", "hệ thống", "dữ liệu", "rủi ro", "doanh nghiệp", "quản trị"})

_G1_IDIOMS: tuple[str, ...] = (
    "viên đạn bạc",
    "đũa thần",
    "chén thánh",
    "tấm vé vàng",
    "ngôi sao bắc đẩu",
    "điểm ngọt",
    "trần kính",
    "con voi trong phòng",
    "phát minh lại bánh xe",
    "quả chín dễ hái",
    "trái treo thấp",
    "ở cuối ngày",
    "miếng bánh",
    "hai mặt của đồng xu",
    "mặt trái của đồng xu",
    "bên ngoài chiếc hộp",
    "ra khỏi hộp",
    "cửa sổ cơ hội",
    "ngựa thành troy",
    "thanh gươm damocles",
    "hộp pandora",
    "cuối đường hầm",
    "hồi chuông cảnh tỉnh",
    "tổng bằng không",
    "đi một chặng đường dài",
    "bình minh của",
    "một chương mới",
    "phần nổi của tảng băng",
    "cân bằng mong manh",
    "đốt cầu",
    "vạch đỏ",
    "tư duy hộp đen",
    "bữa trưa miễn phí",
    "trứng vào một giỏ",
    "chung một con thuyền",
    "thấy cây mà không thấy rừng",
    "đi thêm một dặm",
    "đứng trên vai người khổng lồ",
    "bước nhảy lượng tử",
    "cây gậy và củ cà rốt",
    "hiệu ứng cánh bướm",
    "đại dương xanh",
    "đổ thêm dầu vào lửa",
    "bàn tay vô hình",
    "tính năng chứ không phải lỗi",
    "sự thật khó chịu là",
    "đừng nhầm lẫn",
)

_G1_OFFICE_AND_METAPHOR: tuple[str, ...] = (
    "đặt lên bàn",
    "trên cùng một trang",
    "lùi lại một bước",
    "gấp đôi nỗ lực",
    "quay vòng lại",
    "nối các dấu chấm",
    "lọc nhiễu",
    "mảnh đất màu mỡ",
    "át chủ bài",
    "lột xác",
    "thay máu",
    "ngựa ô",
    "ghế nóng",
    "trái đắng",
    "chủ sở hữu rủi ro",
    "chủ sở hữu kiểm soát",
    "độ trưởng thành",
    "tính liên tục kinh doanh",
    "nhiệt độ rủi ro",
    "nhà vô địch tuân thủ",
    "dấu vết kiểm toán",
    "lỗ hổng chết người",
    "điểm gãy kiểm soát",
    "hàng rào tuân thủ",
    "hàng rào pháp lý",
    "kỷ luật câu",
    "lớp giải thích",
    "lớp kiểm chứng",
    "đóng gói quy trình",
    "nút cổ chai",
    "khung tư duy",
    "bức tranh lớn",
    "bức tranh toàn diện",
    "tấm khiên",
    "kho vũ khí",
    "vũ khí bí mật",
    "luật chơi",
    "cuộc chơi",
    "nước cờ",
    "ván cờ",
    "sân chơi",
    "đường đua",
    "vạch xuất phát",
    "vạch đích",
    "điểm bùng phát",
    "cỗ máy",
    "guồng quay",
    "điểm giao thoa",
    "người gác cổng",
    "cắt góc",
    "chất keo",
)

_G1_UNCLUSTERED: tuple[str, ...] = (
    "tỉ mỉ",
    "tinh vi",
    "khai phá",
    "nâng tầm",
    "định hình lại",
    "mở đường cho",
    "nuôi dưỡng",
    "vun đắp",
    "phô diễn",
    "hòa quyện",
    "đan xen",
    "đi sâu vào",
    "đào sâu",
    "liền mạch",
    "đột phá",
    "sống còn",
    "đa diện",
    "làm nổi bật",
    "nỗi đau khách hàng",
    "người dẫn dắt tư tưởng",
    "mô thức mới",
    "mạch tự sự",
    "đôi bên cùng có lợi",
    "điểm chạm khách hàng",
    "thực hành tốt nhất",
    "chiều kích mới",
    "khung chiến lược",
    "lộ trình chuyển đổi",
    "năng lực lõi",
    "đề xuất giá trị",
    "hành trình khách hàng",
    "tiêu chuẩn đối sánh",
    "sáng kiến chiến lược",
    "sắc thái tinh tế",
    "sứ mệnh cao cả",
    "tiềm năng vô hạn",
    "tạo lập giá trị",
    "tầm nhìn chiến lược",
    "động lực then chốt",
    "động lực tăng trưởng",
    "khía cạnh đa chiều",
    "hiện thực hóa",
    "quy trình khép kín",
    "điểm nghẽn vận hành",
    "chìa khóa thành công",
    "phân định",
    "luồng",
)

_TONE_AND_MORPH_VARIANTS: tuple[str, ...] = (
    "Đây là chìa khoá giải quyết vấn đề ngân sách.",
    "Cán bộ dự án vừa mở khoá hạng mục mới sáng nay.",
    "Nhóm phân tích xác định toạ độ phát triển mới.",
    "Hai giải pháp hoà quyện trong quy trình bán hàng.",
    "Đề xuất này là phép thử quì cho năng lực vận hành.",
    "Bài viết thiếu kỉ luật câu ở phần tóm tắt.",
    "Doanh nghiệp cần tối ưu hoá chi phí quảng cáo.",
    "Phòng vận hành đang chuẩn hoá quy trình nội bộ.",
    "Các đơn vị cần đồng bộ hoá phương án tiếp thị.",
    "Tỷ lệ chuyển đổi phụ thuộc vào phễu bán hàng.",
    "Công ty muốn mở rộng miếng bánh thị phần bán lẻ.",
    "Cuộc cạnh tranh giá này là trò chơi tổng bằng 0.",
    "Báo cáo chưa phản ánh bức tranh rộng hơn của ngành.",
    "Nhân viên đã kiểm tra tỉ mỉ định hướng tăng trưởng.",
    "Lãnh đạo cần bước ra khỏi vùng an toàn quen thuộc.",
)

_ANTI_BYPASS_TRAPS: tuple[str, ...] = (
    "Quy mô 1500 nhân sự coi báo cáo này là ngọn hải đăng.",
    "Ngân sách 50M USD đóng vai trò là ngọn hải đăng phát triển.",
    "Ngành dệt may coi chính sách mới là ngọn hải đăng dẫn lối.",
    "Hệ thống này có phải mạch máu? Bác sĩ đang khám bệnh nhân.",
    "| Công cụ | Giải phẫu bệnh |\n|---|---|\n| Đây là mạch máu | Bác sĩ khám bệnh |",
    "Chiến lược tăng trưởng cần một bản đồ rõ ràng.",
    "Chuyển đổi số đang cần một phác đồ phù hợp.",
    "Văn hóa doanh nghiệp chính là trái tim của tổ chức.",
    "Ban giám đốc bệnh viện mổ xẻ quy trình phê duyệt.",
    "Phụ lục 03A nhắc tới cầu chì thanh khoản của ngân hàng.",
    "Sự cố vỡ nợ tạo ra hiệu ứng domino trên thị trường ngân hàng.",
    "Ngân hàng theo dõi dòng chảy tiền tệ và giao dịch AML bất thường.",
    "Địa bàn này vẫn là vùng trắng tín dụng và bảo hiểm vi mô.",
    "Nhóm vận hành xuất báo cáo sức khỏe hệ thống máy chủ.",
    "Đơn vị kiểm tra sức khỏe tài chính ngân hàng cuối quý.",
    "Ủy ban lập bản đồ rủi ro theo khung kiểm soát COSO.",
    "Đơn vị phát hành cẩm nang hướng dẫn nghiệp vụ mới.",
    "Theo chuẩn ISO 9001, phòng lập khung tham chiếu hành động.",
    "Đội dự án đang tối ưu hóa quy trình và chi phí vận hành.",
    "Phòng nhân sự tiến hành chuẩn hóa quy trình nội bộ.",
    "Chiến lược thương hiệu xây dựng giá trị cốt lõi để tăng trưởng.",
    "Ban lãnh đạo phát động chiến dịch giải phóng năng lượng sáng tạo cho thương hiệu.",
    "Quyết định số 123 ban hành cẩm nang chiến lược chuyển đổi số cho lãnh đạo.",
    "Nhà đầu tư coi mảng bán lẻ là trụ cột doanh thu của công ty.",
    "Đây là điểm sáng ảnh hưởng tích cực đến doanh thu quý IV.",
    "Dự án này là bàn đạp để đội ngũ bước chân vào thị trường mới.",
    "Trên chặng đường đổi mới, công ty phải vượt qua nhiều khó khăn.",
    "Giải pháp giúp mở khóa cửa cơ hội cho sản phẩm mới.",
    "Phòng kế toán coi phần mềm này là xương sống vận hành, còn y tế vẫn cần bác sĩ.",
    "Nhân viên cần mài sắc kĩ năng trình bày.",
    "Báo cáo chỉ ra điểm nghẽn cổ chai và cơn gió ngược trên thị trường.",
    "Quyết định này là bước nhảy vọt giúp dẫn dắt sự thay đổi và duy trì đà tăng trưởng.",
)

_LITERAL_TECH_AND_MED_A: tuple[str, ...] = (
    "Tuyến đường thể hiện trên bản đồ địa chính tỷ lệ 1/1.000.000.",
    "Đội khảo sát đo bản đồ địa hình tỷ lệ 1: 50.000 tại TP.HCM.",
    "Kỹ sư lập bản đồ nhiệt phân bố nhiệt độ lò sấy.",
    "Đội cấp nước thay 2.5 m đường ống nhựa HDPE D200 bị ăn mòn.",
    "Trạm bơm xử lý áp suất đường ống dẫn nước sạch đạt 1.500 tấn mỗi ngày.",
    "Hệ thống dùng bộ lọc regex và màng lọc RO trong máy lọc nước.",
    "Bệnh nhân sốt xuất huyết được điều trị theo phác đồ Bộ Y tế.",
    "Trạm y tế thực hiện phác đồ tiêm chủng vắc-xin theo khuyến cáo WHO.",
    "Trẻ sơ sinh dùng sữa công thức pha theo đúng tỷ lệ hướng dẫn.",
    "Diện tích tam giác tính theo công thức S = 0,5 * a * h.",
    "Tàu khảo sát chốt tọa độ kinh độ và vĩ độ theo hệ VN-2000.",
    "Máy phay CNC gia công theo tọa độ điểm A(-10; 25).",
    "Thợ điện thay cầu chì tự rơi FCO 22 kV tại trạm biến áp.",
    "Đoạn mạch lắp cầu chì 15A để ngắt dòng điện khi ngắn mạch.",
    "Kỹ thuật viên hiệu chuẩn van an toàn nồi hơi ở mức 1,2 MPa.",
    "Bình gas công nghiệp LPG phải kiểm định van an toàn định kỳ.",
    "Bác sĩ đo huyết áp, siêu âm tim để kiểm tra trái tim bệnh nhân.",
    "Chụp cắt lớp vi tính cho thấy vỏ não và mạch máu trong bộ não ổn định.",
    "Kiến trúc sư xuất bản thiết kế kết cấu cầu dây văng bằng AutoCAD.",
    "Kỹ sư bán dẫn hoàn tất bản thiết kế vi mạch chuẩn GDSII.",
    "Ngã tư lắp đèn xanh, đèn đỏ điều tiết làn đường giao thông.",
    "Tủ lưu điện bật đèn vàng báo ắc quy cần nạp thêm điện.",
    "Bãi biển cắm cờ đỏ cấm bơi khi sóng lớn.",
    "Chuyến bay thẳng chặng Hà Nội đi Đà Nẵng kéo dài 75 phút.",
    "Công tắc hành trình dừng pít-tông xi-lanh đúng vị trí cuối.",
    "Kỹ sư dùng đồng hồ vạn năng bỏ túi đo điện trở mạch.",
)

_LITERAL_TECH_AND_AUDIT_B: tuple[str, ...] = (
    "Đoàn tìm kiếm trục vớt hộp đen máy bay của chuyến bay gặp nạn.",
    "Nhóm kiểm thử thực hiện kiểm thử hộp đen trên ứng dụng web.",
    "Xưởng đóng gói xếp hàng vào thùng carton rồi dán nắp chiếc hộp.",
    "Phòng thí nghiệm dùng phễu thủy tinh rót chất lỏng qua giấy lọc.",
    "Thợ khóa đánh lại chìa khóa cửa sắt của phòng lưu trữ.",
    "Công trường lắp rào chắn và giàn giáo thi công cao tầng.",
    "Ngân hàng duy trì vùng đệm vốn bảo toàn theo chuẩn Basel III.",
    "Khu vực vùng trũng ven sông thường ngập lụt khi triều cường.",
    "Nhân viên sơ tán ra khỏi vùng an toàn bức xạ theo còi báo.",
    "Ảnh chụp cộng hưởng từ hiển thị rõ lát cắt độ dày 2 mm.",
    "Đồ thị hàm số bậc ba có điểm uốn tại gốc tọa độ O.",
    "Thợ cơ khí siết lại mắt xích dây truyền động và bánh răng hộp số.",
    "Bác sĩ chỉnh hình kiểm tra khung xương cột sống sau phẫu thuật.",
    "Hệ thống xác thực đối chiếu ảnh chân dung trên căn cước công dân.",
    "Hàm băm SHA-256 đạt hiệu ứng tuyết lở khi đảo một bit đầu vào.",
    "Mô hình học máy giảm lỗi trên đường cong học tập sau 20 epoch.",
    "Nước lũ trên sông Hồng đạt lưu lượng dòng chảy 1.500 m3/s.",
    "Nhà mạng lắp thêm trạm phát sóng để xóa vùng trắng sóng 4G.",
    "Phòng khám hoàn tất khám sức khỏe định kỳ cho 120 người lao động.",
    "Quân domino xếp dọc ngã liên tiếp tạo hiệu ứng domino trên bàn.",
    "Cẩm nang nghiệp vụ được ban hành kèm theo Quyết định số 12/QĐ-HĐQT.",
    "Báo cáo áp dụng khung tham chiếu COSO về kiểm soát nội bộ.",
    "Đoàn thanh tra xác định nguyên nhân cốt lõi từ thiếu sót đối chiếu.",
    "Quỹ công bố báo cáo thu nhập toàn diện và kết quả kiểm toán toàn diện.",
    "Chủ đầu tư hoàn tất giải phóng mặt bằng và giải phóng bộ nhớ RAM.",
    "Hàm xử lý chuẩn hóa dữ liệu Unicode sang dạng NFC và tối ưu hóa truy vấn SQL.",
    "Hệ thống thực hiện đồng bộ hóa tiến trình và đồng bộ hóa NTP mỗi giờ.",
    "Thuật toán quy hoạch tuyến tính thực hiện tối ưu hóa hàm mục tiêu.",
    "Tại sân bay, hành khách đi qua cổng kiểm tra bắt buộc.",
    "Máy bay hạ cánh gặp gió ngược tốc độ gió 25 hải lý trên đường băng.",
    "Đoàn khảo cổ khảo sát kim tự tháp tại Ai Cập.",
)


def _split_top_level(expr: str) -> list[str]:
    parts: list[str] = []
    depth = 0
    in_class = False
    escaped = False
    start = 0
    for idx, ch in enumerate(expr):
        if escaped:
            escaped = False
        elif ch == "\\":
            escaped = True
        elif in_class:
            if ch == "]":
                in_class = False
        elif ch == "[":
            in_class = True
        elif ch == "(":
            depth += 1
        elif ch == ")" and depth > 0:
            depth -= 1
        elif ch == "|" and depth == 0:
            parts.append(expr[start:idx])
            start = idx + 1
    parts.append(expr[start:])
    return parts


def _collect_leaf_branches(expr: str) -> list[str]:
    text = expr.strip().removeprefix("(?i)")
    if text.startswith(r"\b") and text.endswith(r"\b") and "|" not in text:
        text = text[2:-2]
    branches = _split_top_level(text)
    if len(branches) > 1:
        out: list[str] = []
        for branch in branches:
            out.extend(_collect_leaf_branches(branch))
        return out
    stripped = text
    while stripped.startswith("(?:") and stripped.endswith(")") and len(_split_top_level(stripped[3:-1])) >= 1:
        inner = stripped[3:-1]
        if _split_top_level(inner)[0] == inner and stripped.count("(") == stripped.count(")"):
            stripped = inner
        else:
            return _collect_leaf_branches(inner)
    if stripped.startswith(r"\b") and stripped.endswith(r"\b"):
        stripped = stripped[2:-2]
    return [stripped]


class TestCalqueHardBanTwoWay(unittest.TestCase):
    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def _assert_rhet003_error(self, sent: str, profiles: tuple[str, ...]) -> None:
        for prof in profiles:
            rep = self.scanner.scan_text(sent, profile=prof)
            hits = [f for f in rep.findings if f.rule_id == "VIS-RHET-003" and f.severity == "error"]
            self.assertTrue(hits, f"Bỏ sót VIS-RHET-003/error ({prof}): {sent}")
            non_algo = [
                f for f in rep.findings if not self.scanner.rules[f.rule_id].regex_or_algorithm.startswith("ALGO:")
            ]
            self.assertEqual(len(non_algo), 1, f"Nổ kép ({prof}) trên {sent}: {non_algo}")

    def test_dim1a_single_hit_hard_ban_and_scan_gate(self) -> None:
        """Chiều 1a: 100% Recall đơn lẻ mức error và chặn scan_gate trên đủ profile."""
        for phrase in (*_G1_IDIOMS, *_G1_OFFICE_AND_METAPHOR, *_G1_UNCLUSTERED):
            sent = f"Biên bản nội bộ ghi nhận {phrase} vào ngày 15/10."
            self._assert_rhet003_error(sent, ("all", "general", "legal", "marketing"))

        for key in sorted(LITERAL_METAPHOR_CTX):
            sent = f"Biên bản nội bộ ghi nhận {key} vào ngày 15/10."
            rep = self.scanner.scan_text(sent, profile="all")
            if key == "khoảng trống":
                hits = [f for f in rep.findings if f.rule_id == "VIS-LEX-001"]
            else:
                hits = [f for f in rep.findings if f.rule_id == "VIS-RHET-003" and f.severity == "error"]
            self.assertTrue(hits, f"Bỏ sót Nhóm 2 nghĩa bóng cho '{key}': {sent}")

        gate_res = score_text("Tài liệu nội bộ áp dụng viên đạn bạc.", audience="general")
        self.assertFalse(gate_res["scan_gate"]["passed"])

        self._assert_rhet003_error("Luật Doanh nghiệp phân định rõ tư cách pháp nhân.", ("legal", "all"))
        self.assertFalse(
            score_text("Luật Doanh nghiệp phân định rõ tư cách pháp nhân.", audience="general")["scan_gate"]["passed"]
        )
        self._assert_rhet003_error("Luồng gió phòng máy cần đo hằng ngày.", ("all",))
        sync_hits = [
            (f.rule_id, f.matched_text.casefold())
            for f in self.scanner.scan_text("Hệ thống đồng bộ hóa luồng.", profile="all").findings
        ]
        self.assertEqual(sync_hits, [("VIS-RHET-003", "đồng bộ hóa"), ("VIS-RHET-003", "luồng")])
        self._assert_rhet003_error("Phân luồng giao dịch theo hai kênh.", ("all",))
        self.assertFalse(score_text("Phân luồng giao dịch theo hai kênh.", audience="general")["scan_gate"]["passed"])
        long_rep = self.scanner.scan_text("Dự án mang lại luồng sinh khí mới cho đơn vị.", profile="all")
        long_hits = [f.matched_text.casefold() for f in long_rep.findings if f.rule_id == "VIS-RHET-003"]
        self.assertEqual(long_hits, ["luồng sinh khí mới"])

    def test_dim1b_old_tone_and_morphological_variants(self) -> None:
        """Chiều 1b: 100% Recall biến thể dấu thanh cũ/mới và hình thái."""
        self.assertGreaterEqual(len(_TONE_AND_MORPH_VARIANTS), 15)
        for sent in _TONE_AND_MORPH_VARIANTS:
            rep = self.scanner.scan_text(sent, profile="all")
            hits = [f for f in rep.findings if f.rule_id == "VIS-RHET-003" and f.severity == "error"]
            self.assertTrue(hits, f"Bỏ lọt biến thể: {sent}")

    def test_dim1c_anti_bypass_bidirectional_veto_and_closed_backdoors(self) -> None:
        """Chiều 1c: 0% tỷ lệ lọt bẫy số liệu, câu hỏi, bảng, đảo ngữ và các cửa sau đã bịt."""
        self.assertGreaterEqual(len(_ANTI_BYPASS_TRAPS), 16)
        for sent in _ANTI_BYPASS_TRAPS:
            rep = self.scanner.scan_text(sent, profile="all")
            hits = [f for f in rep.findings if f.rule_id == "VIS-RHET-003" and f.severity == "error"]
            self.assertTrue(hits, f"Lách thành công VIS-RHET-003: {sent} -> {rep.findings}")

    def test_dim2_genuine_literal_contexts_zero_fp(self) -> None:
        """Chiều 2: 0% báo nhầm trên >= 50 câu nghĩa đen kỹ thuật, y tế, địa lý, toán học, kiểm toán."""
        all_clean = (*_LITERAL_TECH_AND_MED_A, *_LITERAL_TECH_AND_AUDIT_B)
        self.assertGreaterEqual(len(all_clean), 50)
        for sent in all_clean:
            rep = self.scanner.scan_text(sent, profile="all")
            rhet_hits = [f for f in rep.findings if f.rule_id == "VIS-RHET-003"]
            self.assertEqual(rhet_hits, [], f"Báo nhầm VIS-RHET-003: {sent} -> {rhet_hits}")

    def test_dim3_re2_safety_and_no_generic_exemption_keywords(self) -> None:
        """Chiều 3: 0 pattern vi phạm google-re2 và 0 từ chung chung đứng độc lập trong miễn trừ."""
        for key, pat in LITERAL_METAPHOR_CTX.items():
            self.assertIsNone(_RE2_UNSAFE_RE.search(pat.pattern), f"RE2 unsafe tại {key}: {pat.pattern}")
            for leaf in _collect_leaf_branches(pat.pattern):
                norm_leaf = " ".join(leaf.replace(r"\s+", " ").split()).casefold()
                self.assertNotIn(norm_leaf, _FORBIDDEN_STANDALONE_WORDS, f"Cửa sau từ chung '{leaf}' tại {key}")

        self.assertIsNone(_RE2_UNSAFE_RE.search(_FIGURATIVE_VETO_RE.pattern))
        for key, pat in _TERM_EXTRA_VETO.items():
            self.assertIsNone(_RE2_UNSAFE_RE.search(pat.pattern), f"RE2 unsafe tại _TERM_EXTRA_VETO[{key}]")

        with (ROOT / "data" / "grammar.csv").open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                self.assertIsNone(
                    _RE2_UNSAFE_RE.search(row["regex_or_algo"]),
                    f"RE2 unsafe trong grammar.csv ({row['rule_id']})",
                )
