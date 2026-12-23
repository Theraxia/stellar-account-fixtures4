#!/usr/bin/env python3
"""Enforce the house no-em-dash rule across all tracked repository text files (issue #208).

Walks git-tracked files, skipping binary files, site assets under `site/assets/`,
and captured Horizon account payloads (`fixtures/*/account.json`). Every remaining
text file must be free of U+2014.
"""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
EM_DASH = "\u2014"


def is_skipped_path(rel_path: Path) -> bool:
    """Return True for paths outside the house-style prose and code check."""
    parts = rel_path.parts
    if len(parts) >= 2 and parts[0] == "site" and parts[1] == "assets":
        return True
    return len(parts) >= 2 and parts[0] == "fixtures" and rel_path.name == "account.json"


def read_text_if_not_binary(path: Path) -> str | None:
    """Read UTF-8 text or return None when the file is binary or non-UTF-8."""
    raw = path.read_bytes()
    if b"\x00" in raw:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def tracked_files(repo_root: Path) -> list[Path]:
    """List git-tracked relative paths under repo_root."""
    raw = subprocess.check_output(
        ["git", "-C", str(repo_root), "ls-files", "-z"],
        stderr=subprocess.PIPE,
    )
    return [Path(entry.decode("utf-8")) for entry in raw.split(b"\x00") if entry]


def find_em_dashes(repo_root: Path, rel_paths: list[Path]) -> tuple[list[Path], list[str]]:
    """Scan rel_paths under repo_root and return (checked_paths, findings)."""
    checked: list[Path] = []
    findings: list[str] = []
    for rel in rel_paths:
        if is_skipped_path(rel):
            continue
        full = repo_root / rel
        if not full.is_file():
            continue
        text = read_text_if_not_binary(full)
        if text is None:
            continue
        checked.append(rel)
        if EM_DASH in text:
            line_numbers = [
                str(idx) for idx, line in enumerate(text.splitlines(), start=1) if EM_DASH in line
            ]
            findings.append(f"{rel.as_posix()}: lines {', '.join(line_numbers)}")
    return checked, findings


class NoEmDashesTest(unittest.TestCase):
    def test_tracked_text_files_have_no_em_dashes(self) -> None:
        rel_paths = tracked_files(REPO_ROOT)
        checked, findings = find_em_dashes(REPO_ROOT, rel_paths)
        checked_set = {p.as_posix() for p in checked}
        for required in ("README.md", "CONTRIBUTING.md", "SCHEMA.md", "ROADMAP.md", "validate.py"):
            self.assertIn(required, checked_set)
        self.assertGreater(len(checked), 100)
        self.assertEqual(findings, [], "em dashes found:\n" + "\n".join(findings))

    def test_walk_skips_site_assets_and_account_json(self) -> None:
        self.assertTrue(is_skipped_path(Path("site/assets/site.css")))
        self.assertTrue(is_skipped_path(Path("site/assets/favicon.svg")))
        self.assertTrue(is_skipped_path(Path("fixtures/default-plain/account.json")))
        self.assertFalse(is_skipped_path(Path("fixtures/default-plain/fixture.toml")))
        self.assertFalse(is_skipped_path(Path("README.md")))

    def test_walk_skips_binary_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nul_file = root / "blob.bin"
            nul_file.write_bytes(b"\x00\x01" + EM_DASH.encode("utf-8"))
            bad_utf8 = root / "invalid.dat"
            bad_utf8.write_bytes(b"\xff\xfe" + EM_DASH.encode("utf-8"))
            checked, findings = find_em_dashes(root, [Path("blob.bin"), Path("invalid.dat")])
            self.assertEqual(checked, [])
            self.assertEqual(findings, [])

    def test_detector_reports_em_dash_in_text_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample = root / "note.md"
            sample.write_text(f"clean line\nbad {EM_DASH} line\n", encoding="utf-8")
            checked, findings = find_em_dashes(root, [Path("note.md")])
            self.assertEqual(checked, [Path("note.md")])
            self.assertEqual(findings, ["note.md: lines 2"])


if __name__ == "__main__":
    unittest.main()
