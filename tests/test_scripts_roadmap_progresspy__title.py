#!/usr/bin/env python3
"""Pin _title boundary behaviour (issue #227)."""

from __future__ import annotations

import unittest

from scripts.roadmap_progress import _title


class TitleTest(unittest.TestCase):
    def test_representative_parenthetical_suffix_is_stripped(self) -> None:
        self.assertEqual(_title("Ground truth (blocks everything)"), "Ground truth")
        self.assertEqual(_title("Coverage"), "Coverage")

    def test_empty_and_whitespace_boundaries(self) -> None:
        self.assertEqual(_title(""), "")
        self.assertEqual(_title("   "), "")
        self.assertEqual(_title(" (only note)"), "")
        self.assertEqual(_title("  Repository wrapper  (core) "), "Repository wrapper")

    def test_only_space_prefixed_parenthetical_splits(self) -> None:
        self.assertEqual(_title("Phase(alpha)"), "Phase(alpha)")
        self.assertEqual(_title("Backlog (later) (optional)"), "Backlog")


if __name__ == "__main__":
    unittest.main()
