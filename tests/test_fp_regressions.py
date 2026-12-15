#!/usr/bin/env python3
"""Kiểm thử hồi quy hai chiều cho các lỗi báo động giả đã sửa từ benchmark 500 bài báo."""

from __future__ import annotations

import csv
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

from _vi_types import Severity  # noqa: E402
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


class TestBatch2FalsePositiveRegressions(unittest.TestCase):
    """Kiểm thử hai chiều cho toàn bộ bản sửa Đợt 2 (PHẢI QUA vs PHẢI BẮT)."""

    scanner: ClassVar[ViScanner]

    @classmethod
    def setUpClass(cls) -> None:
        cls.scanner = ViScanner()

    def _hits(self, text: str, rule_id: str, profile: str = "all") -> list[tuple[str, str]]:
        rep = self.scanner.scan_text(text, profile=profile, active_rule_ids={rule_id})
        return [(f.severity, f.matched_text) for f in rep.findings]

    def test_ti_mi_hint_consistency_and_khuyen_mai_profile(self) -> None:
        """Gợi ý `một cách tỉ mỉ` không còn trỏ về `tỉ mỉ`, và `khuyến mãi` chỉ bắn ở `--profile legal`."""
        with (ROOT / "data" / "vocab.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = {r["term"]: r for r in csv.DictReader(f)}
        self.assertEqual(len(rows), 2600)
        self.assertNotIn("tỉ mỉ", rows["một cách tỉ mỉ"]["replacement_hint"])
        self.assertNotIn("kỹ lưỡng", rows["một cách tỉ mỉ"]["replacement_hint"])
        self.assertNotIn("cẩn thận", rows["một cách tỉ mỉ"]["replacement_hint"])
        for term_k, bad_frag in (
            ("mạch máu", "bộ phận thiết yếu"),
            ("cốt lõi", "giá trị cốt lõi"),
            ("khóa hợp đồng", "chốt đặc tả"),
            ("mã gen", "cốt lõi"),
            ("bức màn", "ranh giới"),
            ("mũi tên trúng hai đích", "đồng thời"),
            ("trái tim", "trọng yếu"),
            ("nhịp điệu câu", "linh hoạt"),
            ("hố sâu", "đáng kể"),
            ("lột xác", "rõ rệt"),
            ("vấn đề lõi", "trọng tâm"),
            ("điểm ngọt", "tối ưu"),
            ("làm một thỏa thuận", "chốt giao dịch"),
            ("bán ý tưởng", "duyệt ý tưởng"),
        ):
            self.assertNotIn(bad_frag, rows[term_k]["replacement_hint"])
        self.assertTrue(self._hits("Báo cáo phân tích tỉ mỉ tình hình.", "VIS-RHET-003"))

        for sample in (
            "Cửa hàng áp dụng chương trình khuyến mãi cuối tuần.",
            "Cửa hàng áp dụng khuyến mãi cho người mua lẻ.",
        ):
            self.assertEqual(self.scanner.scan_text(sample, active_rule_ids={"VIS-LEX-001"}).findings, [], sample)
            self.assertEqual(self._hits(sample, "VIS-LEX-001", profile="audit_report"), [], sample)
            self.assertTrue(self._hits(sample, "VIS-LEX-001", profile="legal"), sample)

    def test_lex001_convert_tone_placement_and_chuan_muc(self) -> None:
        """Xác nhận bộ lọc convert (`phun`, `đầu năm nay`, `nhân gia`), chuẩn hóa dấu thanh và `chuẩn mực`."""
        for ok_sent in (
            "Luật Hôn nhân và gia đình bảo vệ quyền lợi hôn nhân gia đình.",
            "Cá nhân gia hạn thẻ và pháp nhân gia nhập hiệp hội đúng quy trình.",
            "Vòi phun nước chữa cháy hoạt động bình thường.",
            "Doanh thu đầu năm nay tăng 8% so với cùng kỳ.",
            "Đạt chuẩn mực kĩ thuật, chuẩn mực pháp lí, chuẩn mực quản trị công ty và chuẩn mực ứng xử.",
            "Ổ khoá cửa kho bị hỏng nên bảo vệ phải khóa chặt ổ khoá bằng dây xích.",
        ):
            self.assertEqual(self._hits(ok_sent, "VIS-LEX-001"), [], ok_sent)
        for bad_sent, expected in (
            ("Bất quá nhân gia không chấp nhận cách tính này.", "nhân gia"),
            ("Cư nhiên phun một ngụm máu xuống sàn.", "phun"),
            ("Bất quá đầu năm nay chẳng ai làm vậy.", "đầu năm nay"),
            ("Doanh nghiệp đặt ra chuẩn mực mới cho toàn ngành.", "chuẩn mực"),
            ("Nghe xong thấy buồn cười xswl.", "xswl"),
            ("Gửi bản này cho nhóm xem nha.", "nha"),
        ):
            hits = self._hits(bad_sent, "VIS-LEX-001")
            self.assertTrue(any(expected in m.casefold() for _, m in hits), (bad_sent, hits))

    def test_trans012_proper_names_and_valid_verbs(self) -> None:
        """Miễn tên riêng viết hoa tiếng Việt, từ chỉ số/liên từ và động từ trao gửi; chặn `chỉ/để/xin/ra/vào`."""
        for ok_sent in (
            "Hồ sơ giao cho anh Đức xử lý xong trước hạn.",
            "Nhóm nhờ ông Đạt kiểm tra chứng từ cho ông Đạt đối chiếu.",
            "Văn thư gửi cho chị Ấn xem lại số liệu.",
            "Cán bộ đưa cho tôi một bản sao có công chứng.",
            "Thông báo gửi cho anh và chị cùng em vợ nắm lịch.",
            "Chuyên viên tư vấn cho anh mua bảo hiểm và bố trí cho em ngồi bàn đầu.",
            "Giáo viên dạy cho con đọc sách và cha mẹ để lại cho con thừa kế.",
            "Người uỷ quyền cho cô kiểm tra chứng từ đối chiếu.",
            "Cho tôi hỏi lịch họp sáng mai.",
            "Chào chị, cho em hỏi thăm đường ra ga.",
            "Chào chị cho tôi hỏi lịch họp.",
            "Anh cho em hỏi đường ra ga.",
            "Dạ xin cho em hỏi lịch trực.",
            "Xin cho tôi hỏi thủ tục hồ sơ.",
            "Vui lòng cho em hỏi lịch trực tuần này.",
        ):
            self.assertEqual(self._hits(ok_sent, "VIS-TRANS-012"), [], ok_sent)
        for bad_sent in (
            "Tôi cho bạn nộp học phí.",
            "Tôi chỉ cho bạn nộp học phí.",
            "Nhóm để cho anh ký thay.",
            "Tôi xin cho bạn nghe bản ghi âm.",
            "Tôi cho anh ra ngoài ngay.",
            "Tôi cho bạn vào kho kiểm hàng.",
            "Tôi cho chị sự tự do lựa chọn.",
            "Tôi cho bạn hỏi thầy.",
            "Tôi cho em hỏi thầy.",
            "Tôi xin cho bạn hỏi thầy.",
            "Tôi xin cho em hỏi thầy.",
            "Tôi làm ơn cho em hỏi thầy.",
            "Anh ấy vui lòng cho em hỏi thầy.",
            "Tôi gọi điện cho bạn, cho em hỏi thăm sức khỏe.",
            "Tôi (mới) cho tôi hỏi thầy.",
            "Ông A1 cho em hỏi thầy.",
            "Làm ơn cho tôi hỏi lại nhân viên kiểm kê.",
            "Vui lòng cho em hỏi anh ấy giúp tôi.",
            "Vui lòng\n\ncho em hỏi thầy.",
            "Sếp cho anh hỏi lại đối tác.",
        ):
            self.assertTrue(self._hits(bad_sent, "VIS-TRANS-012"), bad_sent)

    def test_trans007_non_greedy_and_single_connectors(self) -> None:
        """Miễn `vì vậy`/`vì thế` đơn và `không/tạo/làm/gây + nên` đơn; bắt đủ cặp lặp hoặc lồng nhau."""
        for ok_sent in (
            "Vì vậy, doanh nghiệp cần rà soát kỹ để tạo nên kết quả đúng.",
            "Vì thế, nhóm không nên gửi bản nháp ra ngoài.",
            "Vì lẽ đó, báo cáo đã rút gọn nên rõ ý hơn.",
            "Nhóm dừng kế hoạch vì phương án này không nên áp dụng.",
            "Đơn vị phân tích vì yếu tố nào tạo nên chênh lệch.",
            "Tuy nhiên nhóm vẫn đối chiếu nhưng chưa khớp.",
        ):
            self.assertEqual(self._hits(ok_sent, "VIS-TRANS-007"), [], ok_sent)
        for bad_sent in (
            "Bởi vì dữ liệu bị lỗi nên đơn vị không nên nộp báo cáo.",
            "Bởi vì phương án này không nên áp dụng trong quý II nên nhóm đề xuất hủy bỏ.",
            "Vì thiếu kiểm soát nội bộ tạo nên sai lệch lớn nên đơn vị phải rà soát toàn bộ.",
            "Vì quy trình cũ gây nên nhiều chậm trễ do đó ban giám đốc yêu cầu thay đổi.",
            "Vì thế, công tác kiểm kê kéo dài 3 ngày do đó báo cáo nộp trễ.",
            "Vì áp lực tiến độ nên tổ công tác tạo nên sai lệch.",
            "Vì vậy, vì tiến độ chậm nên nhóm phải làm thêm giờ.",
            "Vì thiếu nhân sự nên nhóm không nên gửi bản nháp.",
            "Tuy nhiên, mặc dù tiến độ chậm nhưng nhóm vẫn hoàn thành.",
        ):
            self.assertTrue(self._hits(bad_sent, "VIS-TRANS-007"), bad_sent)

    def test_rhet003_modern_literals_and_hard_errors(self) -> None:
        """Mở ngữ cảnh hiện đại cho `cơn bão/đường ray/công thức/giải phóng/tinh vi`; giữ `error` cho các ẩn dụ."""
        for ok_sent in (
            "Cơn bão nhiệt đới kèm gió giật cấp 11 đổ bộ vào đất liền.",
            "Đoàn tàu hỏa chạy qua đường ray đôi của tuyến metro.",
            "Áp dụng công thức phân bổ chi phí và công thức định giá tài sản.",
            "Giải phóng công suất nhà máy điện và giải phóng hàng tồn kho tại cảng.",
            "Đường dây rửa tiền ngày càng tinh vi.",
            "Hành vi gian lận thuế tinh vi và hoạt động trá hình tinh vi.",
        ):
            self.assertEqual(self._hits(ok_sent, "VIS-RHET-003"), [], ok_sent)
        for bad_sent in (
            "Cơn bão chuyển đổi số cuốn phăng đối thủ.",
            "Đưa dự án trở lại đường ray tăng trưởng.",
            "Đây là công thức thành công của doanh nghiệp.",
            "Chiến dịch giải phóng năng lượng sáng tạo.",
            "Giải pháp phần mềm tinh vi giúp phòng chống rửa tiền.",
            "Hệ thống và thuật toán phát hiện gian lận tinh vi.",
            "Mô hình AI tinh vi phát hiện trá hình.",
        ):
            self.assertTrue(self._hits(bad_sent, "VIS-RHET-003"), bad_sent)
        for hard_err in ("sân chơi bình đẳng", "cuộc chơi công bằng", "mắt xích quan trọng", "bức tranh toàn diện"):
            hits = self._hits(f"Đây là {hard_err} cho mọi người.", "VIS-RHET-003")
            self.assertEqual([sev for sev, _ in hits], [Severity.ERROR.value], hard_err)

    def test_cliche003_cho_biet_ngay_tu_time_anchor(self) -> None:
        """Chỉ miễn riêng `cho biết ngay từ <mốc thời gian>`, giữ nguyên các mẫu `biết ngay` khác."""
        for ok_sent in (
            "Ông Nam cho biết ngay từ tháng 3 giá thép đã tăng.",
            "Đơn vị cho biết ngay từ năm 2024 đã rà soát toàn bộ.",
            "Cơ quan chức năng cho biết ngay từ quí 2 sẽ thanh tra.",
            "Báo cáo cho biết ngay từ 15/05/2026 quy định có hiệu lực.",
            "Ông Nam cho      biết ngay từ tháng 3 giá thép đã tăng.",
            "Cơ quan chức năng cho biết ngay\ntừ năm 2024 đã rà soát toàn bộ.",
        ):
            self.assertEqual(self._hits(ok_sent, "VIS-CLICHE-003"), [], ok_sent)
        for bad_sent in (
            "Nhìn bảng số liệu biết ngay từ tháng 3 doanh thu giảm.",
            "Đơn vị cho biết ngay kết quả trong hôm nay.",
            "Ông Nam cho biết ngay lập tức từ tháng 3 giá đã tăng.",
            "Báo cáo cho biết ngay từ kế hoạch đã có lỗi.",
            "Báo cáo cho biết ngay từ 2 nguồn tin độc lập là hệ thống có lỗi.",
            "Ông Nam cho biết ngay từ năm dòng đầu tiên đã thấy sai sót.",
        ):
            self.assertTrue(self._hits(bad_sent, "VIS-CLICHE-003"), bad_sent)

    def test_metaphor_ctx_linear_time_on_unpunctuated_flood(self) -> None:
        """Khóa cửa sổ mệnh đề giúp `VIS-RHET-003` giữ thời gian tuyến tính trên chuỗi không ngắt câu."""
        for flood in ("vắng " * 600, "tinh vi " * 600):
            t0 = time.perf_counter()
            self._hits(flood.strip(), "VIS-RHET-003")
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            self.assertLess(elapsed_ms, 500.0, f"Quá chậm: {elapsed_ms:.1f} ms")


if __name__ == "__main__":
    unittest.main()
