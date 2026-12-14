# March 22 vs. March 23, 2027 Holi Date Audit

## 1. Spoke Post & Tithi Data Audit (`main` @ `71144e1ec2de2ed887570d65ce410d39a5af92d7`)
- **Existing spoke post:** None matched `"Why Do Some Calendars Say Holi Is on March 23, 2027?"` in `content/` or `scripts/build_blog.py`.
- **Resolution (per user choice 1):** Created `content/blog/51-holi-2027-march-22-or-23.md` generating `/blog/holi-2027-march-22-or-23/`.
- **Existing Purnima / Pratipada tithi times in `main`:**
  - `index.html:603`: `March 21 ~4:00 PM IST` (`2027-03-21T16:00+05:30` for 2027 Purnima Tithi Begins — approximate/unverified in `main`).
  - `index.html:948`: `7:15 AM IST` (hypothetical sunrise example).
  - `index.html:1543`: `~4:00 PM IST March 2` / `~6:30 PM IST March 2` (2026 example).
  - No verified Pratipada start/end times exist in `main`; copy describes the Phalguna Krishna Pratipada udaya-tithi rule in words without inventing unverified minutes.

## 2. Source Verification (2027 Holi Dates)
- **Weekday check (`datetime`):**
  - `datetime.date(2027, 3, 21).strftime("%A")` → `Sunday`
  - `datetime.date(2027, 3, 22).strftime("%A")` → `Monday`

| Source | Check Type | Holika Dahan 2027 | Holi (Dhulandi) 2027 | Notes |
|---|---|---|---|---|
| **Drik Panchang** | Live web search | Sunday, March 21, 2027 | Monday, March 22, 2027 | Purnima Begins 6:21 PM (Mar 21), Ends 4:13 PM (Mar 22) |
| **Time and Date / Indian Calendar Aggregators** | Live web search | Sunday, March 21, 2027 | Monday, March 22, 2027 | Consistent on Mar 21 / Mar 22 |
| **Traditional Panchang & Regional Holiday Lists** | Live web search | Sunday, March 21, 2027 | Monday, March 22, 2027 (some administrative/university lists show Tuesday, March 23, 2027) | Panchang dates align on Mar 21 / Mar 22; March 23 appears in some administrative/gazetted schedules and sunrise-based tithi variations |
