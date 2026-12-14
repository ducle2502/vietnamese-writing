#!/usr/bin/env python3
"""vi_scanner.py - Điểm vào công khai cho công cụ quét câu chữ, chấm điểm 100 điểm và đối soát dữ kiện."""

from __future__ import annotations

import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _vi_cli import (  # noqa: E402
    build_parser,
    main,
    print_scan_report,
    selftest,
)
from _vi_doc_extract import extract_input_text, extract_input_text_and_meta  # noqa: E402
from _vi_docx_dhdna import (  # noqa: E402
    compute_audit_evidence,
    count_vi_syllables,
    detect_thin_paragraphs,
    extract_docx_text_and_meta,
    read_utf8,
)
from _vi_masker import (  # noqa: E402
    SemanticMasker,
    _build_newline_offsets,
    _extract_regex_anchors,
    filter_markdown_table_columns,
    parse_ignore_cols,
    verify_text,
)
from _vi_report_score import score_text  # noqa: E402
from _vi_rules_data import (  # noqa: E402
    ALL_ALLOWED_LOANWORDS,
    DEFAULT_GRAMMAR_CSV,
    DEFAULT_VOCAB_CSV,
    UNIVERSAL_NATURALIZED_LOANWORDS,
    WORKPLACE_TECH_LOANWORDS,
    build_default_rules,
    check_loanwords_maintenance,
    load_rule_bundle,
    load_vocab_catalog,
    parse_code_allowlist,
)
from _vi_scanner_core import ViScanner  # noqa: E402
from _vi_score_step2 import load_step2_review, print_score_report  # noqa: E402
from _vi_types import (  # noqa: E402
    ALL_AUDIENCES,
    ALL_PROFILES,
    EXIT_GATE_FAIL,
    EXIT_OK,
    EXIT_PENDING_STEP2,
    EXIT_USAGE_ERROR,
    LOANWORDS_REVIEW_META,
    SCHEMA_VERSION,
    USING_RE2,
    VERSION,
    Audience,
    CodeAllowlist,
    Finding,
    Profile,
    RuleDefinition,
    ScanReport,
    ScoreReport,
    Severity,
    ThresholdSpec,
    VocabCatalog,
)

__all__ = [
    "ALL_ALLOWED_LOANWORDS",
    "ALL_AUDIENCES",
    "ALL_PROFILES",
    "DEFAULT_GRAMMAR_CSV",
    "DEFAULT_VOCAB_CSV",
    "EXIT_GATE_FAIL",
    "EXIT_OK",
    "EXIT_PENDING_STEP2",
    "EXIT_USAGE_ERROR",
    "LOANWORDS_REVIEW_META",
    "SCHEMA_VERSION",
    "UNIVERSAL_NATURALIZED_LOANWORDS",
    "USING_RE2",
    "VERSION",
    "WORKPLACE_TECH_LOANWORDS",
    "Audience",
    "CodeAllowlist",
    "Finding",
    "Profile",
    "RuleDefinition",
    "ScanReport",
    "ScoreReport",
    "SemanticMasker",
    "Severity",
    "ThresholdSpec",
    "ViScanner",
    "VocabCatalog",
    "_build_newline_offsets",
    "_extract_regex_anchors",
    "build_default_rules",
    "build_parser",
    "check_loanwords_maintenance",
    "compute_audit_evidence",
    "count_vi_syllables",
    "detect_thin_paragraphs",
    "extract_docx_text_and_meta",
    "extract_input_text",
    "extract_input_text_and_meta",
    "filter_markdown_table_columns",
    "load_rule_bundle",
    "load_step2_review",
    "load_vocab_catalog",
    "main",
    "parse_code_allowlist",
    "parse_ignore_cols",
    "print_scan_report",
    "print_score_report",
    "read_utf8",
    "score_text",
    "selftest",
    "verify_text",
]

if __name__ == "__main__":
    raise SystemExit(main())
