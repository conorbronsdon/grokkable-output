from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "eval_harness", ROOT / "scripts" / "eval_harness.py"
)
assert SPEC and SPEC.loader
eval_harness = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(eval_harness)


class EvalHarnessTests(unittest.TestCase):
    def summary_args(self, runs: Path) -> argparse.Namespace:
        return argparse.Namespace(
            suite=ROOT / "evals" / "v2" / "evals.json",
            runs=runs,
            # The archived run pins the v0.3.1 text, not the current skill.
            skill=runs / "skill-v0.3.1.md",
            trials=3,
            output=None,
            require_adjudication=True,
        )

    def test_public_v2_suite_is_valid(self) -> None:
        suite = eval_harness.validate_suite(ROOT / "evals" / "v2" / "evals.json")
        self.assertEqual("grokkable-output-v2", suite["suite_id"])
        self.assertEqual(4, len(suite["scenarios"]))
        self.assertEqual(
            {"write", "review_rewrite"},
            {scenario["mode"] for scenario in suite["scenarios"]},
        )

    def test_duplicate_expectation_id_fails_closed(self) -> None:
        source = json.loads((ROOT / "evals" / "v2" / "evals.json").read_text())
        source["scenarios"][0]["expectations"].append(
            dict(source["scenarios"][0]["expectations"][0])
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = root / "fixture.md"
            fixture.write_text("fixture", encoding="utf-8")
            for scenario in source["scenarios"]:
                scenario["fixture"] = "fixture.md"
            suite = root / "evals.json"
            suite.write_text(json.dumps(source), encoding="utf-8")
            with self.assertRaisesRegex(eval_harness.HarnessError, "repeats"):
                eval_harness.validate_suite(suite)

    def test_prompts_isolate_skill_and_baseline_conditions(self) -> None:
        suite_path = ROOT / "evals" / "v2" / "evals.json"
        scenario = eval_harness.validate_suite(suite_path)["scenarios"][0]
        skill = "UNIQUE SKILL CONTENT"
        with_skill = eval_harness.generation_prompt(
            suite_path, scenario, "with_skill", skill
        )
        baseline = eval_harness.generation_prompt(
            suite_path, scenario, "without_skill", skill
        )
        self.assertIn(skill, with_skill)
        self.assertNotIn(skill, baseline)
        self.assertIn("baseline condition", baseline)

    def test_claude_output_requires_nonempty_result(self) -> None:
        with self.assertRaises(eval_harness.HarnessError):
            eval_harness.parse_claude_output('{"result":""}')
        reply, payload = eval_harness.parse_claude_output(
            '{"result":"A result","is_error":false}'
        )
        self.assertEqual("A result\n", reply)
        self.assertFalse(payload["is_error"])

    def test_grader_json_extraction_ignores_session_prefix(self) -> None:
        value = eval_harness.extract_json_object(
            'session_id: abc\n{"expectations": []}\n'
        )
        self.assertEqual([], value["expectations"])

    def test_hermes_session_pattern_accepts_stderr_shape(self) -> None:
        stream = '{"expectations": []}\n\nsession_id: 20260828_123456_abcdef\n'
        match = eval_harness.re.search(r"session_id:\s*(\S+)", stream)
        self.assertIsNotNone(match)
        self.assertEqual("20260828_123456_abcdef", match.group(1))

    def test_grader_must_return_exact_expectation_order(self) -> None:
        suite = eval_harness.validate_suite(ROOT / "evals" / "v2" / "evals.json")
        scenario = suite["scenarios"][0]
        reversed_items = [
            {"id": item["id"], "passed": True, "evidence": "evidence"}
            for item in reversed(scenario["expectations"])
        ]
        with self.assertRaisesRegex(eval_harness.HarnessError, "ids differ"):
            eval_harness.validate_grading(
                {"expectations": reversed_items}, scenario
            )

    def test_public_summary_is_complete_and_applies_verified_overrides(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            eval_harness.summarize_cells(
                self.summary_args(ROOT / "evals" / "runs" / "validation-v2-sonnet5")
            )
        summary = json.loads(output.getvalue())
        self.assertTrue(summary["complete"])
        self.assertEqual(11, summary["adjudication_corrections"])
        self.assertEqual(1, summary["primary_verification_corrections"])
        nonexpert = next(
            cell
            for cell in summary["cells"]
            if cell["scenario"] == "nonexpert-audit"
            and cell["config"] == "with_skill"
        )
        self.assertAlmostEqual(29 / 30, nonexpert["mean_pass_rate"])

    def test_v3_suite_is_valid_and_extends_v2(self) -> None:
        v2 = eval_harness.validate_suite(ROOT / "evals" / "v2" / "evals.json")
        v3 = eval_harness.validate_suite(ROOT / "evals" / "v3" / "evals.json")
        self.assertEqual(v2["scenarios"], v3["scenarios"][:4])
        self.assertEqual(10, len(v3["scenarios"]))

    def test_published_comparison_table_matches_archived_replies(self) -> None:
        suite = eval_harness.validate_suite(ROOT / "evals" / "v3" / "evals.json")
        scenarios = {item["name"]: item for item in suite["scenarios"]}
        archive = ROOT / "evals" / "runs" / "v0.6.0-comparison" / "replies.jsonl"
        cells: dict[tuple[str, str], list[dict]] = {}
        for line in archive.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            words = len(eval_harness.WORD_RE.findall(row["reply"]))
            self.assertEqual(words, row["words"])
            cells.setdefault((row["model"], row["config"]), []).append(row)
        self.assertEqual(9, len(cells))

        readme = (ROOT / "README.md").read_text(encoding="utf-8").replace("**", "")
        results = (ROOT / "evals" / "RESULTS.md").read_text(encoding="utf-8")
        for (_, config), rows in cells.items():
            total = sum(len(scenarios[r["scenario"]]["expectations"]) for r in rows)

            def passed(grader: str) -> str:
                if any(grader not in r["grades"] for r in rows):
                    return "not run"
                failed = sum(len(r["grades"][grader]["failed"]) for r in rows)
                return f"{total - failed}/{total}"

            over = sum(r["words"] > scenarios[r["scenario"]]["max_words"] for r in rows)
            mean = round(sum(r["words"] for r in rows) / len(rows))
            tail = f"{over}/{len(rows)} | {mean} |"
            label = config.replace("_", " ")
            opus, sonnet = passed("claude-opus-5-6"), passed("claude-sonnet-5-6")
            self.assertIn(f"| {label} | {opus} | {tail}", readme)
            self.assertIn(f"| {label} | {opus} | {sonnet} | {tail}", results)

    def test_rule_candidate_tables_match_archived_replies(self) -> None:
        v3 = ROOT / "evals" / "v3"
        targets = eval_harness.validate_suite(v3 / "rule-candidates.json")["scenarios"]
        others = eval_harness.validate_suite(v3 / "evals.json")["scenarios"]
        scenarios = {item["name"]: item for item in targets + others}
        archive = ROOT / "evals" / "runs" / "v0.6.0-rule-candidates" / "replies.jsonl"
        rows = [json.loads(x) for x in archive.read_text(encoding="utf-8").splitlines()]
        results = (ROOT / "evals" / "RESULTS.md").read_text(encoding="utf-8")
        configs = ("v0.6.0", "source-test", "whole-reply-limit")
        limits = {"review-rewrite-250", "export-review-200"}
        groups = (
            {"cloud-savings", "email-delivery"},
            limits,
            {item["name"] for item in others},
        )
        for names in groups:
            for grader in ("claude-opus-5-6", "claude-sonnet-5-6"):
                cells = []
                for config in configs:
                    chosen = [
                        r
                        for r in rows
                        if r["stage"] == 1
                        and r["config"] == config
                        and r["scenario"] in names
                    ]
                    failed = sum(len(r["grades"][grader]["failed"]) for r in chosen)
                    total = sum(
                        len(scenarios[r["scenario"]]["expectations"]) for r in chosen
                    )
                    cells.append(f"{failed}/{total}")
                self.assertIn(" | ".join(cells) + " |", results)

        def over(stage: int, config: str) -> str:
            chosen = [
                r
                for r in rows
                if r["stage"] == stage
                and r["config"] == config
                and r["scenario"] in limits
            ]
            count = sum(
                len(r["reply"].split()) > scenarios[r["scenario"]]["max_words"]
                for r in chosen
            )
            return f"{count}/{len(chosen)}"

        first = [over(1, config) for config in ("v0.6.0", "whole-reply-limit")]
        second = [
            over(2, config)
            for config in ("v0.6.0", "whole-reply-limit", "whole-reply-limit-90pct")
        ]
        self.assertIn("| 1 | " + " | ".join(first) + " | not run |", results)
        self.assertIn(
            "| 2, fresh replies | " + " | ".join(second) + " |", results
        )

    def test_summary_rejects_mutated_word_count(self) -> None:
        source = ROOT / "evals" / "runs" / "validation-v2-sonnet5"
        with tempfile.TemporaryDirectory() as directory:
            runs = Path(directory) / "runs"
            shutil.copytree(source, runs)
            grading_path = (
                runs / "debug-report" / "with_skill" / "trial-1" / "grading.json"
            )
            grading = json.loads(grading_path.read_text(encoding="utf-8"))
            grading["execution_metrics"]["output_words"] += 1
            grading_path.write_text(json.dumps(grading), encoding="utf-8")
            with self.assertRaisesRegex(eval_harness.HarnessError, "word count"):
                with contextlib.redirect_stdout(io.StringIO()):
                    eval_harness.summarize_cells(self.summary_args(runs))


if __name__ == "__main__":
    unittest.main()
