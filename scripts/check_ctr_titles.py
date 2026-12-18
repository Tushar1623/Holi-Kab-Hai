"""Pure-Python (stdlib only) verification script for zero-click title CTR fixes."""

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


def check_page_meta(path: str, label: str, errors: list[str], min_title: int, max_title: int) -> tuple[str, str]:
    txt = open(path, "r", encoding="utf-8").read()

    m_title = re.search(r"<title>(.*?)</title>", txt, flags=re.S)
    if not m_title:
        errors.append(f"{label}: missing <title>")
        title = ""
    else:
        title = html_lib.unescape(m_title.group(1)).strip()
        if not (min_title <= len(title) <= max_title):
            errors.append(f"{label}: <title> length {len(title)} not in {min_title}-{max_title}: {title!r}")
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
    en_title, en_desc = check_page_meta(idx_path, "index.html", errors, 50, 60)

    hi_path = os.path.join(ROOT, "hi", "holi-kab-hai-2027", "index.html")
    hi_title, hi_desc = check_page_meta(hi_path, "hi/holi-kab-hai-2027/index.html", errors, 30, 60)

    idx_txt = open(idx_path, "r", encoding="utf-8").read()

    # Check scent-match bar & internal links
    if 'id="scent-match-bar"' not in idx_txt:
        errors.append("index.html missing #scent-match-bar above the fold")

    for href in re.findall(r'href="(/[^"]*)"', idx_txt):
        if href.startswith("/assets/"):
            continue
        target = resolve_internal(href)
        if not os.path.exists(target):
            errors.append(f"Broken internal link on index.html: {href} -> {target}")

    # Check all JSON-LD blocks on index.html parse as valid JSON
    ld_blocks = re.findall(
        r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
        idx_txt,
        flags=re.S,
    )
    parsed_count = 0
    for blk in ld_blocks:
        s = blk.strip()
        if not s:
            continue
        try:
            json.loads(s)
            parsed_count += 1
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON-LD block in index.html: {exc}")

    # Check HOLI_SCHEDULE & countdown tick unchanged vs main
    main_idx = subprocess.check_output(["git", "show", "main:index.html"]).decode("utf-8")
    for pat_name, pat in (
        ("HOLI_SCHEDULE", r"const HOLI_SCHEDULE=\[.*?\];"),
        ("countdown_tick", r"function tick\(\)\{.*?\}"),
    ):
        mm = re.search(pat, main_idx, re.S)
        mc = re.search(pat, idx_txt, re.S)
        if not mm or not mc or mm.group(0) != mc.group(0):
            errors.append(f"{pat_name} changed compared to main")

    if errors:
        print("CTR TITLE CHECK FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("OK: Zero-click title CTR checks passed.")
    print(f"  EN <title> ({len(en_title)} chars): {en_title}")
    print(f"  EN meta description ({len(en_desc)} chars): {en_desc}")
    print(f"  HI <title> ({len(hi_title)} chars): {hi_title}")
    print(f"  HI meta description ({len(hi_desc)} chars): {hi_desc}")
    print(f"  JSON-LD static blocks parsed: {parsed_count}")
    print("  All internal links on index.html resolve: True")
    print("  HOLI_SCHEDULE & countdown JS unchanged: True")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
