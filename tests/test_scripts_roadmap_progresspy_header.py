#!/usr/bin/env python3
"""Pin HEADER table header value and render-boundary behaviour (issue #216)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import roadmap_progress  # noqa: E402
from scripts.roadmap_progress import HEADER, Count  # noqa: E402


class RoadmapProgressHeaderTest(unittest.TestCase):
    def test_exact_header_lines(self) -> None:
        self.assertEqual(
            HEADER,
            [
                "| Phase | Name | Done | Total | Progress |",
                "|---|---|---|---|---|",
            ],
        )

    def test_boundary_empty_rows_still_emit_header_and_sum(self) -> None:
        rendered = roadmap_progress.render([], Count(key="sum", name="sum", done=0, total=0))
        lines = rendered.splitlines()
        self.assertEqual(lines[:2], HEADER)
        self.assertEqual(len(lines), 3)
        self.assertEqual(
            lines[2],
            "| **All phases** | **Readiness total** | **0** | **0** | **0%** |",
        )

    def test_representative_rows_follow_header_without_mutating_constant(self) -> None:
        original = list(HEADER)
        rows = [
            Count(key="0", name="Ground truth", done=2, total=2),
            Count(key="Gates", name="G1 to G2", done=1, total=2),
        ]
        rendered = roadmap_progress.render(rows, Count(key="sum", name="sum", done=2, total=2))
        lines = rendered.splitlines()
        self.assertEqual(lines[:2], HEADER)
        self.assertEqual(lines[2], "| 0 | Ground truth | 2 | 2 | 100% |")
        self.assertEqual(
            lines[3],
            "| **All phases** | **Readiness total** | **2** | **2** | **100%** |",
        )
        self.assertEqual(lines[4], "| Gates | G1 to G2 | 1 | 2 | 50% |")
        self.assertEqual(HEADER, original)

    def test_header_column_count_matches_row_cells(self) -> None:
        sample_row = Count(key="2", name="Coverage", done=1, total=2).row()
        for header_line in HEADER:
            self.assertEqual(header_line.count("|"), sample_row.count("|"))


if __name__ == "__main__":
    unittest.main()
