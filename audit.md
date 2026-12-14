# HoliKabHai.co.in — Inventory & Date Verification Audit

## 1. Project Structure
- Static HTML/CSS/Vanilla JS site (`index.html`, `hi/holi-kab-hai-2027/index.html`, trust pages `about/`, `contact/`, `privacy-policy/`, `terms-of-service/`, `disclaimer/`).
- Canonical date source: `data/holi-calendar.json` -> `assets/holi-calendar.js` + `assets/festival-timings.js` + `scripts/sync_holi_calendar.py`.
- Blog pages: `content/blog/*.md`, `content/hindi/*.md`, `content/bengali/*.md` -> `blog/<slug>/index.html` (`121` post directories).

## 2. Step 1 Search Inventory (Excluding `scripts/` Validators)
| Term | Match Count | Sample Locations |
|---|---:|---|
| `[VERIFY]` | 0 | — |
| `VERIFY` | 11 | `index.html:762`, `index.html:1312`, `index.html:1498` |
| `HinduTone` | 0 | — |
| `TODO` | 0 | — |
| `FIXME` | 0 | — |
| `TBD` | 0 | — |
| `Holi 2027` | 375 | `index.html:8`, `index.html:10`, `index.html:22` |
| `2028` | 26 | `index.html:543`, `index.html:544`, `index.html:545` |
| `2030` | 14 | `index.html:621`, `index.html:623`, `index.html:624` |
| `Holika Dahan` | 349 | `index.html:8`, `index.html:9`, `index.html:10` |

## 3. Holi & Holika Dahan Dates (2026–2045)
| Year | Holika Dahan | Rangwali Holi | Status | Flag |
|---:|---|---|---|---|
| 2026 | Tue, Mar 03, 2026 (`2026-03-03`) | Wed, Mar 04, 2026 (`2026-03-04`) | confirmed | — |
| 2027 | Sun, Mar 21, 2027 (`2027-03-21`) | Mon, Mar 22, 2027 (`2027-03-22`) | confirmed | Adhika Maas forward shift (+18d) |
| 2028 | Fri, Mar 10, 2028 (`2028-03-10`) | Sat, Mar 11, 2028 (`2028-03-11`) | confirmed | — |
| 2029 | Wed, Feb 28, 2029 (`2029-02-28`) | Thu, Mar 01, 2029 (`2029-03-01`) | confirmed | February date |
| 2030 | Tue, Mar 19, 2030 (`2030-03-19`) | Wed, Mar 20, 2030 (`2030-03-20`) | confirmed | Adhika Maas forward shift (+19d) |
| 2031 | Sat, Mar 08, 2031 (`2031-03-08`) | Sun, Mar 09, 2031 (`2031-03-09`) | confirmed | — |
| 2032 | Wed, Feb 25, 2032 (`2032-02-25`) | Thu, Feb 26, 2032 (`2032-02-26`) | projected | February date; Unverified projection |
| 2033 | Tue, Mar 15, 2033 (`2033-03-15`) | Wed, Mar 16, 2033 (`2033-03-16`) | projected | Adhika Maas forward shift (+18d); Unverified projection |
| 2034 | Sun, Mar 05, 2034 (`2034-03-05`) | Mon, Mar 06, 2034 (`2034-03-06`) | projected | Unverified projection |
| 2035 | Fri, Mar 23, 2035 (`2035-03-23`) | Sat, Mar 24, 2035 (`2035-03-24`) | projected | Adhika Maas forward shift (+18d); Unverified projection |
| 2036 | Tue, Mar 11, 2036 (`2036-03-11`) | Wed, Mar 12, 2036 (`2036-03-12`) | projected | Unverified projection |
| 2037 | Sun, Mar 01, 2037 (`2037-03-01`) | Mon, Mar 02, 2037 (`2037-03-02`) | projected | Unverified projection |
| 2038 | Fri, Feb 19, 2038 (`2038-02-19`) | Sat, Feb 20, 2038 (`2038-02-20`) | projected | February date; Unverified projection |
| 2039 | Thu, Mar 10, 2039 (`2039-03-10`) | Fri, Mar 11, 2039 (`2039-03-11`) | projected | Adhika Maas forward shift (+19d); Unverified projection |
| 2040 | Wed, Feb 29, 2040 (`2040-02-29`) | Thu, Mar 01, 2040 (`2040-03-01`) | projected | February date; Unverified projection |
| 2041 | Mon, Mar 18, 2041 (`2041-03-18`) | Tue, Mar 19, 2041 (`2041-03-19`) | projected | Adhika Maas forward shift (+17d); Unverified projection |
| 2042 | Sat, Mar 08, 2042 (`2042-03-08`) | Sun, Mar 09, 2042 (`2042-03-09`) | projected | Unverified projection |
| 2043 | Thu, Feb 26, 2043 (`2043-02-26`) | Fri, Feb 27, 2043 (`2043-02-27`) | projected | February date; Unverified projection |
| 2044 | Tue, Mar 15, 2044 (`2044-03-15`) | Wed, Mar 16, 2044 (`2044-03-16`) | projected | Adhika Maas forward shift (+18d); Unverified projection |
| 2045 | Sun, Mar 05, 2045 (`2045-03-05`) | Mon, Mar 06, 2045 (`2045-03-06`) | projected | Unverified projection |

## Needs Drik Panchang verification
The following years (2026–2045) fall in February, show an Adhika Maas shift, or remain unconfirmed `projected` estimates:

- **2027**: Holika Dahan `2027-03-21`, Rangwali Holi `2027-03-22` — Adhika Maas forward shift (+18d)
- **2029**: Holika Dahan `2029-02-28`, Rangwali Holi `2029-03-01` — February date
- **2030**: Holika Dahan `2030-03-19`, Rangwali Holi `2030-03-20` — Adhika Maas forward shift (+19d)
- **2032**: Holika Dahan `2032-02-25`, Rangwali Holi `2032-02-26` — February date; Unverified projection
- **2033**: Holika Dahan `2033-03-15`, Rangwali Holi `2033-03-16` — Adhika Maas forward shift (+18d); Unverified projection
- **2034**: Holika Dahan `2034-03-05`, Rangwali Holi `2034-03-06` — Unverified projection
- **2035**: Holika Dahan `2035-03-23`, Rangwali Holi `2035-03-24` — Adhika Maas forward shift (+18d); Unverified projection
- **2036**: Holika Dahan `2036-03-11`, Rangwali Holi `2036-03-12` — Unverified projection
- **2037**: Holika Dahan `2037-03-01`, Rangwali Holi `2037-03-02` — Unverified projection
- **2038**: Holika Dahan `2038-02-19`, Rangwali Holi `2038-02-20` — February date; Unverified projection
- **2039**: Holika Dahan `2039-03-10`, Rangwali Holi `2039-03-11` — Adhika Maas forward shift (+19d); Unverified projection
- **2040**: Holika Dahan `2040-02-29`, Rangwali Holi `2040-03-01` — February date; Unverified projection
- **2041**: Holika Dahan `2041-03-18`, Rangwali Holi `2041-03-19` — Adhika Maas forward shift (+17d); Unverified projection
- **2042**: Holika Dahan `2042-03-08`, Rangwali Holi `2042-03-09` — Unverified projection
- **2043**: Holika Dahan `2043-02-26`, Rangwali Holi `2043-02-27` — February date; Unverified projection
- **2044**: Holika Dahan `2044-03-15`, Rangwali Holi `2044-03-16` — Adhika Maas forward shift (+18d); Unverified projection
- **2045**: Holika Dahan `2045-03-05`, Rangwali Holi `2045-03-06` — Unverified projection
