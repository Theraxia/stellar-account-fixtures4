#!/usr/bin/env python3
"""Pin TASK_RE boundary behaviour in scripts/roadmap_progress.py (issue #217)."""

from __future__ import annotations

import unittest

from scripts.roadmap_progress import TASK_RE


class TaskReTest(unittest.TestCase):
    def test_pattern_is_pinned(self) -> None:
        self.assertEqual(TASK_RE.pattern, r"^- \[([ x~])\] \*\*(\d+\.\d+)\*\*")

    def test_boundary_valid_task_lines_match(self) -> None:
        cases = (
            ("- [ ] **0.0**", (" ", "0.0")),
            ("- [x] **1.1**", ("x", "1.1")),
            ("- [~] **2.56**", ("~", "2.56")),
            ("- [x] **12.345** Trailing task prose", ("x", "12.345")),
        )
        for line, expected in cases:
            with self.subTest(line=line):
                match = TASK_RE.match(line)
                self.assertIsNotNone(match)
                assert match is not None
                self.assertEqual(match.groups(), expected)

    def test_non_boundary_inputs_do_not_match(self) -> None:
        invalid = (
            "",
            " - [x] **1.1**",
            "- [X] **1.1**",
            "- [?] **1.1**",
            "- [] **1.1**",
            "- [  ] **1.1**",
            "- [x] **G1**",
            "- [x] **1**",
            "- [x] **1.2.3**",
            "- [x] 1.1",
            "* [x] **1.1**",
        )
        for line in invalid:
            with self.subTest(line=line):
                self.assertIsNone(TASK_RE.match(line))


if __name__ == "__main__":
    unittest.main()
