"""Kiểu dữ liệu tĩnh và hằng số phiên bản cho gói `vi_scanner`."""

from __future__ import annotations

import collections
import json
import re as stdlib_re
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING, Any, Protocol, TypedDict, cast

if TYPE_CHECKING:
    from collections.abc import Iterator

    from _vi_phrase_matcher import PhraseTrie

try:
    import re2 as _re2_engine  # type: ignore[import-not-found]

    USING_RE2 = True
except ImportError:
    _re2_engine = None
    USING_RE2 = False

VERSION = "3.2.0"
SCHEMA_VERSION = "3.2.0"
EXIT_OK = 0
EXIT_GATE_FAIL = 1
EXIT_USAGE_ERROR = 2
EXIT_PENDING_STEP2 = 3
STAKEHOLDER_REVIEW_MIN_WORDS = 300
STAKEHOLDER_REVIEW_PROFILES: frozenset[str] = frozenset({"audit_report", "legal"})
STAKEHOLDER_REVIEW_NOTE = (
    "BƯỚC 2 (BẮT BUỘC): 0 lỗi máy quét chỉ mới đạt kiểm tra hình thức. "
    "Mở 2-3 subagent đọc kiểm tra độc lập theo vai người đọc để chấm 4 trục "
    "(diễn đạt tự nhiên, dễ hiểu, nhất quán, không gây hiểu nhầm), sửa hết BLOCKER rồi mới bàn giao."
)


def build_stakeholder_next_step(word_count: int, profile: str, findings_count: int) -> str | None:
    """Nhắc mở vòng đọc kiểm tra độc lập bằng subagent theo vai người đọc khi đã qua tầng máy quét."""
    if findings_count == 0 and (word_count >= STAKEHOLDER_REVIEW_MIN_WORDS or profile in STAKEHOLDER_REVIEW_PROFILES):
        return STAKEHOLDER_REVIEW_NOTE
    return None


class _RegexMatch(Protocol):
    def start(self) -> int: ...
    def end(self) -> int: ...


class _CompiledRegex(Protocol):
    def finditer(self, string: str, /) -> Iterator[_RegexMatch]: ...


def compile_rule_regex(pattern: str) -> _CompiledRegex:
    if _re2_engine is not None:
        return cast("_CompiledRegex", _re2_engine.compile(pattern, _re2_engine.MULTILINE))
    return stdlib_re.compile(pattern, stdlib_re.MULTILINE)


class LoanwordsReviewMeta(TypedDict):
    last_reviewed: str
    cadence: str
    recommended_interval_days: int
    max_interval_days: int
    note: str


class MaintenanceReport(TypedDict):
    last_reviewed: str
    today: str
    days_since_review: int
    recommended_interval_days: int
    max_interval_days: int
    due_for_quarterly_review: bool
    overdue_annual_review: bool
    universal_loanwords_count: int
    workplace_tech_loanwords_count: int
    note: str


class StylometryReport(TypedDict):
    so_cau: int
    so_doan: int
    cau_trung_binh_doan: float
    dai_cau_tb: float
    bien_dong_do_dai_cau_cv: float
    bien_dong_do_dai_doan_cv: float
    canh_bao: list[str]


class InvariantDelta(TypedDict):
    removed: list[str]
    added: list[str]


class VerifyReport(TypedDict):
    version: str
    passed: bool
    errors: list[str]
    warnings: list[str]
    changes: dict[str, InvariantDelta]
    before_sha256: str
    after_sha256: str
    note: str


class DocxMetadata(TypedDict):
    core_title: str
    creator: str
    modified: str
    paragraph_blocks: int
    table_blocks: int
    borderless_layout_tables: int
    template_title_mismatch: str | None


class DhdnaVoiceMetrics(TypedDict):
    mat_do_so_tren_1000_tu: float
    tong_so_ty_le_phan_tram: int
    ty_le_phan_tram_kem_tu_mau: float
    so_cau_phan_tram_khong_neo: int
    ranh_gioi_bang_chung_d12: int
    cong_chan_dieu_kien_d6: int
    tach_hoat_dong_trung_gian_d1: int
    neo_thoi_gian_tre_han_d11: int
    tam_giac_doi_chung_da_nguon: int
    tieu_de_hai_ve_doi_sanh: int
    nhan_doan_ket_thuc_dau_cham: int
    tu_tinh_thai_don_co_the: int
    chong_tu_rao_don: int
    ung_vien_lech_mau_so: dict[str, list[str]]
    nhan_bang_chung: int
    cau_truc_phan_luong_nguoi_doc: int


class Audience(StrEnum):
    GENERAL = "general"
    EXECUTIVE = "executive"
    TECHNICAL = "technical"
    OPERATIONAL = "operational"
    PUBLIC = "public"


ALL_AUDIENCES: tuple[Audience, ...] = tuple(Audience)


class ScanGateSummary(TypedDict):
    passed: bool
    blocking_error_count: int
    advisory_length_count: int
    warning_count: int
    error_rule_ids: list[str]


class CriterionScoreItem(TypedDict):
    id: str
    pillar: str
    name_vi: str
    weight: float
    mode: str
    ratio: float | None
    score: float | None
    measured: str
    target: str
    notes: list[str]


class ThinParagraphItem(TypedDict):
    para_id: str
    line: int
    end_line: int
    syllables: int
    facts_count: int
    facts_per_100: float
    reason: str
    excerpt: str


class CitedReferenceItem(TypedDict):
    path: str
    section: str
    check_applied: str


class ThinParagraphDisposition(TypedDict):
    para_id: str
    action: str
    rationale: str


class Step2ReviewData(TypedDict):
    target_sha256_16: str
    cold_read_roles: list[str]
    gates: dict[str, bool]
    gate_rationales: dict[str, str]
    criteria: dict[str, float]
    criteria_rationales: dict[str, str]
    cited_references: list[CitedReferenceItem]
    thin_paragraph_dispositions: list[ThinParagraphDisposition]


class ScoreRouting(TypedDict):
    status: str
    target_sha256_16: str
    required_references: list[str]
    triggered_warnings: list[str]
    thin_paragraph_ids: list[str]
    required_step2_keys: list[str]


class AutoScoreSummary(TypedDict):
    earned: float
    max_possible: float
    thin_paragraph_count: int
    syllable_count: int
    word_count: int
    prose_word_count: int
    facts_count: int
    facts_per_100_syllables: float
    avg_sentence_syllables: float
    long_unbacked_sentence_pct: float
    max_paragraph_syllables: int
    c6_hits_per_100_syllables: float
    c7_hits_per_100_syllables: float


class ManualPendingSummary(TypedDict):
    mandatory_gates_required: list[str]
    manual_criteria_ids: list[str]
    manual_max: float
    gates_passed: dict[str, bool] | None
    manual_points: float | None
    cold_read_roles: list[str]
    cited_references_count: int
    thin_dispositions_count: int


class ScoreReport(TypedDict):
    schema_version: str
    scanner_version: str
    file: str
    sha256_16: str
    audience: str
    scan_profile: str
    ignored_table_cols: list[int]
    docx_metadata: DocxMetadata | dict[str, Any]
    stylometry: StylometryReport
    audit_evidence: DhdnaVoiceMetrics
    scan_gate: ScanGateSummary
    auto_score: AutoScoreSummary
    thin_paragraphs: list[ThinParagraphItem]
    criteria: list[CriterionScoreItem]
    manual_pending: ManualPendingSummary
    routing: ScoreRouting
    final_score: float | None
    band: str
    next_step: str


class RuleSummaryItem(TypedDict):
    rule_id: str
    category: str
    severity: str
    weight: float
    profiles: list[str]
    exempt_profiles: list[str]
    description_vi: str


LOANWORDS_REVIEW_META: LoanwordsReviewMeta = {
    "last_reviewed": "2026-11-10",
    "cadence": "quarterly_or_annual",
    "recommended_interval_days": 90,
    "max_interval_days": 365,
    "note": (
        "Rà soát định kỳ tại data/vocab.csv. "
        "Bổ sung từ tiếng Anh đã quen dùng rộng rãi, gỡ bỏ từ chỉ dùng trong nhóm hẹp."
    ),
}


@dataclass(frozen=True, slots=True)
class VocabCatalog:
    universal_loanwords: frozenset[str]
    workplace_loanwords: frozenset[str]
    all_allowed_loanwords: frozenset[str]
    reverse_calque_re: stdlib_re.Pattern[str] | None
    reverse_calque_hints: dict[str, str]
    banned_phrases_by_rule: dict[str, tuple[str, ...]]
    phrase_hints: dict[tuple[str, str], str]
    phrase_trie: PhraseTrie


class Profile(StrEnum):
    GENERAL = "general"
    AUDIT_REPORT = "audit_report"
    ACADEMIC = "academic"
    LEGAL = "legal"
    MARKETING = "marketing"
    SOCIAL_MEDIA = "social_media"
    TRANSLATION = "translation"


ALL_PROFILES: tuple[Profile, ...] = tuple(Profile)


class Severity(StrEnum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True, slots=True)
class ThresholdSpec:
    per_doc: int | None = None
    per_para: int | None = None
    per_1000_words: float | None = None
    cv_max: float | None = None
    min_paras: int = 4

    @classmethod
    def parse(cls, raw: str) -> ThresholdSpec:
        per_doc: int | None = None
        per_para: int | None = None
        per_1000w: float | None = None
        cv_max: float | None = None
        min_paras = 4
        for raw_part in raw.split(";"):
            part = raw_part.strip()
            if not part:
                continue
            if part.endswith("/doc"):
                per_doc = int(part.removesuffix("/doc"))
            elif part.endswith("/para"):
                per_para = int(part.removesuffix("/para"))
            elif part.endswith("/1000w"):
                per_1000w = float(part.removesuffix("/1000w"))
            elif part.startswith("CV<"):
                cv_str, paras_str = part.split("/")
                cv_max = float(cv_str.removeprefix("CV<"))
                min_paras = int(paras_str.removesuffix("paras"))
        return cls(
            per_doc=per_doc,
            per_para=per_para,
            per_1000_words=per_1000w,
            cv_max=cv_max,
            min_paras=min_paras,
        )


@dataclass(frozen=True, slots=True)
class RuleDefinition:
    rule_id: str
    category: str
    pattern_type: str
    description_vi: str
    regex_or_algorithm: str
    severity: Severity
    weight: float
    profiles: frozenset[Profile]
    threshold: ThresholdSpec
    exceptions: tuple[str, ...]
    bad_example: str
    better_example: str
    source_url: str
    evidence_strength: str
    source_status: str = "missing"
    status: str = "active"

    @property
    def exempt_profiles(self) -> tuple[str, ...]:
        return tuple(p.value for p in ALL_PROFILES if p not in self.profiles)


@dataclass(slots=True)
class Finding:
    rule_id: str
    category: str
    severity: str
    weight: float
    line: int
    col: int
    matched_text: str
    context: str
    description_vi: str
    suggestion_vi: str
    applicable_profiles: list[str]
    exempt_profiles: list[str]
    evidence_strength: str


@dataclass(slots=True)
class ScanReport:
    schema_version: str
    scanner_version: str
    profile: str
    word_count: int
    paragraph_count: int
    findings_count: int
    error_count: int
    warning_count: int
    findings_per_1000_words: float
    category_breakdown: dict[str, int]
    elapsed_ms: float
    maintenance_due: bool
    disclaimer: str
    semantic_invariants_summary: dict[str, int]
    stylometry: StylometryReport | dict[str, Any] = field(default_factory=dict)
    findings: list[Finding] = field(default_factory=list)
    next_step: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=indent)


@dataclass(frozen=True, slots=True)
class _ScanBuffer:
    raw_text: str
    masked_no_code: str
    masked_no_code_lower: str
    masked_full: str
    masked_prose: str
    masked_prose_lower: str
    nl_offsets: tuple[int, ...]
    para_spans: tuple[tuple[int, int, str], ...]
    word_count: int


OPAQUE_PUBLIC_PREFIXES = frozenset(
    w
    for g in (
        "ISO IEC TCVN QCVN VSA VAS IAS IFRS CMKTNN NIST OWASP RFC CVE CWE PCI SOC",
        "IEEE ANSI ASTM COSO COBIT ITIL ISA ISAE VSRE VSAE GAAP TCCS TCXDVN",
        "SOX BASEL FIPS CIS ICD PACS PAIN CAMT OAUTH SAML SSH WIFI USB JDK CMKTVN BLDS BLLĐ LCTD LKT QH",
        "HTML CSS RHEL GPT LLAMA",
        "UTF SHA AES RSA TLS SSL HTTP HTTPS COVID SARS MD CRC IPV",
    )
    for w in g.split()
)


@dataclass(frozen=True, slots=True)
class CodeAllowlist:
    """Danh sách mã nội bộ và tiền tố được người dùng cho phép tường minh."""

    codes: frozenset[str] = frozenset()
    prefixes: frozenset[str] = frozenset()


def refresh_scan_report_counts(report: ScanReport, *, clear_next_step: bool = True) -> None:
    """Tính lại số lượng cảnh báo/lỗi và phân bố nhóm sau khi chèn thêm tín hiệu vào `ScanReport`."""
    report.findings_count = len(report.findings)
    report.error_count = sum(1 for f in report.findings if f.severity == Severity.ERROR.value)
    report.warning_count = sum(1 for f in report.findings if f.severity == Severity.WARNING.value)
    report.findings_per_1000_words = round((report.findings_count / max(report.word_count, 1)) * 1000, 2)
    report.category_breakdown = dict(sorted(collections.Counter(f.category for f in report.findings).items()))
    if clear_next_step:
        report.next_step = None


def build_scan_report(
    buf: _ScanBuffer,
    findings: list[Finding],
    stylo: StylometryReport | dict[str, Any],
    inv_summary: dict[str, int],
    meta: tuple[str, float, bool, str],
) -> ScanReport:
    """Khởi tạo `ScanReport` chuẩn hóa đầy đủ chỉ số đếm và gợi ý Bước 2."""
    prof_val, elapsed_ms, maint_due, disclaimer = meta
    return ScanReport(
        schema_version=SCHEMA_VERSION,
        scanner_version=VERSION,
        profile=prof_val,
        word_count=buf.word_count,
        paragraph_count=len(buf.para_spans),
        findings_count=len(findings),
        error_count=sum(1 for f in findings if f.severity == Severity.ERROR.value),
        warning_count=sum(1 for f in findings if f.severity == Severity.WARNING.value),
        findings_per_1000_words=round((len(findings) / max(buf.word_count, 1)) * 1000, 2),
        category_breakdown=dict(collections.Counter(f.category for f in findings)),
        elapsed_ms=elapsed_ms,
        maintenance_due=maint_due,
        disclaimer=disclaimer,
        semantic_invariants_summary=inv_summary,
        stylometry=stylo,
        findings=findings,
        next_step=build_stakeholder_next_step(buf.word_count, prof_val, len(findings)),
    )
