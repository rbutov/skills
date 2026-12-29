"""Replay CI timelines without credentials, network calls or host-specific paths."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/ci-triage/scripts/job_times.py"
summarize = runpy.run_path(str(SCRIPT))["summarize"]


def job(number, name, created, started, completed, state="success"):
    def stamp(seconds):
        return None if seconds is None else f"2026-01-01T00:00:{seconds:02d}Z"
    return dict(id=number, name=name, created_at=stamp(created), started_at=stamp(started),
                completed_at=stamp(completed), conclusion=state, run_id=1, run_attempt=1)


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.build = job(1, "build", 0, 2, 25)
        self.test = job(2, "test", 0, 3, 30)
        self.gate = job(3, "gate", 1, 35, 40)
        self.data = {"jobs": [self.build, self.test, self.gate]}

    def test_parallel_span_and_gate(self):
        report = summarize(self.data, "gate", ["build", "test"])
        self.assertEqual(report["job_span_s"], 40)
        self.assertEqual(report["after_prerequisites_s"], 5)
        self.assertEqual(report["jobs"][2]["before_start_s"], 34)
        self.assertEqual(report["jobs"][1]["in_job_s"], 27)

    def test_late_gate_creation_and_unrelated_job(self):
        self.gate["created_at"] = "2026-01-01T01:00:32+01:00"
        self.data["jobs"].append(job(4, "optional", 0, 20, 55))
        self.assertEqual(summarize(self.data, "gate", ["test"])["after_prerequisites_s"], 3)

    def test_missing_timing_is_unknown(self):
        self.gate.update(started_at=None, completed_at=None, conclusion=None, status="queued")
        report = summarize(self.data, "gate", ["test"])
        self.assertIsNone(report["after_prerequisites_s"])
        self.assertIsNone(report["job_span_s"])
        self.assertIsNone(report["jobs"][2]["in_job_s"])

    def test_skips_and_cancellations(self):
        self.build.update(conclusion="skipped", completed_at=None)
        self.test.update(conclusion="cancelled")
        report = summarize(self.data, "gate", ["build", "test"])
        self.assertIsNone(report["after_prerequisites_s"])
        self.assertIsNone(report["jobs"][0]["before_start_s"])
        self.assertEqual(report["jobs"][1]["state"], "cancelled")

    def test_unknown_and_ambiguous_dependencies(self):
        with self.assertRaises(ValueError):
            summarize(self.data, "gate", ["missing"])
        self.build["name"] = "test"
        with self.assertRaises(ValueError):
            summarize(self.data, "gate", ["test"])

    def test_reject_unreliable_inputs(self):
        for bad in [self.build, dict(self.test, run_attempt=2), dict(self.test, run_id=2),
                    job(4, "early", 10, 2, 20), job(4, "late", 0, 30, 25)]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                summarize({"jobs": [self.build, bad]})
        with self.assertRaises(ValueError):
            summarize(dict(self.data, total_count=4))
        with self.assertRaises(ValueError):
            summarize([])

    def test_paginated_cli(self):
        pages = [{"jobs": [self.build], "total_count": 2}, {"jobs": [self.gate], "total_count": 2}]
        command = [sys.executable, str(SCRIPT), "--gate", "gate", "--needs", "build"]
        call = subprocess.run(command, input=json.dumps(pages), text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(call.stdout)["after_prerequisites_s"], 10)


if __name__ == "__main__":
    unittest.main()
