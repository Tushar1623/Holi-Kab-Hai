"""Deterministic solar astronomy calculations in pure Python (stdlib only).

Uses standard NOAA solar equations to compute local sunrise, sunset,
Rahu Kaal, and Pradosh Kaal (convention: sunset to sunset + 2h 24m)
in Indian Standard Time (IST, UTC+05:30).
"""

from __future__ import annotations

import datetime
import math

IST_OFFSET_HOURS = 5.5
IST_TZ = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

# 1-indexed segment of the 8-part daytime duration (sunrise to sunset)
# Python datetime.weekday(): Monday=0 ... Sunday=6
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


def verify_2027_weekdays() -> None:
    """Assert canonical Holi 2027 dates match their expected weekdays."""
    if HOLIKA_DAHAN_DATE.weekday() != 6:
        raise AssertionError(
            f"Expected {HOLIKA_DAHAN_DATE.isoformat()} to be Sunday (6), "
            f"got {HOLIKA_DAHAN_DATE.strftime('%A')}"
        )
    if RANGWALI_HOLI_DATE.weekday() != 0:
        raise AssertionError(
            f"Expected {RANGWALI_HOLI_DATE.isoformat()} to be Monday (0), "
            f"got {RANGWALI_HOLI_DATE.strftime('%A')}"
        )


def _solar_event_minutes_ist(
    target_date: datetime.date,
    lat: float,
    lon: float,
    is_sunrise: bool,
) -> float:
    """Compute sunrise or sunset time in minutes past 00:00 IST using NOAA equations."""
    day_of_year = target_date.timetuple().tm_yday
    # Approximate solar noon in fractional day
    lng_hour = lon / 15.0
    approx_t = day_of_year + ((6.0 - lng_hour) / 24.0 if is_sunrise else (18.0 - lng_hour) / 24.0)

    # Sun's mean anomaly (degrees)
    mean_anomaly = (0.9856 * approx_t) - 3.289

    # Sun's true longitude (degrees)
    true_lon = (
        mean_anomaly
        + 1.916 * math.sin(math.radians(mean_anomaly))
        + 0.020 * math.sin(math.radians(2.0 * mean_anomaly))
        + 282.634
    ) % 360.0

    # Sun's right ascension (degrees, then hours)
    ra_deg = math.degrees(math.atan(0.91764 * math.tan(math.radians(true_lon)))) % 360.0
    l_quadrant = math.floor(true_lon / 90.0) * 90.0
    ra_quadrant = math.floor(ra_deg / 90.0) * 90.0
    ra_hours = (ra_deg + (l_quadrant - ra_quadrant)) / 15.0

    # Sun's declination
    sin_dec = 0.39782 * math.sin(math.radians(true_lon))
    cos_dec = math.cos(math.asin(sin_dec))

    # Standard zenith 90°50' (90.8333°) accounting for refraction & solar radius
    zenith_rad = math.radians(90.8333)
    cos_h = (
        math.cos(zenith_rad) - (sin_dec * math.sin(math.radians(lat)))
    ) / (cos_dec * math.cos(math.radians(lat)))

    if cos_h > 1.0 or cos_h < -1.0:
        raise ValueError(f"Sun does not rise/set at lat={lat}, lon={lon} on {target_date}")

    if is_sunrise:
        h_deg = 360.0 - math.degrees(math.acos(cos_h))
    else:
        h_deg = math.degrees(math.acos(cos_h))
    h_hours = h_deg / 15.0

    # Local mean time of rising/setting
    local_mean_t = h_hours + ra_hours - (0.06571 * approx_t) - 6.622
    utc_hours = (local_mean_t - lng_hour) % 24.0
    ist_hours = (utc_hours + IST_OFFSET_HOURS) % 24.0
    return ist_hours * 60.0


def _minutes_to_dt(target_date: datetime.date, minutes_from_midnight: float) -> datetime.datetime:
    rounded_seconds = round(minutes_from_midnight * 60.0)
    base = datetime.datetime(
        target_date.year, target_date.month, target_date.day, tzinfo=IST_TZ
    )
    return base + datetime.timedelta(seconds=rounded_seconds)


def format_ist_time(dt: datetime.datetime) -> str:
    """Format an IST datetime as e.g. '06:23 AM IST'."""
    return dt.strftime("%I:%M %p IST").lstrip("0")


def compute_city_day_timings(
    target_date: datetime.date,
    lat: float,
    lon: float,
) -> dict[str, str]:
    """Compute sunrise, sunset, Rahu Kaal, and Pradosh Kaal for a city on a date."""
    sunrise_min = _solar_event_minutes_ist(target_date, lat, lon, is_sunrise=True)
    sunset_min = _solar_event_minutes_ist(target_date, lat, lon, is_sunrise=False)

    sunrise_dt = _minutes_to_dt(target_date, sunrise_min)
    sunset_dt = _minutes_to_dt(target_date, sunset_min)

    day_duration_min = sunset_min - sunrise_min
    segment_min = day_duration_min / 8.0
    seg_idx = RAHU_KAAL_SEGMENT_BY_WEEKDAY[target_date.weekday()]
    rahu_start_dt = _minutes_to_dt(target_date, sunrise_min + (seg_idx - 1) * segment_min)
    rahu_end_dt = _minutes_to_dt(target_date, sunrise_min + seg_idx * segment_min)

    pradosh_start_dt = sunset_dt
    pradosh_end_dt = sunset_dt + datetime.timedelta(hours=2, minutes=24)

    return {
        "date": target_date.isoformat(),
        "weekday": target_date.strftime("%A"),
        "sunrise": format_ist_time(sunrise_dt),
        "sunset": format_ist_time(sunset_dt),
        "rahu_kaal": f"{format_ist_time(rahu_start_dt)} – {format_ist_time(rahu_end_dt)}",
        "rahu_kaal_segment": seg_idx,
        "rahu_kaal_label": f"Segment {seg_idx}/8",
        "pradosh_kaal": f"{format_ist_time(pradosh_start_dt)} – {format_ist_time(pradosh_end_dt)}",
    }


def compute_state_holi_2027_timings(lat: float, lon: float) -> dict[str, dict[str, str]]:
    """Verify 2027 weekdays and compute March 21 & March 22, 2027 timings."""
    verify_2027_weekdays()
    return {
        "holika_dahan": compute_city_day_timings(HOLIKA_DAHAN_DATE, lat, lon),
        "rangwali_holi": compute_city_day_timings(RANGWALI_HOLI_DATE, lat, lon),
    }


if __name__ == "__main__":
    verify_2027_weekdays()
    # Reference sanity test: New Delhi (28.6139 N, 77.2090 E) on March 21, 2027
    delhi = compute_state_holi_2027_timings(28.6139, 77.2090)
    print("New Delhi (28.6139, 77.2090) verification:")
    for key, vals in delhi.items():
        print(f"  {key} ({vals['date']}, {vals['weekday']}): "
              f"Sunrise {vals['sunrise']} | Sunset {vals['sunset']} | "
              f"Rahu Kaal {vals['rahu_kaal']} ({vals['rahu_kaal_label']}) | Pradosh {vals['pradosh_kaal']}")
