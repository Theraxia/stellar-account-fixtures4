#!/usr/bin/env python3
"""Pin READINESS_MAX value and phase boundary behaviour (issue #221)."""

from __future__ import annotations

import unittest

from scripts.roadmap_progress import BACKLOG_PHASE, READINESS_MAX, counts


class ReadinessMaxTest(unittest.TestCase):
    def test_exact_constant_value(self) -> None:
        self.assertIs(type(READINESS_MAX), int)
        self.assertEqual(READINESS_MAX, 8)
        self.assertEqual(READINESS_MAX, BACKLOG_PHASE - 1)

    def test_boundary_phase_at_readiness_max_included_and_above_excluded(self) -> None:
        doc = (
            f"### Phase {READINESS_MAX}: Final readiness phase\n"
            f"- [x] **{READINESS_MAX}.1** Included task\n"
            f"- [ ] **{READINESS_MAX}.2** Open readiness task\n"
            f"### Phase {READINESS_MAX + 1}: Backlog\n"
            f"- [x] **{READINESS_MAX + 1}.1** Excluded backlog task\n"
        )
        rows, readiness = counts(doc)
        phase_keys = [row.key for row in rows if row.key != "Gates"]
        self.assertEqual(phase_keys, [str(READINESS_MAX), f"{BACKLOG_PHASE} (backlog)"])
        self.assertEqual((readiness.done, readiness.total), (1, 2))

    def test_representative_non_boundary_phases_below_and_above(self) -> None:
        doc = (
            "### Phase 0: Ground truth\n"
            "- [x] **0.1** First task\n"
            "### Phase 2: Coverage\n"
            "- [x] **2.1** Covered task\n"
            "- [ ] **2.2** Pending task\n"
            "### Phase 10: Future ideas\n"
            "- [x] **10.1** Beyond readiness\n"
        )
        rows, readiness = counts(doc)
        phase_keys = [row.key for row in rows if row.key != "Gates"]
        self.assertEqual(phase_keys, ["0", "2", "10"])
        self.assertEqual((readiness.done, readiness.total), (2, 3))


if __name__ == "__main__":
    unittest.main()
