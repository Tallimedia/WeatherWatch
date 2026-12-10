from datetime import datetime, timedelta, timezone

from app import winter

NOW = datetime(2026, 11, 22, 12, 0, tzinfo=timezone.utc)


def iso(dt: datetime) -> str:
    return dt.isoformat().replace("+00:00", "Z")


def test_precipitation_uses_most_likely_hour():
    rows = [
        {"potentialprecipitationform": 1, "pop": 10},
        {"potentialprecipitationform": 3, "pop": 60},
        {"potentialprecipitationform": 2, "pop": 40},
    ]
    assert winter.precipitation(rows) == (3, False)


def test_freezing_rain_needs_probability():
    unlikely = [{"potentialprecipitationform": 5, "pop": 10}]
    likely = [{"potentialprecipitationform": 1, "pop": 50},
              {"potentialprecipitationform": 4, "pop": 35}]
    assert winter.precipitation(unlikely) == (5, False)
    assert winter.precipitation(likely) == (1, True)


def test_precipitation_without_data():
    assert winter.precipitation([]) == (None, False)
    assert winter.precipitation([{"pop": 50}]) == (None, False)


def test_feels_like_anchors_to_measured_temperature():
    # Rovaniemi 2026-11-20: forecast −1 °C feeling like −5 °C.
    rows = [{"temperature": -1, "feelslike": -5}]
    assert winter.feels_like(-1.4, rows) == -5
    assert winter.feels_like(2.0, rows) == -2
    assert winter.feels_like(None, rows) is None
    assert winter.feels_like(1.0, [{"temperature": None, "feelslike": -5}]) is None


def alert(code, severity="Moderate", onset=None, expires=None):
    return {"event_code": code, "severity": severity,
            "onset": iso(onset) if onset else None,
            "expires": iso(expires) if expires else None}


def test_land_warnings_priority_and_sea_filtered():
    alerts = [
        alert("trafficWeather"),
        alert("seaWind", "Severe"),
        alert("pedestrianSafety"),
        alert("somethingNew"),
    ]
    out = winter.land_warnings(alerts, freezing=True, now=NOW)
    assert [w["c"] for w in out] == ["freezingRain", "pedestrianSafety",
                                     "trafficWeather", "somethingNew"]


def test_land_warnings_keep_highest_severity_once():
    alerts = [alert("wind", "Moderate"), alert("wind", "Severe")]
    assert winter.land_warnings(alerts, False, NOW) == [{"c": "wind", "s": 2}]


def test_land_warnings_time_window():
    alerts = [
        alert("trafficWeather", onset=NOW + timedelta(hours=36)),  # Monday's, on Saturday
        alert("pedestrianSafety", onset=NOW + timedelta(hours=3)),  # tonight
        alert("wind", expires=NOW - timedelta(minutes=1)),          # already over
    ]
    assert [w["c"] for w in winter.land_warnings(alerts, False, NOW)] == ["pedestrianSafety"]


def test_land_warnings_capped():
    codes = ["wind", "rain", "thunderstorm", "coldWeather", "snowOrSleet", "trafficWeather"]
    assert len(winter.land_warnings([alert(c) for c in codes], True, NOW)) == winter.MAX_WARNINGS


def series(*rates):
    return [(NOW + timedelta(minutes=5 * i), r) for i, r in enumerate(rates)]


def test_nowcast_start_stop_and_none():
    assert winter.nowcast(series(0, 0, 0, 0.4, 0.5)) == {"start": 15}
    assert winter.nowcast(series(0.6, 0.3, 0, 0)) == {"stop": 10}
    assert winter.nowcast(series(0, 0, 0)) is None
    assert winter.nowcast(series(0.5, 0.5)) is None
    assert winter.nowcast([]) is None


def test_daily_totals_sums_hours_per_helsinki_day():
    from datetime import date
    hel_midnight_11 = int(datetime(2026, 12, 10, 22, 0, tzinfo=timezone.utc).timestamp())  # 00:00 Helsinki 11.12
    rows = [
        {"epochtime": hel_midnight_11 - 2 * 3600, "precipitation1h": 0.4},   # 22:00 on the 10th
        {"epochtime": hel_midnight_11 - 3600, "precipitation1h": 0.6},       # 23:00 on the 10th
        {"epochtime": hel_midnight_11, "precipitation1h": 1.0},              # 00:00 on the 11th
        {"epochtime": hel_midnight_11 + 3600, "precipitation1h": None},      # missing hour = 0
        {"epochtime": hel_midnight_11 + 2 * 3600, "precipitation1h": 2.25},
        {"epochtime": hel_midnight_11 + 26 * 3600, "precipitation1h": 0.3},  # 02:00 on the 12th
    ]
    assert winter.daily_totals(rows, date(2026, 12, 10)) == [1.0, 3.2, 0.3]


def test_daily_totals_empty_and_past_rows():
    from datetime import date
    assert winter.daily_totals([], date(2026, 12, 10)) == []
    old = int(datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc).timestamp())
    assert winter.daily_totals([{"epochtime": old, "precipitation1h": 5}], date(2026, 12, 10)) == []


def test_daily_snow_only_on_mostly_snow_days():
    from datetime import date
    t0 = int(datetime(2026, 12, 10, 22, 0, tzinfo=timezone.utc).timestamp())  # 00:00 Helsinki 11.12
    h = 3600
    rows = [
        {"epochtime": t0 - h, "precipitation1h": 0.5, "potentialprecipitationform": 1},   # 10th: rain only
        {"epochtime": t0, "precipitation1h": 4.0, "potentialprecipitationform": 3},       # 11th: mostly snow
        {"epochtime": t0 + h, "precipitation1h": 1.0, "potentialprecipitationform": 2},   #       some sleet
        {"epochtime": t0 + 24 * h, "precipitation1h": 0.0, "potentialprecipitationform": 3},  # 12th: dry
        {"epochtime": t0 + 48 * h, "precipitation1h": 0.6, "potentialprecipitationform": 2},  # 13th: sleet
        {"epochtime": t0 + 49 * h, "precipitation1h": 0.5, "potentialprecipitationform": 7},  #       snow grains
    ]
    assert winter.daily_snow_cm(rows, date(2026, 12, 10)) == [None, 4.0, None, None]
