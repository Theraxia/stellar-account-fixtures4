#!/usr/bin/env python3
"""Pin GATE_RE boundary behaviour in scripts/roadmap_progress.py (issue #218)."""

from __future__ import annotations

import unittest

from scripts.roadmap_progress import GATE_RE


class GateReTest(unittest.TestCase):
    def test_pattern_is_pinned(self) -> None:
        self.assertEqual(GATE_RE.pattern, r"^- \[([ x~])\] \*\*(G\d+)\*\*")

    def test_boundary_valid_gate_lines_match(self) -> None:
        cases = (
            ("- [ ] **G0**", (" ", "G0")),
            ("- [x] **G1**", ("x", "G1")),
            ("- [~] **G5**", ("~", "G5")),
            ("- [x] **G12** Readiness gate prose", ("x", "G12")),
        )
        for line, expected in cases:
            with self.subTest(line=line):
                match = GATE_RE.match(line)
                self.assertIsNotNone(match)
                assert match is not None
                self.assertEqual(match.groups(), expected)

    def test_non_boundary_inputs_do_not_match(self) -> None:
        invalid = (
            "",
            " - [x] **G1**",
            "- [X] **G1**",
            "- [-] **G1**",
            "- [] **G1**",
            "- [x] **G**",
            "- [x] **g1**",
            "- [x] **1.1**",
            "- [x] G1",
            "* [x] **G1**",
        )
        for line in invalid:
            with self.subTest(line=line):
                self.assertIsNone(GATE_RE.match(line))


if __name__ == "__main__":
    unittest.main()
