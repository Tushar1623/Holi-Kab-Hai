# Homepage Textbook & Utility Audit (`main` @ `71144e1ec2de2ed887570d65ce410d39a5af92d7`)

## 1. Before Word Count & Verified-Gate Status
- **Homepage visible word count (`index.html`):** `10,783` words
- **`march-22-23-audit.md` on this branch:** Not found on `main` / `feat/homepage-interactive-utility-and-mobile-ux`.
  - Per Verified-date gate: `Event` JSON-LD is **omitted** from `index.html`, and City Quick-Check holiday dates are labeled **subject to final Panchang and official confirmation**.
- **`scripts/astronomy.py` on `main`:** Did not exist on `main`; created `scripts/astronomy.py` (stdlib `math`, `datetime` only) and imported it from `scripts/build_blog.py`.
- **Social preview images (`index.html`):** `og:image` and `twitter:image` point to `/assets/og-holi-2026.webp`, which does not exist in `assets/` (flagged for owner; tags left unchanged).

## 2. Textbook Sections in `index.html`
| Section | Line Numbers | Word Count | Target Spoke Post |
|---|---|---|---|
| What is a Tithi? (Lunar perigee/apogee speed, Kshaya Tithi, Vriddhi Tithi) | `909–915` | 319 | `/blog/phalguna-month-explained/` (`content/blog/39-phalguna-month-explained.md`) |
| Phalgun Purnima — The Specific Full Moon of Holi | `916–922` | 286 | `/blog/phalguna-month-explained/` |
| Surya Siddhanta — India's Ancient Mathematical Astronomy System | `923–929` | 303 | `/blog/phalguna-month-explained/` |
| Pradosh Kaal — The Muhurat Rule for Holika Dahan | `930–936` | 283 | `/blog/phalguna-month-explained/` |
| Adhika Maas — Why Holi Dates Jump Between Years | `937–943` | 313 | `/blog/phalguna-month-explained/` |
| Regional Panchang Variations | `944–950` | 313 | `/blog/phalguna-month-explained/` |

## 3. Existing Built Guides for City Quick-Check Links (`main`)
- Kolkata: `/blog/holi-in-kolkata/`
- Jaipur: `/blog/holi-in-rajasthan/`
- Mathura / Varanasi: `/blog/braj-holi-guide/`
- Delhi, Mumbai, Bengaluru, Chennai, Hyderabad, Lucknow, Patna, Ahmedabad, Bhubaneswar, Pune: `/blog/holi-faq/`
