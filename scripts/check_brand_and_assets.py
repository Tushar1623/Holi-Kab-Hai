"""Pure-Python verification script for brand entity signals, widget, framing, and press hub."""

from __future__ import annotations

import json
import os
import re
import subprocess
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = "https://holikabhai.co.in"


def resolve_internal_path(href: str) -> str:
    rel = href.lstrip("/")
    if not rel:
        return os.path.join(ROOT, "index.html")
    if rel.endswith("/"):
        return os.path.join(ROOT, rel, "index.html")
    return os.path.join(ROOT, rel)


def check_internal_links(html_text: str, source_name: str, errors: list[str]) -> None:
    for href in re.findall(r'(?:href|src)="(/[^"]*)"', html_text):
        clean_href = href.split("#")[0]
        if not clean_href:
            continue
        target = resolve_internal_path(clean_href)
        if not os.path.exists(target):
            errors.append(f"{source_name}: broken internal path {href} -> {target}")


def main() -> int:
    errors: list[str] = []

    # 1. Widget checks
    widget_path = os.path.join(ROOT, "embed", "holi-2027-widget.html")
    if not os.path.isfile(widget_path):
        errors.append("Missing embed/holi-2027-widget.html")
        widget_size = 0
    else:
        widget_size = os.path.getsize(widget_path)
        if widget_size >= 15 * 1024:
            errors.append(f"Widget size {widget_size} bytes >= 15 KB")
        w_txt = open(widget_path, "r", encoding="utf-8").read()
        if '<meta name="robots" content="noindex, follow">' not in w_txt:
            errors.append("Widget missing <meta name=\"robots\" content=\"noindex, follow\">")
        if "Powered by HoliKabHai.co.in" not in w_txt:
            errors.append("Widget missing 'Powered by HoliKabHai.co.in' attribution")
        if re.search(r"<script[^>]+src=", w_txt, re.I):
            errors.append("Widget contains external <script src>")
        if re.search(r"<link[^>]+href=", w_txt, re.I):
            errors.append("Widget contains external <link href>")
        if re.search(r"\bfetch\s*\(|XMLHttpRequest", w_txt, re.I):
            errors.append("Widget contains fetch/XHR network call")
        for ext_url in re.findall(r'(?:src|href)="(https?://[^"]+)"', w_txt, re.I):
            if ext_url != "https://holikabhai.co.in/":
                errors.append(f"Widget has unexpected external URL: {ext_url}")
        for tok in ("[", "]", "DRAFT:", "TODO"):
            if tok in w_txt:
                errors.append(f"Widget contains placeholder token {tok!r}")

    # 2. Framing rule in .htaccess
    htaccess_path = os.path.join(ROOT, ".htaccess")
    if not os.path.isfile(htaccess_path):
        errors.append("Missing .htaccess")
    else:
        ht_txt = open(htaccess_path, "r", encoding="utf-8").read()
        if 'm#^/embed/#' not in ht_txt:
            errors.append(".htaccess missing /embed/ framing rule")
        if "Header unset X-Frame-Options" not in ht_txt:
            errors.append(".htaccess missing Header unset X-Frame-Options inside /embed/ block")
        if 'Header set Content-Security-Policy "frame-ancestors *"' not in ht_txt:
            errors.append('.htaccess missing Content-Security-Policy "frame-ancestors *"')

    # 3. Press hub & footer links
    press_path = os.path.join(ROOT, "press", "index.html")
    if not os.path.isfile(press_path):
        errors.append("Missing press/index.html")
    else:
        p_txt = open(press_path, "r", encoding="utf-8").read()
        if "/embed/holi-2027-widget.html" not in p_txt:
            errors.append("press/index.html missing /embed/holi-2027-widget.html")
        if "Powered by HoliKabHai.co.in" not in p_txt:
            errors.append("press/index.html missing branded attribution in embed snippet")
        check_internal_links(p_txt, "press/index.html", errors)
        for tok in ("[", "]", "DRAFT:", "TODO"):
            if tok in p_txt:
                errors.append(f"press/index.html contains placeholder token {tok!r}")

    # 4. Sitemap checks
    sitemap_path = os.path.join(ROOT, "sitemap.xml")
    tree = ET.parse(sitemap_path)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text.strip() for el in tree.getroot().findall("sm:url/sm:loc", ns) if el.text]
    if any("/embed/" in loc for loc in locs):
        errors.append("sitemap.xml must not contain /embed/")
    if any("/data/" in loc for loc in locs):
        errors.append("sitemap.xml must not contain /data/")
    if f"{BASE_URL}/press/" not in locs:
        errors.append("sitemap.xml missing /press/")
    for loc in locs:
        if loc.startswith(BASE_URL):
            rel = loc[len(BASE_URL):]
            target = resolve_internal_path(rel)
            if not os.path.exists(target):
                errors.append(f"sitemap.xml broken URL {loc} -> {target}")

    # 5. JSON endpoint checks (2027-only)
    json_path = os.path.join(ROOT, "data", "holi-2027.json")
    if not os.path.isfile(json_path):
        errors.append("Missing data/holi-2027.json")
    else:
        raw_json = open(json_path, "r", encoding="utf-8").read()
        if "2028" in raw_json or "2030" in raw_json:
            errors.append("data/holi-2027.json must not contain 2028 or 2030 entries")
        try:
            jdata = json.loads(raw_json)
            for k in ("holika_dahan", "rangwali_holi"):
                if k not in jdata or "status" not in jdata[k]:
                    errors.append(f"data/holi-2027.json missing {k}.status")
                elif jdata[k]["status"] not in ("verified", "pending"):
                    errors.append(f"Invalid status on {k}: {jdata[k]['status']}")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in data/holi-2027.json: {exc}")

    # 6. Index.html brand JSON-LD, footer links, and HOLI_SCHEDULE check
    index_txt = open(os.path.join(ROOT, "index.html"), "r", encoding="utf-8").read()
    ftr = re.search(r"<footer.*?</footer>", index_txt, re.S)
    if not ftr:
        errors.append("index.html missing <footer>")
    else:
        check_internal_links(ftr.group(0), "index.html footer", errors)

    ld_blocks = re.findall(
        r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
        index_txt,
        flags=re.S,
    )
    ws_obj = None
    org_obj = None
    for blk in ld_blocks:
        s = blk.strip()
        if not s:
            continue
        try:
            obj = json.loads(s)
        except json.JSONDecodeError as exc:
            errors.append(f"index.html invalid JSON-LD: {exc}")
            continue
        if isinstance(obj, dict):
            if obj.get("@type") == "WebSite":
                ws_obj = obj
            elif obj.get("@type") == "Organization":
                org_obj = obj

    if not ws_obj or ws_obj.get("name") != "HoliKabHai" or not str(ws_obj.get("url", "")).startswith("https://"):
        errors.append("Invalid or missing WebSite JSON-LD on index.html")
    if not org_obj or org_obj.get("name") != "HoliKabHai" or not str(org_obj.get("url", "")).startswith("https://"):
        errors.append("Invalid or missing Organization JSON-LD on index.html")
    elif "sameAs" in org_obj:
        for item in org_obj["sameAs"]:
            if not item or any(tok in item for tok in ("[", "]", "DRAFT:", "TODO")):
                errors.append(f"Invalid sameAs entry: {item!r}")

    main_idx = subprocess.check_output(["git", "show", "main:index.html"]).decode("utf-8")
    m_main = re.search(r"const HOLI_SCHEDULE=\[.*?\];", main_idx, re.S)
    m_curr = re.search(r"const HOLI_SCHEDULE=\[.*?\];", index_txt, re.S)
    if not m_main or not m_curr or m_main.group(0) != m_curr.group(0):
        errors.append("HOLI_SCHEDULE changed compared to main")

    if errors:
        print("BRAND AND ASSET CHECK FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("OK: All brand entity, widget, framing, press hub, 2027-only JSON, and sitemap checks passed.")
    print(f"  Widget size: {widget_size} bytes (< 15360), noindex, follow, Powered by HoliKabHai.co.in")
    print("  Framing rule: .htaccess /embed/ exemption with frame-ancestors * and Header unset X-Frame-Options")
    print("  Sitemap: /press/ present; /embed/ and /data/ absent")
    print("  HOLI_SCHEDULE unchanged: True")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
