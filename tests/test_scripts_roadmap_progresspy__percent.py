#!/usr/bin/env python3
"""Pin _percent boundary behaviour (issue #225)."""

from __future__ import annotations

import unittest

from scripts.roadmap_progress import _percent


class PercentTest(unittest.TestCase):
    def test_zero_total_boundary_returns_zero_percent(self) -> None:
        self.assertEqual(_percent(0, 0), "0%")
        self.assertEqual(_percent(5, 0), "0%")

    def test_zero_and_full_completion_boundaries(self) -> None:
        self.assertEqual(_percent(0, 5), "0%")
        self.assertEqual(_percent(7, 7), "100%")

    def test_representative_ratios_and_rounding(self) -> None:
        self.assertEqual(_percent(1, 2), "50%")
        self.assertEqual(_percent(1, 4), "25%")
        self.assertEqual(_percent(1, 3), "33%")
        self.assertEqual(_percent(2, 3), "67%")
        # Python round() uses round-half-to-even at .5 boundaries.
        self.assertEqual(_percent(1, 200), "0%")
        self.assertEqual(_percent(3, 200), "2%")


if __name__ == "__main__":
    unittest.main()
