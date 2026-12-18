#!/usr/bin/env python3
"""
Audit index.html size, DOM node count, section-by-section visible word counts,
inline <style>/<script> sizes, FAQ parity, and JS DOM ID references.
Pure Python stdlib only.
"""
import argparse
import html as html_lib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "index.html"


class BloatParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dom_nodes = 0
        self.style_bytes = 0
        self.script_bytes = 0
        self.in_style = False
        self.in_script = False
        self.in_body = False
        self.skip_depth = 0
        self.skip_tags = {"script", "style", "noscript", "nav", "footer", "header"}
        self.body_text_parts = []

        # Track sections and major containers inside <main> or <body>
        self.section_stack = []
        self.sections = []  # list of (tag, id, cls, wc)
        self.details_list = []
        self.tables_list = []
        self.in_details = 0
        self.details_words = []
        self.details_label = ""
        self.in_summary = False
        self.in_table = 0
        self.table_words = []
        self.table_id = ""
        self.faq_visible_count = 0
        self.jsonld_faq_count = 0
        self.all_ids = set()

    def handle_starttag(self, tag, attrs):
        self.dom_nodes += 1
        ad = dict(attrs)
        if ad.get("id"):
            self.all_ids.add(ad["id"])

        if tag == "style":
            self.in_style = True
        elif tag == "script":
            stype = ad.get("type", "").lower()
            if stype not in ("application/ld+json", "application/json"):
                self.in_script = True
        elif tag == "body":
            self.in_body = True

        if self.in_body:
            if tag in self.skip_tags:
                self.skip_depth += 1

            # Track <section> or top-level major <div> with id
            if tag == "section" or (tag == "div" and ad.get("id") in {
                "quick-answer", "countdown-section", "scent-match-bar", "city-quick-check",
                "wishes-section", "cookieBanner", "modal-overlay", "holiModal"
            }):
                self.section_stack.append({
                    "tag": tag,
                    "id": ad.get("id", ""),
                    "cls": ad.get("class", ""),
                    "words": [],
                })

            if tag == "details":
                self.in_details += 1
                if self.in_details == 1:
                    self.details_words = []
                    self.details_label = ad.get("id", "") or ad.get("class", "")
            elif tag == "summary" and self.in_details == 1:
                self.in_summary = True

            if tag == "table":
                self.in_table += 1
                if self.in_table == 1:
                    self.table_words = []
                    self.table_id = ad.get("id", "") or ad.get("class", "")

            if "faq-item" in ad.get("class", "").split() or "faq-q" in ad.get("class", "").split():
                if "faq-item" in ad.get("class", "").split():
                    self.faq_visible_count += 1

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False
        elif tag == "script":
            self.in_script = False
        elif tag == "body":
            self.in_body = False

        if self.in_body:
            if tag in self.skip_tags and self.skip_depth > 0:
                self.skip_depth -= 1

            if self.section_stack and self.section_stack[-1]["tag"] == tag:
                sec = self.section_stack.pop()
                wc = len(" ".join(sec["words"]).split())
                self.sections.append((sec["tag"], sec["id"], sec["cls"], wc))

            if tag == "summary":
                self.in_summary = False
            elif tag == "details" and self.in_details > 0:
                if self.in_details == 1:
                    wc = len(" ".join(self.details_words).split())
                    self.details_list.append((self.details_label, wc))
                self.in_details -= 1

            if tag == "table" and self.in_table > 0:
                if self.in_table == 1:
                    wc = len(" ".join(self.table_words).split())
                    self.tables_list.append((self.table_id, wc))
                self.in_table -= 1

    def handle_data(self, data):
        if self.in_style:
            self.style_bytes += len(data.encode("utf-8"))
        elif self.in_script:
            self.script_bytes += len(data.encode("utf-8"))
        elif self.in_body and self.skip_depth == 0:
            self.body_text_parts.append(data)
            for sec in self.section_stack:
                sec["words"].append(data)
            if self.in_details > 0:
                self.details_words.append(data)
                if self.in_summary and len(self.details_label) < 60:
                    self.details_label = (self.details_label + " " + data.strip()).strip()[:60]
            if self.in_table > 0:
                self.table_words.append(data)


def find_js_blobs(html_text: str) -> list[tuple[str, int]]:
    blobs = []
    scripts = re.findall(r"<script(?![^>]*application/ld\+json)[^>]*>(.*?)</script>", html_text, re.S | re.I)
    js_all = "\n".join(scripts)
    for name in ["T", "WISHES", "HOLI_SCHEDULE", "CITIES", "CITY_ASTRO", "ASTRO_CITIES", "MUHURAT_CITIES"]:
        m = re.search(rf"(?:const|let|var)\s+{name}\s*=\s*([{{\[])", js_all)
        if m:
            start = m.start(1)
            open_ch = m.group(1)
            close_ch = "}" if open_ch == "{" else "]"
            depth = 0
            in_str = None
            esc = False
            end = start
            for i in range(start, len(js_all)):
                ch = js_all[i]
                if esc:
                    esc = False
                    continue
                if ch == "\\" and in_str:
                    esc = True
                    continue
                if in_str:
                    if ch == in_str:
                        in_str = None
                    continue
                if ch in ('"', "'", "`"):
                    in_str = ch
                elif ch == open_ch:
                    depth += 1
                elif ch == close_ch:
                    depth -= 1
                    if depth == 0:
                        end = i + 1
                        break
            blobs.append((name, len(js_all[start:end].encode("utf-8"))))
    return blobs


def check_js_dom_safety(html_text: str, all_ids: set[str]) -> list[str]:
    scripts = re.findall(r"<script(?![^>]*application/ld\+json)[^>]*>(.*?)</script>", html_text, re.S | re.I)
    js_all = "\n".join(scripts)
    missing_unguarded = []

    # Check direct property/method access on document.getElementById('x').prop without ?. or if guard
    for m in re.finditer(r"document\.getElementById\(\s*['\"]([^'\"]+)['\"]\s*\)\s*(\??\.)", js_all):
        el_id, dot = m.group(1), m.group(2)
        if el_id not in all_ids and dot == ".":
            missing_unguarded.append(f"Unguarded document.getElementById('{el_id}').access")

    for m in re.finditer(r"document\.querySelector\(\s*['\"]#([A-Za-z0-9_-]+)['\"]\s*\)\s*(\??\.)", js_all):
        el_id, dot = m.group(1), m.group(2)
        if el_id not in all_ids and dot == ".":
            missing_unguarded.append(f"Unguarded document.querySelector('#{el_id}').access")

    return sorted(set(missing_unguarded))


def check_fragment_links(html_text: str, all_ids: set[str]) -> tuple[int, list[str]]:
    # Strip <script> and <style> before scanning href="#..." and href="/#..."
    cleaned = re.sub(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)>", " ", html_text, flags=re.S | re.I)
    frags = re.findall(r'\bhref\s*=\s*["\']/?#([^"\']+)["\']', cleaned, re.I)
    broken = sorted({f for f in frags if f not in all_ids})
    return len(frags), broken


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--guard", action="store_true", help="Enforce hub word-count (800-2500), FAQ parity, and JS DOM safety")
    args = ap.parse_args()

    raw_text = INDEX_HTML.read_text(encoding="utf-8")
    raw_bytes = len(raw_text.encode("utf-8"))

    p = BloatParser()
    p.feed(raw_text)

    total_words = len(html_lib.unescape(" ".join(p.body_text_parts)).split())

    # FAQ JSON-LD count
    m_faq = re.search(r'<script[^>]*id="schema-faq"[^>]*>(.*?)</script>', raw_text, re.S | re.I)
    faq_ld_count = 0
    if m_faq and m_faq.group(1).strip():
        try:
            faq_data = json.loads(m_faq.group(1))
            faq_ld_count = len(faq_data.get("mainEntity", []))
        except Exception:
            faq_ld_count = -1

    # Also count visible FAQ questions (.fq buttons, .faq-item, or <details> inside #faq)
    faq_vis = p.faq_visible_count
    if faq_vis == 0:
        m_faq_sec = re.search(r'<section[^>]*id="faq"[^>]*>(.*?)</section>', raw_text, re.S | re.I)
        if m_faq_sec:
            faq_vis = len(re.findall(r'<button[^>]*class="[^"]*\bfq\b|<details\b', m_faq_sec.group(1), re.I))

    print(f"=== index.html Bloat & Structure Report ===")
    print(f"Raw size: {raw_bytes/1024:.1f} KB | DOM nodes: {p.dom_nodes} | Visible words: {total_words}")
    print(f"Inline <style>: {p.style_bytes/1024:.1f} KB | Inline <script>: {p.script_bytes/1024:.1f} KB")
    print(f"Visible FAQs: {faq_vis} | #schema-faq mainEntity: {faq_ld_count}")

    print("\n--- Top-Level Sections / Major Containers ---")
    for tag, sid, cls, wc in p.sections:
        label = f"<{tag}" + (f" id='{sid}'" if sid else "") + (f" class='{cls[:30]}'" if cls else "") + ">"
        print(f"  {wc:5d}w | {label}")

    if p.details_list:
        print(f"\n--- <details> Accordions ({len(p.details_list)}) ---")
        for lbl, wc in p.details_list[:20]:
            print(f"  {wc:5d}w | {lbl}")
        if len(p.details_list) > 20:
            print(f"  ... and {len(p.details_list) - 20} more")

    if p.tables_list:
        print(f"\n--- <table> Elements ({len(p.tables_list)}) ---")
        for tid, wc in p.tables_list:
            print(f"  {wc:5d}w | table ({tid or 'no-id'})")

    blobs = find_js_blobs(raw_text)
    if blobs:
        print("\n--- Inline JS Data Blobs ---")
        for name, bsz in blobs:
            print(f"  {bsz/1024:6.2f} KB ({bsz} bytes) | {name}")

    js_issues = check_js_dom_safety(raw_text, p.all_ids)
    frag_total, frag_broken = check_fragment_links(raw_text, p.all_ids)
    print(f"\nJS DOM unguarded missing-ID accesses: {len(js_issues)}")
    for iss in js_issues:
        print(f"  ERR: {iss}")
    print(f"In-page #fragment links checked: {frag_total} | Broken: {len(frag_broken)}")
    for bf in frag_broken:
        print(f"  ERR: Missing target id='{bf}' for href='#{bf}'")

    if args.guard:
        errs = []
        if not (800 <= total_words <= 2500):
            errs.append(f"Visible word count {total_words} outside hub target range [800, 2500]")
        if faq_vis != faq_ld_count:
            errs.append(f"FAQ parity mismatch: visible={faq_vis} vs #schema-faq={faq_ld_count}")
        errs.extend(js_issues)
        errs.extend(f"Broken in-page anchor href='#{bf}'" for bf in frag_broken)
        if errs:
            print("\nGUARD FAILED:")
            for e in errs:
                print(f"  - {e}")
            return 1
        print("\nGUARD PASSED: word count, FAQ parity, and JS DOM safety OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
