"""Bộ kiểm tra tiêu đề Markdown xác định (`VIS-HEAD-001`, `VIS-HEAD-002`, `VIS-HEAD-003`)."""

from __future__ import annotations

import functools
import json
import re as stdlib_re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from _vi_doc_structure import iter_unmasked_lines, mask_doc_surfaces_keep_fences
from _vi_masker import make_finding
from _vi_text_norm import normalize_vi_tone_placement
from _vi_types import Severity

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from _vi_types import Finding, Profile, RuleDefinition, _ScanBuffer

_HEADING_CONFIG_PATH = Path(__file__).resolve().parent.parent / "data" / "heading_rules.json"
_HEADING_LINE_RE = stdlib_re.compile(r"^[ \t]{0,3}(#{1,6})[ \t]+(.+?)[ \t]*$")
_TRAILING_ATX_RE = stdlib_re.compile(r"[ \t]+#+$")
_MD_IMAGE_LINK_RE = stdlib_re.compile(r"!?\[([^\]]*)\]\((?:[^()\n]+|\([^()\n]*\))*\)")
_INLINE_CODE_RE = stdlib_re.compile(r"``[^`\n]*``|`[^`\n]+`")
_HTML_TAG_RE = stdlib_re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s+[^>\n]*)?>")
_INLINE_MARK_RE = stdlib_re.compile(r"[`*_~]")
_INVISIBLE_RE = stdlib_re.compile(r"[\u200b-\u200d\ufeff\u00ad]")
_SECTION_LABEL_RE = stdlib_re.compile(
    r"^(?:[Pp]hần|PHẦN|[Cc]hương|CHƯƠNG|[Mm]ục|MỤC|[Tt]iểu[ \t]+[Mm]ục|TIỂU[ \t]+MỤC|"
    r"[Đđ]iều|ĐIỀU|[Pp]hụ[ \t]+[Ll]ục|PHỤ[ \t]+LỤC)[ \t]+"
    r"(?:\d+(?:\.\d+)*|[IVXLCDM]+|[A-ZÀ-ỸĐ])"
    r"(?:[.):][ \t]*(?:[—–-][ \t]+)?|[ \t]*[—–-][ \t]+|[ \t]+)"
)
_NUMERIC_PREFIX_RE = stdlib_re.compile(r"^(?:\d+\.\d+(?:\.\d+)*[.):]?|\d{1,3}[.)]|\d{1,2}:)[ \t]+(?:[—–-][ \t]+)?")
_LETTER_ROMAN_PREFIX_RE = stdlib_re.compile(r"^(?:[IVXLCDM]+|[A-ZÀ-ỸĐ])[.):][ \t]+")
_URL_RE = stdlib_re.compile(r"https?://\S+")
_TIME_RATIO_RE = stdlib_re.compile(r"\b\d{1,4}:\d{1,4}\b")
_CAP_SIDE_PAT = (
    r"([A-ZÀ-ỸĐ][0-9A-Za-zÀ-ỹĐđ]*(?:[ \t]+[a-zà-ỹđ]+)?"
    r"(?:[ \t]+[A-ZÀ-ỸĐ][0-9A-Za-zÀ-ỹĐđ]*(?:[ \t]+[a-zà-ỹđ]+)?){0,2})"
)
_PROPER_AND_ENTITY_RE = stdlib_re.compile(
    r"\b(?:Bộ|Sở|Cục|Vụ|Ủy ban|Hội đồng|Viện|Trung tâm|Học viện|Trường|Ngân hàng|Tổng cục)"
    rf"[ \t]+{_CAP_SIDE_PAT}[ \t]+và[ \t]+{_CAP_SIDE_PAT}\b"
)
_CLAUSE_PUNCT_RE = stdlib_re.compile(r"[,;:?]|(?:[ \t]+(?:—|–|--|-)[ \t]+)|—")
_NOMINALIZER_SHELL_RE = stdlib_re.compile(r"^(sự|việc)\b|\b(?:về|đối[ \t]+với|cho|của)[ \t]+(sự|việc)\b")
_EDGE_PUNCT = "()[]{}\"'“”‘’.,;:!?"


@dataclass(frozen=True, slots=True)
class _HeadingConfig:
    warn_max_tokens: int
    error_max_tokens: int
    forbidden_actions: tuple[str, ...]
    shell_nouns: tuple[str, ...]
    nominalizer_allowlist: tuple[str, ...]
    allowlist: tuple[str, ...]
    connector_allowlist: tuple[str, ...]
    compound_connectors: tuple[str, ...]
    proper_noun_and_allowlist: tuple[str, ...]


def _sorted_terms(raw_items: list[str]) -> tuple[str, ...]:
    cleaned = [
        normalize_vi_tone_placement(unicodedata.normalize("NFC", " ".join(x.split()))).casefold()
        for x in raw_items
        if x.strip()
    ]
    return tuple(sorted(set(cleaned), key=lambda s: (-len(s), s)))


@functools.lru_cache(maxsize=4)
def load_heading_rules_config(config_path: Path = _HEADING_CONFIG_PATH) -> _HeadingConfig:
    """Đọc và chuẩn hóa cấu hình quy tắc tiêu đề từ `data/heading_rules.json`."""
    data = json.loads(config_path.read_text(encoding="utf-8"))
    proper_raw = [
        normalize_vi_tone_placement(unicodedata.normalize("NFC", " ".join(x.split())))
        for x in data["proper_noun_and_allowlist"]
    ]
    return _HeadingConfig(
        warn_max_tokens=int(data["warn_max_tokens"]),
        error_max_tokens=int(data["error_max_tokens"]),
        forbidden_actions=_sorted_terms(data["forbidden_actions"]),
        shell_nouns=_sorted_terms(data["shell_nouns"]),
        nominalizer_allowlist=_sorted_terms(data.get("nominalizer_allowlist", [])),
        allowlist=_sorted_terms(data["allowlist"]),
        connector_allowlist=_sorted_terms(data.get("connector_allowlist", [])),
        compound_connectors=_sorted_terms(data["compound_connectors"]),
        proper_noun_and_allowlist=tuple(sorted(set(proper_raw), key=lambda s: (-len(s), s))),
    )


def _is_word_boundary(text: str, start: int, end: int) -> bool:
    left_ok = start == 0 or not (text[start - 1].isalnum() or text[start - 1] == "_")
    right_ok = end >= len(text) or not (text[end].isalnum() or text[end] == "_")
    return left_ok and right_ok


def _find_first_phrase(text: str, phrases: Sequence[str], *, case_sensitive: bool = False) -> str | None:
    hay = text if case_sensitive else text.casefold()
    for phrase in phrases:
        needle = phrase if case_sensitive else phrase.casefold()
        pos = 0
        while (idx := hay.find(needle, pos)) != -1:
            end = idx + len(needle)
            if _is_word_boundary(hay, idx, end):
                return hay[idx:end]
            pos = idx + 1
    return None


def _mask_phrases(text: str, phrases: Sequence[str], *, case_sensitive: bool = False) -> str:
    hay = text if case_sensitive else text.casefold()
    chars = list(hay)
    for phrase in phrases:
        needle = phrase if case_sensitive else phrase.casefold()
        pos = 0
        changed = False
        while (idx := hay.find(needle, pos)) != -1:
            end = idx + len(needle)
            if _is_word_boundary(hay, idx, end):
                for k in range(idx, end):
                    chars[k] = " "
                changed = True
            pos = idx + 1
        if changed:
            hay = "".join(chars)
    return hay


def _mask_proper_and_entities(text: str, forbidden_actions: Sequence[str], connectors: Sequence[str]) -> str:
    def _repl(m: stdlib_re.Match[str]) -> str:
        left, right = m.group(1), m.group(2)
        if (
            _find_first_phrase(left, forbidden_actions)
            or _find_first_phrase(right, forbidden_actions)
            or _find_first_phrase(left, connectors)
            or _find_first_phrase(right, connectors)
        ):
            return m.group(0)
        return " "

    return _PROPER_AND_ENTITY_RE.sub(_repl, text)


def _strip_heading_prefixes(text: str) -> str:
    cur = text.strip()
    for _ in range(3):
        nxt = _SECTION_LABEL_RE.sub("", cur, count=1).strip()
        if nxt == cur:
            nxt = _NUMERIC_PREFIX_RE.sub("", cur, count=1).strip()
        if nxt == cur:
            nxt = _LETTER_ROMAN_PREFIX_RE.sub("", cur, count=1).strip()
        if nxt == cur:
            break
        cur = nxt
    return cur


def _finalize_heading_variant(text: str, *, code_repl: str) -> str:
    clean = _INLINE_CODE_RE.sub(code_repl, text)
    clean = _HTML_TAG_RE.sub("", clean)
    clean = _INLINE_MARK_RE.sub("", clean)
    clean = " ".join(clean.split())
    return _strip_heading_prefixes(clean)


def _normalize_heading_variants(raw_title: str, *, zwsp_repl: str = "") -> tuple[str, str]:
    cleaned = raw_title.strip().replace("\u200b", zwsp_repl) if zwsp_repl else raw_title.strip()
    base = _INVISIBLE_RE.sub("", cleaned)
    base = normalize_vi_tone_placement(unicodedata.normalize("NFC", base))
    base = _TRAILING_ATX_RE.sub("", base).strip()
    base = _MD_IMAGE_LINK_RE.sub(r"\1", base)
    return _finalize_heading_variant(base, code_repl=" CODETOK "), _finalize_heading_variant(base, code_repl=" ")


def _tokenize_heading(norm_len: str) -> list[str]:
    tokens: list[str] = []
    for part in norm_len.split():
        cleaned = part.strip(_EDGE_PUNCT)
        if not cleaned or not any(ch.isalnum() for ch in cleaned):
            continue
        if cleaned.count("/") >= 2 and not cleaned[0].isdigit():
            for sub in cleaned.split("/"):
                sub_clean = sub.strip(_EDGE_PUNCT)
                if sub_clean and any(ch.isalnum() for ch in sub_clean):
                    tokens.append(sub_clean)
        else:
            tokens.append(cleaned)
    return tokens


@functools.lru_cache(maxsize=4)
def _extract_headings_from_text(raw_text: str) -> tuple[tuple[int, str, str, str], ...]:
    headings: list[tuple[int, str, str, str]] = []
    masked = mask_doc_surfaces_keep_fences(raw_text)
    for off, ln, in_fence in iter_unmasked_lines(masked):
        if in_fence:
            continue
        m_h = _HEADING_LINE_RE.match(ln)
        if not m_h:
            continue
        raw_title = m_h.group(2).strip()
        norm_len, norm_prose = _normalize_heading_variants(raw_title)
        if norm_len or norm_prose:
            headings.append((off, raw_title, norm_len, norm_prose))
    return tuple(headings)


def run_heading_length_rule(rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None) -> list[Finding]:
    """Kiểm tra trần độ dài tiêu đề Markdown (`VIS-HEAD-001`: >6 cảnh báo, >8 lỗi)."""
    _ = prof
    cfg = load_heading_rules_config()
    findings: list[Finding] = []
    for off, raw_title, norm_len, _ in _extract_headings_from_text(buf.raw_text):
        count = len(_tokenize_heading(norm_len))
        if "\u200b" in raw_title:
            count = max(count, len(_tokenize_heading(_normalize_heading_variants(raw_title, zwsp_repl=" ")[0])))
        if count <= cfg.warn_max_tokens:
            continue
        is_err = count > cfg.error_max_tokens
        limit = cfg.error_max_tokens if is_err else cfg.warn_max_tokens
        hint = (
            f"Tiêu đề dài {count} từ (vượt ngưỡng {limit} từ). Hãy xóa động từ và từ đệm để chỉ giữ nhãn định vị ngắn."
        )
        f = make_finding(rule, buf, off, raw_title[:100], custom_suggestion=hint)
        f.severity = Severity.ERROR.value if is_err else Severity.WARNING.value
        findings.append(f)
    return findings


def _find_nominalizer_shell(text: str, cfg: _HeadingConfig) -> str | None:
    low = text.casefold().rstrip()
    for m in _NOMINALIZER_SHELL_RE.finditer(low):
        pos = m.start(1) if m.group(1) is not None else m.start(2)
        tail = low[pos:]
        if any(tail.startswith(p) and _is_word_boundary(tail, 0, len(p)) for p in cfg.nominalizer_allowlist):
            continue
        return " ".join(m.group(0).split())
    return None


def _match_verb_or_shell(text: str, cfg: _HeadingConfig) -> tuple[str | None, str]:
    stripped = _mask_phrases(text, cfg.allowlist)
    if (hit := _find_first_phrase(stripped, cfg.forbidden_actions)) is not None:
        return hit, "động từ hành động"
    if (hit := _find_first_phrase(stripped, cfg.shell_nouns)) is not None:
        return hit, "danh từ vỏ bọc"
    return _find_nominalizer_shell(stripped, cfg), "danh từ vỏ bọc"


def run_heading_verb_shell_rule(rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None) -> list[Finding]:
    """Bắt động từ hành động và danh từ vỏ bọc rỗng trong tiêu đề Markdown (`VIS-HEAD-002`)."""
    _ = prof
    cfg = load_heading_rules_config()
    findings: list[Finding] = []
    for off, raw_title, _, norm_prose in _extract_headings_from_text(buf.raw_text):
        hit, kind = _match_verb_or_shell(norm_prose, cfg)
        if hit is None and "\u200b" in raw_title:
            hit, kind = _match_verb_or_shell(_normalize_heading_variants(raw_title, zwsp_repl=" ")[1], cfg)
        if hit is None:
            continue
        hint = f"Tiêu đề chứa {kind} `{hit}`. Hãy rút gọn thành tên đối tượng chính."
        f = make_finding(rule, buf, off, raw_title[:100], custom_suggestion=hint)
        f.severity = Severity.WARNING.value
        findings.append(f)
    return findings


def _find_compound_issue(norm_prose: str, cfg: _HeadingConfig) -> tuple[str, str] | None:
    cleaned = _URL_RE.sub(" ", norm_prose)
    cleaned = _TIME_RATIO_RE.sub(" ", cleaned)
    cleaned = _mask_phrases(cleaned, cfg.proper_noun_and_allowlist, case_sensitive=True)
    cleaned = _mask_proper_and_entities(cleaned, cfg.forbidden_actions, cfg.compound_connectors)
    cleaned = _mask_phrases(cleaned, cfg.connector_allowlist)
    if (m_punct := _CLAUSE_PUNCT_RE.search(cleaned)) is not None:
        tok = m_punct.group(0).strip() or m_punct.group(0)
        return "punct", f"Tiêu đề chứa dấu tách vế `{tok}`. Hãy tách phần giải thích xuống đoạn văn bên dưới."
    if (conn := _find_first_phrase(cleaned, cfg.compound_connectors)) is not None:
        return "conn", f"Tiêu đề ghép ý bằng từ nối `{conn}`. Hãy giữ một vế danh từ ngắn gọn."
    return None


def run_heading_compound_rule(rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None) -> list[Finding]:
    """Bắt tiêu đề ghép hai vế, dấu câu tách vế và từ nối mệnh đề (`VIS-HEAD-003`)."""
    _ = prof
    cfg = load_heading_rules_config()
    findings: list[Finding] = []
    for off, raw_title, _, norm_prose in _extract_headings_from_text(buf.raw_text):
        issue = _find_compound_issue(norm_prose, cfg)
        if issue is None and "\u200b" in raw_title:
            issue = _find_compound_issue(_normalize_heading_variants(raw_title, zwsp_repl=" ")[1], cfg)
        if issue is None:
            continue
        f = make_finding(rule, buf, off, raw_title[:100], custom_suggestion=issue[1])
        f.severity = Severity.WARNING.value
        findings.append(f)
    return findings


HEADING_ALGO_RUNNERS: dict[str, Callable[[RuleDefinition, _ScanBuffer, Profile | None], list[Finding]]] = {
    "ALGO:HEADING_LENGTH": run_heading_length_rule,
    "ALGO:HEADING_VERB_AND_SHELL": run_heading_verb_shell_rule,
    "ALGO:HEADING_COMPOUND_STRUCTURE": run_heading_compound_rule,
}
