#!/usr/bin/env python3
"""Kiểm tra NDA: không ghi tên đơn vị, dự án hoặc khách hàng vào tệp được track."""

from __future__ import annotations

import os
import shutil
import subprocess
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_NAME = "VIETNAMESE_WRITING_NDA_TERMS"


def _tracked_files() -> list[Path]:
    git_exe = shutil.which("git")
    if git_exe is None:
        return [p for p in ROOT.rglob("*") if p.is_file() and "raw" not in p.parts and ".git" not in p.parts]
    try:
        tracked = subprocess.run(  # noqa: S603
            [git_exe, "ls-files", "-z"],
            cwd=ROOT,
            capture_output=True,
            check=True,
            text=True,
            encoding="utf-8",
        ).stdout
        untracked = subprocess.run(  # noqa: S603
            [git_exe, "ls-files", "--others", "--exclude-standard", "-z"],
            cwd=ROOT,
            capture_output=True,
            check=True,
            text=True,
            encoding="utf-8",
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return [p for p in ROOT.rglob("*") if p.is_file() and "raw" not in p.parts and ".git" not in p.parts]
    rels = [r for r in (tracked + "\0" + untracked).split("\0") if r and not r.startswith("raw/")]
    return [ROOT / rel for rel in sorted(set(rels))]


class TestNdaGuard(unittest.TestCase):
    def test_tracked_files_do_not_contain_forbidden_names(self) -> None:
        """Đọc danh sách tên cấm từ biến môi trường ngoài repo và bỏ qua khi chưa đặt."""
        terms_path = os.environ.get(ENV_NAME)
        if not terms_path:
            self.skipTest(f"Chưa đặt {ENV_NAME}; bỏ qua kiểm tra NDA.")
        terms = [
            unicodedata.normalize("NFC", line.strip()).casefold()
            for line in Path(terms_path).read_text(encoding="utf-8-sig").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        if not terms:
            self.skipTest("Danh sách NDA rỗng.")
        hits: list[str] = []
        for path in _tracked_files():
            try:
                text = unicodedata.normalize("NFC", path.read_text(encoding="utf-8-sig", errors="ignore")).casefold()
            except OSError:
                continue
            hits.extend(str(path.relative_to(ROOT)) for term in terms if term in text)
        hits = sorted(set(hits))
        self.assertEqual(
            hits,
            [],
            "Phát hiện tên cấm trong tệp được track: " + "; ".join(hits),
        )

    def test_no_raw_files_tracked_by_git(self) -> None:
        """Bảo đảm không có tệp nào trong `raw/` bị `git add -f` theo dõi."""
        git_exe = shutil.which("git")
        if git_exe is None:
            self.skipTest("Không tìm thấy git.")
        raw_tracked = subprocess.run(  # noqa: S603
            [git_exe, "ls-files", "-z", "raw/"],
            cwd=ROOT,
            capture_output=True,
            check=True,
            text=True,
            encoding="utf-8",
        ).stdout
        self.assertEqual([r for r in raw_tracked.split("\0") if r], [])


if __name__ == "__main__":
    unittest.main()
