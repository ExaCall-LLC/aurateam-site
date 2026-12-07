"""Build helpers for the docs (EXA-977). Standard library only.

    python scripts/site_build.py assemble --out build/docs
    python scripts/site_build.py ai-outputs --docs build/docs --site site

`assemble` merges exported/ (the platform repo's export) and pages/ (hand-written pages) into one MkDocs docs folder.
`ai-outputs` runs after `mkdocs build`: it writes a raw .md next to every page, /llms.txt, /llms-full.txt and
/openapi.json into the built site.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

BASE = "https://aurateam.ai"
DOCS_URL = f"{BASE}/docs"
TITLE = "AuraTeam"
SUMMARY = (
    "AuraTeam is ExaCall's agent platform: build AI agents that chat, take phone calls, use your tools and remember "
    "your customers, and reach them through one REST API, a TypeScript SDK (`npm install @aurateam.ai/sdk`) and an MCP "
    "server. The Python SDK is not on PyPI yet. Start with the AI agent quickstart: it covers install, API keys, a "
    "first call, errors, retries and pagination."
)
NOTES = (
    "Every link below is a raw Markdown page. The same pages are HTML at https://aurateam.ai/docs/ . "
    "Arabic pages live under /docs/ar/ . The full OpenAPI spec of the public API is "
    f"{BASE}/openapi.json ."
)
QUICKSTART = "ai-agent-quickstart.md"
_LANG_LINK = re.compile(r"\]\((?:\.\./)+(ar|en)/index\.md\)")


def md_files(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.md") if p.is_file())


# ---------------------------------------------------------------- assemble


def assemble(out: Path, exported: Path = Path("exported"), pages: Path = Path("pages")) -> int:
    shutil.rmtree(out, ignore_errors=True)
    n = 0
    for src in (exported, pages):  # pages override exported files of the same path
        for lang in ("en", "ar"):
            for p in md_files(src / lang):
                dest = out / lang / p.relative_to(src / lang)
                dest.parent.mkdir(parents=True, exist_ok=True)
                text = p.read_text(encoding="utf-8")
                text = _LANG_LINK.sub(lambda m: "](/docs/ar/)" if m.group(1) == "ar" else "](/docs/)", text)
                dest.write_text(text, encoding="utf-8")
                n += 1
    if not (out / "en" / "index.md").is_file() or not (out / "ar" / "index.md").is_file():
        raise SystemExit("assemble: en/index.md or ar/index.md is missing (run the export first)")
    return n


# ---------------------------------------------------------------- AI outputs


def title_of(text: str, fallback: str) -> str:
    for line in text.split("\n"):
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def summary_of(text: str, limit: int = 160) -> str:
    in_fence = False
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not s or s[0] in "#|>-*<!" or s[0].isdigit():
            continue
        s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
        s = re.sub(r"[`*]", "", s).strip()
        first = re.match(r"(.+?[.!?])(\s|$)", s)
        if first and len(first.group(1)) >= 20:
            s = first.group(1)
        if len(s) > limit:
            s = s[: limit - 1].rsplit(" ", 1)[0].rstrip(".,;:") + "…"
        return s
    return ""


def raw_url(rel: str, lang: str) -> str:
    return f"{DOCS_URL}/{rel}" if lang == "en" else f"{DOCS_URL}/{lang}/{rel}"


def index_sections(index_text: str) -> list[tuple[str, list[str]]]:
    """The '## Heading' + '- [t](path)' groups of the docs home page, in order."""
    sections: list[tuple[str, list[str]]] = []
    for line in index_text.split("\n"):
        if line.startswith("## "):
            sections.append((line[3:].strip(), []))
        elif sections:
            m = re.match(r"\s*[-*]\s+\[[^\]]*\]\(([^)#\s]+\.md)", line)
            if m and not m.group(1).startswith(("http", "/")):
                sections[-1][1].append(m.group(1))
    return [s for s in sections if s[1]]


def ai_outputs(docs: Path, site: Path, openapi: Path = Path("exported/openapi.json")) -> None:
    en = docs / "en"
    pages = {p.relative_to(en).as_posix(): p.read_text(encoding="utf-8") for p in md_files(en)}
    # raw .md next to every page (English at /docs/<path>.md, Arabic at /docs/ar/<path>.md)
    for lang in ("en", "ar"):
        for p in md_files(docs / lang):
            rel = p.relative_to(docs / lang).as_posix()
            dest = site / "docs" / rel if lang == "en" else site / "docs" / "ar" / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dest)

    # Arabic pages the site shows from the English text (no translation yet) get a raw .md too, so every page has one
    for rel in pages:
        dest = site / "docs" / "ar" / rel
        if not (docs / "ar" / rel).is_file():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(en / rel, dest)

    used: set[str] = set()

    def entry(rel: str) -> str:
        used.add(rel)
        t = pages[rel]
        d = summary_of(t)
        return f"- [{title_of(t, rel)}]({raw_url(rel, 'en')})" + (f": {d}" if d else "")

    lines = [f"# {TITLE}", "", f"> {SUMMARY}", "", NOTES, ""]
    lines += ["## Start here", ""]
    if QUICKSTART in pages:
        lines.append(entry(QUICKSTART))
    lines.append(f"- [OpenAPI spec (JSON)]({BASE}/openapi.json): every public route, schema and error, machine-readable")
    for rel in ("sdk/index.md", "sdk/typescript.md", "sdk/python.md", "sdk/quickstart.md"):
        if rel in pages:
            lines.append(entry(rel))
    lines.append("")
    for heading, rels in index_sections(pages.get("index.md", "")):
        rels = [r for r in dict.fromkeys(rels) if r in pages and r not in used]
        if rels:
            lines += [f"## {heading}", ""] + [entry(r) for r in rels] + [""]
    rest = [r for r in pages if r not in used and r != "index.md"]
    if rest:
        lines += ["## More", ""] + [entry(r) for r in sorted(rest)] + [""]
    lines += [
        "## Optional",
        "",
        f"- [Docs home (English)]({raw_url('index.md', 'en')}): the docs index",
        f"- [Docs home (Arabic)]({raw_url('index.md', 'ar')}): العربية, the Arabic docs (same structure)",
        f"- [Plugin installer]({BASE}/install.sh): installs the AuraTeam plugin for coding apps (macOS)",
        f"- [All English docs in one file]({BASE}/llms-full.txt): every page above, concatenated",
        "",
    ]
    (site / "llms.txt").write_text("\n".join(lines), encoding="utf-8")

    # llms-full.txt: every English page, quickstart first, then the order of llms.txt
    order = [QUICKSTART] if QUICKSTART in pages else []
    order += [r for r in _order_from(lines) if r in pages and r not in order]
    order += [r for r in pages if r not in order]
    parts = [f"# {TITLE}\n\n> {SUMMARY}\n"]
    for rel in order:
        parts.append(f"\n---\n\nSource: {raw_url(rel, 'en')}\n\n{pages[rel].strip()}\n")
    (site / "llms-full.txt").write_text("".join(parts), encoding="utf-8")

    if openapi.is_file():
        shutil.copyfile(openapi, site / "openapi.json")
    else:
        raise SystemExit(f"ai-outputs: {openapi} is missing (run the export first)")


def verify(site: Path) -> list[str]:
    """Every built docs page must have a raw .md next to it, and every link in llms.txt must resolve to a file."""
    problems = []
    docs = site / "docs"
    for html in docs.rglob("index.html"):
        rel = html.parent.relative_to(docs).as_posix()
        if rel.startswith(("assets", "search")):
            continue
        if not ((docs / f"{rel}.md").is_file() or (docs / rel / "index.md").is_file()):
            problems.append(f"no raw .md for /docs/{rel}/".replace("/./", "/"))
    llms = (site / "llms.txt").read_text(encoding="utf-8")
    for url in re.findall(r"\]\((" + re.escape(BASE) + r"[^)]*)\)", llms):
        if url == f"{BASE}/install.sh":
            continue  # added by the nginx stage of the Dockerfile
        path = site / url[len(BASE) :].lstrip("/")
        if not path.is_file():
            problems.append(f"llms.txt links to a missing file: {url}")
    return problems


def _order_from(llms_lines: list[str]) -> list[str]:
    out = []
    for line in llms_lines:
        m = re.search(r"\]\(" + re.escape(DOCS_URL) + r"/([^)]+\.md)\)", line)
        if m and not m.group(1).startswith("ar/"):
            out.append(m.group(1))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("assemble")
    a.add_argument("--out", default="build/docs")
    b = sub.add_parser("ai-outputs")
    b.add_argument("--docs", default="build/docs")
    b.add_argument("--site", required=True)
    c = sub.add_parser("verify")
    c.add_argument("--site", required=True)
    args = ap.parse_args(argv)
    if args.cmd == "assemble":
        print(f"assembled {assemble(Path(args.out))} pages into {args.out}")
    elif args.cmd == "verify":
        problems = verify(Path(args.site))
        for p in problems:
            print(f"verify: {p}", file=sys.stderr)
        if problems:
            return 1
        print("verify: every page has a raw .md and every llms.txt link resolves")
    else:
        ai_outputs(Path(args.docs), Path(args.site))
        print("wrote raw .md pages, llms.txt, llms-full.txt, openapi.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
