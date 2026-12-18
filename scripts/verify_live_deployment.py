#!/usr/bin/env python3
"""
Post-deploy live HTTP verification for https://holikabhai.co.in/.
Checks 10 consolidated 301 redirects (from .htaccess), /embed/ iframe headers,
core/multilingual/state routes, static JSON-LD, raster assets, /data/holi-2027.json,
and legal noindex + sitemap hygiene.

Pure Python stdlib only.
"""
import argparse
import html as html_lib
import json
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTACCESS = ROOT / ".htaccess"
USER_AGENT = "HoliKabHai-DeployCheck/1.0 (+https://holikabhai.co.in/)"


class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def http_request(url: str, timeout: int, method: str = "GET", follow: bool = True):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedirectHandler())
    try:
        with opener.open(req, timeout=timeout) as resp:
            body = resp.read() if method != "HEAD" else b""
            return resp.status, dict(resp.headers), body
    except urllib.error.HTTPError as exc:
        body = exc.read() if method != "HEAD" else b""
        return exc.code, dict(exc.headers), body


def load_htaccess_redirects() -> list[tuple[str, str]]:
    rules = []
    if not HTACCESS.exists():
        return rules
    for line in HTACCESS.read_text(encoding="utf-8").splitlines():
        mr = re.match(r"^\s*RewriteRule\s+\^([^?\s]+?)(?:/\?)?\$\s+(https://\S+)\s+\[[^\]]*R=301", line)
        if mr:
            src = "/" + mr.group(1).lstrip("/")
            if not src.endswith("/"):
                src += "/"
            rules.append((src, mr.group(2)))
            continue
        ma = re.match(r"^\s*Redirect\s+301\s+(\S+)\s+(\S+)", line)
        if ma:
            rules.append((ma.group(1), ma.group(2)))
    return rules


def get_header(headers: dict, name: str) -> str:
    lname = name.lower()
    for k, v in headers.items():
        if k.lower() == lname:
            return v
    return ""


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify live deployment of HoliKabHai.co.in")
    ap.add_argument("--base-url", default="https://holikabhai.co.in", help="Live base URL (default: https://holikabhai.co.in)")
    ap.add_argument("--timeout", type=int, default=15, help="HTTP request timeout in seconds (default: 15)")
    ap.add_argument("--bust-cache", action="store_true", help="Append ?_cb=<unix_timestamp> to GET page checks (excludes 301 redirect checks)")
    args = ap.parse_args()

    base = args.base_url.rstrip("/")
    timeout = args.timeout
    cb_qs = f"?_cb={int(time.time())}" if args.bust_cache else ""
    results = []  # (status_ok: bool, category: str, target: str, detail: str)

    def record(ok: bool, cat: str, target: str, detail: str):
        results.append((ok, cat, target, detail))

    # 0. Probe root Server and Hostinger/CDN cache headers
    server_hdr = "(unknown)"
    cache_headers = {}
    cache_hit_detected = False
    try:
        _, rhdrs, _ = http_request(base + "/" + cb_qs, timeout, method="HEAD", follow=True)
        server_hdr = get_header(rhdrs, "Server") or "(unset)"
        for ch_name in ("X-LiteSpeed-Cache", "X-HCDN-Cache-Status", "CF-Cache-Status", "Age", "Cache-Control"):
            val = get_header(rhdrs, ch_name)
            if val:
                cache_headers[ch_name] = val
                if ch_name in ("X-LiteSpeed-Cache", "X-HCDN-Cache-Status", "CF-Cache-Status") and "hit" in val.lower():
                    cache_hit_detected = True
                elif ch_name == "Age" and val.isdigit() and int(val) > 0:
                    cache_hit_detected = True
    except Exception as exc:
        server_hdr = f"(probe failed: {exc})"
    # 1. 10 Consolidated 301 Redirect Checks (No Auto-Follow)
    redirects = load_htaccess_redirects()
    if len(redirects) != 10:
        record(False, "301", ".htaccess", f"Expected 10 redirect rules in .htaccess, found {len(redirects)}")

    for src, expected_dst in redirects:
        url = base + src
        expected = expected_dst.replace("https://holikabhai.co.in", base) if base != "https://holikabhai.co.in" else expected_dst
        try:
            code, hdrs, _ = http_request(url, timeout, method="HEAD", follow=False)
            loc = get_header(hdrs, "Location")
            if code == 301 and loc == expected:
                tcode, _, _ = http_request(loc, timeout, method="HEAD", follow=False)
                if tcode == 200:
                    record(True, "301", src, f"301 -> {loc} (200)")
                else:
                    record(False, "301", src, f"301 -> {loc} returned HTTP {tcode} (expected 200)")
            elif code in (200, 404):
                record(
                    False,
                    "301",
                    src,
                    f"HTTP {code} (ALERT: live host is likely ignoring .htaccess; configure platform redirects like _redirects / vercel.json / Cloudflare Rules)",
                )
            else:
                record(False, "301", src, f"HTTP {code}, Location={loc!r} (expected 301 -> {expected})")
        except Exception as exc:
            record(False, "301", src, f"Request failed: {exc}")

    # 2. /embed/holi-2027-widget.html Iframe Header Check
    embed_path = "/embed/holi-2027-widget.html"
    try:
        code, hdrs, _ = http_request(base + embed_path, timeout, method="HEAD", follow=True)
        csp = get_header(hdrs, "Content-Security-Policy")
        xfo = get_header(hdrs, "X-Frame-Options").upper()
        ok = (code == 200) and ("frame-ancestors *" in csp) and (xfo not in ("SAMEORIGIN", "DENY"))
        record(ok, "EMBED", embed_path, f"HTTP {code} | CSP={csp!r} | XFO={xfo or '(unset)'}")
    except Exception as exc:
        record(False, "EMBED", embed_path, f"Request failed: {exc}")

    # 3. Core, Multilingual, State & Asset Live Checks
    core_routes = [
        "/",
        "/hi/",
        "/hi/holi-kab-hai-2027/",
        "/bn/",
        "/press/",
        "/about/",
        "/contact/",
        "/sitemap.xml",
        "/robots.txt",
        "/data/holi-2027.json",
        "/blog/why-some-calendars-say-holi-23-march-2027/",
        "/blog/2027-mein-holi-kab-hai/",
        "/blog/holika-dahan-2027-muhurat-timings/",
        "/blog/dol-jatra-2027-west-bengal/",
        "/blog/holi-2027-date-maharashtra/",
        "/blog/holi-2027-date-gujarat/",
        "/blog/holi-2027-date-odisha/",
        "/blog/holi-2027-date-bihar/",
        "/blog/holi-2027-date-uttar-pradesh/",
    ]
    bodies = {}
    for route in core_routes:
        try:
            code, _hdrs, body = http_request(base + route + cb_qs, timeout, method="GET", follow=True)
            bodies[route] = body.decode("utf-8", errors="replace")
            record(code == 200, "200", route, f"HTTP {code}")
        except Exception as exc:
            record(False, "200", route, f"Request failed: {exc}")

    # 3a. Live / <title>, 6 static JSON-LD blocks, og:image, Organization.logo
    home_html = bodies.get("/", "")
    if home_html:
        mt = re.search(r"<title>(.*?)</title>", home_html, re.S | re.I)
        title = html_lib.unescape(mt.group(1)).strip() if mt else ""
        expected_title = "Holi 2027: March 22 or 23? Bhadra Time & City Muhurat"
        record(title == expected_title, "SEO", "/", f"<title> = {title!r}")

        ld_blocks = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', home_html, re.S | re.I)
        parsed_types = []
        ld_ok = True
        org_logo = ""
        for blk in ld_blocks:
            try:
                obj = json.loads(blk)
                items = obj if isinstance(obj, list) else [obj]
                for it in items:
                    t = it.get("@type", "")
                    parsed_types.append(t)
                    if t == "Organization":
                        logo = it.get("logo")
                        org_logo = logo.get("url", "") if isinstance(logo, dict) else (logo or "")
            except Exception as exc:
                ld_ok = False
                record(False, "JSON-LD", "/", f"Invalid JSON-LD: {exc}")
        req_types = {"WebSite", "Organization", "BreadcrumbList", "FAQPage", "HowTo", "Event"}
        has_all = ld_ok and len(ld_blocks) >= 6 and req_types.issubset(set(parsed_types)) and parsed_types.count("Event") >= 2
        record(has_all, "JSON-LD", "/", f"blocks={len(ld_blocks)}, types={parsed_types}")

        mog = re.search(r'property="og:image"[^>]*content="([^"]+)"', home_html, re.I)
        og_url = mog.group(1) if mog else ""
        for asset_lbl, asset_url in [("og:image", og_url), ("Organization.logo", org_logo)]:
            if not asset_url:
                record(False, "ASSET", asset_lbl, "Missing URL")
                continue
            check_url = asset_url.replace("https://holikabhai.co.in", base) if base != "https://holikabhai.co.in" else asset_url
            try:
                acode, ahdrs, _ = http_request(check_url, timeout, method="HEAD", follow=True)
                ctype = get_header(ahdrs, "Content-Type")
                record(acode == 200 and ctype.lower().startswith("image/"), "ASSET", asset_lbl, f"HTTP {acode} | {ctype} | {asset_url}")
            except Exception as exc:
                record(False, "ASSET", asset_lbl, f"Request failed: {exc}")

    # 3b. Live /data/holi-2027.json
    data_txt = bodies.get("/data/holi-2027.json", "")
    if data_txt:
        try:
            d = json.loads(data_txt)
            raw_dump = json.dumps(d)
            ok = (d.get("status") == "verified") and ("2027-03-21" in raw_dump) and ("2027-03-22" in raw_dump)
            record(ok, "DATA", "/data/holi-2027.json", f"status={d.get('status')!r}, has 2027-03-21 & 2027-03-22")
        except Exception as exc:
            record(False, "DATA", "/data/holi-2027.json", f"Invalid JSON: {exc}")

    # 3b-bis. Root X-Frame-Options, /data/ 403 protection, and 404 noindex check
    try:
        rcode, rhdrs_root, _ = http_request(base + "/" + cb_qs, timeout, method="HEAD", follow=True)
        rxfo = get_header(rhdrs_root, "X-Frame-Options").upper()
        record(rcode == 200 and rxfo == "SAMEORIGIN", "SEC-HDR", "/", f"HTTP {rcode} | X-Frame-Options={rxfo or '(unset)'}")
    except Exception as exc:
        record(False, "SEC-HDR", "/", f"Request failed: {exc}")

    for blocked_path in ("/data/", "/data/author.json", "/data/nav.json"):
        try:
            bcode, _, _ = http_request(base + blocked_path, timeout, method="HEAD", follow=False)
            ok = (bcode == 403) if blocked_path == "/data/" else (bcode in (403, 404))
            record(ok, "DATA-BLK", blocked_path, f"HTTP {bcode}")
        except Exception as exc:
            record(False, "DATA-BLK", blocked_path, f"Request failed: {exc}")

    try:
        nf_code, _, nf_body = http_request(base + "/this-page-does-not-exist-test-404/", timeout, method="GET", follow=False)
        nf_txt = nf_body.decode("utf-8", errors="replace")
        nf_noindex = bool(re.search(r'<meta[^>]*name="robots"[^>]*content="[^"]*noindex', nf_txt, re.I))
        record(nf_code == 404 and nf_noindex, "404", "/this-page-does-not-exist-test-404/", f"HTTP {nf_code} | noindex={nf_noindex}")
    except Exception as exc:
        record(False, "404", "/this-page-does-not-exist-test-404/", f"Request failed: {exc}")

    # 3c. Live legal noindex & sitemap exclusion
    sitemap_txt = bodies.get("/sitemap.xml", "")
    sitemap_locs = set()
    if sitemap_txt:
        try:
            root_xml = ET.fromstring(sitemap_txt)
            ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            sitemap_locs = {el.text.strip() for el in root_xml.findall(".//sm:loc", ns) if el.text}
            record(len(sitemap_locs) == 124, "SITEMAP", "/sitemap.xml", f"urls={len(sitemap_locs)} (expected 124)")
        except Exception as exc:
            record(False, "SITEMAP", "/sitemap.xml", f"XML parse error: {exc}")

    for legal in ("/privacy-policy/", "/terms-of-service/", "/disclaimer/"):
        try:
            code, _hdrs, body = http_request(base + legal + cb_qs, timeout, method="GET", follow=True)
            txt = body.decode("utf-8", errors="replace")
            has_noindex = bool(re.search(r'<meta[^>]*name="robots"[^>]*content="[^"]*noindex', txt, re.I))
            in_sitemap = any(loc.endswith(legal) for loc in sitemap_locs)
            ok = (code == 200) and has_noindex and (not in_sitemap)
            record(ok, "LEGAL", legal, f"HTTP {code} | noindex={has_noindex} | in_sitemap={in_sitemap}")
        except Exception as exc:
            record(False, "LEGAL", legal, f"Request failed: {exc}")

    # Print summary table
    passed = sum(1 for r in results if r[0])
    failed = len(results) - passed
    cache_str = " | ".join(f"{k}: {v}" for k, v in cache_headers.items()) if cache_headers else "(none returned)"
    print(f"\n=== Live Deployment Verification ({base} | Server: {server_hdr}) ===")
    print(f"Cache Headers: {cache_str}")
    for ok, cat, target, detail in results:
        tag = "PASS" if ok else "FAIL"
        print(f"[{tag}] {cat:<7} | {target:<46} | {detail}")
    home_seo_failed = any((not ok) and cat in ("SEO", "JSON-LD") and tgt == "/" for ok, cat, tgt, _ in results)
    if home_seo_failed and cache_hit_detected:
        print("\nHINT: Cached response detected — purge Hostinger CDN / LiteSpeed cache in hPanel and re-run with --bust-cache.")
    print(f"\nSummary: {passed}/{len(results)} passed, {failed} failed.")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
