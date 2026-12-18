"""Deterministic solar astronomy calculations in pure Python (stdlib only)."""

from __future__ import annotations

import datetime
import math

IST_OFFSET_HOURS = 5.5
IST_TZ = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

# 1-indexed segment of the 8-part daytime duration (sunrise to sunset)
RAHU_KAAL_SEGMENT_BY_WEEKDAY = {
    0: 2,  # Monday: 2nd segment
    1: 7,  # Tuesday: 7th segment
    2: 5,  # Wednesday: 5th segment
    3: 6,  # Thursday: 6th segment
    4: 4,  # Friday: 4th segment
    5: 3,  # Saturday: 3rd segment
    6: 8,  # Sunday: 8th segment
}

HOLIKA_DAHAN_DATE = datetime.date(2027, 3, 21)
RANGWALI_HOLI_DATE = datetime.date(2027, 3, 22)
PURNIMA_BEGIN_IST = datetime.datetime(2027, 3, 21, 18, 21, tzinfo=IST_TZ)
PURNIMA_END_IST = datetime.datetime(2027, 3, 22, 16, 13, tzinfo=IST_TZ)

CITIES_2027 = [
    {"city": "Delhi", "lat": 28.6139, "lon": 77.2090, "festival": "Rangwali Holi", "guide": "/blog/holi-faq/"},
    {"city": "Mumbai", "lat": 19.0760, "lon": 72.8777, "festival": "Rangwali Holi (Dhulivandan)", "guide": "/blog/holi-2027-date-maharashtra/"},
    {"city": "Kolkata", "lat": 22.5726, "lon": 88.3639, "festival": "Dol Purnima / Dol Jatra", "guide": "/blog/dol-jatra-2027-west-bengal/"},
    {"city": "Bengaluru", "lat": 12.9716, "lon": 77.5946, "festival": "Rangwali Holi", "guide": "/blog/holi-faq/"},
    {"city": "Chennai", "lat": 13.0827, "lon": 80.2707, "festival": "Rangwali Holi / Kaman Pandigai", "guide": "/blog/holi-faq/"},
    {"city": "Hyderabad", "lat": 17.3850, "lon": 78.4867, "festival": "Rangwali Holi", "guide": "/blog/holi-faq/"},
    {"city": "Jaipur", "lat": 26.9124, "lon": 75.7873, "festival": "Rangwali Holi", "guide": "/blog/holi-in-rajasthan/"},
    {"city": "Lucknow", "lat": 26.8467, "lon": 80.9462, "festival": "Rangwali Holi", "guide": "/blog/holi-2027-date-uttar-pradesh/"},
    {"city": "Patna", "lat": 25.5941, "lon": 85.1376, "festival": "Phaguwa", "guide": "/blog/holi-2027-date-bihar/"},
    {"city": "Ahmedabad", "lat": 23.0225, "lon": 72.5714, "festival": "Dhuleti", "guide": "/blog/holi-2027-date-gujarat/"},
    {"city": "Bhubaneswar", "lat": 20.2961, "lon": 85.8245, "festival": "Dola Purnima", "guide": "/blog/holi-2027-date-odisha/"},
    {"city": "Pune", "lat": 18.5204, "lon": 73.8567, "festival": "Rangwali Holi (Dhulivandan)", "guide": "/blog/holi-2027-date-maharashtra/"},
    {"city": "Varanasi", "lat": 25.3176, "lon": 82.9739, "festival": "Rangwali Holi", "guide": "/blog/holi-2027-date-uttar-pradesh/"},
    {"city": "Mathura", "lat": 27.4924, "lon": 77.6737, "festival": "Rangwali Holi / Braj Holi", "guide": "/blog/braj-holi-guide/"},
]


def verify_2027_weekdays() -> None:
    if HOLIKA_DAHAN_DATE.weekday() != 6:
        raise AssertionError("2027-03-21 must be Sunday")
    if RANGWALI_HOLI_DATE.weekday() != 0:
        raise AssertionError("2027-03-22 must be Monday")


def solar_event_minutes_ist(target_date: datetime.date, lat: float, lon: float, is_sunrise: bool) -> float:
    day_of_year = target_date.timetuple().tm_yday
    lng_hour = lon / 15.0
    approx_t = day_of_year + ((6.0 - lng_hour) / 24.0 if is_sunrise else (18.0 - lng_hour) / 24.0)
    mean_anomaly = (0.9856 * approx_t) - 3.289
    true_lon = (
        mean_anomaly
        + 1.916 * math.sin(math.radians(mean_anomaly))
        + 0.020 * math.sin(math.radians(2.0 * mean_anomaly))
        + 282.634
    ) % 360.0
    ra_deg = math.degrees(math.atan(0.91764 * math.tan(math.radians(true_lon)))) % 360.0
    l_quad = math.floor(true_lon / 90.0) * 90.0
    ra_quad = math.floor(ra_deg / 90.0) * 90.0
    ra_hours = (ra_deg + (l_quad - ra_quad)) / 15.0
    sin_dec = 0.39782 * math.sin(math.radians(true_lon))
    cos_dec = math.cos(math.asin(sin_dec))
    cos_h = (math.cos(math.radians(90.8333)) - (sin_dec * math.sin(math.radians(lat)))) / (
        cos_dec * math.cos(math.radians(lat))
    )
    h_deg = (360.0 - math.degrees(math.acos(cos_h))) if is_sunrise else math.degrees(math.acos(cos_h))
    local_mean_t = (h_deg / 15.0) + ra_hours - (0.06571 * approx_t) - 6.622
    ist_hours = (((local_mean_t - lng_hour) % 24.0) + IST_OFFSET_HOURS) % 24.0
    return ist_hours * 60.0


def _minutes_to_dt(target_date: datetime.date, minutes_from_midnight: float) -> datetime.datetime:
    base = datetime.datetime(target_date.year, target_date.month, target_date.day, tzinfo=IST_TZ)
    return base + datetime.timedelta(seconds=round(minutes_from_midnight * 60.0))


def format_ist(dt: datetime.datetime) -> str:
    return dt.strftime("%I:%M %p IST").lstrip("0")


def compute_city_day_timings(target_date: datetime.date, lat: float, lon: float) -> dict[str, str]:
    sr_min = solar_event_minutes_ist(target_date, lat, lon, True)
    ss_min = solar_event_minutes_ist(target_date, lat, lon, False)
    sr_dt = _minutes_to_dt(target_date, sr_min)
    ss_dt = _minutes_to_dt(target_date, ss_min)
    seg_min = (ss_min - sr_min) / 8.0
    seg_idx = RAHU_KAAL_SEGMENT_BY_WEEKDAY[target_date.weekday()]
    rk_start = _minutes_to_dt(target_date, sr_min + (seg_idx - 1) * seg_min)
    rk_end = _minutes_to_dt(target_date, sr_min + seg_idx * seg_min)
    pr_end = ss_dt + datetime.timedelta(hours=2, minutes=24)
    if target_date == HOLIKA_DAHAN_DATE:
        m_start = max(ss_dt, PURNIMA_BEGIN_IST)
        m_end = min(pr_end, PURNIMA_END_IST)
        if ss_dt < PURNIMA_BEGIN_IST:
            pradosh_str = f"{format_ist(m_start)} – {format_ist(m_end)} (begins at Purnima onset 6:21 PM IST)"
        else:
            pradosh_str = f"{format_ist(m_start)} – {format_ist(m_end)} (approx.)"
    else:
        pradosh_str = f"{format_ist(ss_dt)} – {format_ist(pr_end)}"
    return {
        "date": target_date.isoformat(),
        "weekday": target_date.strftime("%A"),
        "sunrise": format_ist(sr_dt),
        "sunset": format_ist(ss_dt),
        "rahu_kaal": f"{format_ist(rk_start)} – {format_ist(rk_end)}",
        "rahu_kaal_label": f"Segment {seg_idx}/8",
        "pradosh_kaal": pradosh_str,
    }


def compute_state_holi_2027_timings(lat: float, lon: float) -> dict[str, dict[str, str]]:
    verify_2027_weekdays()
    return {
        "holika_dahan": compute_city_day_timings(HOLIKA_DAHAN_DATE, lat, lon),
        "rangwali_holi": compute_city_day_timings(RANGWALI_HOLI_DATE, lat, lon),
    }


def compute_cities_2027(march_22_23_verified: bool = False) -> list[dict]:
    verify_2027_weekdays()
    out = []
    for c in CITIES_2027:
        hd = compute_city_day_timings(HOLIKA_DAHAN_DATE, c["lat"], c["lon"])
        rh = compute_city_day_timings(RANGWALI_HOLI_DATE, c["lat"], c["lon"])
        if c["city"] == "Kolkata":
            holiday_note = (
                "Phalguna Purnima Tithi spans March 21 (6:21 PM IST) to March 22 (4:13 PM IST) per Drik Panchang, "
                "placing Dol Purnima 2027 on Monday, March 22, 2027 (7 Chaitra 1433); "
                "state bank and school schedules are subject to official gazette notification."
            )
        elif c["city"] == "Bhubaneswar":
            holiday_note = (
                "Dola Purnima follows Purnima udaya tithi across March 21–22, 2027, "
                "pending Odisha Panjika confirmation; state bank and school schedules are "
                "subject to official gazette notification."
            )
        elif not march_22_23_verified:
            holiday_note = (
                "Holiday dates are subject to final Panchang and official confirmation; "
                "state bank and school schedules are subject to official gazette notification."
            )
        else:
            holiday_note = (
                "Standard Holi holiday: Monday, March 22, 2027; "
                "state bank and school schedules are subject to official gazette notification."
            )
        out.append({
            "city": c["city"],
            "lat": c["lat"],
            "lon": c["lon"],
            "festival": c["festival"],
            "guide": c["guide"],
            "mar21_sunrise": hd["sunrise"],
            "mar21_sunset": hd["sunset"],
            "mar21_pradosh": hd["pradosh_kaal"],
            "mar22_sunrise": rh["sunrise"],
            "mar22_sunset": rh["sunset"],
            "mar22_pradosh": f"{rh['pradosh_kaal']} (convention)",
            "holiday_note": holiday_note,
        })
    return out
