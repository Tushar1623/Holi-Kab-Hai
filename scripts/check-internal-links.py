#!/usr/bin/env python3
"""
Verify every internal href in index.html, blog/*/index.html, and trust/HI pages
resolves to an existing file/route (and anchor ID when #fragment is present).
Exits non-zero on any broken link.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HREF_RE = re.compile(r'<a\b[^>]*\bhref=["\']([^"\']+)["\']', re.IGNORECASE)
ID_RE = re.compile(r'\bid=["\']([^"\']+)["\']', re.IGNORECASE)


def resolve_target(src_file: str, href: str):
    if href.startswith(("http://", "https://", "mailto:", "tel:", "javascript:")):
        return None, None
    if href.startswith("#"):
        return src_file, href[1:]
    path_part, _, frag = href.partition("#")
    if path_part.startswith("/"):
        rel = path_part.lstrip("/")
    else:
        rel = os.path.normpath(os.path.join(os.path.dirname(os.path.relpath(src_file, ROOT)), path_part))
    cand1 = os.path.join(ROOT, rel)
    cand2 = os.path.join(ROOT, rel, "index.html")
    if os.path.isfile(cand1):
        return cand1, frag or None
    if os.path.isfile(cand2):
        return cand2, frag or None
    return cand1, frag or None


def main() -> int:
    html_files = [
        os.path.join(ROOT, "index.html"),
        os.path.join(ROOT, "hi", "holi-kab-hai-2027", "index.html"),
    ]
    for r in ("about", "contact", "privacy-policy", "terms-of-service", "disclaimer"):
        p = os.path.join(ROOT, r, "index.html")
        if os.path.exists(p):
            html_files.append(p)
    html_files.append(os.path.join(ROOT, "blog", "index.html"))
    html_files.extend(sorted(glob.glob(os.path.join(ROOT, "blog", "*", "index.html"))))

    ids_cache = {}
    for fp in html_files:
        if os.path.exists(fp):
            txt = open(fp, encoding="utf-8", errors="ignore").read()
            ids_cache[os.path.normpath(fp)] = set(ID_RE.findall(txt))

    broken = []
    checked = 0
    for fp in html_files:
        if not os.path.exists(fp):
            continue
        rel_src = os.path.relpath(fp, ROOT)
        txt = open(fp, encoding="utf-8", errors="ignore").read()
        for m in HREF_RE.finditer(txt):
            href = m.group(1).strip()
            target, frag = resolve_target(fp, href)
            if target is None:
                continue
            checked += 1
            norm_t = os.path.normpath(target)
            if not os.path.isfile(norm_t):
                lineno = txt.count("\n", 0, m.start()) + 1
                broken.append(f"{rel_src}:{lineno}: broken link '{href}' (missing {os.path.relpath(norm_t, ROOT)})")
            elif frag and frag not in ids_cache.get(norm_t, set()):
                lineno = txt.count("\n", 0, m.start()) + 1
                broken.append(f"{rel_src}:{lineno}: broken anchor '{href}' (#{frag} not found in {os.path.relpath(norm_t, ROOT)})")

    if broken:
        print(f"FAIL: {len(broken)} broken internal link(s) out of {checked} checked:")
        for b in broken:
            print(" ", b)
        return 1

    print(f"OK: Verified {checked} internal links across {len(html_files)} HTML files (0 broken).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
