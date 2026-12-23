#!/usr/bin/env python3
"""Pin PHASE_RE boundary behaviour in scripts/roadmap_progress.py (issue #219)."""

from __future__ import annotations

import unittest

from scripts.roadmap_progress import PHASE_RE


class PhaseReTest(unittest.TestCase):
    def test_pattern_is_pinned(self) -> None:
        self.assertEqual(PHASE_RE.pattern, r"^### Phase (\d+): (.+)$")

    def test_boundary_valid_phase_headings_match(self) -> None:
        cases = (
            ("### Phase 0: A", ("0", "A")),
            (
                "### Phase 0: Ground truth (blocks everything)",
                ("0", "Ground truth (blocks everything)"),
            ),
            ("### Phase 2: Coverage", ("2", "Coverage")),
            ("### Phase 10: Future work", ("10", "Future work")),
        )
        for line, expected in cases:
            with self.subTest(line=line):
                match = PHASE_RE.match(line)
                self.assertIsNotNone(match)
                assert match is not None
                self.assertEqual(match.groups(), expected)

    def test_non_boundary_inputs_do_not_match(self) -> None:
        invalid = (
            "",
            "### Phase 1: ",
            "### Phase 1:Coverage",
            "### Phase 1 Coverage",
            "## Phase 1: Coverage",
            "#### Phase 1: Coverage",
            " ### Phase 1: Coverage",
            "### phase 1: Coverage",
            "### Phase X: Coverage",
            "### Phase -1: Coverage",
        )
        for line in invalid:
            with self.subTest(line=line):
                self.assertIsNone(PHASE_RE.match(line))


if __name__ == "__main__":
    unittest.main()
