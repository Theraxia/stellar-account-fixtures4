#!/usr/bin/env python3
"""Pin main boundary behaviour in tools/manifest.py (issue #270)."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from tools import manifest


class ManifestMainTest(unittest.TestCase):
    def test_returns_zero_and_prints_one_json_line_per_fixture(self) -> None:
        stdout = io.StringIO()
        with mock.patch.object(sys, "argv", ["manifest.py"]), redirect_stdout(stdout):
            code = manifest.main()
        lines = [line for line in stdout.getvalue().splitlines() if line]
        records = manifest.build_manifest()
        self.assertEqual(code, 0)
        self.assertEqual(len(lines), len(records))
        self.assertEqual([json.loads(line) for line in lines], records)

    def test_empty_fixtures_directory_prints_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            stdout = io.StringIO()
            with (
                mock.patch.object(manifest, "FIXTURES_DIR", Path(tmp)),
                mock.patch.object(sys, "argv", ["manifest.py"]),
                redirect_stdout(stdout),
            ):
                code = manifest.main()
        self.assertEqual(code, 0)
        self.assertEqual(stdout.getvalue(), "")

    def test_output_is_sorted_by_id_and_json_serialisable(self) -> None:
        stdout = io.StringIO()
        with mock.patch.object(sys, "argv", ["manifest.py"]), redirect_stdout(stdout):
            manifest.main()
        records = [json.loads(line) for line in stdout.getvalue().splitlines() if line]
        self.assertEqual([r["id"] for r in records], sorted(r["id"] for r in records))


if __name__ == "__main__":
    unittest.main()
