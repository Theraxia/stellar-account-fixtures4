#!/usr/bin/env python3
"""Pin --report output when a fixture cannot be parsed or is missing a file.

validate.py returns early in validate_fixture when a fixture is missing a required file,
when fixture.toml cannot be parsed, or when account.json is not a JSON object. With
--report, each such fixture still emits one report line carrying REPORT_UNREADABLE so
stdout never silently drops a fixture directory and remains distinguishable from an
empty shape set.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

import validate  # noqa: E402

VALIDATE = REPO_ROOT / "validate.py"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"


def valid_account_id(seed_byte: int = 0) -> str:
    body = bytes([validate.VERSION_ACCOUNT]) + bytes((seed_byte + i) % 256 for i in range(32))
    raw = body + validate.crc16_xmodm(body).to_bytes(2, "little")
    bits = int.from_bytes(raw, "big")
    return "".join(ALPHABET[(bits >> (5 * (55 - index))) & 0x1F] for index in range(56))


def write_root_public(corpus_dir: Path) -> None:
    document = json.dumps({"network_passphrase": validate.NETWORKS["public"][1]}) + "\n"
    path = corpus_dir / "root-public.json"
    path.write_bytes(document.encode())
    digest = hashlib.sha256(document.encode()).hexdigest()
    (corpus_dir / "root-public.toml").write_bytes(
        (
            'url = "https://horizon.stellar.org/"\n'
            'captured_at = "2026-11-25T00:00:00Z"\n'
            f'sha256 = "{digest}"\n'
        ).encode()
    )


def write_valid_synthetic(fixtures_dir: Path, fixture_id: str) -> str:
    account_id = valid_account_id(1)
    account: dict[str, object] = {
        "account_id": account_id,
        "sequence": "1",
        "balances": [],
        "signers": [{"key": account_id, "weight": 1}],
        "thresholds": {"low_threshold": 0, "med_threshold": 0, "high_threshold": 0},
        "flags": {},
    }
    directory = fixtures_dir / fixture_id
    directory.mkdir(parents=True)
    (directory / "account.json").write_bytes(
        (json.dumps(account, indent=2, sort_keys=True) + "\n").encode()
    )
    shapes = sorted(validate.shapes_of(account))
    labels = "".join(f'  "{label}",\n' for label in shapes)
    (directory / "fixture.toml").write_bytes(
        (
            "schema_version = 1\n"
            f'id = "{fixture_id}"\n'
            'kind = "synthetic"\n'
            'scenario = "synthetic: valid fixture beside a broken one"\n'
            f'account_id = "{account_id}"\n'
            'network = "public"\n'
            "shape = [\n"
            f"{labels}"
            "]\n"
        ).encode()
    )
    return f"fixtures/{fixture_id}: {', '.join(shapes)}"


class ValidateReportIncompleteTest(unittest.TestCase):
    def stage_corpus(self) -> tuple[Path, str]:
        stage = tempfile.TemporaryDirectory(prefix="report-incomplete-test-")
        self.addCleanup(stage.cleanup)
        root = Path(stage.name) / "corpus"
        (root / "corpus").mkdir(parents=True)
        write_root_public(root / "corpus")
        valid_line = write_valid_synthetic(root / "fixtures", "alpha-valid")
        return root, valid_line

    def test_missing_file_is_reported_as_unreadable(self) -> None:
        root, valid_line = self.stage_corpus()
        broken = root / "fixtures" / "beta-missing"
        broken.mkdir(parents=True)
        (broken / "account.json").write_bytes(b"{}\n")

        problems, report = validate.validate(root, report=True)

        self.assertEqual(
            report,
            [valid_line, f"fixtures/beta-missing: {validate.REPORT_UNREADABLE}"],
        )
        self.assertTrue(
            any("fixtures/beta-missing: missing file(s): fixture.toml" in p for p in problems)
        )

    def test_unparseable_sidecar_is_reported_as_unreadable(self) -> None:
        root, valid_line = self.stage_corpus()
        broken = root / "fixtures" / "beta-bad-toml"
        broken.mkdir(parents=True)
        (broken / "account.json").write_bytes(b"{}\n")
        (broken / "fixture.toml").write_bytes(b"schema_version = [unterminated\n")

        problems, report = validate.validate(root, report=True)

        self.assertEqual(
            report,
            [valid_line, f"fixtures/beta-bad-toml: {validate.REPORT_UNREADABLE}"],
        )
        self.assertTrue(any("sidecar is not valid TOML" in p for p in problems))

    def test_invalid_json_account_is_reported_as_unreadable(self) -> None:
        root, valid_line = self.stage_corpus()
        write_valid_synthetic(root / "fixtures", "beta-bad-json")
        (root / "fixtures" / "beta-bad-json" / "account.json").write_bytes(b"{not json\n")

        problems, report = validate.validate(root, report=True)

        self.assertEqual(
            report,
            [valid_line, f"fixtures/beta-bad-json: {validate.REPORT_UNREADABLE}"],
        )
        self.assertTrue(any("account.json is not JSON" in p for p in problems))

    def test_non_object_json_account_is_reported_as_unreadable(self) -> None:
        root, valid_line = self.stage_corpus()
        write_valid_synthetic(root / "fixtures", "beta-list-json")
        (root / "fixtures" / "beta-list-json" / "account.json").write_bytes(b"[]\n")

        problems, report = validate.validate(root, report=True)

        self.assertEqual(
            report,
            [valid_line, f"fixtures/beta-list-json: {validate.REPORT_UNREADABLE}"],
        )
        self.assertTrue(any("account.json is not an object" in p for p in problems))

    def test_unreadable_marker_is_distinct_from_empty_shape_set_and_labels(self) -> None:
        empty_line = "fixtures/beta-bad-json: "
        unreadable_line = f"fixtures/beta-bad-json: {validate.REPORT_UNREADABLE}"
        self.assertNotEqual(unreadable_line, empty_line)
        self.assertNotRegex(validate.REPORT_UNREADABLE, r"^[a-z]+(_[a-z]+)*$")

    def test_cli_report_keeps_both_lines_on_stdout_and_exits_one(self) -> None:
        root, valid_line = self.stage_corpus()
        broken = root / "fixtures" / "beta-bad-json"
        write_valid_synthetic(root / "fixtures", "beta-bad-json")
        (broken / "account.json").write_bytes(b"{not json\n")

        result = subprocess.run(
            [sys.executable, str(VALIDATE), "--root", str(root), "--report"],
            capture_output=True,
            text=True,
            check=False,
        )

        unreadable_line = f"fixtures/beta-bad-json: {validate.REPORT_UNREADABLE}"
        self.assertEqual(result.returncode, 1)
        header = validate.report_header(root, [valid_line, unreadable_line])
        self.assertEqual(
            result.stdout.splitlines(),
            [header, valid_line, unreadable_line],
        )
        self.assertIn("fixtures/beta-bad-json: account.json is not JSON", result.stderr)
        self.assertNotIn("Traceback (most recent call last)", result.stdout)
        self.assertNotIn("Traceback (most recent call last)", result.stderr)


if __name__ == "__main__":
    unittest.main()
