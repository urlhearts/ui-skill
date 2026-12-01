import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
sys.path.insert(0, str(SKILL_ROOT))

from regression_report import run_regression  # noqa: E402
from tests.common import make_spec  # noqa: E402
from tests.test_diversity_regression import CASES, brief_for  # noqa: E402

KNOWLEDGE_DIR = SKILL_ROOT / "knowledge"
PREPARE = SKILL_ROOT / "scripts" / "prepare.py"
RENDER = SKILL_ROOT / "scripts" / "render_artifacts.py"


def write_json(path, payload):
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run_cli(*args):
    proc = subprocess.run(
        [sys.executable, *map(str, args)],
        capture_output=True,
        text=True,
        cwd=str(SKILL_ROOT),
    )
    if proc.returncode != 0:
        raise AssertionError(f"command failed: {' '.join(map(str, args))}\n{proc.stdout}\n{proc.stderr}")
    return json.loads(proc.stdout)


def selected_family(bundle):
    directions = bundle["directions"]
    recommended = (bundle.get("selection") or {}).get("recommended_direction_id")
    chosen = next((item for item in directions if item["id"] == recommended), directions[0])
    return str(chosen.get("composition_family") or chosen.get("id"))


class PrepareHistoryWiringTests(unittest.TestCase):
    def test_cli_history_rebalances_recommendation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief_path = root / "brief.json"
            write_json(brief_path, brief_for("coffee", CASES["coffee"]))

            first = run_cli(PREPARE, "--brief", brief_path, "--out-dir", root / "default")
            self.assertIsNotNone(first["recommended_direction_id"])
            default_bundle = json.loads((root / "default" / "directions.json").read_text(encoding="utf-8"))
            default_family = selected_family(default_bundle)

            history = root / "history.json"
            write_json(
                history,
                {
                    "schema_version": 1,
                    "recent": [
                        {
                            "composition_family": default_family,
                            "brief_id": f"earlier-{index}",
                            "at": "2026-01-01T00:00:00+00:00",
                        }
                        for index in range(4)
                    ],
                },
            )
            second = run_cli(
                PREPARE,
                "--brief", brief_path,
                "--out-dir", root / "balanced",
                "--history", history,
            )
            self.assertEqual(second["history_path"], str(history))
            balanced_bundle = json.loads((root / "balanced" / "directions.json").read_text(encoding="utf-8"))
            self.assertNotEqual(selected_family(balanced_bundle), default_family)
            rotation = balanced_bundle["selection"]["recommendation"]["portfolio"]
            self.assertTrue(rotation["enabled"])
            self.assertGreater(len(rotation["viable_direction_ids"]), 1)


class RenderHistoryWiringTests(unittest.TestCase):
    def test_render_records_family_once_per_spec(self):
        spec = make_spec()
        family = spec["layout"]["composition"]["composition_family"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec_path = root / "design-spec.json"
            history = root / "history.json"
            write_json(spec_path, spec)
            for _ in range(2):
                run_cli(
                    RENDER,
                    "--spec", spec_path,
                    "--design", root / "DESIGN.md",
                    "--prompt", root / "prompt.md",
                    "--direction", root / "direction-selection.md",
                    "--history", history,
                )
            payload = json.loads(history.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["recent"]), 1)
            self.assertEqual(payload["recent"][0]["composition_family"], family)
            self.assertTrue(payload["recent"][0]["brief_id"])


class RegressionReportTests(unittest.TestCase):
    def test_history_run_balances_families_and_records_each_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            history = root / "history.json"
            briefs = [(name, brief_for(name, CASES[name])) for name in ("coffee", "ramen", "wine")]
            report = run_regression(
                briefs,
                knowledge_dir=KNOWLEDGE_DIR,
                out_dir=root / "runs",
                history_path=history,
                record=True,
            )
            summary = report["summary"]
            self.assertTrue(summary["gate"]["pass"], summary["gate"])
            self.assertEqual(summary["distinct_family_count"], 3)
            self.assertLessEqual(summary["dominant_family_share"], 0.5)
            payload = json.loads(history.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["recent"]), 3)

    def test_unchanged_batch_fails_the_diversity_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            briefs = [(f"copy-{index}", brief_for("wine", CASES["wine"])) for index in range(3)]
            report = run_regression(
                briefs,
                knowledge_dir=KNOWLEDGE_DIR,
                out_dir=root / "runs",
                history_path=None,
                record=False,
            )
            summary = report["summary"]
            self.assertFalse(summary["gate"]["pass"])
            self.assertGreater(summary["dominant_family_share"], 0.5)
            self.assertTrue(any("exceeds 50%" in reason for reason in summary["gate"]["reasons"]))


if __name__ == "__main__":
    unittest.main()
