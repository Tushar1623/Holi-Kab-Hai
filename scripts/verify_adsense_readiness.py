#!/usr/bin/env python3
"""
Verify AdSense editorial & technical SEO readiness across all sitemap URLs.
Pure Python stdlib only.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITEMAP = ROOT / "sitemap.xml"
HTACCESS = ROOT / ".htaccess"

EXEMPT_HUB_OR_UTILITY = {
    "/",
    "/about/",
    "/contact/",
    "/privacy-policy/",
    "/terms-of-service/",
    "/disclaimer/",
    "/press/",
    "/blog/",
    "/hi/",
    "/bn/",
}

PLACEHOLDER_PATTERNS = [
    r"\[VERIFY\]",
    r"\[TODO\]",
    r"\[TBD\]",
    r"\[AUTHOR",
    r"\[DATE\]",
    r"\[जाँचें",
    r"\[लेखक",
    r"\[তারিখ\]",
    r"\[লেখকের",
]


class PageInspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.in_h1 = False
        self.skip_depth = 0
        self.skip_tags = {"nav", "footer", "script", "style", "noscript"}
        self.author_div_depth = 0
        self.in_body = False
        self.title_parts = []
        self.h1_parts = []
        self.body_words_parts = []
        self.meta_desc = ""
        self.html_lang = ""
        self.hreflangs = {}
        self.links = []
        self.jsonld_blocks = []
        self.in_jsonld = False
        self.jsonld_buf = []

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        if tag == "html":
            self.html_lang = ad.get("lang", "").lower()
        elif tag == "body":
            self.in_body = True
        elif tag == "title":
            self.in_title = True
        elif tag == "h1":
            self.in_h1 = True
        elif tag == "meta" and ad.get("name", "").lower() == "description":
            self.meta_desc = ad.get("content", "").strip()
        elif tag == "link" and ad.get("rel", "").lower() == "alternate" and ad.get("hreflang"):
            self.hreflangs[ad["hreflang"]] = ad.get("href", "")
        elif tag == "a" and ad.get("href"):
            self.links.append(ad["href"])
        elif tag == "script" and ad.get("type", "").lower() == "application/ld+json":
            self.in_jsonld = True
            self.jsonld_buf = []

        if self.in_body:
            if tag in self.skip_tags:
                self.skip_depth += 1
            elif tag == "div" and "author-box" in ad.get("class", "").split():
                self.author_div_depth += 1
            elif self.author_div_depth > 0 and tag == "div":
                self.author_div_depth += 1

    def handle_endtag(self, tag):
        if tag == "body":
            self.in_body = False
        elif tag == "title":
            self.in_title = False
        elif tag == "h1":
            self.in_h1 = False
        elif tag == "script" and self.in_jsonld:
            self.in_jsonld = False
            self.jsonld_blocks.append("".join(self.jsonld_buf).strip())

        if self.in_body:
            if tag in self.skip_tags and self.skip_depth > 0:
                self.skip_depth -= 1
            elif tag == "div" and self.author_div_depth > 0:
                self.author_div_depth -= 1

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)
        if self.in_h1:
            self.h1_parts.append(data)
        if self.in_jsonld:
            self.jsonld_buf.append(data)
        if self.in_body and self.skip_depth == 0 and self.author_div_depth == 0:
            self.body_words_parts.append(data)


def url_to_path(url_path: str) -> Path:
    rel = url_path.strip("/")
    if not rel:
        return ROOT / "index.html"
    p = ROOT / rel
    if p.is_file():
        return p
    return p / "index.html"


def tokenize_words(text: str) -> list[str]:
    return [w.strip(".,!?;:\"'()[]{}।—–-") for w in text.lower().split() if w.strip(".,!?;:\"'()[]{}।—–-")]


def five_grams(words: list[str]) -> set[tuple[str, ...]]:
    if len(words) < 5:
        return set()
    return {tuple(words[i : i + 5]) for i in range(len(words) - 4)}


def main() -> int:
    errors = []
    warnings = []

    tree = ET.parse(SITEMAP)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [el.text.strip() for el in tree.findall(".//sm:loc", ns) if el.text]

    # Parse .htaccess Redirect 301 and mod_rewrite 301 RewriteRule
    redirects = {}
    if HTACCESS.exists():
        for line in HTACCESS.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\s*Redirect\s+301\s+(\S+)\s+(\S+)", line)
            if m:
                redirects[m.group(1)] = m.group(2)
                continue
            mr = re.match(r"^\s*RewriteRule\s+\^([^?\s]+?)(?:/\?)?\$\s+(https://\S+)\s+\[[^\]]*R=301", line)
            if mr:
                src = "/" + mr.group(1).lstrip("/")
                if not src.endswith("/"):
                    src += "/"
                redirects[src] = mr.group(2)

    # Check 301 targets, chains, and shadow folders on disk
    for src, dst in redirects.items():
        dst_path = dst.replace("https://holikabhai.co.in", "")
        if dst_path in redirects:
            errors.append(f"301 chain detected: {src} -> {dst_path} -> {redirects[dst_path]}")
        if not url_to_path(dst_path).exists():
            errors.append(f"301 target missing on disk: {src} -> {dst}")
        src_dir = ROOT / src.strip("/")
        if src_dir.exists():
            errors.append(f"Redirect shadow folder exists on disk for 301 source: {src} ({src_dir})")

    titles = defaultdict(list)
    h1s = defaultdict(list)
    descs = defaultdict(list)
    lang_grams = defaultdict(list)  # lang -> list of (url_path, set_of_5grams)
    all_hreflangs = {}

    for full_url in urls:
        url_path = full_url.replace("https://holikabhai.co.in", "")
        if not url_path.startswith("/"):
            url_path = "/" + url_path

        if url_path in redirects:
            errors.append(f"Sitemap contains 301-redirected URL: {url_path}")

        f = url_to_path(url_path)
        if not f.exists():
            errors.append(f"Sitemap URL missing file on disk: {url_path} ({f})")
            continue

        raw_html = f.read_text(encoding="utf-8")
        for pat in PLACEHOLDER_PATTERNS:
            if re.search(pat, raw_html):
                errors.append(f"Placeholder {pat} found in {url_path}")

        insp = PageInspector()
        insp.feed(raw_html)

        title = re.sub(r"\s+", " ", "".join(insp.title_parts)).strip()
        h1 = re.sub(r"\s+", " ", "".join(insp.h1_parts)).strip()
        desc = re.sub(r"\s+", " ", insp.meta_desc).strip()
        body_text = " ".join(insp.body_words_parts)
        words = tokenize_words(body_text)
        wc = len(words)

        if title:
            titles[title].append(url_path)
        else:
            errors.append(f"Missing <title> on {url_path}")

        if h1:
            h1s[h1].append(url_path)
        else:
            errors.append(f"Missing <h1> on {url_path}")

        if desc:
            descs[desc].append(url_path)
        else:
            errors.append(f"Missing meta description on {url_path}")

        if url_path not in EXEMPT_HUB_OR_UTILITY:
            if wc < 450:
                errors.append(f"Thin page (<450w): {url_path} has {wc} words")
            lang = insp.html_lang.split("-")[0] or "en"
            lang_grams[lang].append((url_path, five_grams(words)))

        # Internal link hygiene
        for href in insp.links:
            clean_href = href.split("#")[0].split("?")[0]
            if clean_href in redirects:
                errors.append(f"Internal link to 301 URL on {url_path}: {clean_href}")

        # JSON-LD validation
        for idx, blk in enumerate(insp.jsonld_blocks):
            if not blk:
                continue
            try:
                json.loads(blk)
            except Exception as exc:
                errors.append(f"Invalid JSON-LD #{idx+1} on {url_path}: {exc}")

        if insp.hreflangs:
            all_hreflangs[url_path] = insp.hreflangs

    # Uniqueness checks
    for t, paths in titles.items():
        if len(paths) > 1:
            errors.append(f"Duplicate <title> ({len(paths)}x): '{t}' -> {paths}")
    for h, paths in h1s.items():
        if len(paths) > 1:
            errors.append(f"Duplicate <h1> ({len(paths)}x): '{h}' -> {paths}")
    for d, paths in descs.items():
        if len(paths) > 1:
            errors.append(f"Duplicate meta description ({len(paths)}x): '{d[:60]}...' -> {paths}")

    # Pairwise 5-gram Jaccard within each language
    max_jaccards = {}
    for lang, items in lang_grams.items():
        best = 0.0
        for i in range(len(items)):
            u1, g1 = items[i]
            if not g1:
                continue
            for j in range(i + 1, len(items)):
                u2, g2 = items[j]
                if not g2:
                    continue
                inter = len(g1 & g2)
                if inter == 0:
                    continue
                jaccard = inter / len(g1 | g2)
                if jaccard > best:
                    best = jaccard
                if jaccard >= 0.35:
                    errors.append(f"High 5-gram overlap ({jaccard:.1%}) in [{lang}]: {u1} <-> {u2}")
        max_jaccards[lang] = best

    # Reciprocal hreflang check
    for src_path, alts in all_hreflangs.items():
        for hl, target_url in alts.items():
            if hl == "x-default":
                continue
            t_path = target_url.replace("https://holikabhai.co.in", "")
            if not t_path.startswith("/"):
                t_path = "/" + t_path
            if t_path in all_hreflangs:
                back_targets = {
                    v.replace("https://holikabhai.co.in", "")
                    for v in all_hreflangs[t_path].values()
                }
                if src_path not in back_targets:
                    warnings.append(f"Non-reciprocal hreflang: {src_path} -> {t_path} ({hl})")

    print(f"Checked {len(urls)} sitemap URLs and {len(redirects)} 301 redirects.")
    for lang, mx in sorted(max_jaccards.items()):
        print(f"  Max 5-gram Jaccard in [{lang}] ({len(lang_grams[lang])} articles): {mx:.1%}")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
    for w in warnings:
        print(f"  WARN: {w}")
    for e in errors:
        print(f"  ERR:  {e}")

    if not errors and not warnings:
        print("OK: ALL ADSENSE READINESS CHECKS PASSED.")
        return 0
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
