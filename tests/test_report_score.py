#!/usr/bin/env python3
"""Kiểm thử hệ thống chấm báo cáo `v3.2.0`, `thin_paragraphs`, mã thoát và kiểm định `--step2-review`."""

from __future__ import annotations

import contextlib
import copy
import io
import json
import re
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path
from typing import Any

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
SCRIPTS_DIR = ROOT / "scripts"
for _dir in (str(SCRIPTS_DIR), str(TESTS_DIR)):
    if _dir not in sys.path:
        sys.path.insert(0, _dir)

from vi_scanner import (  # noqa: E402
    ALL_AUDIENCES,
    EXIT_GATE_FAIL,
    EXIT_OK,
    EXIT_PENDING_STEP2,
    EXIT_USAGE_ERROR,
    ViScanner,
    count_vi_syllables,
    detect_thin_paragraphs,
    load_step2_review,
    main,
    score_text,
)

_DEFAULT_GATE_RATS: dict[str, str] = {
    "gate_1": "Số liệu doanh thu và tỷ lệ phần trăm khớp biên bản nghiệm thu.",
    "gate_2": "Đoạn đầu trả lời thẳng câu hỏi phê duyệt ngân sách của người nhận.",
    "gate_3": "Văn bản quản trị nội bộ không thuộc phạm vi thể thức Nghị định 30.",
}
_DEFAULT_CRIT_RATS: dict[str, str] = {
    "C2": "Các câu đều mang dữ kiện mới và tách bạch rõ ước tính với thực tế.",
    "C3": "Không chứa câu mở đầu hoàn cảnh hay lặp lại nội dung giữa các phần.",
    "C4b": "Dùng nhất quán một thuật ngữ cho cùng khái niệm suốt toàn bài.",
    "C8": "Đặt kết luận chính ngay ba dòng đầu kèm tiêu đề nêu trực tiếp kết quả.",
    "C9": "Gắn đủ đơn vị phụ trách, đầu việc cụ thể và hạn hoàn thành.",
}


def _valid_step2_payload(
    text: str,
    *,
    audience: str = "executive",
    gates: tuple[bool, bool, bool] = (True, True, True),
    ratio: float = 1.0,
    thin_ids: list[str] | None = None,
) -> dict[str, Any]:
    rep = score_text(text, audience=audience)
    refs: list[dict[str, str]] = [
        {
            "path": rt.split("#", 1)[0],
            "section": rt.split("#", 1)[1],
            "check_applied": f"Kiểm tra đối chiếu tiêu chuẩn mục {rt} trên bản thảo hiện tại.",
        }
        for rt in rep["routing"]["required_references"]
        if "#" in rt
    ]
    disps: list[dict[str, str]] = []
    if thin_ids:
        disps = [
            {
                "para_id": pid,
                "action": (act := "cut" if i % 2 else "deepen"),
                "rationale": f"Đoạn {pid} thứ {i} lặp ý rà soát quy trình phối hợp nên xử lý nhánh {act}.",
            }
            for i, pid in enumerate(thin_ids, 1)
        ]
    return {
        "target_sha256_16": rep["sha256_16"],
        "cold_read_roles": ["Lãnh đạo phê duyệt đọc 30 giây", "Biên tập viên đọc thành tiếng"],
        "gates": {"gate_1": gates[0], "gate_2": gates[1], "gate_3": gates[2]},
        "gate_rationales": dict(_DEFAULT_GATE_RATS),
        "criteria": {"C2": ratio, "C3": ratio, "C4b": ratio, "C8": ratio, "C9": ratio},
        "criteria_rationales": dict(_DEFAULT_CRIT_RATS),
        "cited_references": refs,
        "thin_paragraph_dispositions": disps,
    }


def _write_step2(tmp: Path, payload: dict[str, Any], name: str = "step2.json") -> Path:
    path = tmp / name
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return path


class TestReportScoreEngine(unittest.TestCase):
    def test_five_audiences_weights_and_syllables(self) -> None:
        """Mỗi chế độ đọc có tổng trọng số đúng 100,0, khớp 4 trụ cột `.docx`, không có `normalized_auto_100`."""
        expected: dict[str, tuple[float, float, tuple[float, float, float, float]]] = {
            "general": (44.0, 56.0, (35.0, 20.0, 25.0, 20.0)),
            "executive": (34.0, 66.0, (35.0, 20.0, 15.0, 30.0)),
            "technical": (43.0, 57.0, (45.0, 15.0, 20.0, 20.0)),
            "operational": (40.0, 60.0, (25.0, 20.0, 25.0, 30.0)),
            "public": (53.0, 47.0, (20.0, 20.0, 40.0, 20.0)),
        }
        sample = "Quý 3/2026, doanh thu đạt 148 tỷ đồng tại TP.HCM, tăng 8,2% so với quý 2."
        for aud in ALL_AUDIENCES:
            rep = score_text(sample, audience=aud)
            max_possible, manual_max = rep["auto_score"]["max_possible"], rep["manual_pending"]["manual_max"]
            exp_auto, exp_man, exp_pillars = expected[aud.value]
            self.assertEqual((max_possible, manual_max), (exp_auto, exp_man))
            self.assertEqual(max_possible + manual_max, 100.0)
            w = {c["id"]: c["weight"] for c in rep["criteria"]}
            self.assertEqual(sum(w.values()), 100.0)
            self.assertEqual(sum(c["weight"] for c in rep["criteria"] if c["mode"] == "auto"), max_possible)
            self.assertEqual(sum(c["weight"] for c in rep["criteria"] if c["mode"] == "manual"), manual_max)
            self.assertEqual(
                (w["C1"] + w["C2"], w["C3"] + w["C4a"] + w["C4b"], w["C5"] + w["C6"] + w["C7"], w["C8"] + w["C9"]),
                exp_pillars,
            )
            self.assertNotIn("normalized_auto_100", rep["auto_score"])

        nfc = "Báo cáo tái-cơ-cấu hòa đồng ngày 01/11/2026."
        self.assertEqual(count_vi_syllables(nfc), count_vi_syllables(unicodedata.normalize("NFD", nfc)))
        self.assertEqual(count_vi_syllables("giải pháp tái-cơ-cấu 01/11/2026"), 6)

    def test_anti_fake_pass_states_and_four_bands(self) -> None:
        """Chặn lỗi máy quét hoặc rớt Cổng bắt buộc và xếp đúng 4 hạng khi đủ `--step2-review`."""
        dirty = "Trong bối cảnh hiện nay, việc tổ chức triển khai thực hiện cần sớm được nâng tầm."
        clean = (
            "Kết luận: Doanh thu quý 3/2026 đạt 148 tỷ đồng (+8,2% so với quý 2), biên ròng giảm còn 7,8%.\n\n"
            "Phòng Kinh doanh rà soát danh mục hàng chậm bán và gửi phương án cắt lỗ về Ban điều hành "
            "trước ngày 30/11/2026."
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            p_dirty_obj = _valid_step2_payload(dirty)
            p_dirty_obj["gate_rationales"]["gate_1"] = (
                "Văn bản nêu bối cảnh và triển khai công việc nhưng thiếu hoàn toàn số liệu gốc."
            )
            p_dirty = _write_step2(tmp_dir, p_dirty_obj, "dirty.json")
            s_dirty = score_text(dirty, audience="executive", step2_review=load_step2_review(p_dirty))
            self.assertEqual(s_dirty["band"], "FAIL_SCAN_ERRORS")
            self.assertIsNone(s_dirty["final_score"])

            s_pending = score_text(clean, audience="executive")
            self.assertEqual(s_pending["band"], "PENDING_GATES_AND_STEP2")
            self.assertIsNone(s_pending["final_score"])

            for idx, gates in enumerate(((False, True, True), (True, False, True), (True, True, False)), 1):
                p_fail = _write_step2(tmp_dir, _valid_step2_payload(clean, gates=gates), f"g{idx}.json")
                s_gate = score_text(clean, audience="executive", step2_review=load_step2_review(p_fail))
                self.assertEqual(s_gate["band"], f"FAIL_GATE_{idx}")
                self.assertEqual(s_gate["final_score"], 0.0)

            for ratio, expected_prefix in ((1.0, "85-100"), (0.75, "70-84"), (0.4, "50-69"), (0.0, "<50")):
                p_band = _write_step2(tmp_dir, _valid_step2_payload(clean, ratio=ratio), f"b{ratio}.json")
                s_band = score_text(clean, audience="executive", step2_review=load_step2_review(p_band))
                self.assertTrue(s_band["band"].startswith(expected_prefix), f"{ratio} -> {s_band['band']}")
                self.assertIsNotNone(s_band["final_score"])

    def test_scan_gate_advisory_length_and_blocking_rules(self) -> None:
        """Cho phép 1 câu 36–45 từ có neo số liệu qua `scan_gate`, chặn câu không neo hoặc câu thứ 2."""
        one_backed_38w = (
            "Thông báo quan trọng: Từ ngày 01/11/2026, khi chuyển tiền trên 10 triệu đồng một lần "
            "(hoặc tổng trên 20 triệu đồng một ngày), bạn cần quét khuôn mặt trực tiếp trên ứng dụng ngân hàng "
            "để chống lừa đảo."
        )
        rep_adv = score_text(one_backed_38w, audience="public")
        self.assertTrue(rep_adv["scan_gate"]["passed"])
        self.assertEqual(rep_adv["scan_gate"]["advisory_length_count"], 1)
        c5_item = next(c for c in rep_adv["criteria"] if c["id"] == "C5")
        self.assertLess(c5_item["ratio"] or 1.0, 1.0)

        two_backed = f"{one_backed_38w}\n\n{one_backed_38w}"
        self.assertEqual(score_text(two_backed, audience="public")["band"], "FAIL_SCAN_ERRORS")

        unbacked_39w = (
            "Bộ phận vận hành phối hợp kiểm tra lại toàn bộ quy trình tiếp nhận phản ánh khách hàng "
            "giữa các ca trực nhằm bảo đảm tiến độ xử lý ổn định tại từng chi nhánh trên toàn quốc mỗi tuần."
        )
        self.assertEqual(score_text(unbacked_39w, audience="public")["band"], "FAIL_SCAN_ERRORS")

    def test_c1_bare_percent_and_structured_list_tolerance(self) -> None:
        """Câu chứa `%` thiếu neo toàn bài bị chặn trần C1 <= 0,70; danh sách nới trần C1."""
        bare_pct_doc = "Đạt 85% khối lượng quý 3 tại TP.HCM. Tỷ lệ hoàn thành 90% tại Hà Nội."
        rep_bare = score_text(bare_pct_doc, audience="general")
        c1_bare = next(c for c in rep_bare["criteria"] if c["id"] == "C1")
        self.assertLessEqual(float(c1_bare["ratio"] if c1_bare["ratio"] is not None else 1.0), 0.70)

        dense_lines = [
            f"Ngày 0{i}/10/2026, Phòng Kinh doanh kiểm kê 2{i} cửa hàng và tiết kiệm 1{i}0 triệu đồng."
            for i in range(1, 7)
        ]
        rep_list = score_text("\n".join(f"- {ln}" for ln in dense_lines), audience="executive")
        rep_prose = score_text(" ".join(dense_lines), audience="executive")
        c1_list = next(c for c in rep_list["criteria"] if c["id"] == "C1")
        c1_prose = next(c for c in rep_prose["criteria"] if c["id"] == "C1")
        r_list = float(c1_list["ratio"] if c1_list["ratio"] is not None else 0.0)
        r_prose = float(c1_prose["ratio"] if c1_prose["ratio"] is not None else 0.0)
        self.assertGreater(r_list, r_prose)
        self.assertGreaterEqual(r_list, 0.2)

    def test_empty_ignore_cols_heading_crlf_and_docx_mismatch(self) -> None:
        """Bắt văn bản rỗng, lọc `--ignore-table-cols`, C4a kề tiêu đề, CRLF và lệch tiêu đề `.docx`."""
        self.assertEqual(count_vi_syllables("Xem [tài liệu](https://example.com/a/b/c) và https://foo.bar/baz."), 4)
        for empty in ("", "   \n\n  "):
            rep_e = score_text(empty)
            self.assertFalse(rep_e["scan_gate"]["passed"])
            self.assertEqual(rep_e["band"], "FAIL_SCAN_ERRORS")

        tbl_doc = "Kết luận: Quý 3/2026.\n\n| A | B |\n| --- | --- |\n| 1 | " + " ".join(["từ"] * 40) + " |\n"
        self.assertEqual(score_text(tbl_doc, audience="public")["band"], "FAIL_SCAN_ERRORS")
        rep_ig = score_text(tbl_doc, audience="public", ignore_cols={2})
        self.assertTrue(rep_ig["scan_gate"]["passed"])
        self.assertEqual(rep_ig["ignored_table_cols"], [2])
        with tempfile.TemporaryDirectory() as tmp:
            tbl_p = Path(tmp) / "tbl.md"
            tbl_p.write_text(tbl_doc, encoding="utf-8")
            out_buf = io.StringIO()
            with contextlib.redirect_stdout(out_buf):
                rc_ig = main(
                    ["score", str(tbl_p), "--audience", "public", "--ignore-table-cols", "2", "--auto-only", "--json"]
                )
            self.assertEqual(rc_ig, EXIT_OK)
            self.assertEqual(json.loads(out_buf.getvalue())["sha256_16"], rep_ig["sha256_16"])

        nfc_txt = "Quý 3/2026, báo cáo hòa đồng đạt 148 tỷ đồng."
        self.assertEqual(
            score_text(nfc_txt)["sha256_16"], score_text(unicodedata.normalize("NFD", nfc_txt))["sha256_16"]
        )

        crlf_rep = ViScanner().scan_text("— Hội thoại.\r\nĐoạn có dấu — bị lệch.", profile="all")
        self.assertEqual([f.matched_text for f in crlf_rep.findings if f.rule_id == "VIS-FMT-003"], ["—"])

        doc = "Kết luận: Quý 3/2026, doanh thu đạt 148 tỷ đồng (+8,2% so với quý 2)."
        rep_m = score_text(
            doc,
            audience="executive",
            docx_meta={"core_title": "Đợt 2", "template_title_mismatch": "Lệch Đợt 2 vs Đợt 6"},
        )
        self.assertGreaterEqual(rep_m["scan_gate"]["warning_count"], 1)


def _invalid_step2_cases(base: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    g_rat, c_rat, refs = base["gate_rationales"], base["criteria_rationales"], base["cited_references"]
    bad_ref = {
        "path": "references/voice-and-argument-patterns.md",
        "section": "99.9",
        "check_applied": "Kiểm tra một mục không hề tồn tại trong tài liệu.",
    }
    unrouted = [
        {
            "path": "references/pattern-bank.md",
            "section": "Phần B",
            "check_applied": "Đối chiếu mục ngoài luồng định tuyến của tài liệu sạch.",
        },
        {
            "path": "references/rule-catalog.md",
            "section": "Ma trận bảy hồ sơ thể loại",
            "check_applied": "Kiểm tra ma trận ngoại lệ bảy hồ sơ trong kho hướng dẫn.",
        },
    ]
    return [
        ("minimal", {"gates": {"gate_1": True, "gate_2": True, "gate_3": True}, "criteria": {"C2": 1.0}}),
        ("wrong_sha", {**base, "target_sha256_16": "0000000000000000"}),
        ("placeholder", {**base, "gate_rationales": {**g_rat, "gate_1": "TODO kiểm tra sau này cho đủ."}}),
        ("spam_words", {**base, "gate_rationales": {**g_rat, "gate_2": "đạt đạt đạt đạt đạt đạt đạt"}}),
        ("dup_rat", {**base, "criteria_rationales": {**c_rat, "C3": c_rat["C2"]}}),
        ("bad_ref", {**base, "cited_references": [bad_ref, refs[1]]}),
        ("unrouted_refs", {**base, "cited_references": unrouted}),
        ("one_role_exec", {**base, "cold_read_roles": ["Lãnh đạo phê duyệt đọc 30 giây"]}),
        ("generic_role", {**base, "cold_read_roles": ["Người đọc 1", "Người đọc 2"]}),
        ("punct_pad", {**base, "gate_rationales": {**g_rat, "gate_1": "a b c d e !!!!!!!!!!!!!!!!!"}}),
        ("non_vi", {**base, "gate_rationales": {**g_rat, "gate_2": "alpha beta gamma delta epsilon"}}),
        ("bad_tier", {**base, "criteria": {**base["criteria"], "C2": 0.7}}),
        ("cross_dup", {**base, "cited_references": [{**refs[0], "check_applied": g_rat["gate_1"]}, *refs[1:]]}),
    ]


class TestThinParagraphsAndEnforcement(unittest.TestCase):
    def test_thin_paragraphs_detection_and_exclusions(self) -> None:
        """Phát hiện đoạn văn xuôi >=50 âm tiết loãng tin kể cả khi có bảng số liệu, bỏ qua code/heading/list."""
        doc = (
            "# Tiêu đề chính không chứa số\n\n"
            "~~~text\nĐoạn mã với ngắt dòng Unicode\u2028nhiều dòng không có số liệu dài hơn năm mươi âm tiết "
            "mô tả cấu hình nội bộ của hệ thống vận hành trực tuyến.\n\nDòng hai trong khối.\n~~~\n\n"
            "- Mục danh sách dài không có số liệu "
            + " ".join(["cần kiểm tra lại quy trình phối hợp nội bộ hàng tuần"] * 3)
            + "\n# Tiêu đề ngay sau danh sách\n\n"
            "> Trích dẫn ngắn không có số liệu.\n\n"
            "| Chỉ tiêu | Giá trị |\n| --- | --- |\n| Doanh thu quý 3/2026 | 148 tỷ đồng |\n\n"
            "<b>Lưu ý vận hành:</b> "
            + " ".join(["Đơn vị cần đẩy mạnh rà soát quy trình phối hợp giải quyết công việc hiệu quả [1]."] * 4)
            + "\n\n"
            "Ngưỡng `35` từ áp dụng theo `ISO 24495-1` và mục tiêu từ `6` đến `11` dữ kiện "
            "giúp bảo đảm đoạn ngắn gọn, rõ chủ thể thực hiện và đọc nhanh.\n"
        )
        thins = detect_thin_paragraphs(doc)
        self.assertEqual(len(thins), 1)
        self.assertEqual(thins[0]["para_id"], "P1")
        self.assertEqual(thins[0]["facts_count"], 0)
        self.assertGreaterEqual(thins[0]["syllables"], 50)

        crisp_short = "Đơn vị cần đẩy mạnh rà soát quy trình phối hợp giữa các bộ phận."
        self.assertEqual(detect_thin_paragraphs(crisp_short), [])

        bloated_one_anchor = (
            " ".join(["Hệ thống vận hành tiếp tục ghi nhận nhiều vướng mắc cần rà soát nội bộ."] * 5)
            + " Từ ngày 01/10, đội ngũ kỹ thuật vẫn đang theo dõi diễn biến chung của hạ tầng "
            + " ".join(["nhằm bảo đảm chất lượng dịch vụ ổn định hơn cho người dùng cuối."] * 3)
        )
        bloated_thins = detect_thin_paragraphs(bloated_one_anchor)
        self.assertEqual(len(bloated_thins), 1)
        self.assertLess(bloated_thins[0]["facts_per_100"], 1.0)

    def test_score_cli_exit_codes_auto_only_and_routing(self) -> None:
        """Kiểm tra mã thoát `3` khi thiếu `--step2-review`, `0` với `--auto-only`, `1` khi lỗi và `0` khi đủ."""
        clean = (
            "Kết luận: Quý 3/2026, doanh thu đạt 148 tỷ đồng (+8,2% so với quý 2).\n\n"
            "Phòng Kinh doanh rà soát tồn kho và báo cáo trước ngày 30/11/2026."
        )
        dirty = "Trong bối cảnh hiện nay, việc tổ chức triển khai thực hiện cần sớm được nâng tầm."
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            p_clean = tmp_dir / "clean.md"
            p_clean.write_text(clean, encoding="utf-8")
            p_dirty = tmp_dir / "dirty.md"
            p_dirty.write_text(dirty, encoding="utf-8")

            buf3 = io.StringIO()
            with contextlib.redirect_stdout(buf3):
                rc3 = main(["score", str(p_clean), "--audience", "executive"])
            out3 = buf3.getvalue()
            self.assertEqual(rc3, EXIT_PENDING_STEP2)
            self.assertIn("PENDING_GATES_AND_STEP2", out3)
            self.assertIn("references/voice-and-argument-patterns.md", out3)
            self.assertNotIn("voice-and-argument-patterns.md#1.1", out3)
            self.assertIn("target_sha256_16", out3)
            self.assertIn("Tổng: CHỜ BƯỚC 2", out3)
            self.assertIsNone(re.search(r"Tổng:\s*\d+(?:\.\d+)?/100", out3))

            buf_auto = io.StringIO()
            with contextlib.redirect_stdout(buf_auto):
                rc_auto = main(["score", str(p_clean), "--audience", "executive", "--auto-only"])
            self.assertEqual(rc_auto, EXIT_OK)
            self.assertIn("--auto-only", buf_auto.getvalue())
            self.assertIsNone(re.search(r"Tổng:\s*\d+(?:\.\d+)?/100", buf_auto.getvalue()))

            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["score", str(p_dirty), "--auto-only"]), EXIT_GATE_FAIL)

            p_ok = _write_step2(tmp_dir, _valid_step2_payload(clean))
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
                main(["score", str(p_clean), "--auto-only", "--step2-review", str(p_ok)])
            self.assertEqual(cm.exception.code, EXIT_USAGE_ERROR)

            buf_ok = io.StringIO()
            with contextlib.redirect_stdout(buf_ok):
                rc_ok = main(["score", str(p_clean), "--audience", "executive", "--step2-review", str(p_ok)])
            self.assertEqual(rc_ok, EXIT_OK)
            self.assertIn("/100", buf_ok.getvalue())

    def test_step2_proof_of_reading_rejections(self) -> None:
        """Từ chối `--step2-review` giữ chỗ, lặp từ, lệch hash, `NaN` hoặc bịa mục tham chiếu."""
        clean = "Ngày 10/01/2026, Phòng Kinh doanh chốt doanh thu 128 tỷ đồng tại TP.HCM."
        base = _valid_step2_payload(clean)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            p_doc = tmp_dir / "clean.md"
            p_doc.write_text(clean, encoding="utf-8")
            for tag, payload in _invalid_step2_cases(base):
                p_bad = _write_step2(tmp_dir, payload, f"{tag}.json")
                with contextlib.redirect_stderr(io.StringIO()):
                    rc = main(["score", str(p_doc), "--audience", "executive", "--step2-review", str(p_bad)])
                self.assertEqual(rc, EXIT_USAGE_ERROR, f"Lẽ ra phải từ chối {tag}")
            p_nan = tmp_dir / "nan.json"
            p_nan.write_text(json.dumps(base).replace("}", ', "extra": NaN}', 1), encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(
                    main(["score", str(p_doc), "--audience", "executive", "--step2-review", str(p_nan)]),
                    EXIT_USAGE_ERROR,
                )

    def test_step2_grounding_gate1_and_thin_cap(self) -> None:
        """Chặn mẫu khác tài liệu, mâu thuẫn Cổng 1 thiếu mẫu số và khóa trần <85 khi còn đoạn loãng."""
        thin_doc = "Ngày 10/01/2026, Phòng Kinh doanh chốt doanh thu 128 tỷ đồng tại TP.HCM.\n\n" + " ".join(
            ["Đơn vị cần đẩy mạnh rà soát quy trình phối hợp giải quyết công việc hiệu quả."] * 4
        )
        unrelated = "Máy chủ cụm phụ gặp nghẽn bộ nhớ lúc 08h15 sáng thứ Tư tại phòng máy chủ."
        bare_pct = "Phòng Kinh doanh báo cáo doanh thu đạt 85% khối lượng quý ba tại TP.HCM."
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            p_thin = tmp_dir / "thin.md"
            p_thin.write_text(thin_doc, encoding="utf-8")
            p_miss = _write_step2(tmp_dir, _valid_step2_payload(thin_doc, audience="general"), "missing_disp.json")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(["score", str(p_thin), "--step2-review", str(p_miss)]), EXIT_USAGE_ERROR)

            p_t_ok = _write_step2(
                tmp_dir, _valid_step2_payload(thin_doc, audience="general", thin_ids=["P2"]), "t.json"
            )
            rep_cap = score_text(thin_doc, audience="general", step2_review=load_step2_review(p_t_ok))
            self.assertLess(float(rep_cap["final_score"] or 0.0), 85.0)

            for fname, aud, txt in (("unrel.md", "executive", unrelated), ("bare.md", "executive", bare_pct)):
                fp = tmp_dir / fname
                fp.write_text(txt, encoding="utf-8")
                sp = _write_step2(tmp_dir, _valid_step2_payload(txt, audience=aud), f"{fname}.json")
                with contextlib.redirect_stderr(io.StringIO()):
                    rc = main(["score", str(fp), "--audience", aud, "--step2-review", str(sp)])
                self.assertEqual(rc, EXIT_USAGE_ERROR, fname)

    def test_representative_before_after_separation(self) -> None:
        """Mẫu công văn hóa trước sửa phải rớt `scan_gate`; mẫu sạch sau sửa phải qua và cách biệt lớn."""
        pairs = (
            (
                "executive",
                "Trong bối cảnh thị trường phức tạp, việc tổ chức triển khai thực hiện các giải pháp thúc đẩy "
                "doanh thu thời gian qua luôn nhận được sự quan tâm chỉ đạo sát sao và cần đẩy mạnh việc rà soát "
                "một cách bài bản và bền vững.",
                "Kết luận: Quý 3/2026, doanh thu bán lẻ đạt 148 tỷ đồng (+8,2% so với quý 2), thấp hơn kế hoạch. "
                "Phòng Kinh doanh rà soát chi phí thuê mặt bằng và gửi phương án cắt giảm trước 30/11/2026.",
            ),
            (
                "technical",
                "Trong quá trình tiến hành việc đánh giá toàn diện hiệu năng hệ thống được nâng cấp bởi đội ngũ "
                "kỹ thuật trong thời gian gần đây, vấn đề bất cập nói trên vẫn là yêu cầu hết sức cấp thiết cần sớm "
                "được giải quyết triệt để.",
                "Mẫu 1,2 triệu truy vấn (01–07/10/2026): độ trễ P99 tăng từ 310 ms lên 1.480 ms. "
                "Nhóm Hạ tầng tách chỉ mục sang nhánh phụ trước 18/10/2026.",
            ),
        )
        for aud, before_txt, after_txt in pairs:
            r_before = score_text(before_txt, audience=aud)
            r_after = score_text(after_txt, audience=aud)
            self.assertFalse(r_before["scan_gate"]["passed"])
            self.assertTrue(r_after["scan_gate"]["passed"])
            before_pct = (r_before["auto_score"]["earned"] / r_before["auto_score"]["max_possible"]) * 100.0
            after_pct = (r_after["auto_score"]["earned"] / r_after["auto_score"]["max_possible"]) * 100.0
            self.assertGreater(after_pct - before_pct, 45.0)
            _ = copy.deepcopy(r_after)


if __name__ == "__main__":
    unittest.main()
