#!/usr/bin/env python3
"""
Shared navigation and footer Popular Guides renderer reading data/nav.json.
Used by scripts/build_blog.py and syncs into index.html between markers.
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAV_PATH = os.path.join(ROOT, "data", "nav.json")


def load_nav() -> dict:
    with open(NAV_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def render_nav_html(current_path: str = "/", indent: str = "  ") -> str:
    nav = load_nav()
    items = []
    for item in nav["primary"]:
        href = item["href"]
        label = html.escape(item["label"])
        is_active = current_path == href
        cls = ' class="active"' if is_active else ""
        aria = ' aria-current="page"' if is_active else ""
        children = item.get("children")
        if children:
            sub = "".join(
                f'<li><a href="{html.escape(c["href"], quote=True)}">{html.escape(c["label"])}</a></li>'
                for c in children
            )
            items.append(
                f'<li class="nav-more"><details><summary>{label}</summary><ul class="nav-more-menu" role="list">{sub}</ul></details></li>'
            )
        else:
            items.append(f'<li><a href="{html.escape(href, quote=True)}"{cls}{aria}>{label}</a></li>')

    trans = nav.get("translations", {}).get(current_path)
    lang_html = ""
    if trans:
        btns = "".join(
            f'<a class="lang-btn{" active" if t["href"] == current_path else ""}" href="{html.escape(t["href"], quote=True)}" hreflang="{t["lang"]}">{html.escape(t["label"])}</a>'
            for t in trans
        )
        lang_html = f'\n{indent}  <div class="lang-bar" role="group" aria-label="Language selector">{btns}</div>'

    return (
        f'<nav aria-label="Main navigation">\n'
        f'{indent}  <a href="/" class="logo"><em>Holi</em> Kab Hai</a>\n'
        f'{indent}  <ul class="nav-links" id="navLinks" role="list">\n'
        + "\n".join(f"{indent}    {li}" for li in items)
        + f"\n{indent}  </ul>"
        + lang_html
        + f'\n{indent}  <button class="menu-toggle" id="menuToggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="navLinks"><span></span><span></span><span></span></button>\n'
        f'{indent}</nav>'
    )


def render_popular_guides_html(indent: str = "      ") -> str:
    nav = load_nav()
    links = "\n".join(
        f'{indent}  <li><a href="{html.escape(g["href"], quote=True)}">{html.escape(g["label"])}</a></li>'
        for g in nav["popularGuides"]
    )
    return (
        f'{indent}<div class="popular-guides">\n'
        f'{indent}  <strong>Popular Guides:</strong>\n'
        f'{indent}  <ul role="list">\n{links}\n{indent}  </ul>\n'
        f'{indent}</div>'
    )


def sync_homepage() -> None:
    idx_path = os.path.join(ROOT, "index.html")
    with open(idx_path, "r", encoding="utf-8", newline="") as f:
        txt = f.read()
    nl = "\r\n" if "\r\n" in txt else "\n"

    nav_block = render_nav_html("/", "  ").replace("\n", nl)
    txt, n1 = re.subn(
        r"<!-- SHARED-NAV:START -->.*?<!-- SHARED-NAV:END -->",
        lambda _: f"<!-- SHARED-NAV:START -->{nl}  {nav_block}{nl}  <!-- SHARED-NAV:END -->",
        txt,
        count=1,
        flags=re.DOTALL,
    )
    assert n1 == 1, "SHARED-NAV markers not found in index.html"

    pop_block = render_popular_guides_html("      ").replace("\n", nl)
    txt, n2 = re.subn(
        r"<!-- SHARED-FOOTER-GUIDES:START -->.*?<!-- SHARED-FOOTER-GUIDES:END -->",
        lambda _: f"<!-- SHARED-FOOTER-GUIDES:START -->{nl}{pop_block}{nl}      <!-- SHARED-FOOTER-GUIDES:END -->",
        txt,
        count=1,
        flags=re.DOTALL,
    )
    assert n2 == 1, "SHARED-FOOTER-GUIDES markers not found in index.html"

    with open(idx_path, "w", encoding="utf-8", newline="") as f:
        f.write(txt)
    print("Synced shared nav and Popular Guides footer into index.html")
