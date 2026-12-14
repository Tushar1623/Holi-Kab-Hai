# Regional Holi Audit (`main` @ `71144e1ec2de2ed887570d65ce410d39a5af92d7`)

## 1. URL Convention & Build Stack
- **URL pattern:** `/blog/<slug>/` (each post outputs to `blog/<slug>/index.html`).
- **`requirements.txt`:** Does not exist. `scripts/build_blog.py` uses only the Python standard library (`datetime`, `glob`, `html`, `os`, `re`).

## 2. Existing Regional Posts & Sections

### English Blog Posts (`content/blog/*.md`)
| Source File | Exact URL | `<title>` | `<h1>` |
|---|---|---|---|
| `content/blog/47-holi-in-kolkata.md` | `/blog/holi-in-kolkata/` | Holi in Kolkata: Where to Celebrate Dol Jatra and Holi in the City | Holi in Kolkata: Where to Celebrate Dol Jatra and Holi in the City |
| `content/blog/24-basanta-utsav-shantiniketan.md` | `/blog/basanta-utsav-shantiniketan/` | Basanta Utsav at Shantiniketan: Bengal's Spring Festival and Holi | Basanta Utsav at Shantiniketan: Bengal's Spring Festival and Holi |
| `content/blog/48-holi-in-bengal-vs-north-india.md` | `/blog/holi-in-bengal-vs-north-india/` | Holi in Bengal vs North India: How the Celebrations Differ | Holi in Bengal vs North India: How the Celebrations Differ |
| `content/blog/21-lathmar-holi-barsana.md` | `/blog/lathmar-holi-barsana/` | Lathmar Holi in Barsana: The Playful Festival of Sticks and Colours | Lathmar Holi in Barsana: The Playful Festival of Sticks and Colours |
| `content/blog/22-braj-holi-guide.md` | `/blog/braj-holi-guide/` | Braj Holi Guide: Mathura, Vrindavan and Nandgaon Celebrations | Braj Holi Guide: Mathura, Vrindavan and Nandgaon Celebrations |
| `content/blog/23-phoolon-wali-holi.md` | `/blog/phoolon-wali-holi/` | Phoolon Wali Holi in Vrindavan: The Flower Festival Explained | Phoolon Wali Holi in Vrindavan: The Flower Festival Explained |

### Bengali Blog Post (`content/bengali/*.md`)
| Source File | Exact URL | `<title>` | `<h1>` |
|---|---|---|---|
| `content/bengali/05-dol-purnima-2027.md` | `/blog/dol-purnima-2027/` | দোল পূর্ণিমা ২০২৭: তারিখ, সময় এবং শুভ মুহূর্ত | দোল পূর্ণিমা ২০২৭: তারিখ, সময় এবং শুভ মুহূর্ত |

### Homepage Regional Section (`index.html`, `#regional`)
- Section `#regional` covers:
  - Lathmar Holi in Barsana & Nandgaon (Mathura, Uttar Pradesh)
  - Dol Jatra / Dol Purnima / Basanta Utsav (West Bengal & Odisha)
  - Hola Mohalla (Anandpur Sahib, Punjab)
  - Shigmo (Goa)
  - Kaman Pandigai / Kamadahana (South India)
  - Royal Holi in Rajasthan (Jaipur, Udaipur & Pushkar)

## 3. Existing Verified 2027 Panchang Data Search
- **Core 2027 Dates (`index.html`):** Holika Dahan = Sunday, March 21, 2027; Rangwali Holi = Monday, March 22, 2027.
- **Purnima Tithi Start/End (`index.html`):** Only approximate text (`March 21 ~4:00 PM IST`) is present on `main`; no verified 2027 Drik/Bangla Panjika start/end timestamps exist in `index.html`, `content/`, or `assets/` (which is empty).
- **Dol Purnima (West Bengal) & Dola Purnima (Odisha):** No verified 2027 Bangla Panjika or Odisha Panjika date exists in the repo. Marked **Pending Bangla Panjika confirmation** / **Pending Odisha Panjika confirmation**, describing the Purnima udaya tithi overlap across March 21–22, 2027.
- **Multi-day Observances (Rang Panchami, Lathmar Holi, Braj Holi):** `index.html` contains an unverified estimate (`approximately February 12–13`) for Lathmar Holi 2027 and no verified 2027 Rang Panchami or Braj Holi schedule. Marked **Pending Panchang confirmation for 2027**.
