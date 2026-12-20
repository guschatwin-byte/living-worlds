"""The simulator's clock.

Time is a whole number of minutes since midnight at the start of
Saturday 1 January 1927, London civil time. The sim runs exactly one
hundred years behind the real calendar.
"""
from __future__ import annotations

import math
import re
from datetime import date, datetime, timedelta

EPOCH = datetime(1927, 1, 1, 0, 0)
DAY = 1440
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def tmin(year: int, month: int, day: int, hour: int = 0, minute: int = 0) -> int:
    """Minutes since the epoch for a 1927-or-later date and time."""
    return int((datetime(year, month, day, hour, minute) - EPOCH).total_seconds() // 60)


def parse(text: str) -> int:
    """Minutes since the epoch for 'YYYY-MM-DD HH:MM'. A time before 1 January 1927 gives a negative number:
    the run may begin on the evening of 31 December 1926."""
    return int((datetime.strptime(text, "%Y-%m-%d %H:%M") - EPOCH).total_seconds() // 60)


def minute_from(value, t: int) -> int | None:
    """The minute a mind meant where a minute is asked (ledger job 20): a number; the time as the request's "clock"
    gives it ("Mon 10 Jan 1927 11:00", the weekday and the year may be left off); a bare time of day ("11:00"),
    taken as on the day of `t`; or "t+30", thirty minutes from `t`. None for anything else, which the referee refuses.
    Read from the text and `t` alone, never from the wall clock (standing rule 6)."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip()
    try:
        return int(float(text))
    except ValueError:
        pass
    m = re.search(r"\b(\d{1,2}) ([A-Z][a-z]{2})[a-z]*(?: (\d{4}))?,? (?:at )?(\d{1,2}):(\d{2})\b", text)
    if m and m.group(2) in MONTHS:
        year = int(m.group(3)) if m.group(3) else to_datetime(t).year
        try:
            return tmin(year, MONTHS.index(m.group(2)) + 1, int(m.group(1)), int(m.group(4)), int(m.group(5)))
        except ValueError:
            return None
    m = re.fullmatch(r"[tT]\s*\+\s*(\d+)\s*(?:m|min|mins|minutes?)?", text)
    if m:
        return t + int(m.group(1))
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", text)
    if m and int(m.group(1)) < 24 and int(m.group(2)) < 60:
        return t - t % DAY + int(m.group(1)) * 60 + int(m.group(2))
    return None


def to_datetime(t: int) -> datetime:
    return EPOCH + timedelta(minutes=t)


def day_index(t: int) -> int:
    """0 for 1 January 1927, 1 for 2 January, and so on."""
    return t // DAY


def minute_of_day(t: int) -> int:
    return t % DAY


def weekday(t: int) -> int:
    """0 = Monday ... 6 = Sunday. 1 January 1927 was a Saturday."""
    return to_datetime(t).weekday()


def hhmm(minute: int) -> str:
    minute %= DAY
    return f"{minute // 60:02d}:{minute % 60:02d}"


def fmt(t: int) -> str:
    d = to_datetime(t)
    return f"{WEEKDAYS[d.weekday()]} {d.day} {MONTHS[d.month - 1]} {d.year} {d:%H:%M}"


def sim_date_for_real(real: date) -> date:
    """The 1927-era date that corresponds to a real-world date: 100 years back."""
    try:
        return real.replace(year=real.year - 100)
    except ValueError:               # 29 February with no match
        return real.replace(year=real.year - 100, day=28)


def sun_times(d: date, lat: float, lon: float) -> tuple[int, int]:
    """Sunrise and sunset as minutes after midnight GMT.

    Uses the standard sunrise equation. Good to a few minutes, which is
    all a street-level simulation needs. lon is degrees east (London is
    slightly negative).
    """
    jd_noon = d.toordinal() + 1721425                      # Julian day at noon GMT
    n = jd_noon - 2451545.0 + 0.0008
    j_star = n - lon / 360.0
    m = math.radians((357.5291 + 0.98560028 * j_star) % 360)
    c = 1.9148 * math.sin(m) + 0.02 * math.sin(2 * m) + 0.0003 * math.sin(3 * m)
    lam = math.radians((math.degrees(m) + c + 180 + 102.9372) % 360)
    j_transit = 2451545.0 + j_star + 0.0053 * math.sin(m) - 0.0069 * math.sin(2 * lam)
    sin_dec = math.sin(lam) * math.sin(math.radians(23.44))
    cos_dec = math.cos(math.asin(sin_dec))
    phi = math.radians(lat)
    cos_w = (math.sin(math.radians(-0.833)) - math.sin(phi) * sin_dec) / (math.cos(phi) * cos_dec)
    cos_w = max(-1.0, min(1.0, cos_w))
    w = math.degrees(math.acos(cos_w))
    j_rise, j_set = j_transit - w / 360.0, j_transit + w / 360.0

    def to_minutes(jd: float) -> int:
        frac = (jd + 0.5) % 1.0                               # fraction of the GMT day
        return int(round(frac * DAY)) % DAY

    return to_minutes(j_rise), to_minutes(j_set)


def is_dark(t: int, lat: float, lon: float, clock_offset: int = 0) -> bool:
    """True when the sun is down. clock_offset is minutes civil time runs
    ahead of GMT (60 during summer time, 0 otherwise)."""
    rise, sett = sun_times(to_datetime(t).date(), lat, lon)
    gmt_minute = (minute_of_day(t) - clock_offset) % DAY
    return not (rise <= gmt_minute < sett)
