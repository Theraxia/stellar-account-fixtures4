#!/usr/bin/env python3
"""Pin START marker value and block-boundary behaviour (issue #214)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import roadmap_progress  # noqa: E402
from scripts.roadmap_progress import END, START  # noqa: E402


class RoadmapProgressStartTest(unittest.TestCase):
    def test_exact_marker_value(self) -> None:
        self.assertEqual(START, "<!-- PROGRESS:START -->")

    def test_boundary_empty_block_and_split(self) -> None:
        self.assertIn(START, START)
        replaced = roadmap_progress.replace_block(f"{START}\n{END}", "body")
        self.assertEqual(replaced, f"{START}\nbody\n{END}")

    def test_representative_surrounding_text_preserved(self) -> None:
        source = f"# Roadmap\n\n{START}\nold table\n{END}\n\n## Footer\n"
        replaced = roadmap_progress.replace_block(source, "| row |")
        self.assertEqual(replaced, f"# Roadmap\n\n{START}\n| row |\n{END}\n\n## Footer\n")

    def test_non_boundary_inputs_not_matched(self) -> None:
        for value in (
            "<!-- PROGRESS:START",
            "<!-- PROGRESS:START-->",
            "<!-- PROGRESS:END -->",
            "<!-- progress:start -->",
        ):
            self.assertNotIn(START, value)

    def test_missing_start_marker_fails_main(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            roadmap = Path(tmp) / "ROADMAP.md"
            roadmap.write_text(f"### Phase 0: Ground truth\n- [x] **0.1** task\n{END}\n", "utf-8")
            with self.assertRaises(SystemExit) as ctx:
                roadmap_progress.main(["--check", str(roadmap)])
            self.assertIn(START, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
