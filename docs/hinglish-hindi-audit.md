# Hinglish, Hindi Gap & Eastern-City Muhurat Audit (`fix/hinglish-hindi-gap-and-muhurat`)

**Base:** `main` (`2660122` / `f4cb0c2`)

## 1. Existing Hinglish Guide Search
- **Existing URL:** `https://holikabhai.co.in/blog/2027-mein-holi-kab-hai/` (source: `content/hindi/02-2027-mein-holi-kab-hai.md`)
- **Current `<html lang>`:** `hi` (**Needs fix -> `en-IN`**; current body is Devanagari with `[तारीख]` placeholder)
- **Current `<title>` (`54 chars`):** `2027 Mein Holi Kab Hai? March 21 or 22 & Muhurat Guide`
- **Canonical:** `https://holikabhai.co.in/blog/2027-mein-holi-kab-hai/` (`hreflang`: `[]`, `124` sitemap URLs)

## 2. Hindi Hub vs. Spoke & Switcher Audit
- `/hi/` (`hi/index.html`, `lang="hi"`, `55 chars`): links prominently to `/hi/holi-kab-hai-2027/` and `/blog/2027-mein-holi-kab-hai/`; distinct `<title>` and `<h1>` from `/hi/holi-kab-hai-2027/`.
- Switcher on `/`, `/hi/`, `/bn/`: real `<a href="...">` links (`/`, `/hi/`, `/bn/`), zero `#` or JS-only swaps, zero `/mr/` or `/gu/` links.
- March 22 vs. 23 spoke in `sitemap.xml`: `https://holikabhai.co.in/blog/why-some-calendars-say-holi-23-march-2027/`.

## 3. 14-City Pradosh / Purnima Overlap Bug (`scripts/astronomy.py`)
Phalguna Purnima begins at **`6:21 PM IST`** (`18:21`) on **Sunday, March 21, 2027**. Currently `compute_city_day_timings()` sets `pradosh_kaal` start directly to `local_sunset`, causing **6 cities** with `local_sunset < 6:21 PM IST` to advertise Muhurat start times *before* Purnima begins:
- **Kolkata:** sunset `5:47 PM IST` → old `5:47 PM – 8:11 PM IST` (34 min early)
- **Bhubaneswar:** sunset `5:57 PM IST` → old `5:57 PM – 8:21 PM IST` (24 min early)
- **Patna:** sunset `6:00 PM IST` → old `6:00 PM – 8:24 PM IST` (21 min early)
- **Varanasi:** sunset `6:09 PM IST` → old `6:09 PM – 8:33 PM IST` (12 min early)
- **Lucknow:** sunset `6:17 PM IST` → old `6:17 PM – 8:41 PM IST` (4 min early)
- **Chennai:** sunset `6:19 PM IST` → old `6:19 PM – 8:43 PM IST` (2 min early)

## 4. Hardcoded `124` Sitemap Count Checks
- `scripts/verify_all_seo_fixes.py`, `scripts/verify_adsense_readiness.py`, `scripts/audit_homepage_bloat.py`: `0` hardcoded `124` checks.
- `scripts/verify_live_deployment.py:258`: checks `len(sitemap_locs) == 124`.
