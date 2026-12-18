"""Pure-Python (stdlib only) verification script for static JSON-LD and CTR titles."""

from __future__ import annotations

import html as html_lib
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resolve_internal(href: str) -> str:
    clean = href.split("#")[0]
    if not clean:
        return os.path.join(ROOT, "index.html")
    rel = clean.lstrip("/")
    if rel.endswith("/"):
        return os.path.join(ROOT, rel, "index.html")
    return os.path.join(ROOT, rel)


def check_page_meta(path: str, label: str, errors: list[str]) -> tuple[str, str]:
    txt = open(path, "r", encoding="utf-8").read()

    m_title = re.search(r"<title>(.*?)</title>", txt, flags=re.S)
    if not m_title:
        errors.append(f"{label}: missing <title>")
        title = ""
    else:
        title = html_lib.unescape(m_title.group(1)).strip()
        if not (50 <= len(title) <= 60):
            errors.append(f"{label}: <title> length {len(title)} not in 50-60: {title!r}")
        if "22 March (Mon) | Holika Dahan 21 March" in title or "22 मार्च (सोमवार) | होलिका दहन 21 मार्च" in title:
            errors.append(f"{label}: still contains old zero-click giveaway title: {title!r}")

    m_desc = re.search(r'<meta\s+name="description"[^>]*content="([^"]*)"', txt, flags=re.I)
    if not m_desc:
        errors.append(f"{label}: missing <meta name=\"description\">")
        desc = ""
    else:
        desc = html_lib.unescape(m_desc.group(1)).strip()
        if not (140 <= len(desc) <= 155):
            errors.append(f"{label}: <meta name=\"description\"> length {len(desc)} not in 140-155: {desc!r}")

    for prop in ("og:title", "twitter:title"):
        m_p = re.search(rf'<meta\s+(?:property|name)="{prop}"[^>]*content="([^"]*)"', txt, flags=re.I)
        if not m_p:
            errors.append(f"{label}: missing {prop}")
        else:
            val = html_lib.unescape(m_p.group(1)).strip()
            if val != title:
                errors.append(f"{label}: {prop} ({val!r}) does not match <title> ({title!r})")

    for prop in ("og:description", "twitter:description"):
        m_p = re.search(rf'<meta\s+(?:property|name)="{prop}"[^>]*content="([^"]*)"', txt, flags=re.I)
        if not m_p:
            errors.append(f"{label}: missing {prop}")
        else:
            val = html_lib.unescape(m_p.group(1)).strip()
            if val != desc:
                errors.append(f"{label}: {prop} ({val!r}) does not match meta description ({desc!r})")

    return title, desc


def main() -> int:
    errors: list[str] = []

    idx_path = os.path.join(ROOT, "index.html")
    en_title, en_desc = check_page_meta(idx_path, "index.html", errors)

    hi_path = os.path.join(ROOT, "hi", "holi-kab-hai-2027", "index.html")
    hi_title, hi_desc = check_page_meta(hi_path, "hi/holi-kab-hai-2027/index.html", errors)

    idx_txt = open(idx_path, "r", encoding="utf-8").read()

    # Check #scent-match-bar links to /blog/why-some-calendars-say-holi-23-march-2027/
    m_scent = re.search(r'<div id="scent-match-bar"[^>]*>(.*?)</div>', idx_txt, flags=re.S)
    if not m_scent:
        errors.append("index.html missing #scent-match-bar")
    else:
        spoke_href = "/blog/why-some-calendars-say-holi-23-march-2027/"
        if spoke_href not in m_scent.group(1):
            errors.append(f"#scent-match-bar missing link to {spoke_href}")
        if not os.path.isfile(resolve_internal(spoke_href)):
            errors.append(f"Spoke file missing on disk: {spoke_href}")

    # Check all 5 <script id="schema-*" type="application/ld+json"> tags are non-empty and valid
    schema_tags = re.findall(
        r'<script id="(schema-[^"]+)" type="application/ld\+json">(.*?)</script>',
        idx_txt,
        flags=re.S,
    )
    if len(schema_tags) != 5:
        errors.append(f"Expected 5 schema-* JSON-LD tags, found {len(schema_tags)}")

    schema_summary: list[str] = []
    for sid, body in schema_tags:
        stripped = body.strip()
        if not stripped:
            errors.append(f"Static JSON-LD tag #{sid} is empty")
            continue
        if "[VERIFY]" in stripped or "TODO" in stripped or "TBD" in stripped:
            errors.append(f"Static JSON-LD tag #{sid} contains placeholder/VERIFY marker")
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in #{sid}: {exc}")
            continue
        items = parsed if isinstance(parsed, list) else [parsed]
        types = []
        for it in items:
            if not isinstance(it, dict) or "@context" not in it or "@type" not in it:
                errors.append(f"#{sid} item missing @context or @type")
            else:
                types.append(it["@type"])
                if it.get("sameAs") == []:
                    errors.append(f"#{sid} contains empty sameAs array")
        schema_summary.append(f"#{sid} ({', '.join(types)})")

    if "!el.textContent.trim()" not in idx_txt:
        errors.append("buildSchemas() write() guard missing (!el.textContent.trim())")

    # Check all internal links on index.html resolve to existing files
    for href in re.findall(r'href="(/[^"]*)"', idx_txt):
        if href.startswith("/assets/"):
            continue
        target = resolve_internal(href)
        if not os.path.exists(target):
            errors.append(f"Broken internal link on index.html: {href} -> {target}")

    # Check HOLI_SCHEDULE & countdown tick unchanged vs ux-improvements
    base_idx = subprocess.check_output(["git", "show", "ux-improvements:index.html"]).decode("utf-8")
    for pat_name, pat in (
        ("HOLI_SCHEDULE", r"const HOLI_SCHEDULE=\[.*?\];"),
        ("countdown_tick", r"function tick\(\)\{.*?\}"),
    ):
        mm = re.search(pat, base_idx, re.S)
        mc = re.search(pat, idx_txt, re.S)
        if not mm or not mc or mm.group(0) != mc.group(0):
            errors.append(f"{pat_name} changed compared to ux-improvements")

    if errors:
        print("CTR & STATIC JSON-LD CHECK FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("OK: Static JSON-LD, CTR titles, and March 23 spoke link verified.")
    print(f"  EN <title> ({len(en_title)} chars): {en_title}")
    print(f"  EN meta description ({len(en_desc)} chars): {en_desc}")
    print(f"  HI <title> ({len(hi_title)} chars): {hi_title}")
    print(f"  HI meta description ({len(hi_desc)} chars): {hi_desc}")
    print(f"  Static JSON-LD blocks parsed ({len(schema_summary)}): {', '.join(schema_summary)}")
    print("  #scent-match-bar -> /blog/why-some-calendars-say-holi-23-march-2027/: True")
    print("  All internal links resolve: True")
    print("  HOLI_SCHEDULE & countdown JS unchanged: True")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
