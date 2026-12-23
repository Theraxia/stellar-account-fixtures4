#!/usr/bin/env python3
"""Pin Count.row formatting and boundary behaviour (issue #224)."""

from __future__ import annotations

import unittest

from scripts.roadmap_progress import Count


class CountRowTest(unittest.TestCase):
    def test_boundary_zero_denominator_and_extremes(self) -> None:
        empty = Count(key="Gates", name="Gates", done=0, total=0)
        self.assertEqual(empty.row(), "| Gates | Gates | 0 | 0 | 0% |")

        zero_done = Count(key="3", name="Consumer contract", done=0, total=5)
        self.assertEqual(zero_done.row(), "| 3 | Consumer contract | 0 | 5 | 0% |")

        complete = Count(key="0", name="Ground truth", done=6, total=6)
        self.assertEqual(complete.row(), "| 0 | Ground truth | 6 | 6 | 100% |")

    def test_representative_non_boundary_percentages_and_labels(self) -> None:
        partial = Count(key="2", name="Coverage", done=2, total=3)
        self.assertEqual(partial.row(), "| 2 | Coverage | 2 | 3 | 67% |")

        half = Count(key="1", name="Repository wrapper", done=1, total=2)
        self.assertEqual(half.row(), "| 1 | Repository wrapper | 1 | 2 | 50% |")

        backlog = Count(key="9 (backlog)", name="Backlog", done=1, total=4)
        self.assertEqual(backlog.row(), "| 9 (backlog) | Backlog | 1 | 4 | 25% |")


if __name__ == "__main__":
    unittest.main()
