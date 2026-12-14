# HoliKabHai.co.in — Step 1 Navigation Audit (`main` Baseline)

## 1. Three Existing Navigation Templates Side by Side
| Page Type | Source File & Lines | Current Nav Items & Targets | Uses `#` Anchors or Real Paths? |
|---|---|---|---|
| **Homepage (`/`)** | `index.html:516–536` | `Dates` (`#dates`), `Muhurat` (`#astro`), `Regional` (`#regional`), `Safety` (`#health`), `Blog` (`/blog/`), `FAQ` (`#faq`) + JS lang switcher (`EN`, `हिं`, `বাং`, `मर`, `ગુ`) | 5 of 6 primary items are `#` anchors; `mr`/`gu`/`bn` have no translated pages |
| **Blog Index (`/blog/`)** | `blog/index.html:61–67` (from `scripts/build_blog.py:379–385`) | `Holi 2027 Date` (`/`), `Blog` (`/blog/`), `हिंदी` (`/hi/holi-kab-hai-2027/`), `About` (`/about/`), `Contact` (`/contact/`) | Real paths (different items & order from `/`) |
| **Blog Posts (`/blog/<slug>/`)** | `scripts/build_blog.py:379–385` (`HEADER_HTML`) | `Holi 2027 Date` (`/`), `Blog` (`/blog/`), `हिंदी` (`/hi/holi-kab-hai-2027/`), `About` (`/about/`), `Contact` (`/contact/`) | Real paths (identical to `/blog/`, mismatches `/`) |

## 2. Page Inventory on `main` (`97` Total HTML Pages)
- **Root & Hindi:** `/` (`index.html`), `/hi/holi-kab-hai-2027/` (`hi/holi-kab-hai-2027/index.html`)
- **Trust Pages (`5`):** `/about/`, `/contact/`, `/privacy-policy/`, `/terms-of-service/`, `/disclaimer/`
- **Blog Index (`1`):** `/blog/`
- **Generated Blog Posts (`90`):** `50` English (`content/blog/*.md`), `20` Hindi (`content/hindi/*.md`), `20` Bengali (`content/bengali/*.md`)

## 3. High-Intent Sub-Page Availability Check
| Requested Topic | Status on `main` | Actual Existing Path(s) |
|---|---|---|
| Holi 2027 Date | Exists | `/` (EN), `/hi/holi-kab-hai-2027/` (HI) |
| Holiday List | Missing in EN (exists in HI/BN) | `/blog/holi-2027-chhuti/` (HI), `/blog/holi-chhuti-2027/` (BN) |
| Dol Jatra (West Bengal) | Exists | `/blog/holi-in-kolkata/` (EN), `/blog/holi-in-bengal-vs-north-india/` (EN), `/blog/dol-jatra-2027/` (BN) |
| Holika Dahan Puja Vidhi | **Does not exist** | — |
| March 22 vs 23 | **Does not exist** | — |
| Holi Puja 2027 | **Does not exist** | — |
| Muhurat | Missing in EN (exists in HI/BN) | `/blog/holika-dahan-2027-muhurat/` (HI), `/blog/holika-dahan-2027-shubho-muhurto/` (BN) |
| Regional Holi | Exists as individual guides | `/blog/braj-holi-guide/`, `/blog/lathmar-holi-barsana/`, `/blog/shigmo-goa/`, `/blog/hola-mohalla-anandpur-sahib/` |
| FAQ | Exists | `/blog/holi-faq/` (EN) |
