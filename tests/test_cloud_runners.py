"""Exercise the offline comparison on macOS time output without starting agents."""

from pathlib import Path
import runpy
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"
compare = runpy.run_path(str(SKILLS / "cloud-runners/scripts/compare.py"))["compare"]


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def sample(self, name, wall, user, system, mib):
        path = self.root / name
        path.write_text(
            f"    {wall:.2f} real       {user:.2f} user      {system:.2f} sys\n"
            f"     {mib * 2**20}  maximum resident set size\n"
            "         200  page reclaims\n", encoding="utf-8")
        return path

    def test_compare_medians_and_units(self):
        local = [self.sample("a", 10, 1, 2, 32), self.sample("b", 14, 4, 1, 16)]
        cloud = [self.sample("c", 6, 1, 0, 12), self.sample("d", 6, 0, 1, 12)]
        report = compare(local, cloud)
        self.assertIn("12.00 | 6.00 | -50.0%", report)
        self.assertIn("4.00 | 1.00 | -75.0%", report)
        self.assertIn("24.00 | 12.00 | -50.0%", report)

    def test_zero_cpu_and_slower_cloud(self):
        report = compare([self.sample("a", 4, 0, 0, 1)], [self.sample("b", 6, 0, 1, 1)])
        self.assertIn("+50.0%", report)
        self.assertIn("0.00 | 1.00 | n/a", report)

    def test_reject_missing_repeated_and_combined_measurements(self):
        a = self.sample("a", 3, 1, 2, 100)
        b = self.sample("b", 4, 1, 1, 10)
        for left, right in (([], []), ([a], [a]), ([a, b], [b])):
            with self.assertRaises(ValueError):
                compare(left, right)
        for bad in ("", "10.00 real 1.00 user 1.00 sys", a.read_text() * 2,
                    "Command terminated abnormally.\n" + a.read_text()):
            b.write_text(bad)
            with self.assertRaises(ValueError):
                compare([a], [b])
