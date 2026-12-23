#!/usr/bin/env python3
"""Pin the named BADGE_SCHEMA_VERSION constant in scripts/sync_readme.py (issue #209).

Asserts that BADGE_SCHEMA_VERSION is a named module constant equal to 1, that
build_badge_json emits it, and that every written badge JSON file carries that
constant with sorted keys.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import scripts.sync_readme as sr  # noqa: E402

BADGE_FILES = ("badge-fixtures.json", "badge-tests.json", "badge-status.json")


class ReadmeBadgeSchemaTest(unittest.TestCase):
    def test_badge_schema_version_constant_is_one(self) -> None:
        self.assertIs(type(sr.BADGE_SCHEMA_VERSION), int)
        self.assertEqual(sr.BADGE_SCHEMA_VERSION, 1)

    def test_build_badge_json_uses_constant(self) -> None:
        badge = sr.build_badge_json("fixtures", "15 verified", "06b6d4")
        self.assertEqual(badge["schemaVersion"], sr.BADGE_SCHEMA_VERSION)

    def test_sync_writes_badges_with_constant_and_sorted_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            tmp_data = tmp_path / "data"
            tmp_readme = tmp_path / "README.md"
            shutil.copy2(REPO_ROOT / "README.md", tmp_readme)

            orig_data_dir = sr.DATA_DIR
            orig_readme_path = sr.README_PATH
            orig_count_tests = sr.count_tests
            try:
                sr.DATA_DIR = tmp_data
                sr.README_PATH = tmp_readme
                sr.count_tests = lambda: 123
                self.assertTrue(sr.sync(check=False))
            finally:
                sr.DATA_DIR = orig_data_dir
                sr.README_PATH = orig_readme_path
                sr.count_tests = orig_count_tests

            for filename in BADGE_FILES:
                badge_path = tmp_data / filename
                self.assertTrue(badge_path.is_file(), filename)
                raw = badge_path.read_text(encoding="utf-8")
                parsed = json.loads(raw)
                self.assertEqual(parsed["schemaVersion"], sr.BADGE_SCHEMA_VERSION, filename)
                self.assertEqual(raw, json.dumps(parsed, indent=2, sort_keys=True) + "\n", filename)

    def test_shipped_badges_carry_constant(self) -> None:
        for filename in BADGE_FILES:
            badge_path = REPO_ROOT / "site" / "data" / filename
            parsed = json.loads(badge_path.read_text(encoding="utf-8"))
            self.assertEqual(parsed["schemaVersion"], sr.BADGE_SCHEMA_VERSION, filename)


if __name__ == "__main__":
    unittest.main()
