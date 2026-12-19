import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
FIRST = {"screen":"Cart","control":"review","intended":"Review your order",
         "baseline":"Review your order","large":"Review your order"}

class CliTest(unittest.TestCase):
    def run_fixture(self, data):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "fixture.json"
            p.write_text(data if isinstance(data, str) else json.dumps(data))
            return subprocess.run([sys.executable, str(ROOT/"main.py"), str(p)],
                                  capture_output=True, text=True, timeout=5)

    def test_demo(self):
        r = self.run_fixture((ROOT/"demo.json").read_text())
        self.assertEqual(r.returncode, 1)
        v = json.loads(r.stdout)
        self.assertEqual((v["ready"], v["held"]), (1, 4))
        self.assertEqual([o["large"] for o in v["observations"]],
                         ["match", "truncated", "not_visible", "missing_evidence", "different"])
        self.assertEqual(v["observations"][-1]["verdict"], "BASELINE_ISSUE")

    def test_wrap(self):
        r = self.run_fixture([dict(FIRST, large="Review your\norder")])
        self.assertEqual(r.returncode, 0)

    def test_unrelated_prefix(self):
        r = self.run_fixture([dict(FIRST, large="Go…")])
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads(r.stdout)["observations"][0]["large"], "different")

    def test_literal_ellipsis(self):
        r = self.run_fixture([dict(FIRST, intended="Loading…", baseline="Loading…", large="Loading…")])
        self.assertEqual(r.returncode, 0)

    def test_missing_control(self):
        r = self.run_fixture([dict(FIRST, baseline=None, large="Review…")])
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads(r.stdout)["observations"][0]["verdict"], "NEEDS_EVIDENCE")

    def test_two_screens(self):
        r = self.run_fixture([FIRST, dict(FIRST, screen="Checkout")])
        self.assertEqual(r.returncode, 0)

    def test_malformed(self):
        for data in ("[", "[]" , "{}", "[NaN]", '{"x":{"k":1,"k":2}}',
                     "["*2000+"]"*2000, [FIRST, dict(FIRST, screen="Cart ")],
                     [dict(FIRST, large=True)]):
            with self.subTest(data=str(data)[:35]):
                r = self.run_fixture(data)
                self.assertEqual(r.returncode, 2)
                self.assertNotIn("Traceback", r.stderr)

if __name__ == "__main__":
    unittest.main()
