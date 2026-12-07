"""A second, generic leak check for this public repository (EXA-977). Standard library only.

    python scripts/public_scan.py exported pages README.md

The platform repository's export runs the full scan before it writes exported/. This one runs on every pull request
here, so a sync PR (or a hand edit) with a key, a private address, credentials or an internal reference fails CI.
It knows no internal host names: it only checks shapes. Exit 1 on any finding.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

RULES = (
    (
        "key-like",
        re.compile(
            r"\bat_[A-Za-z0-9]{16,}|\batn_[A-Za-z0-9]+_[A-Za-z0-9]+_[A-Za-z0-9_-]{8,}|\bpst1\.[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]{6,}"
            r"|\bqak_[A-Za-z0-9]{16,}|\bsk-[A-Za-z0-9_-]{16,}|\bsk_(?:live|test)_[A-Za-z0-9]{10,}|\bwhsec_[A-Za-z0-9]{16,}"
            r"|\bBearer\s+[A-Za-z0-9._~+/=-]{20,}|\bgh[pousr]_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}"
            r"|\bAKIA[0-9A-Z]{16}\b|\bAIza[0-9A-Za-z_-]{30,}|\beyJ[A-Za-z0-9_-]{16,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
        ),
    ),
    (
        "private-address",
        re.compile(
            r"(?<![\d.])(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])|169\.254)\.\d{1,3}\.\d{1,3}(?![\d])"
            r"|\blocalhost\b|(?<![\d.])127\.\d+\.\d+\.\d+|\.(?:internal|local|corp|lan)\b(?!\w)",
            re.I,
        ),
    ),
    ("url-credentials", re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@\"'<>`]+:[^/\s@\"'<>`]+@", re.I)),
    ("internal-route", re.compile(r"(?<![\w.])/internal/|/v1/admin\b")),
    ("internal-reference", re.compile(r"\bEXA-\d+\b|\bM\d+\s?S\d+[a-z]?\b")),
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})")),
)
SAFE_EMAILS = {"support@aurateam.ai", "user@company.com"}
SAFE_DOMAINS = ("example.com", "example.org", "example.net")
SKIP_SUFFIXES = {".png", ".jpg", ".svg", ".ico", ".woff2"}
MARK = "leak-scan: ok"


def scan_text(path: str, text: str) -> list[str]:
    found = []
    for n, line in enumerate(text.split("\n"), 1):
        if MARK in line:
            continue
        for rule, rx in RULES:
            for m in rx.finditer(line):
                if rule == "email":
                    full, dom = m.group(0).lower(), m.group(1).lower()
                    if full in SAFE_EMAILS or dom in SAFE_DOMAINS or dom.endswith(".example"):
                        continue
                if rule == "key-like" and re.search(r"[…]|\.\.\.|x{6,}|<", m.group(0)):
                    continue
                found.append(f"{path}:{n}: {rule}: {m.group(0)[:8]}…")
    return found


def scan_paths(paths: list[Path]) -> list[str]:
    found: list[str] = []
    for root in paths:
        files = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file())
        for f in files:
            if f.suffix in SKIP_SUFFIXES:
                continue
            found += scan_text(str(f), f.read_text(encoding="utf-8", errors="replace"))
    return found


def main(argv: list[str]) -> int:
    paths = [Path(a) for a in argv] or [Path("exported"), Path("pages")]
    found = scan_paths(paths)
    for line in found:
        print(line, file=sys.stderr)
    if found:
        print(f"public scan FAILED: {len(found)} finding(s)", file=sys.stderr)
        return 1
    print("public scan: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
