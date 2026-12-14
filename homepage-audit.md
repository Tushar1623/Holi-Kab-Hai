# Homepage Textbook & Utility Audit (`main` @ `71144e1ec2de2ed887570d65ce410d39a5af92d7`)

## 1. Before Word Count & Verified-Gate Status
- **Homepage visible word count (`index.html`):** `10,783` words
- **Verified-date gate (`march-22-23-audit.md` on `fix/homepage-march-22-vs-23-hook`):**
  - Holika Dahan 2027: **Sunday, March 21, 2027** (`20270321`, verified)
  - Rangwali Holi 2027: **Monday, March 22, 2027** (`20270322`, verified)
  - Therefore `Event` JSON-LD is **included** for both 2027 dates.
- **Social preview images (`index.html`):** `og:image` and `twitter:image` currently point to `/assets/og-holi-2026.webp`, which does not exist in `assets/` (empty on `main`). A static social preview image will be generated in `assets/og-holi-2027.png` and referenced.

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
- Delhi, Mumbai, Bengaluru, Chennai, Hyderabad, Lucknow, Patna, Ahmedabad, Bhubaneswar, Pune: `/blog/holi-faq/` / `/#dates`
