#!/usr/bin/env python3
"""Pin BACKLOG_PHASE boundary behaviour in scripts/roadmap_progress.py (issue #220)."""

from __future__ import annotations

import unittest

from scripts.roadmap_progress import BACKLOG_PHASE, READINESS_MAX, counts, render


class BacklogPhaseTest(unittest.TestCase):
    def test_exact_constant_value_and_boundary(self) -> None:
        self.assertIs(type(BACKLOG_PHASE), int)
        self.assertEqual(BACKLOG_PHASE, 9)
        self.assertGreater(BACKLOG_PHASE, READINESS_MAX)

    def test_boundary_backlog_phase_is_labelled_and_excluded_from_readiness(self) -> None:
        roadmap = "\n".join(
            [
                f"### Phase {READINESS_MAX}: Final readiness phase",
                f"- [x] **{READINESS_MAX}.1** Ready item",
                f"### Phase {BACKLOG_PHASE}: Backlog",
                f"- [x] **{BACKLOG_PHASE}.1** Deferred item",
                f"- [ ] **{BACKLOG_PHASE}.2** Open deferred item",
            ]
        )
        rows, readiness = counts(roadmap)
        keys = [row.key for row in rows]
        self.assertIn(f"{BACKLOG_PHASE} (backlog)", keys)
        self.assertEqual(readiness.done, 1)
        self.assertEqual(readiness.total, 1)

        table = render(rows, readiness)
        self.assertIn(f"| {BACKLOG_PHASE} (backlog) | Backlog | 1 | 2 | 50% |", table)
        self.assertIn("| **All phases** | **Readiness total** | **1** | **1** | **100%** |", table)

    def test_non_boundary_phases_do_not_get_backlog_label(self) -> None:
        below = BACKLOG_PHASE - 1
        above = BACKLOG_PHASE + 1
        roadmap = "\n".join(
            [
                f"### Phase {below}: Pre-backlog",
                f"- [x] **{below}.1** Done item",
                f"### Phase {above}: Post-backlog",
                f"- [x] **{above}.1** Later item",
            ]
        )
        rows, readiness = counts(roadmap)
        keys = [row.key for row in rows]
        self.assertIn(str(below), keys)
        self.assertIn(str(above), keys)
        self.assertNotIn(f"{below} (backlog)", keys)
        self.assertNotIn(f"{above} (backlog)", keys)
        self.assertEqual(readiness.done, 1)
        self.assertEqual(readiness.total, 1)


if __name__ == "__main__":
    unittest.main()
