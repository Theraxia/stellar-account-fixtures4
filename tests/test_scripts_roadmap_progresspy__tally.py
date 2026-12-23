#!/usr/bin/env python3
"""Pin _tally boundary behaviour (issue #226)."""

from __future__ import annotations

import unittest

from scripts.roadmap_progress import _tally


class TallyTest(unittest.TestCase):
    def test_representative_done_mark_returns_one(self) -> None:
        result = _tally("x")
        self.assertEqual(result, 1)
        self.assertIs(type(result), int)

    def test_unfinished_and_boundary_marks_return_zero(self) -> None:
        for mark in (" ", "~", "", "X", " x ", "xx", "y"):
            with self.subTest(mark=mark):
                result = _tally(mark)
                self.assertEqual(result, 0)
                self.assertIs(type(result), int)


if __name__ == "__main__":
    unittest.main()
