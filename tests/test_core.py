import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from labelgapmosaic import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"
GOOD = json.loads((ROOT / "clean.json").read_text(encoding="utf-8"))
BAD = json.loads((ROOT / "flagged.json").read_text(encoding="utf-8"))


class AcceptanceTest(unittest.TestCase):
    def test_positive(self):
        self.assertTrue(analyze(GOOD, ROOT)["ok"])

    def test_negative(self):
        self.assertFalse(analyze(BAD, ROOT)["ok"])

    def test_deterministic(self):
        self.assertEqual(analyze(GOOD, ROOT), analyze(GOOD, ROOT))

    def test_cli_positive_negative(self):
        for name, code in [("clean", 0), ("flagged", 1)]:
            with self.subTest(name=name):
                p = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "labelgapmosaic",
                        str(ROOT / (name + ".json")),
                        "--json",
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(p.returncode, code, p.stderr)
                self.assertEqual(json.loads(p.stdout), analyze(GOOD if code == 0 else BAD, ROOT))

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            p.write_text('{"x":1,"x":2}', encoding="utf-8")
            r = subprocess.run(
                [sys.executable, "-m", "labelgapmosaic", str(p), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 2)
            self.assertIn("duplicate JSON key", r.stderr)

    def test_absent_group(self):
        r = analyze(BAD, ROOT)["details"]["groups"]
        self.assertIsNone(next(x for x in r if x["group"] == "coast")["coverage"])

    def test_underlabelled(self):
        r = analyze(BAD, ROOT)["details"]["groups"]
        self.assertIn("underlabelled", next(x for x in r if x["group"] == "urban")["flags"])

    def test_unexpected(self):
        self.assertFalse(
            analyze({"expected_groups": [], "records": [{"group": "new", "labeled": True}]}, ROOT)[
                "ok"
            ]
        )

    def test_exact_floor(self):
        self.assertTrue(
            analyze(
                {
                    "expected_groups": ["g"],
                    "records": [{"group": "g", "labeled": True}, {"group": "g", "labeled": False}],
                    "min_coverage": 0.5,
                },
                ROOT,
            )["ok"]
        )
