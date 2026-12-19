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


class HostAndTheme(unittest.TestCase):
    def test_old_host_links_to_files_of_this_site_are_rewritten(self):
        text = "[spec](https://aurateam.ai/openapi.json) [d](https://aurateam.ai/docs/x/) [home](https://aurateam.ai)"
        out = sb.to_new_host(text)
        self.assertIn("(https://platform.aurateam.ai/openapi.json)", out)
        self.assertIn("(https://platform.aurateam.ai/docs/x/)", out)
        self.assertIn("[home](https://aurateam.ai)", out)  # the marketing site keeps its host

    def test_dark_tokens_are_rekeyed_for_material(self):
        css = ':root { --a: 1; }\n:root[data-theme="dark"] {\n  --a: 2;\n}\n'
        out = sb.dark_for_material(css)
        self.assertIn('body[data-md-color-scheme="slate"] {\n  --a: 2;\n}', out)
        with self.assertRaises(SystemExit):
            sb.dark_for_material(":root { --a: 1; }")

    def test_the_real_tokens_have_a_dark_block(self):
        root = Path(__file__).resolve().parent.parent
        self.assertIn("slate", sb.dark_for_material((root / "static/tokens.css").read_text(encoding="utf-8")))


class Sitemap(unittest.TestCase):
    def test_sitemap_lists_landing_and_docs_pages_on_the_public_host(self):
        site = Path(tempfile.mkdtemp())
        write(site, {"docs/index.html": "", "docs/sdk/typescript/index.html": "", "docs/ar/index.html": "", "docs/assets/x/index.html": "", "docs/search/index.html": ""})
        xml = sb.sitemap(site)
        for u in ("/", "/ar/", "/signup/", "/ar/signup/", "/docs/", "/docs/sdk/typescript/", "/docs/ar/"):
            self.assertIn(f"<loc>https://platform.aurateam.ai{u}</loc>", xml)
        self.assertNotIn("/docs/assets/", xml)
        self.assertNotIn("/docs/search/", xml)
        self.assertNotIn("<loc>https://aurateam.ai", xml)


class SiteBuild(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        write(self.tmp / "exported", EXPORTED)
        write(self.tmp / "pages", PAGES)
        self.docs = self.tmp / "build/docs"
        self.site = self.tmp / "out"
        sb.assemble(self.docs, self.tmp / "exported", self.tmp / "pages")
        sb.ai_outputs(self.docs, self.site, self.tmp / "exported/openapi.json", self.tmp / "pages/descriptions.json")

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
        self.assertIn("- [AI agent quickstart](https://platform.aurateam.ai/docs/ai-agent-quickstart.md): Install the SDK.", text)
        self.assertIn("## Getting started", text)
        self.assertIn("- [Overview](https://platform.aurateam.ai/docs/overview.md): AuraTeam is a platform for agents.", text)
        self.assertIn("## More", text)  # pages the index does not list
        self.assertIn("(https://platform.aurateam.ai/docs/extra.md)", text)
        self.assertIn("## Optional", text)
        self.assertIn("(https://platform.aurateam.ai/docs/ar/index.md)", text)
        self.assertIn("(https://platform.aurateam.ai/openapi.json)", text)
        self.assertNotIn("](https://platform.aurateam.ai/docs/index.md)\n\n## Getting", text)

    def test_every_llms_link_has_a_raw_file(self):
        import re

        text = (self.site / "llms.txt").read_text(encoding="utf-8")
        for rel in re.findall(r"\(https://aurateam\.ai/docs/([^)]+\.md)\)", text):
            self.assertTrue((self.site / "docs" / rel).is_file(), rel)

    def test_llms_full_has_every_english_page_and_no_arabic(self):
        text = (self.site / "llms-full.txt").read_text(encoding="utf-8")
        for rel in ("ai-agent-quickstart.md", "overview.md", "sdk/index.md", "extra.md", "index.md"):
            self.assertIn(f"Source: https://platform.aurateam.ai/docs/{rel}\n", text)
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
        long = "[Link text](x.md) is a very **bold** page that explains something."
        self.assertEqual(sb.summary_of(f"# T\n\n```\ncode\n```\n\n- list\n\n{long} More."), "Link text is a very bold page that explains something.")
        self.assertEqual(sb.summary_of("# T\n"), "")

    def test_a_short_opening_sentence_is_joined_with_the_next(self):
        self.assertEqual(sb.summary_of("# T\n\nBoth need no authentication. They answer with JSON."), "Both need no authentication. They answer with JSON.")

    def test_descriptions_json_wins(self):
        write(self.tmp / "pages", {"descriptions.json": '{"overview.md": "Hand written."}'})
        sb.ai_outputs(self.docs, self.site, self.tmp / "exported/openapi.json", self.tmp / "pages/descriptions.json")
        self.assertIn("(https://platform.aurateam.ai/docs/overview.md): Hand written.", (self.site / "llms.txt").read_text(encoding="utf-8"))

    def test_arabic_fallback_page_links_to_english_pages_and_says_so(self):
        write(self.tmp / "exported", {"en/sdk/typescript.md": "# TS\n\nSee [send](../getting-started/send.md#run) and [home](index.md) and [x](https://e.com/a.md).\n```\n[k](a.md)\n```\n"})
        sb.assemble(self.docs, self.tmp / "exported", self.tmp / "pages")
        text = (self.docs / "ar/sdk/typescript.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# TS\n\n!!! note"))
        self.assertIn("[send](/docs/getting-started/send/#run)", text)
        self.assertIn("[home](/docs/sdk/)", text)
        self.assertIn("[x](https://e.com/a.md)", text)
        self.assertIn("[k](a.md)", text)
        self.assertIn("sdk/typescript.md", (self.docs.parent / "fallback-pages.txt").read_text())

    def test_llms_full_links_are_absolute(self):
        write(self.tmp / "exported", {"en/sdk/index.md": "# SDK\n\nSee [overview](../overview.md#a) and [spec](https://platform.aurateam.ai/openapi.json) and [ar](/docs/ar/).\n"})
        sb.assemble(self.docs, self.tmp / "exported", self.tmp / "pages")
        sb.ai_outputs(self.docs, self.site, self.tmp / "exported/openapi.json", self.tmp / "pages/descriptions.json")
        text = (self.site / "llms-full.txt").read_text(encoding="utf-8")
        self.assertIn("[overview](https://platform.aurateam.ai/docs/overview.md#a)", text)
        self.assertIn("[ar](https://platform.aurateam.ai/docs/ar/)", text)
        self.assertNotIn("](../", text)


if __name__ == "__main__":
    unittest.main()
