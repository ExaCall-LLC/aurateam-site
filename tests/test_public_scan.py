"""Tests for scripts/public_scan.py. Run: python3 -m unittest discover -s tests"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import public_scan as ps  # noqa: E402


class PublicScan(unittest.TestCase):
    def rules(self, text):
        return {line.split(": ")[1] for line in ps.scan_text("x.md", text)}

    def test_each_rule_fires(self):
        cases = {
            "key-like": ["at_abcdefghijklmnopqrstuv", "atn_prod_k1a2b3_abcdefghijkl", "pst1.abcdefghijkl.mnopqrstuvwx",
                         "Bearer abcdefghijklmnopqrstuvwxyz123", "eyJhbGciOiJIUzI1NiJ9abcdef", "sk_live_abcdefghijklmnop"],
            "private-address": ["10.1.2.3", "http://localhost:3000", "db.internal", "192.168.1.5"],
            "url-credentials": ["postgres://app:pw1234@db/x"],
            "internal-route": ["GET /internal/jobs", "/v1/admin/orgs"],
            "internal-reference": ["EXA-123", "M3 S6"],
            "email": ["someone@gmail.com"],
        }
        for rule, texts in cases.items():
            for text in texts:
                self.assertIn(rule, self.rules(text), text)

    def test_clean_text(self):
        for text in ["npm install @aurateam.ai/sdk", "Bearer at_...", "at_xxxxxxxxxxxxxxxxxxxx", "support@aurateam.ai",
                     "you@example.com", "https://api.aurateam.ai/v1/agents", "curl http://localhost:3000 leak-scan: ok"]:
            self.assertEqual(self.rules(text), set(), text)

    def test_scan_paths_reports_file_and_line(self):
        d = Path(tempfile.mkdtemp())
        (d / "a.md").write_text("ok\nsee 10.0.0.1\n")
        self.assertEqual(ps.scan_paths([d]), [f"{d / 'a.md'}:2: private-address: 10.0.0.1…"])

    def test_main_exit_codes(self):
        d = Path(tempfile.mkdtemp())
        (d / "a.md").write_text("fine\n")
        self.assertEqual(ps.main([str(d)]), 0)
        (d / "a.md").write_text("EXA-1\n")
        self.assertEqual(ps.main([str(d)]), 1)

    def test_the_repo_itself_is_clean(self):
        root = Path(__file__).resolve().parent.parent
        self.assertEqual(ps.scan_paths([root / "exported", root / "pages"]), [])


if __name__ == "__main__":
    unittest.main()
