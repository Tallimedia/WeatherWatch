"""Winter extras for the watch's Land page (FIWeatherWatch v1.3, roadmap C11–C14).

Pure functions over data the backend already fetches — FMI forecast rows, the
CAP warning feed, MET Norway's nowcast — reduced to the few numbers and codes a
watch can afford to parse. Served only when a client asks for them
(`/v1/observations?winter=1`), so the shipped app's responses don't grow.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

# FMI `potentialprecipitationform` codes (verified live 2026-11-20).
DRIZZLE, RAIN, SLEET, SNOW, FREEZING_DRIZZLE, FREEZING_RAIN = 0, 1, 2, 3, 4, 5
FREEZING_FORMS = {FREEZING_DRIZZLE, FREEZING_RAIN}

#: How likely freezing precipitation must be before it becomes a warning.
FREEZING_POP_MIN = 30

#: Priority on the watch's rotating warning chip, highest first (Nico,
#: 2026-11-22). `freezingRain` is derived from the forecast here; road ice is
#: added on the watch from `/v1/road`, at priority 2. Unknown land codes go
#: last, so a new FMI warning type still shows rather than vanishing.
LAND_PRIORITY = [
    "freezingRain",
    "iceCoveredRoads",
    "pedestrianSafety",
    "trafficWeather",
    "snowOrSleet",
    "coldWeather",
    "wind",
    "thunderstorm",
    "rain",
    "floodLevel",
    "forestFireWeather",
    "grassFireWeather",
    "hotWeather",
    "uvNote",
]

_SEVERITY = {"Minor": 0, "Moderate": 1, "Severe": 2, "Extreme": 3}

#: A warning starting within this window already counts — "ice tonight" is
#: worth seeing in the evening, Monday's traffic weather on a Saturday isn't.
UPCOMING_WINDOW = timedelta(hours=6)

#: How many warnings the watch rotates through at most.
MAX_WARNINGS = 4


def precipitation(rows: list[dict]) -> tuple[int | None, bool]:
    """The precipitation form to draw, and whether freezing rain is coming.

    ``rows`` are hourly forecast rows for the next few hours. The form shown is
    the one at the most likely hour, so a dry first hour followed by snow
    still draws snow. Freezing rain counts only when it is reasonably likely,
    since FMI reports a *potential* form even at near-zero probability.
    """
    best_form, best_pop = None, -1
    freezing = False
    for row in rows:
        form, pop = row.get("potentialprecipitationform"), row.get("pop")
        if form is None:
            continue
        pop = pop if pop is not None else 0
        if pop > best_pop:
            best_form, best_pop = int(form), pop
        if int(form) in FREEZING_FORMS and pop >= FREEZING_POP_MIN:
            freezing = True
    return best_form, freezing


def feels_like(observed_temp: float | None, rows: list[dict]) -> int | None:
    """Feels-like temperature anchored to the measured one.

    FMI's `feelslike` is a forecast value. Shown raw next to a measured
    temperature the two can contradict (measured −1, forecast +1, feels −3),
    so the forecast's own wind/humidity *effect* is applied to the measured
    reading instead: measured + (forecast feels-like − forecast temperature).
    """
    if observed_temp is None or not rows:
        return None
    row = rows[0]
    fc_feels, fc_temp = row.get("feelslike"), row.get("temperature")
    if fc_feels is None or fc_temp is None:
        return None
    return round(observed_temp + (fc_feels - fc_temp))


def _parse_time(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=timezone.utc)


def land_warnings(alerts: list[dict], freezing: bool, now: datetime) -> list[dict]:
    """The warnings the watch rotates through, compact and in priority order.

    Sea warnings are left to the Sea and Waves pages. Each warning type appears
    once, at its highest severity. Only warnings active now or starting within
    `UPCOMING_WINDOW` count. Output is ``[{"c": code, "s": severity 0-3}]``.
    """
    best: dict[str, int] = {}
    for alert in alerts:
        code = alert.get("event_code")
        if not code or code.startswith("sea"):
            continue
        onset, expires = _parse_time(alert.get("onset")), _parse_time(alert.get("expires"))
        if expires is not None and expires <= now:
            continue
        if onset is not None and onset > now + UPCOMING_WINDOW:
            continue
        rank = _SEVERITY.get(alert.get("severity") or "", 1)
        best[code] = max(best.get(code, -1), rank)
    if freezing:
        best["freezingRain"] = max(best.get("freezingRain", -1), 1)

    def order(code: str) -> tuple[int, int]:
        pos = LAND_PRIORITY.index(code) if code in LAND_PRIORITY else len(LAND_PRIORITY)
        return pos, -best[code]

    return [{"c": c, "s": best[c]} for c in sorted(best, key=order)][:MAX_WARNINGS]


def nowcast(series: list[tuple[datetime, float]], threshold_mmh: float = 0.1) -> dict | None:
    """When precipitation starts or stops in the next two hours, in minutes.

    ``{"start": 15}`` — dry now, precipitation in 15 minutes.
    ``{"stop": 40}`` — precipitating now, stops in 40 minutes.
    ``None`` — nothing changes within the nowcast horizon, so the watch hides
    the nowcast and keeps showing the 1 h / 3 h probabilities.
    Minutes are relative to the first nowcast step (see `bike.minutes_to_rain`).
    """
    if not series:
        return None
    t0 = series[0][0]
    wet_now = series[0][1] >= threshold_mmh
    for stamp, rate in series[1:]:
        if (rate >= threshold_mmh) != wet_now:
            minutes = max(0, round((stamp - t0).total_seconds() / 60))
            return {"stop": minutes} if wet_now else {"start": minutes}
    return None


#: Precipitation forms that fall as snow (snow, snow grains, ice pellets).
SNOW_FORMS = {3, 7, 8}


def daily_snow_cm(rows: list[dict], today) -> list[float | None]:
    """Estimated fresh snow per Helsinki calendar day, today first.

    A day gets a figure only when snow is most of its precipitation; otherwise
    None, and the watch keeps showing millimetres. The estimate is the usual
    1 mm of water ≈ 1 cm of fresh snow — the real depth varies with the snow
    (wet snow less, dry powder more), so the watch shows it with "≈". FMI
    publishes no snowfall-depth forecast, only water amounts.
    """
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Helsinki")
    total: dict[int, float] = {}
    snow: dict[int, float] = {}
    for row in rows:
        epoch = row.get("epochtime")
        if epoch is None:
            continue
        offset = (datetime.fromtimestamp(epoch, tz).date() - today).days
        if offset < 0:
            continue
        mm = row.get("precipitation1h") or 0.0
        total[offset] = total.get(offset, 0.0) + mm
        form = row.get("potentialprecipitationform")
        if form is not None and int(form) in SNOW_FORMS:
            snow[offset] = snow.get(offset, 0.0) + mm
    if not total:
        return []
    out: list[float | None] = []
    for i in range(max(total) + 1):
        t, sn = total.get(i, 0.0), snow.get(i, 0.0)
        out.append(round(sn, 1) if t >= 0.1 and sn >= 0.5 * t else None)
    return out


def daily_totals(rows: list[dict], today) -> list[float]:
    """Sum hourly ``precipitation1h`` per Helsinki calendar day.

    Index 0 is ``today`` (only the hours still to come), then one entry per
    following day up to the last day with any row. Missing hours count as
    zero; values are rounded to 0.1 mm.
    """
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Helsinki")
    sums: dict[int, float] = {}
    for row in rows:
        epoch = row.get("epochtime")
        if epoch is None:
            continue
        offset = (datetime.fromtimestamp(epoch, tz).date() - today).days
        if offset < 0:
            continue
        sums[offset] = sums.get(offset, 0.0) + (row.get("precipitation1h") or 0.0)
    if not sums:
        return []
    return [round(sums.get(i, 0.0), 1) for i in range(max(sums) + 1)]
