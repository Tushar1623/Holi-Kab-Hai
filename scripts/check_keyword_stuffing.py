#!/usr/bin/env python3
"""
Pure-Python check for visible keyword stuffing and hidden keyword blocks
across index.html and all generated HTML files under blog/.
Exits non-zero on any failure.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRIP_RE = re.compile(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)>", re.IGNORECASE | re.DOTALL)
BODY_RE = re.compile(r"<body\b[^>]*>(.*?)</body>", re.IGNORECASE | re.DOTALL)
TAG_RE = re.compile(r"<[^>]+>")

TERM_PAT = r"(?:holika dahan 2027 date and time|holika dahan muhurat 2027|bhadra kaal|chhoti holi 2027|होलिका दहन शुभ मुहूर्त 2027)"
# Flag unpunctuated runs of 3+ stuffed keywords, not legitimate single-term prose mentions
STUFFED_RE = re.compile(rf"{TERM_PAT}(?:[\s,|/]+{TERM_PAT}){{2,}}", re.IGNORECASE)
HIDDEN_BLOCK_RE = re.compile(
    r'<([a-z0-9]+)\b[^>]*(?:style=["\'][^"\']*(?:display\s*:\s*none|visibility\s*:\s*hidden|text-indent\s*:\s*-9999)[^"\']*["\']|class=["\'][^"\']*\bsr-only\b[^"\']*["\'])[^>]*>(.*?)</\1>',
    re.IGNORECASE | re.DOTALL,
)


def main() -> int:
    html_files = [os.path.join(ROOT, "index.html"), os.path.join(ROOT, "blog", "index.html")]
    html_files.extend(sorted(glob.glob(os.path.join(ROOT, "blog", "*", "index.html"))))

    errors = []
    for fp in html_files:
        if not os.path.isfile(fp):
            continue
        rel = os.path.relpath(fp, ROOT)
        raw = open(fp, encoding="utf-8", errors="ignore").read()
        bm = BODY_RE.search(raw)
        body_html = bm.group(1) if bm else raw

        for hm in HIDDEN_BLOCK_RE.finditer(body_html):
            inner_txt = TAG_RE.sub(" ", hm.group(2)).strip()
            if inner_txt.count(",") >= 3 or STUFFED_RE.search(inner_txt):
                errors.append(f"{rel}: hidden keyword-list block detected: {inner_txt[:100]}")

        visible = TAG_RE.sub(" ", STRIP_RE.sub(" ", body_html))
        for sm in STUFFED_RE.finditer(visible):
            errors.append(f"{rel}: stuffed keyword phrase in visible body: '{sm.group(0)}'")

    if errors:
        print(f"FAIL: {len(errors)} keyword-stuffing issue(s) found:")
        for e in errors:
            print(" ", e)
        return 1

    print(f"OK: Scanned {len(html_files)} HTML files (0 visible keyword dumps, 0 hidden keyword blocks).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
