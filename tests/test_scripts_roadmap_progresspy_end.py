#!/usr/bin/env python3
"""Pin END marker value and block-boundary behaviour (issue #215)."""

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


class RoadmapProgressEndTest(unittest.TestCase):
    def test_exact_marker_value(self) -> None:
        self.assertEqual(END, "<!-- PROGRESS:END -->")

    def test_boundary_marker_alone_and_empty_block(self) -> None:
        self.assertIn(END, END)
        replaced = roadmap_progress.replace_block(f"{START}\n{END}", "body")
        self.assertEqual(replaced, f"{START}\nbody\n{END}")

    def test_representative_trailing_text_preserved(self) -> None:
        source = f"Intro\n{START}\nstale\n{END}\nAfter section\n"
        replaced = roadmap_progress.replace_block(source, "fresh")
        self.assertEqual(replaced, f"Intro\n{START}\nfresh\n{END}\nAfter section\n")

    def test_non_boundary_inputs_not_matched(self) -> None:
        for value in (
            "<!-- PROGRESS:END",
            "<!-- PROGRESS:END-->",
            "<!-- PROGRESS:START -->",
            "<!-- progress:end -->",
        ):
            self.assertNotIn(END, value)

    def test_missing_end_marker_fails_main(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            roadmap = Path(tmp) / "ROADMAP.md"
            roadmap.write_text(f"### Phase 0: Ground truth\n- [x] **0.1** task\n{START}\n", "utf-8")
            with self.assertRaises(SystemExit) as ctx:
                roadmap_progress.main(["--check", str(roadmap)])
            self.assertIn(END, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
