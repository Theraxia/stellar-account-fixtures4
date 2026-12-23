#!/usr/bin/env python3
"""Pin Count dataclass fields, immutability and boundary behaviour (issue #223)."""

from __future__ import annotations

import unittest
from dataclasses import FrozenInstanceError

from scripts.roadmap_progress import Count


class CountTest(unittest.TestCase):
    def test_boundary_zero_and_empty_fields(self) -> None:
        item = Count(key="", name="", done=0, total=0)
        self.assertEqual(item.key, "")
        self.assertEqual(item.name, "")
        self.assertEqual(item.done, 0)
        self.assertEqual(item.total, 0)

    def test_representative_non_boundary_fields_and_equality(self) -> None:
        first = Count(key="2", name="Coverage", done=54, total=56)
        same = Count(key="2", name="Coverage", done=54, total=56)
        different = Count(key="2", name="Coverage", done=55, total=56)
        self.assertEqual(first, same)
        self.assertEqual(hash(first), hash(same))
        self.assertNotEqual(first, different)

    def test_frozen_and_slotted_contract(self) -> None:
        item = Count(key="0", name="Ground truth", done=6, total=6)
        self.assertFalse(hasattr(item, "__dict__"))
        with self.assertRaises(FrozenInstanceError):
            item.done = 5  # type: ignore[misc]
        with self.assertRaises((AttributeError, TypeError)):
            item.extra = 1  # type: ignore[attr-defined]


if __name__ == "__main__":
    unittest.main()
