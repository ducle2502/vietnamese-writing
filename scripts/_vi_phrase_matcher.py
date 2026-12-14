"""Cây tiền tố từ vựng O(N) (`PhraseTrie`) và quy tắc nhịp câu cụt (`VIS-FMT-006`) cho `vi_scanner`."""

from __future__ import annotations

import re as stdlib_re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from _vi_context_and_echo import check_contextual_vocab_hit
from _vi_doc_structure import check_bold_leadin_lists
from _vi_masker import make_finding, sentence_around
from _vi_norm_checks import filter_rhet002_distinct_cluster
from _vi_text_norm import normalize_vi_tone_placement

if TYPE_CHECKING:
    from collections.abc import Sequence

    from _vi_types import Finding, Profile, RuleDefinition, _RegexMatch, _ScanBuffer

_TOKEN_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"\w+|[^\w\s]")
_PARA_GAP_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"\n[ \t]*\n")
_TRAILING_FOOTNOTE_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?<=[A-Za-zÀ-ỹĐđ.!?])\s*\d{1,3}$")
_VI_CHAR_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"[à-ỹđÀ-ỸĐ]")

_CONVERT_UNAMBIGUOUS: frozenset[str] = frozenset(
    {
        "bất quá",
        "cư nhiên",
        "hạ khứ",
        "hảo cảm",
        "một cái nha hoàn",
        "sở hữu nhân",
        "tiểu tâm dực dực",
        "tử tâm",
        "vuốt mông ngựa",
        "xào mực",
        "ăn dưa",
        "ăn giấm",
        "đánh gãy lời",
    }
)
_CONVERT_CTX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)\b(?:bất\s+quá|cư\s+nhiên|hạ\s+khứ|sở\s+hữu\s+nhân|thập\s+phần|"
    r"tiểu\s+tâm\s+dực\s+dực|một\s+cái\s+(?:nha\s+hoàn|nhân|kế\s+toán|giáo\s+sư|bác\s+sĩ)|"
    r"tỷ\s+như|mỗ\s+(?:nam|nữ)|(?:nàng|hắn|ta|ngươi)\s+đích)\b"
)
_NUMERIC_SLANG_LEAD_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"(?i)(?:đồ|thằng|con|kẻ|quá|đỉnh|cười|chế\s+độ|làm\s+việc|kiểu)\s+$"
)
_SENT_START_PREFIX_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?:^|[.!?…\n])(?:\s*(?:[-*•◦–>]|\d+[.)]))*\s*$")
_DIRECT_HOMOGRAPH_TERMS: frozenset[str] = frozenset(
    {"bộ vệ sinh", "sở vệ sinh", "tổ hạng mục", "phân tử sinh học", "ý vị trứ", "lợi dụng nguyên liệu"}
)
_POLYSEMOUS_CONVERT_TERMS: frozenset[str] = frozenset(
    {
        "cua đồng",
        "điềm tâm",
        "đại gia",
        "đơn từ",
        "khả năng di truyền",
        "làm sao vậy",
        "lão tử",
        "một khắc",
        "một vòng",
        "nam nhân",
        "nguyên bản",
        "người gia",
        "nhãn lực",
        "phun",
        "phúc tướng",
        "quân cơ",
        "rượu đỏ",
        "tẩu tử",
        "thoát đơn",
        "từ mở rộng",
    }
)

_PAREN_MASK_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"\([^()\n]{1,260}\)")
_STACCATO_SPLIT_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?<=[.!?…])\s+")
_STACCATO_WORD_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"[0-9A-Za-zÀ-ỹĐđ]+(?:[.,/-][0-9A-Za-zÀ-ỹĐđ]+)*")
_NON_PROSE_PARA_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"^\s*(?:[#|>—\"“]|[-*•◦–]\s|\d+[.)]\s)")
_BOLD_COLON_BULLET_RE: stdlib_re.Pattern[str] = stdlib_re.compile(
    r"^\s*(?:[-*•◦–]|\d+[.)])\s+(?:"
    r"\*\*[^*\n]{2,85}?(?::|[.!?]|[—–-])\*\*(?:\s+\S|\s*$)"
    r"|\*\*[^*\n]{2,85}?\*\*\s*(?::|(?:[.!?]|[—–-])\s+\S)"
    r")"
)
_EX_LEGAL_GLOSSARY_RE: stdlib_re.Pattern[str] = stdlib_re.compile(r"(?i)\b(?:giải thích từ ngữ|bên a|bên b)\b")
_CLUSTER_ELIGIBLE_RULES: frozenset[str] = frozenset(
    {"VIS-AI-004", "VIS-AI-005", "VIS-CLICHE-001", "VIS-CLICHE-002", "VIS-FMT-004", "VIS-RHET-002", "VIS-RHET-003"}
)


def sanitize_hint(raw_hint: str) -> str:
    """Loại bỏ số chú thích chân trang PDF dính cuối chuỗi gợi ý nhưng giữ nguyên số liệu hợp lệ."""
    cleaned = " ".join(raw_hint.split())
    return _TRAILING_FOOTNOTE_RE.sub("", cleaned).strip() if cleaned else ""


@dataclass(frozen=True, slots=True)
class PhraseEntry:
    rule_id: str
    term_key: str
    hint: str
    is_reverse_calque: bool = False
    is_code_mixing: bool = False
    requires_cluster: bool = False
    requires_convert_ctx: bool = False
    is_numeric_slang: bool = False
    sentence_initial_only: bool = False


@dataclass(frozen=True, slots=True)
class PhraseHit:
    pos: int
    end_pos: int
    entry: PhraseEntry

    def start(self) -> int:
        return self.pos

    def end(self) -> int:
        return self.end_pos


@dataclass(frozen=True, slots=True)
class GroupedSpanMatch:
    pos: int
    end_pos: int
    display_text: str
    custom_hint: str | None = None

    def start(self) -> int:
        return self.pos

    def end(self) -> int:
        return self.end_pos


@dataclass(frozen=True, slots=True)
class TokenizedProse:
    words: tuple[str, ...]
    starts: tuple[int, ...]
    ends: tuple[int, ...]
    has_space_after: tuple[bool, ...]
    same_para_next: tuple[bool, ...]


@dataclass(slots=True)
class _TrieNode:
    edges: dict[tuple[str, bool], _TrieNode] = field(default_factory=dict)
    entries: list[PhraseEntry] = field(default_factory=list)


def tokenize_prose(lower_text: str) -> TokenizedProse:
    words: list[str] = []
    starts: list[int] = []
    ends: list[int] = []
    for m in _TOKEN_RE.finditer(lower_text):
        words.append(m.group(0))
        s, e = m.span()
        starts.append(s)
        ends.append(e)
    n = len(words)
    if n == 0:
        return TokenizedProse((), (), (), (), ())
    has_space = (*(s > e for s, e in zip(starts[1:], ends[:-1], strict=True)), False)
    if "\n" not in lower_text:
        same_para: tuple[bool, ...] = ((True,) * (n - 1)) + (False,)
    else:
        same_para = (
            *(
                (s - e < 2) or not _PARA_GAP_RE.search(lower_text, e, s)
                for s, e in zip(starts[1:], ends[:-1], strict=True)
            ),
            False,
        )
    return TokenizedProse(tuple(words), tuple(starts), tuple(ends), has_space, same_para)


def _needs_convert_context(term_key: str, word_count: int, note: str, *, rule_id: str, is_bulk_ai: bool) -> bool:
    if is_bulk_ai:
        return False
    if term_key in _POLYSEMOUS_CONVERT_TERMS:
        return True
    if "đồng hình dị nghĩa" in note and term_key not in _DIRECT_HOMOGRAPH_TERMS:
        return True
    is_conv = "Từ lậm convert" in note or (rule_id == "VIS-LEX-001" and note == "Convert Trung–Việt")
    if is_conv and term_key not in _CONVERT_UNAMBIGUOUS:
        return True
    return (
        rule_id in ("VIS-LEX-001", "VIS-LEX-002")
        and word_count == 1
        and not term_key.isdigit()
        and bool(_VI_CHAR_RE.search(term_key) or "!" in term_key)
    )


def build_vocab_entry(
    *,
    term: str,
    kind: str,
    rule_id: str,
    raw_hint: str,
    note: str,
) -> PhraseEntry:
    term_key = normalize_vi_tone_placement(" ".join(term.split()).casefold())
    hint = sanitize_hint(raw_hint)
    words = term_key.split(" ")
    is_bulk_ai = note.startswith(("Cụm văn mẫu AI", "Khuôn câu AI cố định"))
    eff_rid = "VIS-LEX-002" if kind == "reverse_calque" else rule_id
    needs_conv = _needs_convert_context(term_key, len(words), note, rule_id=eff_rid, is_bulk_ai=is_bulk_ai)
    if kind == "reverse_calque":
        return PhraseEntry(
            rule_id="VIS-LEX-002",
            term_key=term_key,
            hint=hint,
            is_reverse_calque=True,
            is_code_mixing=("từ lóng" in note.casefold() or "chêm" in note.casefold()),
            requires_convert_ctx=needs_conv,
            is_numeric_slang=term_key.isdigit(),
        )
    sent_init = (is_bulk_ai and rule_id == "VIS-FMT-002") or (rule_id == "VIS-AI-004" and "đầu câu" in note.casefold())
    buzz_group = rule_id == "VIS-CLICHE-001" and "khẩu hiệu" in note.casefold()
    rhet2_cl = rule_id == "VIS-RHET-002" and "mật độ 500" in note.casefold()
    max_cl_words = 5 if (buzz_group or rhet2_cl) else 3
    has_conj = ("," in term_key or " và " in term_key) and not rhet2_cl
    can_cluster = (is_bulk_ai and rule_id in _CLUSTER_ELIGIBLE_RULES and "bắt ngay" not in note) or rhet2_cl
    req_cluster = can_cluster and not has_conj and len(words) <= max_cl_words
    return PhraseEntry(
        rule_id=rule_id,
        term_key=term_key,
        hint=hint,
        requires_cluster=req_cluster,
        requires_convert_ctx=needs_conv,
        is_numeric_slang=term_key.isdigit(),
        sentence_initial_only=sent_init,
    )


def is_valid_phrase_hit(
    entry: PhraseEntry,
    prose_text: str,
    start: int,
    end: int,
    prof: Profile | None,
) -> bool:
    special = check_contextual_vocab_hit(entry, prose_text, start, end, prof)
    if special is not None:
        return special
    if entry.sentence_initial_only:
        at_start = start == 0 or bool(_SENT_START_PREFIX_RE.search(prose_text[max(0, start - 10) : start]))
        has_comma = (
            entry.rule_id == "VIS-AI-004"
            or len(entry.term_key.split()) > 3
            or prose_text[end : end + 2].startswith(",")
        )
        return at_start and has_comma
    if entry.is_numeric_slang:
        lead = prose_text[max(0, start - 18) : start]
        return bool(_NUMERIC_SLANG_LEAD_RE.search(lead) or prose_text[end : end + 3].startswith("!"))
    if entry.requires_convert_ctx:
        return bool(_CONVERT_CTX_RE.search(sentence_around(prose_text, start, end)))
    return True


def _flush_trie_hits(
    best_rev: PhraseHit | None,
    best_by_rule: dict[str, PhraseHit] | None,
    by_rule: dict[str, list[PhraseHit]],
    rev_hits: list[PhraseHit],
) -> None:
    if best_rev is not None:
        rev_hits.append(best_rev)
    if best_by_rule is not None:
        for rid, hit in best_by_rule.items():
            by_rule.setdefault(rid, []).append(hit)


class PhraseTrie:
    """Cây tiền tố băm theo token giúp quét hàng nghìn cụm từ `vocab.csv` trong thời gian tuyến tính O(N)."""

    __slots__ = ("_root",)

    def __init__(self, entries: Sequence[PhraseEntry] = ()) -> None:
        self._root: dict[str, _TrieNode] = {}
        for entry in entries:
            self.add(entry)

    def add(self, entry: PhraseEntry) -> None:
        tok_matches = list(_TOKEN_RE.finditer(entry.term_key))
        if not tok_matches:
            return
        first = tok_matches[0].group(0)
        node = self._root.get(first)
        if node is None:
            node = _TrieNode()
            self._root[first] = node
        for idx in range(len(tok_matches) - 1):
            had_space = tok_matches[idx + 1].start() > tok_matches[idx].end()
            edge_key = (tok_matches[idx + 1].group(0), had_space)
            nxt = node.edges.get(edge_key)
            if nxt is None:
                nxt = _TrieNode()
                node.edges[edge_key] = nxt
            node = nxt
        node.entries.append(entry)

    def scan_all(self, tokens: TokenizedProse) -> tuple[dict[str, list[PhraseHit]], list[PhraseHit]]:
        by_rule: dict[str, list[PhraseHit]] = {}
        rev_hits: list[PhraseHit] = []
        words, has_space, same_para = tokens.words, tokens.has_space_after, tokens.same_para_next
        last = len(words) - 1
        root = self._root
        for i, word in enumerate(words):
            node = root.get(word)
            if node is None:
                continue
            if node.entries:
                self._collect_from_index(i, node, tokens, by_rule, rev_hits)
                continue
            if i < last and same_para[i]:
                nxt = node.edges.get((words[i + 1], has_space[i]))
                if nxt is None and word == ",":
                    nxt = node.edges.get((words[i + 1], True))
                if nxt is not None:
                    self._collect_from_index(i, nxt, tokens, by_rule, rev_hits, j=i + 1)
        return by_rule, rev_hits

    @staticmethod
    def _collect_from_index(
        i: int,
        node: _TrieNode,
        tokens: TokenizedProse,
        by_rule: dict[str, list[PhraseHit]],
        rev_hits: list[PhraseHit],
        *,
        j: int | None = None,
    ) -> None:
        words, starts, ends = tokens.words, tokens.starts, tokens.ends
        last = len(words) - 1
        best_by_rule: dict[str, PhraseHit] | None = None
        best_rev: PhraseHit | None = None
        cur_j = i if j is None else j
        while True:
            for ent in node.entries:
                hit = PhraseHit(starts[i], ends[cur_j], ent)
                if ent.is_reverse_calque:
                    best_rev = hit
                else:
                    if best_by_rule is None:
                        best_by_rule = {}
                    best_by_rule[ent.rule_id] = hit
            if cur_j >= last or not tokens.same_para_next[cur_j]:
                break
            nxt = node.edges.get((words[cur_j + 1], tokens.has_space_after[cur_j]))
            if nxt is None and words[cur_j] == ",":
                nxt = node.edges.get((words[cur_j + 1], True))
            if nxt is None:
                break
            node = nxt
            cur_j += 1
        _flush_trie_hits(best_rev, best_by_rule, by_rule, rev_hits)


def select_first_reverse_calque(
    rev_hits: Sequence[PhraseHit],
    prose_text: str,
    prof: Profile | None,
) -> PhraseHit | None:
    for hit in rev_hits:
        if is_valid_phrase_hit(hit.entry, prose_text, hit.pos, hit.end_pos, prof):
            return hit
    return None


def filter_non_overlapping_hits(hits: Sequence[PhraseHit]) -> list[PhraseHit]:
    out: list[PhraseHit] = []
    last_end = -1
    for h in hits:
        if h.pos >= last_end:
            out.append(h)
            last_end = h.end_pos
    return out


def _build_cluster_group_match(
    para_hits: Sequence[PhraseHit],
    raw_text: str,
    rid: str,
) -> _RegexMatch | None:
    if rid == "VIS-FMT-004":
        for i in range(len(para_hits) - 2):
            h1, h3 = para_hits[i], para_hits[i + 2]
            span = raw_text[h1.pos : h3.end_pos] if raw_text else ""
            if (h3.end_pos - h1.pos) <= 85 and not any(ch in ".!?…\n" for ch in span):
                disp = " ".join(span.split()) if span else h1.entry.term_key
                return GroupedSpanMatch(
                    h1.pos,
                    h3.end_pos,
                    disp,
                    "Tránh ghép bộ 3 tính từ khen ngợi theo nhịp văn mẫu; hãy thay bằng chỉ tiêu định lượng cụ thể.",
                )
        return None
    if not raw_text:
        return para_hits[0]
    top = para_hits[:3]
    disp = " ... ".join(" ".join(raw_text[h.pos : h.end_pos].split()) for h in top)
    return GroupedSpanMatch(
        top[0].pos,
        top[-1].end_pos,
        disp,
        f"Tránh dồn nhiều từ ngữ khuôn mẫu trong cùng một đoạn ({disp}); hãy thay bằng hành động và số liệu cụ thể.",
    )


def filter_statistical_cluster_hits(
    hits: Sequence[PhraseHit],
    para_spans: Sequence[tuple[int, int, str]],
    *,
    raw_text: str = "",
    rid: str = "",
    min_cluster: int = 3,
) -> list[_RegexMatch]:
    """Giữ trực tiếp cụm dài cố định; cụm ngắn `requires_cluster` chỉ kích hoạt khi lặp `>= min_cluster` trong đoạn."""
    strong: list[_RegexMatch] = list(filter_non_overlapping_hits([h for h in hits if not h.entry.requires_cluster]))
    short_hits = filter_non_overlapping_hits([h for h in hits if h.entry.requires_cluster])
    if rid == "VIS-RHET-002" and short_hits:
        strong.extend(filter_rhet002_distinct_cluster(short_hits, raw_text, GroupedSpanMatch, min_cluster=min_cluster))
        strong.sort(key=lambda m: m.start())
        return strong
    if len(short_hits) < min_cluster:
        return strong
    idx = 0
    n_short = len(short_hits)
    for p_start, p_end, _ in para_spans:
        while idx < n_short and short_hits[idx].pos < p_start:
            idx += 1
        s_idx = idx
        while idx < n_short and short_hits[idx].pos < p_end:
            idx += 1
        if (idx - s_idx) >= min_cluster:
            grp = _build_cluster_group_match(short_hits[s_idx:idx], raw_text, rid)
            if grp is not None:
                strong.append(grp)
    strong.sort(key=lambda m: m.start())
    return strong


def _find_staccato_offset_in_para(p_start: int, para_text: str) -> tuple[int, int] | None:
    if _NON_PROSE_PARA_RE.match(para_text):
        return None
    lines = [ln.strip() for ln in para_text.splitlines() if ln.strip()]
    if len(lines) >= 3 and all(len(ln.split()) < 8 for ln in lines):
        return None
    masked_para = _PAREN_MASK_RE.sub(lambda m: " " * len(m.group(0)), para_text) if "(" in para_text else para_text
    splits = list(_STACCATO_SPLIT_RE.finditer(masked_para))
    if len(splits) < 2:
        return None
    streak = 0
    streak_off = 0
    pos = 0
    for m_sp in [*splits, None]:
        seg_end = m_sp.start() if m_sp is not None else len(masked_para)
        seg = masked_para[pos:seg_end].strip()
        wc = len(_STACCATO_WORD_RE.findall(seg))
        is_frag = 1 <= wc < 6 and bool(_VI_CHAR_RE.search(seg)) and seg[-1] in ".!?…"
        if is_frag:
            if streak == 0:
                lead_ws = len(masked_para[pos:seg_end]) - len(masked_para[pos:seg_end].lstrip())
                streak_off = p_start + pos + lead_ws
            streak += 1
            if streak >= 3:
                raw_end = p_start + seg_end
                return streak_off, raw_end - streak_off
        else:
            streak = 0
        if m_sp is not None:
            pos = m_sp.end()
    return None


def run_bold_colon_list_rule(rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None) -> list[Finding]:
    """Chạy kiểm tra danh sách nhãn in đậm đầu dòng (`VIS-FMT-001` / `R-025`)."""
    return check_bold_leadin_lists(rule, buf, prof, make_finding)


def run_staccato_fragment_rule(rule: RuleDefinition, buf: _ScanBuffer, prof: Profile | None) -> list[Finding]:
    """Bắt chuỗi >= 3 câu cực ngắn liên tiếp (< 6 từ/câu) dùng làm khẩu hiệu giả triết lý (`VIS-FMT-006`)."""
    if prof is not None and prof not in rule.profiles:
        return []
    for p_start, _, para_text in buf.para_spans:
        res = _find_staccato_offset_in_para(p_start, para_text)
        if res is not None:
            off, span_len = res
            snippet = " ".join(buf.raw_text[off : off + span_len].split())
            return [make_finding(rule, buf, off, snippet)]
    return []
