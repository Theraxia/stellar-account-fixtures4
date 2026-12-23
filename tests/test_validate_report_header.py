#!/usr/bin/env python3
"""Pin the validate.py --report header line and counts (issue #212)."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import validate  # noqa: E402

VALIDATE = REPO_ROOT / "validate.py"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"


def generate_account_id(seed_byte: int) -> str:
    body = bytes([validate.VERSION_ACCOUNT]) + bytes([seed_byte] * 32)
    raw = body + validate.crc16_xmodm(body).to_bytes(2, "little")
    bits = int.from_bytes(raw, "big")
    return "".join(ALPHABET[(bits >> (5 * (55 - index))) & 0x1F] for index in range(56))


def write_root_public(corpus_dir: Path) -> None:
    document = json.dumps({"network_passphrase": validate.NETWORKS["public"][1]}) + "\n"
    path = corpus_dir / "root-public.json"
    path.write_text(document, encoding="utf-8")
    digest = hashlib.sha256(document.encode("utf-8")).hexdigest()
    (corpus_dir / "root-public.toml").write_text(
        'url = "https://horizon.stellar.org/"\n'
        'captured_at = "2026-11-25T00:00:00Z"\n'
        f'sha256 = "{digest}"\n',
        encoding="utf-8",
    )


def write_synthetic_fixture(root: Path, name: str, account: dict[str, object]) -> list[str]:
    fixture_dir = root / "fixtures" / name
    fixture_dir.mkdir(parents=True, exist_ok=True)
    (fixture_dir / "account.json").write_text(
        json.dumps(account, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    derived = sorted(validate.shapes_of(account))
    labels = "".join(f'  "{label}",\n' for label in derived)
    (fixture_dir / "fixture.toml").write_text(
        "schema_version = 1\n"
        f'id = "{name}"\n'
        'kind = "synthetic"\n'
        'scenario = "synthetic: temporary fixture for report header test"\n'
        f'account_id = "{account["account_id"]}"\n'
        'network = "public"\n'
        "shape = [\n"
        f"{labels}"
        "]\n",
        encoding="utf-8",
    )
    return derived


class TestValidateReportHeader(unittest.TestCase):
    def setUp(self) -> None:
        self.stage = tempfile.TemporaryDirectory(prefix="report-header-test-")
        self.addCleanup(self.stage.cleanup)
        self.root = Path(self.stage.name) / "two-fixture-corpus"
        (self.root / "corpus").mkdir(parents=True)
        write_root_public(self.root / "corpus")

        first_id = generate_account_id(1)
        second_id = generate_account_id(2)
        second_signer = generate_account_id(3)

        self.alpha_labels = write_synthetic_fixture(
            self.root,
            "alpha-plain",
            {
                "account_id": first_id,
                "sequence": "1",
                "balances": [{"asset_type": "native", "balance": "10.0000000"}],
                "signers": [{"key": first_id, "weight": 1}],
                "thresholds": {"low_threshold": 0, "med_threshold": 0, "high_threshold": 0},
                "flags": {},
            },
        )
        self.bravo_labels = write_synthetic_fixture(
            self.root,
            "bravo-domain",
            {
                "account_id": second_id,
                "sequence": "2",
                "home_domain": "example.org",
                "balances": [{"asset_type": "native", "balance": "20.0000000"}],
                "signers": [
                    {"key": second_id, "weight": 1},
                    {"key": second_signer, "weight": 1},
                ],
                "thresholds": {"low_threshold": 1, "med_threshold": 2, "high_threshold": 2},
                "flags": {"auth_required": True},
            },
        )

    def test_two_fixture_corpus_prints_header_and_counts_on_stdout(self) -> None:
        result = subprocess.run(
            [sys.executable, str(VALIDATE), "--root", str(self.root), "--report"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        lines = result.stdout.splitlines()
        distinct_labels = set(self.alpha_labels) | set(self.bravo_labels)
        expected_header = (
            f"validate: report for {self.root.resolve()} "
            f"(2 fixtures, {len(distinct_labels)} labels)"
        )
        self.assertEqual(lines[0], expected_header)
        self.assertEqual(lines[1], f"fixtures/alpha-plain: {', '.join(self.alpha_labels)}")
        self.assertEqual(lines[2], f"fixtures/bravo-domain: {', '.join(self.bravo_labels)}")
        self.assertEqual(lines[3], "validate: corpus agrees with itself")
        self.assertEqual(len(lines), 4)

    def test_without_report_flag_omits_header(self) -> None:
        result = subprocess.run(
            [sys.executable, str(VALIDATE), "--root", str(self.root)],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout, "validate: corpus agrees with itself\n")

    def test_report_header_handles_singular_and_empty_boundaries(self) -> None:
        resolved = self.root.resolve()
        self.assertEqual(
            validate.report_header(resolved, []),
            f"validate: report for {resolved} (0 fixtures, 0 labels)",
        )
        self.assertEqual(
            validate.report_header(resolved, ["fixtures/one: single_signer"]),
            f"validate: report for {resolved} (1 fixture, 1 label)",
        )

    def test_shipped_corpus_report_starts_with_header(self) -> None:
        result = subprocess.run(
            [sys.executable, str(VALIDATE), "--report"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        lines = result.stdout.splitlines()
        fixture_rows = [line for line in lines if line.startswith("fixtures/")]
        distinct_labels: set[str] = set()
        for row in fixture_rows:
            distinct_labels.update(row.split(": ", 1)[1].split(", "))
        expected_header = (
            f"validate: report for {REPO_ROOT.resolve()} "
            f"({len(fixture_rows)} fixtures, {len(distinct_labels)} labels)"
        )
        self.assertEqual(lines[0], expected_header)
        self.assertEqual(lines[-1], "validate: corpus agrees with itself")


if __name__ == "__main__":
    unittest.main()
