#!/usr/bin/env python3
"""
Pure-Python internal link checker for every <nav> and <footer> link
in index.html, blog/index.html, and all generated HTML under blog/.
Exits non-zero on any broken link.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCK_RE = re.compile(r"<(?:nav|footer)\b[^>]*>.*?</(?:nav|footer)>", re.IGNORECASE | re.DOTALL)
HREF_RE = re.compile(r'<a\b[^>]*\bhref=["\']([^"\']+)["\']', re.IGNORECASE)


def resolve_internal(src_file: str, href: str):
    if href.startswith(("mailto:", "tel:", "javascript:", "#")):
        return None
    if href.startswith(("http://", "https://")):
        m = re.match(r"^https?://(?:www\.)?holikabhai\.co\.in(/.*)?$", href, re.IGNORECASE)
        if not m:
            return None
        href = m.group(1) or "/"

    path_part = href.split("#", 1)[0].split("?", 1)[0].strip()
    if not path_part:
        return None

    if path_part.startswith("/"):
        rel = path_part.lstrip("/")
    else:
        rel = os.path.normpath(os.path.join(os.path.dirname(os.path.relpath(src_file, ROOT)), path_part))

    if rel in ("", "."):
        return os.path.join(ROOT, "index.html")
    cand_file = os.path.join(ROOT, rel)
    cand_index = os.path.join(ROOT, rel, "index.html")
    if os.path.isfile(cand_file):
        return cand_file
    if os.path.isfile(cand_index):
        return cand_index
    return cand_file


def main() -> int:
    html_files = [
        os.path.join(ROOT, "index.html"),
        os.path.join(ROOT, "blog", "index.html"),
    ]
    html_files.extend(sorted(glob.glob(os.path.join(ROOT, "blog", "*", "index.html"))))

    broken = []
    checked = 0
    for fp in html_files:
        if not os.path.isfile(fp):
            continue
        rel_src = os.path.relpath(fp, ROOT)
        txt = open(fp, encoding="utf-8", errors="ignore").read()
        for bm in BLOCK_RE.finditer(txt):
            for m in HREF_RE.finditer(bm.group(0)):
                href = m.group(1).strip()
                target = resolve_internal(fp, href)
                if target is None:
                    continue
                checked += 1
                if not os.path.isfile(target):
                    broken.append(f"{rel_src}: broken nav/footer link '{href}' -> missing {os.path.relpath(target, ROOT)}")

    if broken:
        print(f"FAIL: {len(broken)} broken nav/footer link(s) out of {checked} checked:")
        for b in broken:
            print(" ", b)
        return 1

    print(f"OK: Verified {checked} <nav>/<footer> internal links across {len(html_files)} HTML files (0 broken).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
