# Hinglish & Hindi Gap Audit (`fix/hinglish-hindi-gap`)

**Base:** `main` (`2660122` / `f4cb0c2`)

## 1. Existing Hinglish Guide Search
- **Existing URL:** `https://holikabhai.co.in/blog/2027-mein-holi-kab-hai/` (source: `content/hindi/02-2027-mein-holi-kab-hai.md`)
- **Current `<html lang>`:** `hi` (**Needs fix -> `en-IN`** per Task 2, since Hinglish is Latin-script Hindi)
- **Current `<title>` (`54 chars`):** `2027 Mein Holi Kab Hai? March 21 or 22 & Muhurat Guide`
- **Current `<h1>`:** `2027 Mein Holi Kab Hai? March 21 or 22 & Muhurat Guide`
- **Canonical:** `https://holikabhai.co.in/blog/2027-mein-holi-kab-hai/` (self-referencing)
- **`hreflang`:** `[]` (already excluded from all `hreflang` clusters)
- **Sitemap:** Present (`124` URLs total; optimizing in place keeps count at `124`).

## 2. Hindi Hub vs. Hindi Spoke Cannibalization Audit
| Page | `<html lang>` | `<title>` (Chars) | `<h1>` | Canonical | `hreflang` |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `/` ([index.html](file:///c:/Users/lenovo/Downloads/holikabhai/index.html)) | `en-IN` | `Holi 2027: March 22 or 23? Bhadra Time & City Muhurat` (`53`) | `Holi Kab Hai 2027? Dates, Muhurat & 20-Year Calendar` | `https://holikabhai.co.in/` | `en`, `hi`, `bn`, `x-default` |
| `/hi/` ([hi/index.html](file:///c:/Users/lenovo/Downloads/holikabhai/hi/index.html)) | `hi` | `होली 2027 हिंदी ब्लॉग, मुहूर्त और सभी गाइड — HoliKabHai` (`55`) | `होली 2027: सभी हिंदी लेख और गाइड` | `https://holikabhai.co.in/hi/` | `en`, `hi`, `bn`, `x-default` |
| `/hi/holi-kab-hai-2027/` ([hi/holi-kab-hai-2027/index.html](file:///c:/Users/lenovo/Downloads/holikabhai/hi/holi-kab-hai-2027/index.html)) | `hi` | `होली 2027: 21 या 22 मार्च? भद्रा काल, मुहूर्त और छुट्टी` (`55`) | `होली कब है 2027? तारीख, दिन और होलिका दहन की पूरी जानकारी` | `https://holikabhai.co.in/hi/holi-kab-hai-2027/` | None (excluded) |

- `/hi/index.html` already links prominently to both `/hi/holi-kab-hai-2027/` and `/blog/2027-mein-holi-kab-hai/`.
- All `16` Hindi posts in `content/hindi/*.md` have distinct titles and H1s with zero cannibalization against `होली कब है 2027`.
- **Language switcher:** Uses real crawlable `<a href="...">` links (`/`, `/hi/`, `/bn/`) with zero JS-only swaps, zero `#` targets, and zero dangling `/mr/` or `/gu/` links.
- **March 22 vs. 23 spoke in `sitemap.xml`:** `https://holikabhai.co.in/blog/why-some-calendars-say-holi-23-march-2027/`.

## 3. Verified 2027 Panchang & Bhadra Data Inventory
- `data/holi-2027.json` & `data/holi_dates.json`:
  - Holika Dahan: `2027-03-21` (`Sunday, March 21, 2027`)
  - Rangwali Holi: `2027-03-22` (`Monday, March 22, 2027`)
  - 2026: `2026-03-03` (Tue) / `2026-03-04` (Wed); 2028: `2028-03-10` (Fri) / `2028-03-11` (Sat); 2030: `2030-03-19` (Tue) / `2030-03-20` (Wed)
- `index.html` (Tithi Timeline & Quick Answer):
  - Phalguna Purnima Tithi: `March 21, 2027, 6:21 PM IST` → `March 22, 2027, 4:13 PM IST`
  - New Delhi Pradosh Muhurat: `6:33 PM – 8:55 PM IST` (`March 21, 2027`)
  - Bhadra Kaal: `6:21 PM (Mar 21) – 5:14 AM IST (Mar 22)` (`Bhadra Punchha`: `1:26 AM – 2:31 AM`; `Bhadra Mukha`: `2:31 AM – 4:20 AM`; New Delhi after-Bhadra: `5:14 AM – 6:23 AM IST`)
- `scripts/astronomy.py` & `data/states_holi_2027.json`: Precomputed 2027 sunrise/sunset/Rahu Kaal/Pradosh Kaal for 14 cities and 6 states.

## 4. Hardcoded Sitemap URL Count Checks
- `scripts/verify_all_seo_fixes.py`, `scripts/verify_adsense_readiness.py`, `scripts/audit_homepage_bloat.py`: **0** hardcoded `124` assertions.
- `scripts/verify_live_deployment.py:258`: checks `len(sitemap_locs) == 124` (since we optimize the existing Hinglish page in place, sitemap stays `124` URLs).
