#!/usr/bin/env python3
"""
Pure-Python multilingual, language-switcher, hreflang, and sitemap checker.
Exits non-zero on any failure.
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = "https://holikabhai.co.in"
HTML_LANG_RE = re.compile(r'<html\b[^>]*\blang=["\']([^"\']+)["\']', re.IGNORECASE)
CANON_RE = re.compile(r'<link\b[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)["\']', re.IGNORECASE)
ALT_RE = re.compile(r'<link\b[^>]*rel=["\']alternate["\'][^>]*hreflang=["\']([^"\']+)["\'][^>]*href=["\']([^"\']+)["\']', re.IGNORECASE)
LANG_BAR_RE = re.compile(r'<div\b[^>]*aria-label=["\']Language selector["\'][^>]*>(.*?)</div>', re.IGNORECASE | re.DOTALL)
A_HREF_RE = re.compile(r'<a\b[^>]*\bhref=["\']([^"\']+)["\']', re.IGNORECASE)
BTN_RE = re.compile(r'<button\b', re.IGNORECASE)


def url_to_file(url: str) -> str:
    path = url.replace(BASE_URL, "").split("#", 1)[0].split("?", 1)[0]
    rel = path.lstrip("/")
    if not rel:
        return os.path.join(ROOT, "index.html")
    cand = os.path.join(ROOT, rel)
    if os.path.isfile(cand):
        return cand
    return os.path.join(ROOT, rel, "index.html")


def main() -> int:
    errors = []
    pages = [
        (os.path.join(ROOT, "index.html"), "en-IN"),
        (os.path.join(ROOT, "hi", "index.html"), "hi"),
        (os.path.join(ROOT, "bn", "index.html"), "bn"),
        (os.path.join(ROOT, "2027-mein-holi-kab-hai", "index.html"), "en-IN"),
        (os.path.join(ROOT, "hi", "holi-kab-hai-2027", "index.html"), "hi"),
        (os.path.join(ROOT, "blog", "index.html"), "en-IN"),
    ]
    for fp in sorted(glob.glob(os.path.join(ROOT, "blog", "*", "index.html"))):
        pages.append((fp, None))

    alt_map = {}
    canon_to_file = {}

    for fp, expected_lang in pages:
        rel = os.path.relpath(fp, ROOT)
        if not os.path.isfile(fp):
            errors.append(f"{rel}: missing generated file")
            continue
        txt = open(fp, encoding="utf-8", errors="ignore").read()

        lm = HTML_LANG_RE.search(txt)
        if not lm:
            errors.append(f"{rel}: missing <html lang>")
        elif expected_lang and lm.group(1) != expected_lang:
            errors.append(f"{rel}: expected <html lang=\"{expected_lang}\">, got \"{lm.group(1)}\"")

        cm = CANON_RE.search(txt)
        if not cm:
            errors.append(f"{rel}: missing canonical tag")
        else:
            canon_to_file[cm.group(1)] = fp
            if not os.path.isfile(url_to_file(cm.group(1))):
                errors.append(f"{rel}: canonical target does not exist: {cm.group(1)}")

        for lbm in LANG_BAR_RE.finditer(txt):
            bar = lbm.group(1)
            if BTN_RE.search(bar):
                errors.append(f"{rel}: language switcher still contains JS <button>")
            for am in A_HREF_RE.finditer(bar):
                href = am.group(1).strip()
                if href.startswith("#") or not os.path.isfile(url_to_file(href)):
                    errors.append(f"{rel}: broken language switcher link '{href}'")

        alts = {}
        for am in ALT_RE.finditer(txt):
            hl, href = am.group(1), am.group(2)
            alts[hl] = href
            if not os.path.isfile(url_to_file(href)):
                errors.append(f"{rel}: hreflang=\"{hl}\" target missing: {href}")
        if cm and alts:
            alt_map[cm.group(1)] = alts
            if "x-default" in alts and alts["x-default"] != f"{BASE_URL}/":
                errors.append(f"{rel}: x-default must point to {BASE_URL}/, got {alts['x-default']}")

    # Check Hinglish guide is NOT in any hreflang cluster
    hinglish_url = f"{BASE_URL}/2027-mein-holi-kab-hai/"
    if hinglish_url in alt_map:
        errors.append(f"Hinglish guide {hinglish_url} must not have hreflang tags")
    for src_url, alts in alt_map.items():
        if hinglish_url in alts.values():
            errors.append(f"{src_url} must not include Hinglish guide {hinglish_url} in hreflang cluster")

    # Check hreflang reciprocity
    for src_url, alts in alt_map.items():
        for hl, dst_url in alts.items():
            if hl == "x-default":
                continue
            dst_alts = alt_map.get(dst_url, {})
            if src_url not in dst_alts.values():
                errors.append(f"hreflang not reciprocal: {src_url} -> {dst_url} ({hl}) missing backlink")

    # Check sitemap.xml URLs exist
    sm_path = os.path.join(ROOT, "sitemap.xml")
    tree = ET.parse(sm_path)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text.strip() for el in tree.findall(".//sm:loc", ns) if el.text]
    for loc in locs:
        if not os.path.isfile(url_to_file(loc)):
            errors.append(f"sitemap.xml: URL has no generated file: {loc}")

    if errors:
        print(f"FAIL: {len(errors)} multilingual/hreflang issue(s) found:")
        for e in errors:
            print(" ", e)
        return 1

    print(f"OK: Verified {len(pages)} HTML pages, {len(alt_map)} reciprocal hreflang hubs, and {len(locs)} sitemap URLs (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
