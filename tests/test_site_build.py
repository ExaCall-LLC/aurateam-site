"""Tests for scripts/site_build.py. Run: python -m unittest discover -s tests"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import site_build as sb  # noqa: E402


def write(root: Path, files: dict) -> None:
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


EXPORTED = {
    "en/index.md": "# Docs\n\nIntro.\n\n[العربية](../ar/index.md)\n\n## Getting started\n\n- [Overview](overview.md)\n",
    "en/overview.md": "# Overview\n\nAuraTeam is a platform for agents. It does things.\n\n| a |\n",
    "en/sdk/index.md": "# SDK guide\n\nTwo SDKs exist.\n",
    "en/extra.md": "# Extra\n\nNot in the index page.\n",
    "ar/index.md": "# الوثائق\n\n[English](../en/index.md)\n",
    "openapi.json": '{"openapi": "3.1.0"}',
}
PAGES = {
    "en/ai-agent-quickstart.md": "# AI agent quickstart\n\nInstall the SDK.\n",
    "ar/ai-agent-quickstart.md": "# دليل البدء\n\nثبّت الحزمة.\n",
}


class SiteBuild(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        write(self.tmp / "exported", EXPORTED)
        write(self.tmp / "pages", PAGES)
        self.docs = self.tmp / "build/docs"
        self.site = self.tmp / "out"
        sb.assemble(self.docs, self.tmp / "exported", self.tmp / "pages")
        sb.ai_outputs(self.docs, self.site, self.tmp / "exported/openapi.json")

    def test_assemble_merges_exported_and_hand_written_pages(self):
        for rel in ("en/index.md", "en/ai-agent-quickstart.md", "ar/ai-agent-quickstart.md", "ar/index.md"):
            self.assertTrue((self.docs / rel).is_file(), rel)

    def test_assemble_points_language_links_at_the_site(self):
        self.assertIn("[العربية](/docs/ar/)", (self.docs / "en/index.md").read_text(encoding="utf-8"))
        self.assertIn("[English](/docs/)", (self.docs / "ar/index.md").read_text(encoding="utf-8"))

    def test_pages_override_exported_files_of_the_same_path(self):
        write(self.tmp / "pages", {"en/overview.md": "# Mine\n"})
        sb.assemble(self.docs, self.tmp / "exported", self.tmp / "pages")
        self.assertEqual((self.docs / "en/overview.md").read_text(encoding="utf-8"), "# Mine\n")

    def test_assemble_needs_the_export(self):
        with self.assertRaises(SystemExit):
            sb.assemble(self.tmp / "b2", self.tmp / "nothing", self.tmp / "pages")

    def test_a_raw_md_sits_next_to_every_page(self):
        self.assertTrue((self.site / "docs/overview.md").is_file())
        self.assertTrue((self.site / "docs/sdk/index.md").is_file())
        self.assertTrue((self.site / "docs/ai-agent-quickstart.md").is_file())
        self.assertTrue((self.site / "docs/ar/ai-agent-quickstart.md").is_file())

    def test_llms_txt_follows_the_llmstxt_format(self):
        lines = (self.site / "llms.txt").read_text(encoding="utf-8").split("\n")
        self.assertEqual(lines[0], "# AuraTeam")
        self.assertTrue(lines[2].startswith("> "))
        text = "\n".join(lines)
        self.assertIn("## Start here", text)
        self.assertIn("- [AI agent quickstart](https://aurateam.ai/docs/ai-agent-quickstart.md): Install the SDK.", text)
        self.assertIn("## Getting started", text)
        self.assertIn("- [Overview](https://aurateam.ai/docs/overview.md): AuraTeam is a platform for agents.", text)
        self.assertIn("## More", text)  # pages the index does not list
        self.assertIn("(https://aurateam.ai/docs/extra.md)", text)
        self.assertIn("## Optional", text)
        self.assertIn("(https://aurateam.ai/docs/ar/index.md)", text)
        self.assertIn("(https://aurateam.ai/openapi.json)", text)
        self.assertNotIn("](https://aurateam.ai/docs/index.md)\n\n## Getting", text)

    def test_every_llms_link_has_a_raw_file(self):
        import re

        text = (self.site / "llms.txt").read_text(encoding="utf-8")
        for rel in re.findall(r"\(https://aurateam\.ai/docs/([^)]+\.md)\)", text):
            self.assertTrue((self.site / "docs" / rel).is_file(), rel)

    def test_llms_full_has_every_english_page_and_no_arabic(self):
        text = (self.site / "llms-full.txt").read_text(encoding="utf-8")
        for rel in ("ai-agent-quickstart.md", "overview.md", "sdk/index.md", "extra.md", "index.md"):
            self.assertIn(f"Source: https://aurateam.ai/docs/{rel}\n", text)
        self.assertNotIn("دليل البدء", text)
        self.assertLess(text.index("ai-agent-quickstart.md"), text.index("overview.md"))

    def test_arabic_pages_without_a_translation_get_the_english_raw_md(self):
        self.assertEqual((self.site / "docs/ar/overview.md").read_text(encoding="utf-8"), (self.docs / "en/overview.md").read_text(encoding="utf-8"))
        self.assertTrue((self.site / "docs/ar/sdk/index.md").is_file())

    def test_verify_finds_a_page_without_a_raw_md(self):
        (self.site / "docs/overview").mkdir(parents=True)
        (self.site / "docs/overview/index.html").write_text("x")
        (self.site / "docs/ghost").mkdir()
        (self.site / "docs/ghost/index.html").write_text("x")
        (self.site / "docs/sdk").mkdir(exist_ok=True)
        (self.site / "docs/sdk/index.html").write_text("x")
        self.assertEqual(sb.verify(self.site), ["no raw .md for /docs/ghost/"])

    def test_openapi_is_copied(self):
        self.assertEqual((self.site / "openapi.json").read_text(), '{"openapi": "3.1.0"}')

    def test_summary_of(self):
        self.assertEqual(sb.summary_of("# T\n\n```\ncode\n```\n\n- list\n\n[Link text](x.md) is a very **bold** page. More."), "Link text is a very bold page.")
        self.assertEqual(sb.summary_of("# T\n"), "")


if __name__ == "__main__":
    unittest.main()
