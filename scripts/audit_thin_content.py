"""Pure-Python thin-content and cannibalization audit across all sitemap.xml URLs."""

from __future__ import annotations

import glob
import html as html_lib
import os
import re
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = "https://holikabhai.co.in"


def resolve_url(loc: str) -> str:
    rel = loc[len(BASE_URL):].lstrip("/")
    if not rel:
        return os.path.join(ROOT, "index.html")
    if rel.endswith("/"):
        return os.path.join(ROOT, rel, "index.html")
    return os.path.join(ROOT, rel)


def extract_body_words(html_txt: str) -> list[str]:
    m_art = re.search(r"<article\b[^>]*>(.*?)</article>", html_txt, flags=re.S | re.I)
    if m_art:
        chunk = m_art.group(1)
    else:
        m_main = re.search(r"<main\b[^>]*>(.*?)</main>", html_txt, flags=re.S | re.I)
        chunk = m_main.group(1) if m_main else html_txt
    chunk = re.sub(r"<script\b[^>]*>.*?</script>", " ", chunk, flags=re.S | re.I)
    chunk = re.sub(r"<style\b[^>]*>.*?</style>", " ", chunk, flags=re.S | re.I)
    chunk = re.sub(r"<aside\b[^>]*class=\"author-box\"[^>]*>.*?</aside>", " ", chunk, flags=re.S | re.I)
    chunk = re.sub(r"<div\b[^>]*class=\"author-box\"[^>]*>.*?</div>", " ", chunk, flags=re.S | re.I)
    chunk = re.sub(r"<nav\b[^>]*>.*?</nav>", " ", chunk, flags=re.S | re.I)
    text = html_lib.unescape(re.sub(r"<[^>]+>", " ", chunk))
    return text.split()


def main() -> None:
    md_map = {}
    for md_path in glob.glob(os.path.join(ROOT, "content", "*", "*.md")):
        txt = open(md_path, "r", encoding="utf-8").read()
        m_s = re.search(r"^slug:\s*(.+)", txt, re.M)
        if m_s:
            md_map[m_s.group(1).strip().strip('"').strip("'")] = os.path.relpath(md_path, ROOT)

    tree = ET.parse(os.path.join(ROOT, "sitemap.xml"))
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text.strip() for el in tree.getroot().findall("sm:url/sm:loc", ns) if el.text]

    rows = []
    for loc in locs:
        fp = resolve_url(loc)
        raw = open(fp, "r", encoding="utf-8", errors="ignore").read()
        words = extract_body_words(raw)
        m_lang = re.search(r'<html[^>]*lang="([^"]+)"', raw, re.I)
        lang = m_lang.group(1) if m_lang else "en"
        m_t = re.search(r"<title>(.*?)</title>", raw, re.S)
        title = html_lib.unescape(m_t.group(1)).strip() if m_t else ""
        slug = loc.rstrip("/").split("/")[-1]
        src = md_map.get(slug, "pack/static")
        rows.append((len(words), lang, loc[len(BASE_URL):], src, title))

    rows.sort(key=lambda r: (r[0], r[2]))
    under_300 = [r for r in rows if r[0] < 300]
    under_450 = [r for r in rows if r[0] < 450]
    print(f"Total sitemap URLs: {len(rows)} | <300 words: {len(under_300)} | <450 words: {len(under_450)}")
    print("\n=== ALL PAGES UNDER 450 WORDS ===")
    for wc, lang, path, src, title in under_450:
        print(f"  {wc:4d}w | {lang:5s} | {path} | {src} | {title[:60]}")


if __name__ == "__main__":
    main()
