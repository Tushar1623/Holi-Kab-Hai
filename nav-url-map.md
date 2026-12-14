# HoliKabHai.co.in — Step 1 Navigation URL Map (`main` Baseline)

## 1. Priority Guide Slug Scan (`main` at `71144e1ec2de2ed887570d65ce410d39a5af92d7`)
| Requested Guide | Status on `main` | Exact Path |
|---|---|---|
| Holika Dahan 2027 Muhurat and City-Wise Timings | Exists (Hindi only; no EN page) | `/blog/holika-dahan-2027-muhurat/` |
| 20-Year Holi Calendar (2026–2046) | **Missing** (only 2027-only HI/BN calendars exist) | — |
| Holika Dahan Puja Vidhi | **Missing** | — |
| Holiday List / Dol Jatra (West Bengal) | Exists (EN Kolkata/Dol Jatra guide) | `/blog/holi-in-kolkata/` |
| Date Confusion Guide (March 21 vs 22 / 22 vs 23) | **Missing** | — |
| Blog index | Exists | `/blog/` |

## 2. Language Switcher URL Patterns on `main`
- **`index.html` (`L526–532`):** Client-side JS buttons (`EN`, `हिं`, `বাং`, `मर`, `ગુ`) mutating DOM strings in-place; only `EN` (`/`) and `हिं` (`/hi/holi-kab-hai-2027/`) have real translated pages.
- **`/blog/` & blog posts (`scripts/build_blog.py:382`):** Static `हिंदी` link pointing to `/hi/holi-kab-hai-2027/`.
