#!/usr/bin/env python3
"""Pin that count_fixtures() requires both account.json and fixture.toml (issue #210).

A half fixture missing its sidecar (or missing account.json) must not be counted
by scripts/sync_readme.py, matching tools/manifest.py and validate.py. Synthetic
fixtures carry both files and are counted the same as captured fixtures.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import scripts.sync_readme as sr  # noqa: E402
from tools.manifest import build_manifest  # noqa: E402


class ReadmeHalfFixtureTest(unittest.TestCase):
    def test_count_fixtures_skips_half_fixtures(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)

            # Complete captured fixture.
            captured = tmp_path / "captured-complete"
            captured.mkdir()
            (captured / "account.json").write_text("{}\n", encoding="utf-8")
            (captured / "fixture.toml").write_text('kind = "captured"\n', encoding="utf-8")

            # Complete synthetic fixture (must be counted the same).
            synthetic = tmp_path / "synthetic-complete"
            synthetic.mkdir()
            (synthetic / "account.json").write_text("{}\n", encoding="utf-8")
            (synthetic / "fixture.toml").write_text('kind = "synthetic"\n', encoding="utf-8")

            # Half fixture: account.json only (no sidecar).
            no_sidecar = tmp_path / "half-no-sidecar"
            no_sidecar.mkdir()
            (no_sidecar / "account.json").write_text("{}\n", encoding="utf-8")

            # Half fixture: fixture.toml only (no account.json).
            no_account = tmp_path / "half-no-account"
            no_account.mkdir()
            (no_account / "fixture.toml").write_text('kind = "captured"\n', encoding="utf-8")

            # Empty directory and plain file.
            (tmp_path / "empty-dir").mkdir()
            (tmp_path / "README.md").write_text("# index\n", encoding="utf-8")

            orig_dir = sr.FIXTURES_DIR
            try:
                sr.FIXTURES_DIR = tmp_path
                self.assertEqual(sr.count_fixtures(), 2)
            finally:
                sr.FIXTURES_DIR = orig_dir

    def test_count_fixtures_matches_manifest_on_shipped_corpus(self) -> None:
        self.assertEqual(sr.count_fixtures(), len(build_manifest()))


if __name__ == "__main__":
    unittest.main()
