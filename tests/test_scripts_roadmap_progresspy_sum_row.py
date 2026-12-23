#!/usr/bin/env python3
"""Pin SUM_ROW template value and formatting boundary behaviour (issue #222)."""

from __future__ import annotations

import unittest

from scripts.roadmap_progress import SUM_ROW, Count, render


class SumRowTest(unittest.TestCase):
    def test_exact_template_value(self) -> None:
        self.assertEqual(
            SUM_ROW,
            "| **All phases** | **Readiness total** | **{done}** | **{total}** | **{pct}** |",
        )

    def test_boundary_zero_and_complete_formatting(self) -> None:
        self.assertEqual(
            SUM_ROW.format(done=0, total=0, pct="0%"),
            "| **All phases** | **Readiness total** | **0** | **0** | **0%** |",
        )
        self.assertEqual(
            SUM_ROW.format(done=1, total=1, pct="100%"),
            "| **All phases** | **Readiness total** | **1** | **1** | **100%** |",
        )

    def test_representative_non_boundary_formatting_and_render(self) -> None:
        formatted = SUM_ROW.format(done=74, total=77, pct="96%")
        self.assertEqual(
            formatted,
            "| **All phases** | **Readiness total** | **74** | **77** | **96%** |",
        )
        rows = [
            Count(key="0", name="Ground truth", done=6, total=6),
            Count(key="Gates", name="G1 to G1", done=1, total=1),
        ]
        table = render(rows, Count(key="sum", name="sum", done=6, total=6))
        self.assertIn(SUM_ROW.format(done=6, total=6, pct="100%"), table.splitlines())

    def test_missing_placeholder_raises_key_error(self) -> None:
        with self.assertRaises(KeyError):
            SUM_ROW.format(done=1, total=2)


if __name__ == "__main__":
    unittest.main()
