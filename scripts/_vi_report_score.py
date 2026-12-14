"""Chấm điểm báo cáo tiếng Việt 100 điểm (`C1-C9`, 5 chế độ người đọc, 3 cổng bắt buộc)."""

from __future__ import annotations

import hashlib
import re as stdlib_re
import statistics
import unicodedata
from dataclasses import dataclass
from typing import Any

from _vi_docx_dhdna import (
    _SYLLABLE_TOKEN_RE,
    compute_audit_evidence,
    compute_stylometry,
    count_vi_syllables,
    detect_thin_paragraphs,
    extract_anchored_facts,
    max_table_sentence_words,
)
from _vi_extra_rules import apply_public_opaque_guard, sentence_slice_at
from _vi_masker import SemanticMasker, filter_markdown_table_columns
from _vi_rules_data import resolve_code_allowlist_kwargs
from _vi_scanner_core import ViScanner
from _vi_score_step2 import build_score_routing, validate_step2_against_report
from _vi_text_norm import normalize_presentation_chars
from _vi_types import (
    SCHEMA_VERSION,
    VERSION,
    Audience,
    AutoScoreSummary,
    CriterionScoreItem,
    DhdnaVoiceMetrics,
    DocxMetadata,
    Finding,
    Profile,
    ScanGateSummary,
    ScoreReport,
    Step2ReviewData,
)

_PARA_BREAK_RE = stdlib_re.compile(r"\n\s*\n")
_SENT_SPLIT_NL_RE = stdlib_re.compile(r"[.!?…]+(?:[*_)\"”’\]])*\s+|\n+")
_DATA_BACKED_RE = stdlib_re.compile(r"\d+(?:[.,:/-]\d+)*%?")
_LEN_COUNT_RE = stdlib_re.compile(r"^\[(\d+)\s+từ\]")
_DOC_TOK_RE = stdlib_re.compile(r"[0-9A-Za-zÀ-ỹĐđ]{3,}")
_ROUNDABOUT_HINTS = ("dẫn dắt vòng vo", "mở câu", "rào đón", "dấu phẩy")

_NON_C7_PREFIXES: tuple[str, ...] = ("VIS-LEN-", "VIS-HEAD-")
_C6_RULES: frozenset[str] = frozenset(
    {
        *(f"VIS-AI-00{i}" for i in range(1, 8)),
        *(f"VIS-RHET-{i:03d}" for i in range(1, 11)),
        *(f"VIS-CLICHE-{i:03d}" for i in (1, 3, 4, 5)),
        *(f"VIS-TONE-00{i}" for i in (1, 2, 3)),
        *(f"VIS-FMT-00{i}" for i in (2, 4, 6, 7, 8)),
        "VIS-TRANS-004",
    }
)
_CRITERIA_IDS: tuple[str, ...] = ("C1", "C2", "C3", "C4a", "C4b", "C5", "C6", "C7", "C8", "C9")
_MANUAL_ORDER: tuple[tuple[str, str, str], ...] = (
    ("C2", "1. Thông tin & Tin cậy", "Câu có thông tin mới & rõ mức độ chắc chắn"),
    ("C3", "2. Cô đọng & Không lặp", "Loại bỏ lặp ý & câu mào đầu rườm rà"),
    ("C4b", "2. Cô đọng & Không lặp", "Nhất quán thuật ngữ xuyên suốt (ISO 24495-1)"),
    ("C8", "4. Quét nhanh & Hành động", "Kết luận trước & dễ tìm ý (BLUF)"),
    ("C9", "4. Quét nhanh & Hành động", "Rõ đầu mối & bước làm tiếp theo (Ai–Làm gì–Hạn–Đo)"),
)


@dataclass(frozen=True, slots=True)
class _AudienceSpec:
    audience: Audience
    scan_profile: Profile
    weights: dict[str, float]
    c1_bounds: tuple[float, float, float, float]
    c5_bounds: tuple[float, float, float, int]


_A, _P = Audience, Profile
_AUDIENCE_SPECS: dict[Audience, _AudienceSpec] = {
    c[0]: _AudienceSpec(c[0], c[1], dict(zip(_CRITERIA_IDS, c[2], strict=True)), c[3], c[4])
    for c in (
        (_A.GENERAL, _P.GENERAL, (15, 20, 12, 4, 4, 10, 8, 7, 10, 10), (6, 11, 3, 18), (18, 26, 36, 35)),
        (_A.EXECUTIVE, _P.AUDIT_REPORT, (15, 20, 12, 4, 4, 6, 5, 4, 15, 15), (8, 13, 3.5, 20), (16, 24, 32, 32)),
        (_A.TECHNICAL, _P.ACADEMIC, (20, 25, 9, 3, 3, 8, 6, 6, 10, 10), (9, 15, 4, 22), (20, 28, 38, 38)),
        (_A.OPERATIONAL, _P.GENERAL, (11, 14, 12, 4, 4, 10, 8, 7, 12, 18), (6, 10, 3, 18), (15, 22, 32, 32)),
        (_A.PUBLIC, _P.GENERAL, (9, 11, 12, 4, 4, 16, 12, 12, 10, 10), (3, 6, 1, 12), (12, 18, 28, 28)),
    )
}


def _criterion_item(
    meta: tuple[str, str, str, float],
    mode: str,
    ratio: float | None,
    labels: tuple[str, str],
    notes: list[str] | None = None,
) -> CriterionScoreItem:
    cid, pillar, name_vi, weight = meta
    return {
        "id": cid,
        "pillar": pillar,
        "name_vi": name_vi,
        "weight": weight,
        "mode": mode,
        "ratio": round(ratio, 3) if ratio is not None else None,
        "score": round(weight * ratio, 2) if ratio is not None else None,
        "measured": labels[0],
        "target": labels[1],
        "notes": notes or [],
    }


def _split_sentences(prose_text: str) -> tuple[list[str], list[int]]:
    clean_lines = [ln.strip() for ln in prose_text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    sents = [
        s.strip() for s in _SENT_SPLIT_NL_RE.split("\n".join(clean_lines)) if len(_SYLLABLE_TOKEN_RE.findall(s)) >= 2
    ]
    return sents, [len(_SYLLABLE_TOKEN_RE.findall(s)) for s in sents]


def _linear_band(val: float, ideal_low: float, ideal_high: float, zero_low: float | None, zero_high: float) -> float:
    ratio = 1.0
    if val < ideal_low and zero_low is not None:
        ratio = 0.0 if val <= zero_low else (val - zero_low) / max(ideal_low - zero_low, 1e-6)
    elif val > ideal_high:
        ratio = 0.0 if val >= zero_high else (zero_high - val) / max(zero_high - ideal_high, 1e-6)
    return ratio


def _evaluate_scan_gate(findings: list[Finding], *, is_empty: bool, raw_norm: str) -> ScanGateSummary:
    blocking, advisory_len, warnings = 0, 0, 0
    error_ids: list[str] = []
    raw_lines = raw_norm.splitlines()
    for f in findings:
        if f.severity != "error":
            warnings += 1
            continue
        if f.rule_id == "VIS-LEN-001" and advisory_len == 0:
            m_wc = _LEN_COUNT_RE.match(f.matched_text)
            wc = int(m_wc.group(1)) if m_wc else 999
            is_clean_len = not any(k in f.suggestion_vi for k in _ROUNDABOUT_HINTS)
            if 36 <= wc <= 45 and is_clean_len and _DATA_BACKED_RE.search(sentence_slice_at(raw_lines, f.line, f.col)):
                advisory_len = 1
                continue
        blocking += 1
        if f.rule_id not in error_ids:
            error_ids.append(f.rule_id)
    if is_empty:
        blocking = max(blocking, 1)
        error_ids.append("EMPTY_DOCUMENT")
    return {
        "passed": blocking == 0,
        "blocking_error_count": blocking,
        "advisory_length_count": advisory_len,
        "warning_count": warnings,
        "error_rule_ids": error_ids,
    }


def _score_c1(
    spec: _AudienceSpec,
    facts_per_100: float,
    struct_ratio: float,
    ev: DhdnaVoiceMetrics,
    *,
    thin_count: int = 0,
) -> CriterionScoreItem:
    c1_low, c1_hi, z_low, z_hi = spec.c1_bounds
    ratio = _linear_band(facts_per_100, c1_low, c1_hi, z_low, z_hi * (1.4 if struct_ratio >= 0.45 else 1.0))
    notes: list[str] = []
    pct_total, bare_pct = ev["tong_so_ty_le_phan_tram"], ev["so_cau_phan_tram_khong_neo"]
    if pct_total > 0 and bare_pct == pct_total:
        ratio = min(ratio, 0.70)
        notes.append(f"{bare_pct}/{pct_total} câu chứa '%' thiếu mẫu số hoặc mốc đối chiếu (giới hạn tối đa 70%).")
    elif bare_pct > 0:
        ratio = max(0.0, ratio - min(0.24, 0.08 * bare_pct))
        notes.append(f"Có {bare_pct} câu chứa '%' chưa nêu mẫu số hoặc mốc so sánh trong câu.")
    if ev["ung_vien_lech_mau_so"]:
        ratio = max(0.0, ratio - 0.25)
        notes.append(f"Cảnh báo lệch mẫu số tiềm ẩn: {ev['ung_vien_lech_mau_so']}.")
    if thin_count > 0:
        ratio = max(0.0, ratio - min(0.24, 0.08 * thin_count))
        notes.append(f"Có {thin_count} đoạn >=50 âm tiết thiếu dữ kiện; cần rút gọn hoặc bổ sung số liệu.")
    return _criterion_item(
        ("C1", "1. Thông tin & Tin cậy", "Mật độ dữ kiện có dẫn chứng cụ thể", spec.weights["C1"]),
        "auto",
        ratio,
        (f"{facts_per_100:.2f}/100 âm tiết", f"{c1_low:.0f}–{c1_hi:.0f}/100 âm tiết"),
        notes,
    )


def _score_c4a(spec: _AudienceSpec, prose_text: str, *, head_hits: int = 0) -> tuple[CriterionScoreItem, int]:
    prose_no_h = "\n".join(ln for ln in prose_text.splitlines() if not ln.lstrip().startswith("#"))
    paras = [p.strip() for p in _PARA_BREAK_RE.split(prose_no_h) if p.strip()]
    para_syls = [len(_SYLLABLE_TOKEN_RE.findall(p)) for p in paras]
    max_para = max(para_syls, default=0)
    if not paras:
        ratio, notes = 0.0, ["Không có đoạn văn bản hợp lệ."]
    else:
        over_ratio = sum(1 for x in para_syls if x > 120) / len(para_syls)
        ratio = 0.5 * _linear_band(float(max_para), 0.0, 120.0, None, 220.0) + 0.5 * max(0.0, 1.0 - over_ratio * 2.0)
        notes = [f"Đoạn dài nhất {max_para} âm tiết (mục tiêu <=120 âm tiết)."] if max_para > 120 else []
    if head_hits > 0:
        ratio = max(0.0, ratio - min(0.75, 0.15 * head_hits))
        notes.append(f"Có {head_hits} lỗi cấu trúc hoặc độ dài tiêu đề Markdown (VIS-HEAD-*).")
    extra = f" ({head_hits} lỗi tiêu đề)" if head_hits else ""
    item = _criterion_item(
        ("C4a", "2. Cô đọng & Không lặp", "Kiểm soát độ dài đoạn văn", spec.weights["C4a"]),
        "auto",
        ratio,
        (f"tối đa {max_para} âm tiết/đoạn{extra}", "<=120 âm tiết/đoạn"),
        notes,
    )
    return item, max_para


def _score_c5(
    spec: _AudienceSpec, sents: list[str], sent_syls: list[int], advisory_len: int
) -> tuple[CriterionScoreItem, float, float]:
    c5_low, c5_hi, c5_zero, long_lim = spec.c5_bounds
    avg_syl, unbacked_pct, ratio, notes = 0.0, 0.0, 0.0, ["Không có câu tiếng Việt hợp lệ."]
    if sent_syls:
        avg_syl = statistics.mean(sent_syls)
        unbacked_long = sum(
            1 for s, n in zip(sents, sent_syls, strict=True) if n > long_lim and not _DATA_BACKED_RE.search(s)
        )
        unbacked_pct = (unbacked_long * 100.0) / len(sents)
        ratio = 0.6 * _linear_band(avg_syl, c5_low, c5_hi, None, c5_zero) + 0.4 * _linear_band(
            unbacked_pct, 0.0, 10.0, None, 25.0
        )
        notes = [f"Có {unbacked_long} câu vượt {long_lim} âm tiết thiếu số liệu đi kèm."] if unbacked_long > 0 else []
        if advisory_len > 0:
            ratio = max(0.0, ratio - 0.15)
            notes.insert(0, "Có 1 câu dài 36–45 từ dù đã có số liệu đi kèm; nên tách ngắn thêm.")
    return (
        _criterion_item(
            ("C5", "3. Bình dị & Dễ hiểu", "Độ dài câu & cách đặt câu mạch lạc", spec.weights["C5"]),
            "auto",
            ratio,
            (
                f"TB {avg_syl:.1f} âm tiết/câu ({unbacked_pct:.1f}% câu dài thiếu số liệu)",
                f"TB {c5_low:.0f}–{c5_hi:.0f}; <10% câu dài thiếu số liệu",
            ),
            notes,
        ),
        avg_syl,
        unbacked_pct,
    )


def _score_c6_c7(
    spec: _AudienceSpec, findings: list[Finding], syl_total: int, ev: DhdnaVoiceMetrics
) -> tuple[CriterionScoreItem, CriterionScoreItem, float, float]:
    c6_hits = sum(1 for f in findings if f.rule_id in _C6_RULES)
    c7_hits = sum(1 for f in findings if f.rule_id not in _C6_RULES and not f.rule_id.startswith(_NON_C7_PREFIXES))
    per_100 = 100.0 / max(syl_total, 1)
    c6_rate, c7_rate = c6_hits * per_100, c7_hits * per_100
    c6_ratio, c7_ratio = _linear_band(c6_rate, 0.0, 0.99, None, 3.5), _linear_band(c7_rate, 0.0, 0.99, None, 3.5)
    c6_notes = [f"Phát hiện {c6_hits} cụm sáo ngữ/thổi phồng."] if c6_hits else []
    if ev["chong_tu_rao_don"] > 0:
        c6_ratio = max(0.0, c6_ratio - 0.15)
        c6_notes.append(f"Chồng từ rào đón mơ hồ: {ev['chong_tu_rao_don']} vị trí.")
    c7_notes = [f"Phát hiện {c7_hits} lỗi công văn hóa/bị động/từ khó."] if c7_hits else []
    c6_item = _criterion_item(
        ("C6", "3. Bình dị & Dễ hiểu", "Không chứa từ đệm & sáo ngữ hoa mỹ", spec.weights["C6"]),
        "auto",
        c6_ratio,
        (f"{c6_rate:.2f}/100 âm tiết ({c6_hits} lỗi)", "<1,0/100 âm tiết"),
        c6_notes,
    )
    c7_item = _criterion_item(
        ("C7", "3. Bình dị & Dễ hiểu", "Không mắc lỗi công văn hóa, mờ chủ thể & từ khó", spec.weights["C7"]),
        "auto",
        c7_ratio,
        (f"{c7_rate:.2f}/100 âm tiết ({c7_hits} lỗi)", "<1,0/100 âm tiết"),
        c7_notes,
    )
    return c6_item, c7_item, c6_rate, c7_rate


def _resolve_band(
    scan_gate: ScanGateSummary,
    gates: dict[str, bool] | None,
    total_score: float | None,
    *,
    thin_count: int = 0,
) -> tuple[float | None, str, str]:
    if not scan_gate["passed"]:
        errs = ", ".join(scan_gate["error_rule_ids"])
        return None, "FAIL_SCAN_ERRORS", f"Sửa {scan_gate['blocking_error_count']} lỗi ({errs}) trước khi chấm đạt."
    if gates is None or total_score is None:
        return (
            None,
            "PENDING_GATES_AND_STEP2",
            "Đã qua bước kiểm tra hình thức: chạy Bước 2 đọc kiểm tra độc lập để kiểm tra 3 Cổng và chấm "
            "C2/C3/C4b/C8/C9 qua --step2-review.",
        )
    for idx, gk in enumerate(("gate_1", "gate_2", "gate_3"), 1):
        if not gates[gk]:
            return 0.0, f"FAIL_GATE_{idx}", f"Không đạt Cổng {idx}; cần xử lý lỗi nghiêm trọng trước khi gửi."
    if thin_count > 0 and total_score >= 85.0:
        return 84.9, "70-84: Cần rút gọn/bổ sung đoạn thiếu tin", f"Còn {thin_count} đoạn thiếu dữ kiện; giữ <85."
    band = (
        "85-100: Đạt chuẩn phát hành"
        if total_score >= 85.0
        else "70-84: Đạt yêu cầu, cần gọt nhẹ"
        if total_score >= 70.0
        else "50-69: Rườm rà, cần biên tập lại"
        if total_score >= 50.0
        else "<50: Loãng hoặc sáo rỗng; cần viết lại"
    )
    return total_score, band, "Hoàn tất đối soát cổng và điểm Bước 2."


def _finalize_manual_bundle(
    spec: _AudienceSpec,
    auto: list[CriterionScoreItem],
    scan_gate: ScanGateSummary,
    auto_sum: AutoScoreSummary,
    step2_review: Step2ReviewData | None,
) -> dict[str, Any]:
    gates = step2_review["gates"] if step2_review else None
    m_ratios = step2_review["criteria"] if (step2_review and scan_gate["passed"]) else None
    manual = [
        _criterion_item(
            (cid, pillar, name_vi, spec.weights[cid]),
            "manual",
            m_ratios[cid] if m_ratios else None,
            (f"{m_ratios[cid] * 100:.0f}%" if m_ratios else "PENDING_STEP2", "Đọc kiểm tra độc lập theo vai người đọc"),
        )
        for cid, pillar, name_vi in _MANUAL_ORDER
    ]
    manual_pts = round(sum(float(x["score"] or 0.0) for x in manual), 2) if m_ratios else None
    total = round(auto_sum["earned"] + manual_pts, 1) if manual_pts is not None else None
    final_score, band, next_step = _resolve_band(scan_gate, gates, total, thin_count=auto_sum["thin_paragraph_count"])
    return {
        "criteria": [auto[0], *manual[:2], auto[1], manual[2], *auto[2:], *manual[3:]],
        "final_score": final_score,
        "band": band,
        "next_step": next_step,
        "manual_pending": {
            "mandatory_gates_required": ["gate_1", "gate_2", "gate_3"],
            "manual_criteria_ids": [cid for cid, _, _ in _MANUAL_ORDER],
            "manual_max": round(100.0 - auto_sum["max_possible"], 2),
            "gates_passed": gates,
            "manual_points": manual_pts,
            "cold_read_roles": list(step2_review["cold_read_roles"]) if step2_review else [],
            "cited_references_count": len(step2_review["cited_references"]) if step2_review else 0,
            "thin_dispositions_count": len(step2_review["thin_paragraph_dispositions"]) if step2_review else 0,
        },
    }


def _prepare_score_inputs(norm: str) -> dict[str, Any]:
    masked_full = SemanticMasker.mask_preserve_offsets(norm, mask_quotes=True)
    prose_only = "\n".join(
        ln for ln in masked_full.splitlines() if not (ln.strip().startswith("|") and ln.strip().endswith("|"))
    )
    masked_all = SemanticMasker.flatten_markdown_tables_preserve_lines(masked_full)
    raw_syls = count_vi_syllables(masked_all)
    sents, sent_syls = _split_sentences(prose_only)
    facts_count, struct_ratio = extract_anchored_facts(masked_all)
    total_wc = len(masked_all.split())
    return {
        "raw_norm": norm,
        "prose_only": prose_only,
        "is_empty": raw_syls == 0 or not sent_syls,
        "total_wc": total_wc,
        "prose_wc": len(prose_only.split()),
        "syl_total": raw_syls,
        "syl_div": max(raw_syls, 1),
        "stylometry": compute_stylometry(prose_only, max_table_sent=max_table_sentence_words(masked_full)),
        "evidence": compute_audit_evidence(masked_full, prose_only, masked_all, max(total_wc, 1)),
        "sents": sents,
        "sent_syls": sent_syls,
        "facts_count": facts_count,
        "struct_ratio": struct_ratio,
        "thin_paragraphs": detect_thin_paragraphs(norm),
        "doc_tokens": frozenset(_DOC_TOK_RE.findall(masked_all.casefold())),
    }


def _evaluate_auto_criteria(
    spec: _AudienceSpec, prep: dict[str, Any], findings: list[Finding]
) -> tuple[list[CriterionScoreItem], ScanGateSummary, AutoScoreSummary]:
    scan_gate = _evaluate_scan_gate(findings, is_empty=bool(prep["is_empty"]), raw_norm=str(prep["raw_norm"]))
    facts_per_100 = (prep["facts_count"] * 100.0) / prep["syl_div"]
    thin_count = len(prep["thin_paragraphs"])
    c4a, max_para = _score_c4a(
        spec, prep["prose_only"], head_hits=sum(1 for f in findings if f.rule_id.startswith("VIS-HEAD-"))
    )
    c5, avg_syl, long_pct = _score_c5(spec, prep["sents"], prep["sent_syls"], scan_gate["advisory_length_count"])
    c6, c7, c6_rate, c7_rate = _score_c6_c7(spec, findings, prep["syl_div"], prep["evidence"])
    auto_items = [
        _score_c1(spec, facts_per_100, prep["struct_ratio"], prep["evidence"], thin_count=thin_count),
        c4a,
        c5,
        c6,
        c7,
    ]
    return (
        auto_items,
        scan_gate,
        {
            "earned": round(sum(float(x["score"] or 0.0) for x in auto_items), 2),
            "max_possible": round(sum(x["weight"] for x in auto_items), 2),
            "thin_paragraph_count": thin_count,
            "syllable_count": prep["syl_total"],
            "word_count": prep["total_wc"],
            "prose_word_count": prep["prose_wc"],
            "facts_count": prep["facts_count"],
            "facts_per_100_syllables": round(facts_per_100, 2),
            "avg_sentence_syllables": round(avg_syl, 1),
            "long_unbacked_sentence_pct": round(long_pct, 1),
            "max_paragraph_syllables": max_para,
            "c6_hits_per_100_syllables": round(c6_rate, 2),
            "c7_hits_per_100_syllables": round(c7_rate, 2),
        },
    )


def score_text(
    text: str,
    *,
    audience: Audience | str = Audience.GENERAL,
    label: str = "-",
    docx_meta: DocxMetadata | dict[str, Any] | None = None,
    ignore_cols: set[int] | None = None,
    **extra_opts: Any,
) -> ScoreReport:
    """Chấm điểm báo cáo theo bộ tiêu chí 100 điểm và cấu hình 5 đối tượng người đọc."""
    step2_review: Step2ReviewData | None = extra_opts.pop("step2_review", None)
    allow = resolve_code_allowlist_kwargs(extra_opts)
    aud = audience if isinstance(audience, Audience) else Audience(str(audience))
    spec = _AUDIENCE_SPECS[aud]
    text = unicodedata.normalize("NFC", text)
    sha256_16 = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
    norm = normalize_presentation_chars(text)
    if ignore_cols:
        norm = filter_markdown_table_columns(norm, ignore_cols)
    prep = _prepare_score_inputs(norm)
    scanner = ViScanner()
    scan_rep = scanner.scan_text(norm, profile=spec.scan_profile, code_allowlist=allow)
    if aud == Audience.PUBLIC:
        apply_public_opaque_guard(scanner.rules, spec.scan_profile, norm, scan_rep, allow)
    if isinstance(mismatch := (docx_meta or {}).get("template_title_mismatch"), str) and mismatch:
        scanner.prepend_docx_title_mismatch(
            scan_rep, norm, str((docx_meta or {}).get("core_title") or "docProps/core.xml"), mismatch
        )
    auto, scan_gate, auto_sum = _evaluate_auto_criteria(spec, prep, scan_rep.findings)
    report = _build_report_from_parts(
        meta=(label, aud, spec, sha256_16),
        prep=prep,
        bundle=(auto, scan_gate, auto_sum, _finalize_manual_bundle(spec, auto, scan_gate, auto_sum, step2_review)),
        docx_meta=docx_meta,
        ignore_cols=ignore_cols,
    )
    if step2_review is not None:
        validate_step2_against_report(step2_review, report, prep["doc_tokens"])
    return report


def _build_report_from_parts(
    *,
    meta: tuple[str, Audience, _AudienceSpec, str],
    prep: dict[str, Any],
    bundle: tuple[list[CriterionScoreItem], ScanGateSummary, AutoScoreSummary, dict[str, Any]],
    docx_meta: DocxMetadata | dict[str, Any] | None,
    ignore_cols: set[int] | None,
) -> ScoreReport:
    label, aud, spec, sha256_16 = meta
    auto, scan_gate, auto_sum, fin = bundle
    routing = build_score_routing(
        audience=aud, sha256_16=sha256_16, scan_gate=scan_gate, auto_items=auto, prep=prep, final_band=str(fin["band"])
    )
    return {
        "schema_version": SCHEMA_VERSION,
        "scanner_version": VERSION,
        "file": label,
        "sha256_16": sha256_16,
        "audience": aud.value,
        "scan_profile": spec.scan_profile.value,
        "ignored_table_cols": sorted(ignore_cols) if ignore_cols else [],
        "docx_metadata": docx_meta or {},
        "stylometry": prep["stylometry"],
        "audit_evidence": prep["evidence"],
        "scan_gate": scan_gate,
        "auto_score": auto_sum,
        "thin_paragraphs": prep["thin_paragraphs"],
        "criteria": fin["criteria"],
        "manual_pending": fin["manual_pending"],
        "routing": routing,
        "final_score": fin["final_score"],
        "band": fin["band"],
        "next_step": fin["next_step"],
    }
