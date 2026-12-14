"""Deterministic solar astronomy calculations in pure Python (stdlib only)."""

from __future__ import annotations

import datetime
import math

IST_OFFSET_HOURS = 5.5
IST_TZ = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

CITIES_2027 = [
    {"city": "Delhi", "lat": 28.6139, "lon": 77.2090, "festival": "Rangwali Holi", "guide": "/blog/holi-faq/"},
    {"city": "Mumbai", "lat": 19.0760, "lon": 72.8777, "festival": "Rangwali Holi (Dhulivandan)", "guide": "/blog/holi-faq/"},
    {"city": "Kolkata", "lat": 22.5726, "lon": 88.3639, "festival": "Dol Purnima / Dol Jatra", "guide": "/blog/holi-in-kolkata/"},
    {"city": "Bengaluru", "lat": 12.9716, "lon": 77.5946, "festival": "Rangwali Holi", "guide": "/blog/holi-faq/"},
    {"city": "Chennai", "lat": 13.0827, "lon": 80.2707, "festival": "Rangwali Holi / Kaman Pandigai", "guide": "/blog/holi-faq/"},
    {"city": "Hyderabad", "lat": 17.3850, "lon": 78.4867, "festival": "Rangwali Holi", "guide": "/blog/holi-faq/"},
    {"city": "Jaipur", "lat": 26.9124, "lon": 75.7873, "festival": "Rangwali Holi", "guide": "/blog/holi-in-rajasthan/"},
    {"city": "Lucknow", "lat": 26.8467, "lon": 80.9462, "festival": "Rangwali Holi", "guide": "/blog/holi-faq/"},
    {"city": "Patna", "lat": 25.5941, "lon": 85.1376, "festival": "Phaguwa", "guide": "/blog/holi-faq/"},
    {"city": "Ahmedabad", "lat": 23.0225, "lon": 72.5714, "festival": "Dhuleti", "guide": "/blog/holi-faq/"},
    {"city": "Bhubaneswar", "lat": 20.2961, "lon": 85.8245, "festival": "Dola Purnima", "guide": "/blog/holi-faq/"},
    {"city": "Pune", "lat": 18.5204, "lon": 73.8567, "festival": "Rangwali Holi (Dhulivandan)", "guide": "/blog/holi-faq/"},
    {"city": "Varanasi", "lat": 25.3176, "lon": 82.9739, "festival": "Rangwali Holi", "guide": "/blog/braj-holi-guide/"},
    {"city": "Mathura", "lat": 27.4924, "lon": 77.6737, "festival": "Rangwali Holi / Braj Holi", "guide": "/blog/braj-holi-guide/"},
]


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


def fmt_ist(target_date: datetime.date, minutes_from_midnight: float) -> str:
    base = datetime.datetime(target_date.year, target_date.month, target_date.day, tzinfo=IST_TZ)
    dt = base + datetime.timedelta(seconds=round(minutes_from_midnight * 60.0))
    return dt.strftime("%I:%M %p IST").lstrip("0")


def compute_cities_2027() -> list[dict]:
    d_dahan = datetime.date(2027, 3, 21)
    d_holi = datetime.date(2027, 3, 22)
    if d_dahan.weekday() != 6 or d_holi.weekday() != 0:
        raise AssertionError("2027 weekday verification failed")
    out = []
    for c in CITIES_2027:
        sr21 = solar_event_minutes_ist(d_dahan, c["lat"], c["lon"], True)
        ss21 = solar_event_minutes_ist(d_dahan, c["lat"], c["lon"], False)
        sr22 = solar_event_minutes_ist(d_holi, c["lat"], c["lon"], True)
        ss22 = solar_event_minutes_ist(d_holi, c["lat"], c["lon"], False)

        if c["city"] == "Kolkata":
            holiday_note = (
                "Dol Purnima follows Purnima udaya tithi across March 21–22, 2027, "
                "pending Bangla Panjika confirmation; state bank and school schedules are "
                "subject to official gazette notification."
            )
        elif c["city"] == "Bhubaneswar":
            holiday_note = (
                "Dola Purnima follows Purnima udaya tithi across March 21–22, 2027, "
                "pending Odisha Panjika confirmation; state bank and school schedules are "
                "subject to official gazette notification."
            )
        else:
            holiday_note = (
                "Holiday dates are subject to final Panchang and official confirmation; "
                "state bank and school schedules are subject to official gazette notification."
            )

        out.append({
            "city": c["city"],
            "lat": c["lat"],
            "lon": c["lon"],
            "festival": c["festival"],
            "guide": c["guide"],
            "mar21_sunrise": fmt_ist(d_dahan, sr21),
            "mar21_sunset": fmt_ist(d_dahan, ss21),
            "mar21_pradosh": f"{fmt_ist(d_dahan, ss21)} – {fmt_ist(d_dahan, ss21 + 144.0)} (convention)",
            "mar22_sunrise": fmt_ist(d_holi, sr22),
            "mar22_sunset": fmt_ist(d_holi, ss22),
            "mar22_pradosh": f"{fmt_ist(d_holi, ss22)} – {fmt_ist(d_holi, ss22 + 144.0)} (convention)",
            "holiday_note": holiday_note,
        })
    return out


if __name__ == "__main__":
    delhi = next(c for c in compute_cities_2027() if c["city"] == "Delhi")
    print("Delhi reference test:", delhi)
