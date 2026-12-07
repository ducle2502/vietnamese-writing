"""Điều hướng tài liệu hướng dẫn, kiểm định bằng chứng `--step2-review` và in báo cáo điểm."""

from __future__ import annotations

import functools
import json
import re as stdlib_re
import unicodedata
from pathlib import Path
from typing import TYPE_CHECKING, Any

from _vi_types import (
    Audience,
    CitedReferenceItem,
    CriterionScoreItem,
    DhdnaVoiceMetrics,
    ScanGateSummary,
    ScoreReport,
    ScoreRouting,
    Step2ReviewData,
    ThinParagraphDisposition,
    ThinParagraphItem,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

_REPO_ROOT = Path(__file__).resolve().parent.parent
_MANUAL_KEYS: tuple[str, ...] = ("C2", "C3", "C4b", "C8", "C9")
_GATE_KEYS: tuple[str, ...] = ("gate_1", "gate_2", "gate_3")
_VALID_MANUAL_TIERS: frozenset[float] = frozenset({0.0, 0.4, 0.75, 1.0})
_ALLOWED_REF_DOCS: frozenset[str] = frozenset(
    {
        "SKILL.md",
        "references/voice-and-argument-patterns.md",
        "references/rule-catalog.md",
        "references/sentence-craft-and-syntax.md",
        "references/pattern-bank.md",
        "references/loanwords-and-exceptions.md",
    }
)
_REQ_STEP2_KEYS: tuple[str, ...] = (
    "target_sha256_16",
    "cold_read_roles",
    "gates",
    "gate_rationales",
    "criteria",
    "criteria_rationales",
    "cited_references",
)
_STOP_WORDS: frozenset[str] = frozenset(
    {
        "của",
        "các",
        "cho",
        "với",
        "trong",
        "trên",
        "theo",
        "này",
        "khi",
        "tại",
        "đến",
        "được",
        "không",
        "chưa",
        "phải",
        "cần",
        "những",
        "từng",
        "nhiều",
        "làm",
        "việc",
        "hoặc",
        "nhưng",
        "nếu",
    }
)
_FILLER_WORDS: frozenset[str] = frozenset(
    {"ok", "pass", "done", "checked", "đạt", "tốt", "hợp", "lệ", "n", "a", "none", "null", "todo", "tbd", "fixme"}
)

_SHA256_16_RE = stdlib_re.compile(r"^[0-9a-f]{16}$")
_WORD_TOK_RE = stdlib_re.compile(r"[0-9A-Za-zÀ-ỹĐđ]+")
_ALPHA_WORD_RE = stdlib_re.compile(r"^[A-Za-zÀ-ỹĐđ]{2,}$")
_VI_DIAC_RE = stdlib_re.compile(r"[à-ỹđÀ-ỸĐ]")
_PLACEHOLDER_RE = stdlib_re.compile(
    r"(?i)\b(?:todo|tbd|fixme|placeholder|lorem\s+ipsum|dummy|xxx)\b"
    r"|^\s*(?:n/a|none|null|ok|pass|done|checked|đạt|tốt|hợp\s+lệ|\.{3,}|\?{2,})\s*$"
)
_GENERIC_ROLE_RE = stdlib_re.compile(r"(?i)^(?:người\s+đọc|reader|role|vai|reviewer|agent)\s*\d+$")
_HEADING_RE = stdlib_re.compile(r"^#{1,6}\s+(.+)$")
_HEADING_NUM_STRIP_RE = stdlib_re.compile(r"^(?:(?:\d+(?:\.\d+)*|phần\s+[a-c]|nhóm\s+\d+)[.:]?\s+)+")
_BOLD_LEAD_RE = stdlib_re.compile(r"^\*\*([^*]{6,60}?)[.:]\*\*")
_RULE_ID_RE = stdlib_re.compile(r"\bVIS-[A-Z]+-\d{3}\b")

_AUDIENCE_ROUTES: dict[Audience, tuple[str, ...]] = {
    Audience.GENERAL: (
        "references/voice-and-argument-patterns.md#1.2",
        "references/voice-and-argument-patterns.md#6.1",
    ),
    Audience.EXECUTIVE: (
        "references/voice-and-argument-patterns.md#3.1",
        "references/voice-and-argument-patterns.md#7.8",
    ),
    Audience.TECHNICAL: (
        "references/voice-and-argument-patterns.md#4.5",
        "references/voice-and-argument-patterns.md#4.6",
    ),
    Audience.OPERATIONAL: ("references/voice-and-argument-patterns.md#7.6",),
    Audience.PUBLIC: (
        "references/voice-and-argument-patterns.md#1.4",
        "references/loanwords-and-exceptions.md#2",
    ),
}
_CRITERION_ROUTES: dict[str, tuple[str, ...]] = {
    "thin_paragraphs": ("SKILL.md#Cắt gọn và Đào sâu", "references/voice-and-argument-patterns.md#1.6"),
    "C1": ("references/voice-and-argument-patterns.md#4.1", "references/voice-and-argument-patterns.md#4.5"),
    "C4a": ("references/voice-and-argument-patterns.md#1.2",),
    "C5": ("references/sentence-craft-and-syntax.md#1", "references/sentence-craft-and-syntax.md#3"),
    "C6": ("references/pattern-bank.md#Phần A", "references/voice-and-argument-patterns.md#6.1"),
    "C7": ("references/rule-catalog.md#Nhóm 4", "references/rule-catalog.md#Nhóm 5"),
    "scan_gate": ("references/rule-catalog.md#Bảng dương tính giả cho người đọc",),
}


def _add_unique(dst: list[str], items: Sequence[str]) -> None:
    for item in items:
        if item not in dst:
            dst.append(item)


def build_score_routing(
    *,
    audience: Audience,
    sha256_16: str,
    scan_gate: ScanGateSummary,
    auto_items: Sequence[CriterionScoreItem],
    prep: dict[str, Any],
    final_band: str,
) -> ScoreRouting:
    """Tổng hợp đường dẫn `references/*.md` theo đối tượng đọc và các cảnh báo kích hoạt."""
    by_id = {c["id"]: c for c in auto_items}
    thin_paras: Sequence[ThinParagraphItem] = prep["thin_paragraphs"]
    ev: DhdnaVoiceMetrics = prep["evidence"]
    refs = [
        "references/voice-and-argument-patterns.md#1.1",
        "references/voice-and-argument-patterns.md#1.3",
        "references/voice-and-argument-patterns.md#7.11",
    ]
    _add_unique(refs, _AUDIENCE_ROUTES[audience])
    checks = {
        "thin_paragraphs": bool(thin_paras),
        "C1": (by_id["C1"]["ratio"] or 0.0) < 1.0 or ev["so_cau_phan_tram_khong_neo"] > 0,
        "C4a": (by_id["C4a"]["ratio"] or 0.0) < 1.0,
        "C5": (by_id["C5"]["ratio"] or 0.0) < 1.0 or scan_gate["advisory_length_count"] > 0,
        "C6": (by_id["C6"]["ratio"] or 0.0) < 1.0 or ev["chong_tu_rao_don"] > 0,
        "C7": (by_id["C7"]["ratio"] or 0.0) < 1.0,
        "scan_gate": not scan_gate["passed"],
    }
    warnings = [key for key, hit in checks.items() if hit]
    for key in warnings:
        _add_unique(refs, _CRITERION_ROUTES[key])
    req_keys = list(_REQ_STEP2_KEYS)
    if thin_paras:
        req_keys.append("thin_paragraph_dispositions")
    return {
        "status": final_band,
        "target_sha256_16": sha256_16,
        "required_references": refs,
        "triggered_warnings": warnings,
        "thin_paragraph_ids": [tp["para_id"] for tp in thin_paras],
        "required_step2_keys": req_keys,
    }


def _norm_text(raw: str) -> str:
    return " ".join(unicodedata.normalize("NFC", raw).strip().casefold().split())


def _check_substantive_text(
    val: Any,
    field_name: str,
    *,
    min_chars: int = 20,
    min_words: int = 5,
    require_vi: bool = True,
) -> str:
    if not isinstance(val, str):
        msg = f"Trường '{field_name}' phải là chuỗi mô tả cụ thể."
        raise ValueError(msg)
    cleaned = " ".join(unicodedata.normalize("NFC", val).strip().split())
    if _PLACEHOLDER_RE.search(cleaned):
        msg = f"Trường '{field_name}' chứa nội dung giữ chỗ hoặc chung chung không hợp lệ."
        raise ValueError(msg)
    words = [w.casefold() for w in _WORD_TOK_RE.findall(cleaned)]
    alnum_chars = sum(len(w) for w in words)
    alpha_words = [w for w in words if _ALPHA_WORD_RE.match(w)]
    filler_hits = sum(1 for w in words if w in _FILLER_WORDS)
    bad_shape = alnum_chars < min_chars or len(words) < min_words or len(set(words)) < min(4, min_words)
    bad_alpha = (min_words >= 4 and len(alpha_words) < 3) or (filler_hits * 2 > max(len(words), 1))
    bad_vi = require_vi and not _VI_DIAC_RE.search(cleaned)
    if bad_shape or bad_alpha or bad_vi:
        msg = f"Trường '{field_name}' quá ngắn, thiếu chữ tiếng Việt có dấu hoặc lặp từ giữ chỗ."
        raise ValueError(msg)
    return cleaned


@functools.lru_cache(maxsize=16)
def _extract_doc_anchors(rel_path: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    lines = (_REPO_ROOT / rel_path).read_text(encoding="utf-8-sig").splitlines()
    headings: list[str] = []
    extra_ids: list[str] = []
    in_fence = False
    for ln in lines:
        s = ln.strip()
        if s.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if m_h := _HEADING_RE.match(s):
            headings.append(_norm_text(m_h.group(1)))
        if rel_path == "SKILL.md" and (m_b := _BOLD_LEAD_RE.match(s)):
            headings.append(_norm_text(m_b.group(1)))
        if rel_path == "references/rule-catalog.md":
            extra_ids.extend(r.casefold() for r in _RULE_ID_RE.findall(ln))
    return tuple(headings), tuple(dict.fromkeys(extra_ids))


def _section_matches_doc(rel_path: str, section_query: str) -> bool:
    q = _norm_text(section_query.lstrip("#"))
    if not q:
        return False
    headings, extra_ids = _extract_doc_anchors(rel_path)
    if q in extra_ids:
        return True
    return any(
        h == q or h.startswith((f"{q}.", f"{q}:", f"{q} ")) or _HEADING_NUM_STRIP_RE.sub("", h).strip() == q
        for h in headings
    )


def _match_section_route(cited_sec: str, route_sec: str) -> bool:
    c_norm = _norm_text(cited_sec.lstrip("#"))
    r_norm = _norm_text(route_sec.lstrip("#"))
    return c_norm == r_norm or c_norm.startswith((f"{r_norm}.", f"{r_norm}:", f"{r_norm} "))


def _parse_rationales(keys: Sequence[str], rats_raw: dict[str, Any], field_prefix: str) -> dict[str, str]:
    rats = {k: _check_substantive_text(rats_raw.get(k), f"{field_prefix}.{k}") for k in keys}
    if len({_norm_text(v) for v in rats.values()}) < len(keys):
        msg = f"Các giải trình '{field_prefix}' không được sao chép trùng lặp."
        raise ValueError(msg)
    return rats


def _parse_gate_block(gates_raw: dict[str, Any], rats_raw: dict[str, Any]) -> tuple[dict[str, bool], dict[str, str]]:
    gates: dict[str, bool] = {}
    for gk in _GATE_KEYS:
        val = gates_raw.get(gk)
        if not isinstance(val, bool):
            msg = f"Thiếu giá trị boolean hợp lệ cho '{gk}' trong --step2-review."
            raise ValueError(msg)
        gates[gk] = val
    return gates, _parse_rationales(_GATE_KEYS, rats_raw, "gate_rationales")


def _parse_criteria_block(
    crit_raw: dict[str, Any], rats_raw: dict[str, Any]
) -> tuple[dict[str, float], dict[str, str]]:
    ratios: dict[str, float] = {}
    for ck in _MANUAL_KEYS:
        val = crit_raw.get(ck)
        if isinstance(val, bool) or not isinstance(val, (int, float)) or float(val) not in _VALID_MANUAL_TIERS:
            msg = f"Tiêu chí '{ck}' trong --step2-review phải thuộc thang 4 bậc {{0.0, 0.4, 0.75, 1.0}}."
            raise ValueError(msg)
        ratios[ck] = float(val)
    return ratios, _parse_rationales(_MANUAL_KEYS, rats_raw, "criteria_rationales")


def _parse_cited_references(raw_refs: Any) -> list[CitedReferenceItem]:
    if not isinstance(raw_refs, list) or len(raw_refs) < 2:
        msg = "Trường 'cited_references' phải là mảng có ít nhất 2 mục tài liệu thực tế."
        raise ValueError(msg)
    items: list[CitedReferenceItem] = []
    seen_pairs: set[tuple[str, str]] = set()
    for idx, entry in enumerate(raw_refs):
        if not isinstance(entry, dict):
            msg = f"Mục 'cited_references[{idx}]' phải là đối tượng JSON."
            raise ValueError(msg)
        path_raw = str(entry.get("path", "")).strip().replace("\\", "/").removeprefix("./")
        sec_raw = str(entry.get("section", "")).strip()
        if path_raw not in _ALLOWED_REF_DOCS or not _section_matches_doc(path_raw, sec_raw):
            msg = f"Tham chiếu không hợp lệ hoặc không tồn tại: '{path_raw}#{sec_raw}'."
            raise ValueError(msg)
        pair = (path_raw, _norm_text(sec_raw.lstrip("#")))
        if pair in seen_pairs:
            msg = f"Mục đối chiếu tài liệu bị trùng lặp: {path_raw}#{sec_raw}."
            raise ValueError(msg)
        seen_pairs.add(pair)
        check_txt = _check_substantive_text(entry.get("check_applied"), f"cited_references[{idx}].check_applied")
        items.append({"path": path_raw, "section": sec_raw, "check_applied": check_txt})
    return items


def _parse_thin_dispositions(raw_disp: Any) -> list[ThinParagraphDisposition]:
    if raw_disp is None:
        return []
    if not isinstance(raw_disp, list):
        msg = "Trường 'thin_paragraph_dispositions' phải là mảng JSON."
        raise ValueError(msg)
    out: list[ThinParagraphDisposition] = []
    for idx, entry in enumerate(raw_disp):
        if not isinstance(entry, dict):
            msg = f"Mục 'thin_paragraph_dispositions[{idx}]' phải là đối tượng JSON."
            raise ValueError(msg)
        pid, action = str(entry.get("para_id", "")).strip(), str(entry.get("action", "")).strip().lower()
        if not pid or action not in {"cut", "deepen"}:
            msg = f"Mục 'thin_paragraph_dispositions[{idx}]' cần 'para_id' và 'action' là 'cut' hoặc 'deepen'."
            raise ValueError(msg)
        rat = _check_substantive_text(entry.get("rationale"), f"thin_paragraph_dispositions[{idx}].rationale")
        out.append({"para_id": pid, "action": action, "rationale": rat})
    return out


def _reject_json_nan(token: str) -> Any:
    msg = f"JSON --step2-review chứa hằng số không hợp lệ: {token!r}."
    raise ValueError(msg)


def load_step2_review(path: Path | None) -> Step2ReviewData | None:
    """Đọc và kiểm định chặt chẽ bằng chứng đọc tài liệu + đọc soát độc lập trong tệp JSON `--step2-review`."""
    if path is None:
        return None
    raw = json.loads(path.read_text(encoding="utf-8-sig"), parse_constant=_reject_json_nan)
    if not isinstance(raw, dict):
        msg = "Tệp --step2-review phải là đối tượng JSON."
        raise ValueError(msg)
    sha_val = str(raw.get("target_sha256_16", "")).strip().lower()
    if not _SHA256_16_RE.match(sha_val):
        msg = "Thiếu 'target_sha256_16' (16 ký tự hex viết thường khớp đầu ra score)."
        raise ValueError(msg)
    roles_raw = raw.get("cold_read_roles")
    if not isinstance(roles_raw, list) or not roles_raw:
        msg = "Thiếu danh sách 'cold_read_roles' không rỗng trong --step2-review."
        raise ValueError(msg)
    roles = [
        _check_substantive_text(r, f"cold_read_roles[{i}]", min_chars=8, min_words=2) for i, r in enumerate(roles_raw)
    ]
    if any(_GENERIC_ROLE_RE.match(r) for r in roles) or len({_norm_text(r) for r in roles}) != len(roles):
        msg = "'cold_read_roles' không được trùng lặp hoặc dùng tên vai chung chung kiểu đánh số."
        raise ValueError(msg)
    if not all(isinstance(raw.get(k), dict) for k in ("gates", "gate_rationales", "criteria", "criteria_rationales")):
        msg = "Thiếu đối tượng 'gates', 'gate_rationales', 'criteria' hoặc 'criteria_rationales'."
        raise ValueError(msg)
    gates, g_rats = _parse_gate_block(raw["gates"], raw["gate_rationales"])
    ratios, c_rats = _parse_criteria_block(raw["criteria"], raw["criteria_rationales"])
    cited = _parse_cited_references(raw.get("cited_references"))
    disps = _parse_thin_dispositions(raw.get("thin_paragraph_dispositions"))
    all_texts = [
        *g_rats.values(),
        *c_rats.values(),
        *(c["check_applied"] for c in cited),
        *(d["rationale"] for d in disps),
    ]
    if len({_norm_text(t) for t in all_texts}) < len(all_texts):
        msg = "Không được sao chép trùng giải trình giữa các cổng, tiêu chí, tham chiếu và đoạn thiếu dữ kiện."
        raise ValueError(msg)
    return {
        "target_sha256_16": sha_val,
        "cold_read_roles": roles,
        "gates": gates,
        "gate_rationales": g_rats,
        "criteria": ratios,
        "criteria_rationales": c_rats,
        "cited_references": cited,
        "thin_paragraph_dispositions": disps,
    }


def _route_satisfied(cited: Sequence[CitedReferenceItem], routes: Sequence[str]) -> bool:
    for rt in routes:
        if "#" not in rt:
            continue
        rp, rs = rt.split("#", 1)
        if any(c["path"] == rp and _match_section_route(c["section"], rs) for c in cited):
            return True
    return False


def _validate_doc_grounding(
    review: Step2ReviewData, doc_tokens: frozenset[str], thin_paras: Sequence[ThinParagraphItem]
) -> None:
    content_tokens = {tok for tok in doc_tokens if len(tok) >= 3 and tok not in _STOP_WORDS}
    if len(content_tokens) >= 8:
        combined = _norm_text(
            f"{review['gate_rationales']['gate_1']} {review['gate_rationales']['gate_2']} "
            f"{review['criteria_rationales']['C2']} {review['criteria_rationales']['C9']}"
        )
        rat_tokens = {w for w in _WORD_TOK_RE.findall(combined) if len(w) >= 3 and w not in _STOP_WORDS}
        if len(content_tokens & rat_tokens) < 2:
            msg = "Giải trình --step2-review không gắn với thuật ngữ hoặc số liệu thực tế trong tài liệu."
            raise ValueError(msg)
    tp_map = {tp["para_id"]: tp for tp in thin_paras}
    for disp in review["thin_paragraph_dispositions"]:
        tp = tp_map[disp["para_id"]]
        ex_toks = {
            w.casefold() for w in _WORD_TOK_RE.findall(tp["excerpt"]) if len(w) >= 3 and w.casefold() not in _STOP_WORDS
        }
        rat_toks = {w.casefold() for w in _WORD_TOK_RE.findall(disp["rationale"]) if len(w) >= 3}
        if ex_toks and not (ex_toks & rat_toks):
            msg = f"Giải trình cho {disp['para_id']} phải nhắc ít nhất 1 từ khóa thực tế của đoạn đó."
            raise ValueError(msg)


def validate_step2_against_report(review: Step2ReviewData, report: ScoreReport, doc_tokens: frozenset[str]) -> None:
    """Đối chiếu `--step2-review` với mã băm, vai đọc soát, đường dẫn định tuyến, dữ kiện gốc và `thin_paragraphs`."""
    if review["target_sha256_16"] != report["sha256_16"]:
        msg = f"'target_sha256_16' ({review['target_sha256_16']}) không khớp tài liệu ({report['sha256_16']})."
        raise ValueError(msg)
    aud = Audience(report["audience"])
    if (report["auto_score"]["word_count"] >= 150 or aud != Audience.GENERAL) and len(review["cold_read_roles"]) < 2:
        msg = "Chế độ chuyên biệt hoặc tài liệu >=150 từ bắt buộc >=2 vai trong 'cold_read_roles'."
        raise ValueError(msg)
    cited = review["cited_references"]
    if not _route_satisfied(cited, _AUDIENCE_ROUTES[aud]):
        msg = f"'cited_references' phải trích mục hướng dẫn dành cho chế độ '{aud.value}'."
        raise ValueError(msg)
    for warn_key in report["routing"]["triggered_warnings"]:
        if not _route_satisfied(cited, _CRITERION_ROUTES[warn_key]):
            msg = f"'cited_references' thiếu mục đối chiếu cho cảnh báo '{warn_key}'."
            raise ValueError(msg)
    thin_paras = report["thin_paragraphs"]
    exp_ids = [tp["para_id"] for tp in thin_paras]
    disp_ids = [d["para_id"] for d in review["thin_paragraph_dispositions"]]
    if len(disp_ids) != len(set(disp_ids)) or set(disp_ids) != set(exp_ids):
        msg = f"'thin_paragraph_dispositions' phải khớp đúng danh sách đoạn thiếu dữ kiện {exp_ids} (nhận {disp_ids})."
        raise ValueError(msg)
    ev = report["audit_evidence"]
    pct_tot, pct_bare = ev["tong_so_ty_le_phan_tram"], ev["so_cau_phan_tram_khong_neo"]
    if review["gates"]["gate_1"] and (ev["ung_vien_lech_mau_so"] or (pct_tot > 0 and pct_bare == pct_tot)):
        msg = "Cổng 1 không thể đạt khi mọi '%' thiếu mẫu số đối chiếu hoặc có lệch mẫu số tiềm ẩn."
        raise ValueError(msg)
    _validate_doc_grounding(review, doc_tokens, thin_paras)


def print_score_report(report: ScoreReport, *, auto_only: bool = False) -> None:
    """In báo cáo chấm điểm bề mặt, đoạn loãng và điều hướng `PENDING_GATES_AND_STEP2` ra console."""
    auto, sg, rt = report["auto_score"], report["scan_gate"], report["routing"]
    print(f"CHẤM ĐIỂM ({report['file']}) | Đối tượng: {report['audience']} (hồ sơ: {report['scan_profile']})")
    print(f"Độ dài: {auto['syllable_count']} âm tiết ({auto['word_count']} từ) | sha256_16: {report['sha256_16']}")
    print(
        f"Kiểm tra máy quét: {'ĐẠT' if sg['passed'] else 'KHÔNG ĐẠT'} "
        f"(chặn={sg['blocking_error_count']}, nhắc={sg['advisory_length_count']}, cảnh báo={sg['warning_count']})"
    )
    band = str(report["band"])
    total_str = (
        f"{report['final_score']}/100"
        if report["final_score"] is not None and not band.startswith("FAIL_")
        else (
            "0.0/100"
            if band.startswith("FAIL_GATE_")
            else ("KHÔNG ĐẠT" if band == "FAIL_SCAN_ERRORS" else "CHỜ BƯỚC 2")
        )
    )
    print(f"Điểm tự động (hình thức): {auto['earned']}/{auto['max_possible']} | Tổng: {total_str} [{band}]")
    for c in report["criteria"]:
        sc = f"{c['score']}/{c['weight']}" if c["score"] is not None else f"CHỜ/{c['weight']}"
        print(f"  - {c['id']} ({c['name_vi']}): {sc} [{c['measured']}]")
    if report["thin_paragraphs"]:
        print(
            f"Đoạn thiếu dữ kiện ({len(report['thin_paragraphs'])} đoạn - Rút gọn [cut] hay Bổ sung số liệu [deepen]):"
        )
        for tp in report["thin_paragraphs"]:
            info = (
                f"{tp['para_id']} (dòng {tp['line']}-{tp['end_line']}, "
                f"{tp['syllables']} âm tiết, {tp['facts_count']} dữ kiện, {tp['reason']})"
            )
            print(f"  * {info}: {tp['excerpt']}")
    if band in {"PENDING_GATES_AND_STEP2", "FAIL_SCAN_ERRORS"}:
        doc_files = list(dict.fromkeys(r.split("#", 1)[0] for r in rt["required_references"]))
        tag = (
            "CHẾ ĐỘ --auto-only (exit 0)"
            if (auto_only and band == "PENDING_GATES_AND_STEP2")
            else (
                "DỪNG: FAIL_SCAN_ERRORS (exit 1)"
                if band == "FAIL_SCAN_ERRORS"
                else "DỪNG: PENDING_GATES_AND_STEP2 (exit 3)"
            )
        )
        print(f"\n[{tag}] Mở và đọc các tệp hướng dẫn sau trước khi nộp --step2-review:")
        print(f"  target_sha256_16: {rt['target_sha256_16']}")
        print(f"  Tệp cần đọc: {', '.join(doc_files)}")
        if rt["triggered_warnings"]:
            print(f"  Cảnh báo kích hoạt: {', '.join(rt['triggered_warnings'])}")
        print(f"  Khóa JSON bắt buộc: {', '.join(rt['required_step2_keys'])}")
    print(f"Bước tiếp theo: {report['next_step']}")
