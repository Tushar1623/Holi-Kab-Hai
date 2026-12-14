# HoliKabHai.co.in — Step 1 Regional & URL Convention Audit (`main` Baseline)

- **Branch:** `feat/programmatic-state-holi-pages` (from `main` at `71144e1ec2de2ed887570d65ce410d39a5af92d7`)
- **URL Convention:** `/blog/<slug>/` (`blog/<slug>/index.html`, built by `scripts/build_blog.py`)
- **Python Dependencies:** `requirements.txt` does **not** exist; build uses Python 3 standard library only (`csv`, `datetime`, `glob`, `html`, `os`, `re`, `math`, `json`).

## 1. Existing Regional / State Posts on `main`
- **West Bengal / Dol Jatra (EN):**
  - `/blog/holi-in-kolkata/` — `Holi in Kolkata: Where to Celebrate Dol Jatra and Holi in the City` *(chosen for in-place West Bengal consolidation)*
  - `/blog/basanta-utsav-shantiniketan/` — `Basanta Utsav at Shantiniketan: Bengal's Spring Festival and Holi`
  - `/blog/holi-in-bengal-vs-north-india/` — `Holi in Bengal vs North India: How the Celebrations Differ`
- **West Bengal / Dol Jatra (BN):** `/blog/holi-2027-paschimbanga/`, `/blog/dol-jatra-2027/`, `/blog/dol-purnima-2027/`, `/blog/basanta-utsav-2027/`, `/blog/kolkata-holi-2027/`
- **Braj / UP / North India (EN):** `/blog/braj-holi-guide/`, `/blog/lathmar-holi-barsana/`, `/blog/phoolon-wali-holi/`, `/blog/hola-mohalla-anandpur-sahib/`, `/blog/holi-in-punjab/`, `/blog/holi-in-rajasthan/`, `/blog/shigmo-goa/`, `/blog/yaoshang-manipur/`
- **State Posts (HI):** `/blog/holi-2027-bihar/`, `/blog/holi-2027-madhya-pradesh/`, `/blog/holi-2027-rajasthan/`, `/blog/holi-2027-uttar-pradesh/`

## 2. Homepage `#regional` Section (`index.html`)
- `<h2>`: `Regional Holi Celebrations Across India`
- `<h3>` blocks: `Dol Jatra / Dol Purnima / Basanta Utsav`, `Lathmar Holi in Barsana & Nandgaon`, `Hola Mohalla`, `Shigmo: Goa's 14-Day Spring Festival`, `Kaman Pandigai / Kama Dahanam in South India`, `Royal Holi in Rajasthan`.
