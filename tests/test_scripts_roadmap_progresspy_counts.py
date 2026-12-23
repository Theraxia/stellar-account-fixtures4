#!/usr/bin/env python3
"""Pin counts boundary behaviour (issue #228)."""

from __future__ import annotations

import unittest

from scripts.roadmap_progress import Count, counts


class CountsTest(unittest.TestCase):
    def test_no_phase_headings_raises_system_exit(self) -> None:
        for text in ("", "- [x] **0.1** Orphan task.\n- [x] **G1** Gate.\n"):
            with self.subTest(text=text), self.assertRaises(SystemExit) as ctx:
                counts(text)
            self.assertIn("no `### Phase N:` heading to count tasks under", str(ctx.exception))

    def test_phase_heading_without_tasks_raises_system_exit(self) -> None:
        text = "### Phase 0: Ground truth\n- [x] **0.1** Done.\n### Phase 2: Empty\n"
        with self.assertRaises(SystemExit) as ctx:
            counts(text)
        self.assertIn("Phase 2 has a heading and no task lines", str(ctx.exception))

    def test_no_gates_and_pre_heading_tasks_ignored(self) -> None:
        text = (
            "- [x] **0.0** Ignored before any phase heading.\n"
            "### Phase 0: Ground truth (blocks everything)\n"
            "- [~] **0.1** Half landed.\n"
        )
        rows, readiness = counts(text)
        self.assertEqual(
            rows,
            [
                Count(key="0", name="Ground truth", done=0, total=1),
                Count(key="Gates", name="Gates", done=0, total=0),
            ],
        )
        self.assertEqual(readiness, Count(key="sum", name="sum", done=0, total=1))

    def test_representative_phases_backlog_and_gates(self) -> None:
        text = (
            "### Phase 0: Ground truth (blocks everything)\n"
            "- [x] **0.1** Seed.\n"
            "### Phase 1: Wrapper\n"
            "- [x] **1.1** First.\n"
            "- [ ] **1.2** Second.\n"
            "- [~] **1.3** Partial.\n"
            "### Phase 9: Future work (later)\n"
            "- [x] **9.1** Backlog done.\n"
            "- [ ] **9.2** Backlog open.\n"
            "- [x] **G1** First gate.\n"
            "- [ ] **G2** Second gate.\n"
            "- [~] **G3** Partial gate.\n"
        )
        rows, readiness = counts(text)
        self.assertEqual(
            rows,
            [
                Count(key="0", name="Ground truth", done=1, total=1),
                Count(key="1", name="Wrapper", done=1, total=3),
                Count(key="9 (backlog)", name="Future work", done=1, total=2),
                Count(key="Gates", name="G1 to G3", done=1, total=3),
            ],
        )
        # Readiness total sums only phases <= 8 and excludes backlog and gates.
        self.assertEqual(readiness, Count(key="sum", name="sum", done=2, total=4))


if __name__ == "__main__":
    unittest.main()
