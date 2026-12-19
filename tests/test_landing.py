"""Link and asset check for the platform.aurateam.ai landing pages (EXA-1707). Run: python -m unittest discover -s tests"""

import re
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import landing_build as lb  # noqa: E402

ALLOWED_EXTERNAL = {lb.MARKETING, lb.STUDIO, lb.PLUGIN_REPO}  # the only hosts the landing links to
ROOT_FILES = {"/llms.txt", "/llms-full.txt", "/openapi.json", "/install.sh"}  # built by site_build.py / the Dockerfile


class Refs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs: list[tuple[str, str]] = []
        self.ids: set[str] = set()
        self.html_attrs: dict = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.html_attrs = a
        if "id" in a:
            self.ids.add(a["id"])
        for key in ("href", "src"):
            if key in a and a[key] is not None:
                self.refs.append((tag, a[key]))


def docs_page_exists(path: str) -> bool:
    """/docs/<page>/ or /docs/ar/<page>/ exists when its source page does (Arabic falls back to the English page)."""
    rel = path[len("/docs/"):]
    rel = rel[len("ar/"):] if rel.startswith("ar/") else rel
    rel = rel.strip("/")
    if not rel:
        return True
    for base in (ROOT / "exported" / "en", ROOT / "pages" / "en"):
        if (base / f"{rel}.md").is_file() or (base / rel / "index.md").is_file():
            return True
    return False


class Landing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = Path(tempfile.mkdtemp())
        cls.files = set(lb.build(cls.out))
        cls.pages = {}
        for lang, rel in (("en", "index.html"), ("ar", "ar/index.html")):
            p = Refs()
            p.feed((cls.out / rel).read_text(encoding="utf-8"))
            cls.pages[lang] = p

    def test_both_languages_are_built_with_the_right_direction(self):
        self.assertEqual((self.pages["en"].html_attrs["lang"], self.pages["en"].html_attrs["dir"]), ("en", "ltr"))
        self.assertEqual((self.pages["ar"].html_attrs["lang"], self.pages["ar"].html_attrs["dir"]), ("ar", "rtl"))

    def test_every_local_reference_resolves(self):
        for lang, page in self.pages.items():
            for tag, ref in page.refs:
                with self.subTest(lang=lang, ref=ref):
                    if ref.startswith("#"):
                        self.assertIn(ref[1:], page.ids, "anchor without a target")
                    elif ref.startswith("https://"):
                        self.assertTrue(any(ref.startswith(h) for h in ALLOWED_EXTERNAL | {lb.HOST + "/"}), f"unexpected host: {ref}")
                    elif ref.startswith("/docs/"):
                        self.assertTrue(docs_page_exists(ref), f"no docs page for {ref}")
                    elif ref in ROOT_FILES:
                        continue
                    elif ref in ("/", "/ar/"):
                        continue
                    elif ref.startswith("/static/"):
                        self.assertIn(ref[1:], self.files, f"missing asset {ref}")
                    else:
                        self.fail(f"unexpected reference: {tag} {ref}")

    def test_stylesheets_and_fonts_referenced_by_css_exist(self):
        for css in ("static/fonts.css", "static/site.css", "static/components.css", "static/tokens.css"):
            text = (self.out / css).read_text(encoding="utf-8")
            for url in re.findall(r"url\('?([^')]+)'?\)", text):
                if url.startswith(("data:", "http")):
                    continue
                target = (self.out / css).parent / url
                self.assertTrue(target.is_file(), f"{css} refers to missing {url}")

    def test_no_third_party_requests(self):
        for rel in ("index.html", "ar/index.html"):
            text = (self.out / rel).read_text(encoding="utf-8")
            for url in re.findall(r"(?:src|href)=\"(https?://[^\"]+)", text):
                self.assertTrue(url.startswith(tuple(ALLOWED_EXTERNAL | {lb.HOST})), url)
            self.assertNotIn("googleapis", text)

    def test_the_two_languages_have_the_same_structure(self):
        def shape(lang):
            skip = ("/docs/", lb.HOST, "/ar/")
            return sorted(r for _, r in self.pages[lang].refs if r != "/" and not r.startswith(skip))
        self.assertEqual(shape("en"), shape("ar"))
        self.assertEqual(self.pages["en"].ids, self.pages["ar"].ids)
        for key in lb.CONTENT["en"]:
            self.assertIn(key, lb.CONTENT["ar"], f"Arabic is missing {key}")
        for en, ar in zip(lb.CONTENT["en"]["caps"], lb.CONTENT["ar"]["caps"]):
            self.assertEqual(en[3], ar[3])

    def test_language_switch_and_canonical_urls(self):
        en = (self.out / "index.html").read_text(encoding="utf-8")
        ar = (self.out / "ar/index.html").read_text(encoding="utf-8")
        self.assertIn('href="/ar/"', en)
        self.assertIn('href="/"', ar)
        self.assertIn(f'rel="canonical" href="{lb.HOST}/"', en)
        self.assertIn(f'rel="canonical" href="{lb.HOST}/ar/"', ar)

    def test_install_line_uses_the_platform_host_and_matches_install_sh(self):
        self.assertIn("https://platform.aurateam.ai/install.sh", lb.INSTALL_LINE)
        self.assertIn(lb.INSTALL_LINE, (self.out / "index.html").read_text(encoding="utf-8").replace("&amp;", "&"))
        self.assertTrue((ROOT / "install.sh").is_file())

    def test_sign_in_and_sign_up_buttons_and_the_request_form(self):
        for rel in ("index.html", "ar/index.html"):
            text = (self.out / rel).read_text(encoding="utf-8")
            self.assertIn(f'href="{lb.STUDIO}"', text)
            self.assertIn("data-signup", text)
            for field in ('name="name"', 'name="email"', 'name="company"', 'name="country"', 'name="phone"', 'name="goal"', 'name="consent"', 'name="website"'):
                self.assertIn(field, text, f"{rel}: {field}")
            self.assertIn("https://api.aurateam.ai/v1/public/signup-requests", text)
            self.assertNotIn("use_case", text)  # the API key is "goal"
            for status in ("e422", "e429", "e503", "e0"):
                self.assertIn(f'"{status}"', text)
            self.assertIn('id="signup-thanks"', text)
            self.assertIn('id="signup-error"', text)
            self.assertNotIn("password", text.lower())  # Studio signs in with the organization's account only
            self.assertNotIn("كلمة المرور", text)
        nginx = (ROOT / "nginx.conf").read_text(encoding="utf-8")
        self.assertIn("connect-src https://api.aurateam.ai", nginx)

    def test_code_examples_come_from_the_docs(self):
        sdk = (ROOT / "exported/en/sdk/typescript.md").read_text(encoding="utf-8") + (ROOT / "exported/en/sdk/index.md").read_text(encoding="utf-8")
        mcp = (ROOT / "exported/en/more/mcp-server.md").read_text(encoding="utf-8")
        self.assertIn('new AuraTeam({ apiKey: process.env.AURATEAM_API_KEY })', sdk)
        self.assertIn('aurateam.agents.messages.send(agentId, { message: "Hi" })', sdk)
        self.assertIn('aurateam.agents.messages.send(agent_id, message="Hi")', sdk)
        self.assertIn(lb.MCP_LINE, mcp)
        self.assertIn("npm install @aurateam.ai/sdk", sdk)


if __name__ == "__main__":
    unittest.main()
