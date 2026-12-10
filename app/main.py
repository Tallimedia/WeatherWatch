"""FIWeatherWatch backend.

Serves reshaped FMI data to the Garmin watch app. Every response is kept small
deliberately: Connect IQ starts failing somewhere around 32 kB and must hold
roughly twice the payload in memory to parse it (RESEARCH.md §10).

The same image runs in two places (RESEARCH.md §19): internally with
``ENABLE_CHARTS=true`` for the prototype data-graphics site, and on public-vm
with charts off for production.
"""

from __future__ import annotations

import json
import logging
import re
import time
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, AsyncIterator

import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

import httpx
from fastapi import FastAPI, HTTPException, Query, Request, Response

from . import bike, config, radar, legal, road, stations, winter, warnings as warn
from .cache import cache
from .fmi import (
    FMIError,
    UnknownPlace,
    aclose as fmi_aclose,
    client as fmi_client,
    resolve_place,
    timeseries,
    wave_observations,
    wfs_raw as fmi_wfs_raw,
    wfs_simple,
    wfs_timevaluepair,
)
from .geo import bearing_deg, compass_8, haversine_km

class _RedactCoordinates(logging.Filter):
    """Keep caller coordinates out of the access log.

    Uvicorn logs the request line verbatim, so ``/v1/road?lat=60.17&lon=24.94``
    was writing a caller's position to disk on every request — and to any log
    shipper downstream of it. That is a location history, built passively, of
    exactly the kind both privacy policies say does not exist, and the car
    app's Play Data safety declaration depends on the *ephemeral processing*
    exemption: coordinates used to answer the request and never persisted.
    An access log breaks that quietly and would be discovered, if ever, by
    somebody else.

    Only the coordinates are scrubbed. Path, status, method and timing stay,
    so the log remains useful for the thing it is for. ``place=`` is left
    alone deliberately — a gazetteer name is coarse, and it is needed to debug
    the "unknown place" path that 404s.
    """

    _COORD = re.compile(r"\b(lat|lon|latlon)=([^&\s]+)")

    def filter(self, record: logging.LogRecord) -> bool:
        args = record.args
        if isinstance(args, tuple) and len(args) >= 3 and isinstance(args[2], str):
            scrubbed = self._COORD.sub(r"\1=<redacted>", args[2])
            if scrubbed != args[2]:
                record.args = (*args[:2], scrubbed, *args[3:])
        return True


@asynccontextmanager
async def _lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Install the log filter, then close the shared upstream clients."""
    logging.getLogger("uvicorn.access").addFilter(_RedactCoordinates())
    yield
    await fmi_aclose()
    await road.aclose()


app = FastAPI(
    lifespan=_lifespan,
    title="FIWeatherWatch backend",
    version="0.1.0",
    description="FMI open data, reshaped for a Garmin watch. Data: "
    "Finnish Meteorological Institute, CC BY 4.0.",
)

ATTRIBUTION = "Finnish Meteorological Institute, CC BY 4.0"



async def _resolve(place: str) -> tuple[float, float, str]:
    """Coordinates for a place, with the failure cached too.

    An unknown name costs four upstream calls — `resolve_place` tries every
    gazetteer in turn — and nothing stopped a caller repeating it. Negative
    results are cached for a spell so a typo, or a loop of them, is paid for
    once rather than every time.
    """
    hit = cache.get(f"geo:{place}")
    if hit is not None:
        if hit == "unknown":
            raise UnknownPlace(place)
        return hit
    try:
        found = await cache.aget_or_set(f"geo:{place}", 86400, lambda: resolve_place(place))
    except UnknownPlace:
        cache.set(f"geo:{place}", "unknown", config.TTL_UNKNOWN_PLACE)
        raise
    return found

# Forecast parameters. Gust is `hourlymaximumgust` on this side (RESEARCH.md §2).
_FORECAST_PARAMS = [
    "temperature",
    "smartsymbol",
    # FMI serves the weather description already localised in fi/sv/en, so the
    # app never has to translate symbol codes itself (RESEARCH.md §16).
    "smartsymboltext",
    "windspeedms",
    "hourlymaximumgust",
    "winddirection",
    "windcompass8",
    "precipitation1h",
    # Probability of precipitation. Distinct from the amount and not derivable
    # from it: 68 % overcast with 0.0 mm and 56 % showers with 0.4 mm are both
    # real readings (FIRoadWeather/SPEC.md §9).
    "pop",
]

# Observation parameters. Gust is `windgust` here — asking for
# `hourlymaximumgust` returns nulls instead of erroring (RESEARCH.md §2).
_OBSERVATION_PARAMS = [
    "stationname",
    "fmisid",
    "distance",
    "temperature",
    "humidity",
    "pressure",
    "windspeedms",
    "windgust",
    "winddirection",
    "windcompass8",
    # Snow depth from the weather-station network itself (not the Digitraffic
    # road stations `_latest_road` already reads). Confirmed live against this
    # endpoint (not just the WFS one): a station with a snow sensor but no
    # snow uses the same -1 "no snow" sentinel as the road network, guarded
    # below. Stations without a snow sensor at all report JSON `null`, which
    # `_latest()` already treats as missing.
    "snow_aws",
]


def _latest(rows: list[dict], keys: list[str]) -> tuple[dict[str, Any], dict[str, int]]:
    """Collapse a series to its most recent non-null value per key.

    Returns the values and, alongside them, **the measurement time of each one
    separately**. Stations report parameters on different cadences and drop
    sensors they do not have — Harmaja publishes wind every minute but returns
    null `cloudheight`, and the Suomenlinna buoy reports water temperature every
    5 minutes against waves every 30 (RESEARCH.md §3, Appendix A). A single age
    for the whole reading would therefore be wrong for most of its fields.
    """
    out: dict[str, Any] = {}
    at: dict[str, int] = {}
    for key in keys:
        for row in reversed(rows):
            if row.get(key) is not None:
                out[key] = row[key]
                stamp = row.get("epochtime")
                if stamp is not None:
                    at[key] = int(stamp)
                break
        else:
            out[key] = None
    if rows:
        out["epochtime"] = rows[-1].get("epochtime")
    return out, at


def _nearest_station_rows(rows: list[dict]) -> list[dict]:
    """Keep only the closest station's rows.

    ``numberofstations`` interleaves several stations, so this has to run
    before :func:`_latest` — coalescing across all of them would quietly build
    a composite reading from stations tens of kilometres apart and present it
    as one place. Same reasoning as :func:`_latest_road`, which hit this first.
    """
    distances = [r.get("distance") for r in rows if r.get("distance") is not None]
    if not distances:
        return rows
    nearest = min(distances)
    return [r for r in rows if r.get("distance") == nearest] or rows


async def _observation_rows(
    place: str | None = None,
    lat: float | None = None,
    lon: float | None = None,
    fmisid: int | None = None,
) -> tuple[list[dict], int]:
    """Observation rows for a station, cached.

    The key and the upstream query are built together here on purpose. They
    used to be built separately in each endpoint, and drifted: /v1/glance
    reused this key while asking FMI by `place=` where /v1/observations asks by
    resolved coordinates. Same key, two different questions — whichever ran
    first won, and the place-resolution fix (`lang` changes what resolves at
    all) was silently bypassed half the time.
    """
    key = f"obs:{place}:{lat}:{lon}:{fmisid}"

    async def fetch() -> list[dict]:
        query: dict[str, Any] = {"producer": "opendata", "starttime": "-60m"}
        if fmisid is not None:
            query["fmisid"] = fmisid
            return await timeseries(_OBSERVATION_PARAMS, **query)
        if place is not None:
            # Resolve the name first, then ask by coordinates — `lang` must not
            # be able to make a valid Finnish place name unresolvable (app/fmi.py).
            plat, plon, _ = await _resolve(place)
            query["latlon"] = f"{plat},{plon}"
        else:
            query["latlon"] = f"{lat},{lon}"
        # Ask for several stations, not one. Given a bare `latlon` FMI returns
        # whichever station is *geometrically* nearest regardless of what it
        # measures, so a precipitation-only station next door produced an empty
        # response and a 404 while a full station a few km further would have
        # answered — `place=Kerava` and `place=Järvenpää` both did exactly that
        # in production. `numberofstations` makes FMI skip the ones with no
        # data for these parameters; `_nearest_station_rows` then picks the
        # closest of whatever came back.
        query["numberofstations"] = config.OBSERVATION_STATIONS
        return _nearest_station_rows(await timeseries(_OBSERVATION_PARAMS, **query))

    return await cache.aget_or_set_entry(key, config.TTL_OBSERVATIONS, fetch)


async def _station_rows(fmisid: int) -> tuple[list[dict], int]:
    """Observation rows for a marine station, by fmisid.

    Separate key from :func:`_observation_rows` because marine stations are
    addressed by id, never by name — free-text lookup returns airports for
    several of them (RESEARCH.md §11).
    """

    async def fetch() -> list[dict]:
        return await timeseries(
            _OBSERVATION_PARAMS, producer="opendata", fmisid=fmisid, starttime="-60m"
        )

    return await cache.aget_or_set_entry(
        f"marine:{fmisid}", config.TTL_OBSERVATIONS, fetch
    )


def _age_seconds(epoch: Any) -> int | None:
    if epoch is None:
        return None
    return max(0, int(time.time()) - int(epoch))


def _latest_road(rows: list[dict]) -> dict:
    """Collapse FMI road-station rows to one reading from the nearest station.

    ``numberofstations`` interleaves several stations, so filtering to the
    closest one first matters: coalescing across all of them would quietly
    build a composite reading from stations tens of kilometres apart and
    present it as one place.
    """
    if not rows:
        return {}
    # FMI's `producer=road` mirrors Fintraffic's station list, test rigs and
    # all, and at Utsjoki the test rig is genuinely the closest one. Same
    # filter as `nearest_station`, applied here because the two sources are
    # selected independently and would otherwise disagree about the place.
    rows = [r for r in rows
            if not str(r.get("stationname") or "").upper().startswith("TEST")] or []
    if not rows:
        return {}
    distances = [r.get("distance") for r in rows if r.get("distance") is not None]
    if distances:
        nearest = min(distances)
        rows = [r for r in rows if r.get("distance") == nearest] or rows

    fields = {
        "temperature": "air_temp_c",
        "roadtemperature": "road_temp_c",
        "dewpoint": "dew_point_c",
        "humidity": "humidity_pct",
        "visibility": "visibility_m",
        "snowdepth": "snow_depth_cm",
        "windspeedms": "wind_ms",
        "winddirection": "wind_dir_deg",
    }
    values, at = _latest(rows, list(fields))
    out: dict[str, Any] = {fields[k]: values.get(k) for k in fields}
    out["station"] = rows[-1].get("stationname")
    out["distance_km"] = rows[-1].get("distance")
    out["at"] = {fields[k]: v for k, v in at.items() if k in fields}
    out["age_seconds"] = _age_seconds(values.get("epochtime"))

    # -1 is FMI's "no snow", not a missing reading. Passing it through as a
    # depth would have the client draw a negative snow bar.
    if out.get("snow_depth_cm") is not None and out["snow_depth_cm"] < 0:
        out["snow_depth_cm"] = 0
    return out


def _shape_section(section: dict, forecasts: dict) -> dict | None:
    """Attach the 0-12 h outlook to the nearest road section.

    The bbox call returns every section in the box, so the forecasts are
    matched back by id rather than assumed to be in the same order.
    """
    wanted = section.get("id")
    entries = forecasts.get("forecastSections", [])
    match = next((e for e in entries if e.get("id") == wanted), None)
    if match is None:
        return None
    points = []
    for f in match.get("forecasts", []):
        reason = f.get("forecastConditionReason") or {}
        points.append({
            "at": f.get("forecastName"),
            "type": f.get("type"),
            "road_condition": f.get("overallRoadCondition"),
            "surface": reason.get("roadCondition"),
            "precipitation": reason.get("precipitationCondition"),
            "road_temp_c": f.get("roadTemperature"),
            "air_temp_c": f.get("temperature"),
            "wind_ms": f.get("windSpeed"),
            # Digitraffic is candid about whether a road station backed the
            # forecast. Passing it through lets the client say so too.
            "reliability": f.get("reliability"),
        })
    return {
        "description": section.get("description"),
        "road_number": section.get("road_number"),
        "distance_km": section.get("distance_km"),
        "outlook": points,
    }


def _fail(exc: FMIError) -> HTTPException:
    # An unrecognised place name is the caller's problem, not an upstream
    # outage — returning 502 made a typo look like the service was down.
    if isinstance(exc, UnknownPlace):
        return HTTPException(status_code=404, detail=f"unknown place: {exc}")
    if "Unknown location" in str(exc):
        return HTTPException(status_code=404, detail=str(exc))
    return HTTPException(status_code=502, detail=f"upstream FMI error: {exc}")


@app.get("/healthz")
async def healthz() -> dict:
    return {"ok": True, "version": app.version, "charts": config.ENABLE_CHARTS}


@app.get("/version")
async def version() -> dict:
    """Asset fingerprint, so a deploy can be confirmed past any CDN cache."""
    return {"version": app.version, "assets": globals().get("ASSET_V")}


@app.get("/v1/forecast")
async def forecast(
    place: str | None = Query(None, max_length=config.MAX_PLACE_LEN,
                             description="Place name, geocoded by FMI"),
    lat: float | None = None,
    lon: float | None = None,
    hours: int = Query(48, ge=3, le=240),
    step: int = Query(180, ge=15, le=1440, description="Minutes between points"),
    lang: str = Query("en", pattern="^(fi|sv|en)$"),
    daily_rain: bool = Query(False, description="Add true daily precipitation totals"),
) -> dict:
    """Land forecast for a place or point.

    ``daily_rain=1`` adds ``daily_rain_mm``: the precipitation total per
    Helsinki calendar day (index 0 = the rest of today), summed from hourly
    values. Summing ``precipitation1h`` over coarser points is wrong — each is
    one hour's amount, so a 6-hour step counts 4 hours a day (the watch's
    Forecast page did exactly that until v1.3.01: 2.5 mm shown for a 13 mm
    day). Opt-in so existing clients' responses don't change.

    Uses FMI's default producer (`pal_skandinavia`) — the post-processed,
    meteorologist-corrected product shown on ilmatieteenlaitos.fi, not raw
    model output (RESEARCH.md §3).

    **`step` floor lowered to 15 min, 2026-10-15**: verified live that FMI
    genuinely returns distinct `pop` values at 15-minute resolution, not an
    artifact of our own `ge=60` — needed for a near-term (next-hour) rain
    probability on Land, where hourly is too coarse to say "imminent."

    **B6 fix (2026-09-27):** FMI silently ignores the `hours=` parameter on
    this producer — verified live, `hours=3` and `hours=240` return the
    byte-identical 8 points (24h at the default 3h step) regardless. Explicit
    `starttime`/`endtime` does not have this problem and was verified live
    the same day to return the full requested span (24 points for 72h at a
    3h step). `hours` stays the public parameter for backward compatibility
    with the shipped watch app; it is converted to absolute bounds here
    rather than forwarded as-is. FI-WEATHER-ROADMAP.md tracked this as B6 —
    this is its backend half (C5b); harmless to ship ahead of any client
    change, since a caller that only ever read the first few points still
    does, and now simply has more it can choose to read.
    """
    if place is None and (lat is None or lon is None):
        place = config.DEFAULT_PLACE
    if place is None and not (59.0 <= lat <= 70.5 and 19.0 <= lon <= 32.0):
        # Every other coordinate-taking endpoint rejects a point outside
        # Finland; this one didn't, letting a caller pull weather for any
        # point on Earth through a backend otherwise scoped to Finland.
        raise HTTPException(status_code=404, detail="outside Finland")
    key = f"fc:{place}:{lat}:{lon}:{hours}:{step}:{lang}"

    async def fetch() -> list[dict]:
        now = datetime.now(timezone.utc)
        end = now + timedelta(hours=hours)
        query: dict[str, Any] = {
            "timestep": step,
            "starttime": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "endtime": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "lang": lang,
        }
        if place is not None:
            # Resolve the name first, then ask by coordinates — `lang` must not
            # be able to make a valid Finnish place name unresolvable (app/fmi.py).
            plat, plon, _ = await _resolve(place)
            query["latlon"] = f"{plat},{plon}"
        else:
            query["latlon"] = f"{lat},{lon}"
        return await timeseries(_FORECAST_PARAMS, **query)

    try:
        rows = await cache.aget_or_set(key, config.TTL_FORECAST, fetch)
    except FMIError as exc:
        raise _fail(exc) from exc
    out = {"place": place, "attribution": ATTRIBUTION, "points": rows}
    if daily_rain:
        hourly = await _hourly_precip(place, lat, lon, hours)
        today = datetime.now(_HELSINKI).date()
        out["daily_rain_mm"] = None if hourly is None else winter.daily_totals(hourly, today)
        # Estimated fresh snow (cm) on days that are mostly snow, else null —
        # shown as "≈13 cm" instead of "13.1 mm" (Nico, 2026-12-10).
        out["daily_snow_cm"] = None if hourly is None else winter.daily_snow_cm(hourly, today)
    return out


async def _hourly_precip(place: str | None, lat: float | None, lon: float | None,
                         hours: int) -> list[dict] | None:
    """Hourly precipitation amount and form, for the daily totals.

    None (not an error) if the fetch fails: the caller keeps whatever it
    showed before rather than losing the whole forecast.
    """
    async def fetch() -> list[dict]:
        now = datetime.now(timezone.utc)
        if place is not None:
            plat, plon, _ = await _resolve(place)
        else:
            plat, plon = lat, lon
        return await timeseries(
            ["precipitation1h", "potentialprecipitationform"],
            latlon=f"{plat},{plon}",
            timestep=60,
            starttime=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            endtime=(now + timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )

    try:
        return await cache.aget_or_set(f"fcprecip:{place}:{lat}:{lon}:{hours}",
                                       config.TTL_FORECAST, fetch)
    except (FMIError, httpx.HTTPError):
        return None


@app.get("/v1/geocode")
async def geocode(place: str = Query(..., max_length=config.MAX_PLACE_LEN)) -> dict:
    """Coordinates for a place name, exposed directly.

    Every other endpoint resolves a place name internally (`_resolve`,
    cached) and never hands the coordinates back — callers only ever see
    place-shaped results. The mobile page needs the actual lat/lon client-side
    to pick the nearest marine station to whatever land place is selected
    (2026-09-27), rather than duplicating FMI's gazetteer server-side just
    for that one lookup.
    """
    try:
        lat, lon, resolved = await _resolve(place)
    except UnknownPlace as exc:
        raise _fail(exc) from exc
    return {"place": place, "resolved": resolved, "lat": lat, "lon": lon}


@app.get("/v1/observations")
async def observations(
    place: str | None = Query(None, max_length=config.MAX_PLACE_LEN),
    lat: float | None = None,
    lon: float | None = None,
    fmisid: int | None = Query(None, description="Preferred for marine stations"),
    winter: bool = Query(False, description="Add the watch v1.3 winter extras"),
) -> dict:
    """Current conditions from a station.

    Marine stations must be selected by `fmisid`: free-text lookup silently
    returns airports for several of them (RESEARCH.md §11).

    ``winter=1`` adds `feelslike`, `precip_form`, `warnings` and `nowcast` for
    the Land page (`_winter_extras`). Opt-in so clients that never asked —
    the shipped watch app among them — get exactly the response they always did.
    """
    if fmisid is None and place is None and (lat is None or lon is None):
        place = config.DEFAULT_PLACE
    if fmisid is None and place is None and not (59.0 <= lat <= 70.5 and 19.0 <= lon <= 32.0):
        # Same Finland-only scope every other coordinate-taking endpoint
        # already enforces.
        raise HTTPException(status_code=404, detail="outside Finland")
    try:
        rows, retrieved = await _observation_rows(place, lat, lon, fmisid)
    except FMIError as exc:
        raise _fail(exc) from exc
    if not rows:
        raise HTTPException(status_code=404, detail="no observations for that location")

    current, measured_at = _latest(rows, _OBSERVATION_PARAMS)
    # -1 is this endpoint's own "no snow" sentinel too (confirmed live against
    # Helsinki Kaisaniemi), same as `_latest_road`'s road-station guard — not
    # a missing reading, so it must not reach the client as a negative depth.
    if current.get("snow_aws") is not None and current["snow_aws"] < 0:
        current["snow_aws"] = 0
    current["age_seconds"] = _age_seconds(current.get("epochtime"))
    # `at` is when FMI measured each field; `retrieved` is when we fetched from
    # FMI, which differs by up to the cache TTL.
    current["at"] = measured_at
    current["retrieved"] = retrieved
    # So a moving client can recompute its distance to the station instead of
    # displaying the one computed here, which is only true for the position
    # this request carried.
    position = await _station_position(current.get("fmisid"))
    if position is not None:
        current["station_lat"], current["station_lon"] = position

    # Two-tier wind fallback (RESEARCH.md §C5j), Land-only — a station
    # addressed by `fmisid` (marine) always has its own wind reading and
    # never falls through to this. A live reading from a nearby road station
    # beats a modelled forecast value, so tier 1 is tried first.
    current["wind_source"] = "station"
    if fmisid is None and current.get("windspeedms") is None:
        wlat, wlon = position if position is not None else (None, None)
        if wlat is None:
            wlat, wlon = (lat, lon) if place is None else (await _resolve(place))[:2]
        road_wind = await _road_wind(wlat, wlon)
        if road_wind is not None:
            current["windspeedms"] = road_wind["windspeedms"]
            current["winddirection"] = road_wind["winddirection"]
            current["wind_source"] = "road"
            current["wind_station"] = road_wind["station"]
            current["wind_distance_km"] = road_wind["distance_km"]
        else:
            forecast_wind = await _forecast_wind(wlat, wlon)
            if forecast_wind is not None:
                current["windspeedms"] = forecast_wind["windspeedms"]
                current["windgust"] = forecast_wind["windgust"]
                current["winddirection"] = forecast_wind["winddirection"]
                current["windcompass8"] = forecast_wind["windcompass8"]
                current["wind_source"] = "forecast"

    # Temperature fallback, Land-only like the wind one: a station that has
    # wind but no temperature borrows from the next reporting station within
    # `TEMP_FALLBACK_KM`, and says so — the client's header names the station
    # the reading *came from*, which would otherwise be the wrong one.
    current["temp_source"] = "station"
    if fmisid is None and current.get("temperature") is None:
        tlat, tlon = position if position is not None else (None, None)
        if tlat is None:
            tlat, tlon = (lat, lon) if place is None else (await _resolve(place))[:2]
        nearby = await _nearby_temperature(tlat, tlon)
        if nearby is not None:
            current["temperature"] = nearby["temperature"]
            current["temp_source"] = "nearby"
            current["temp_station"] = nearby["station"]
            current["temp_distance_km"] = nearby["distance_km"]
            if nearby["epochtime"] is not None:
                current["at"]["temperature"] = int(nearby["epochtime"])

    if winter and fmisid is None:
        # The user's own place, not the station's position: warnings and the
        # nowcast are about where they are, and the station can be km away.
        wlat, wlon = (lat, lon) if place is None else (await _resolve(place))[:2]
        current.update(await _winter_extras(wlat, wlon, current.get("temperature")))

    current["attribution"] = ATTRIBUTION
    return current


async def _winter_extras(lat: float, lon: float, observed_temp: float | None) -> dict:
    """Land-page winter extras (roadmap C11–C14), each degrading on its own.

    One failing source never fails the others or the request: a missing value
    comes back as None / an empty list, the same way the wind and temperature
    fallbacks already degrade.
    """
    out: dict[str, Any] = {"feelslike": None, "precip_form": None,
                           "warnings": [], "nowcast": None}
    now = datetime.now(timezone.utc)

    freezing = False
    try:
        rows = await cache.aget_or_set(
            f"winterfc:{lat:.3f}:{lon:.3f}",
            config.TTL_FORECAST,
            lambda: timeseries(
                ["temperature", "feelslike", "potentialprecipitationform", "pop"],
                latlon=f"{lat},{lon}",
                timestep=60,
                starttime=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                endtime=(now + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            ),
        )
        out["feelslike"] = winter.feels_like(observed_temp, rows)
        out["precip_form"], freezing = winter.precipitation(rows)
    except (FMIError, httpx.HTTPError):
        pass

    try:
        xml = await cache.aget_or_set("cap:en", config.TTL_CAP, lambda: warn.fetch_cap("en"))
        alerts = warn.alerts_at(warn.parse_cap(xml, warn.CAP_LANG["en"]), lat, lon)
    except (road.RoadDataError, httpx.HTTPError, ET.ParseError):
        alerts = []
    out["warnings"] = winter.land_warnings(alerts, freezing, now)

    try:
        out["nowcast"] = winter.nowcast((await _nowcast(lat, lon))["series"])
    except (FMIError, httpx.HTTPError, KeyError, ValueError):
        pass
    return out


# Wave-buoy observation parameters. Note ModalWDi is the direction and WHDD is
# directional *spread* — confusing them points the arrow ~180 degrees wrong
# (RESEARCH.md §4).
_BUOY_FIELDS = {
    "WaveHs": "wave_height_m",
    "WTP": "wave_period_s",
    "ModalWDi": "wave_direction_deg",
    "WHDD": "wave_spread_deg",
    "TWATER": "water_temp_c",
}

#: FMI's CAP severity scale, highest first — used to pick one alert when a
#: point happens to be covered by more than one live warning.
_SEVERITY_RANK = {"Extreme": 3, "Severe": 2, "Moderate": 1, "Minor": 0}


async def _sea_warning(lat: float, lon: float, event_code: str, lang: str) -> str | None:
    """The most severe live warning of one type at a point, or None.

    Reuses FIRoadWeather's CAP pipeline (`app/warnings.py`) exactly as built —
    same cache entry (`cap:{lang}`, `TTL_CAP`), same point-in-polygon matching
    — filtered here by `event_code` (`seaWind` for the Sea page, `seaWaveHeight`
    for Waves) rather than by area, since a wind warning and a wave warning
    for the same point are two different rows, not one (RESEARCH.md §16, found
    2026-10-09). Never fails the caller: a CAP outage degrades to "no
    warning", the same way a missing buoy or road station already does.
    """
    try:
        xml = await cache.aget_or_set(f"cap:{lang}", config.TTL_CAP,
                                      lambda: warn.fetch_cap(lang))
        alerts = warn.alerts_at(
            warn.parse_cap(xml, warn.CAP_LANG.get(lang)), lat, lon
        )
    except (road.RoadDataError, httpx.HTTPError, ET.ParseError):
        return None

    matches = [a for a in alerts if a.get("event_code") == event_code]
    if not matches:
        return None
    best = max(matches, key=lambda a: _SEVERITY_RANK.get(a.get("severity"), -1))
    return best.get("severity")


async def _buoy_reading(
    lat: float,
    lon: float,
    prefer_fmisid: int | None,
    auto: bool = True,
) -> dict | None:
    """Nearest reporting wave buoy, or None.

    Buoys are seasonal (RESEARCH.md §4), so "no reading" is a normal winter
    state rather than an error.

    ``auto=False`` turns off nearest-buoy selection entirely, for stations on
    inland water. Distance was the wrong test for this: it is a proxy for "is
    this the same body of water", and the station list answers that directly.
    Näsijärvi should not be handed a Baltic buoy at any distance, while Hanko
    legitimately uses one 119 km away because no buoy sits closer to the same
    sea. An explicitly chosen buoy is still honoured either way — that is the
    user saying they know what they are asking for.
    """
    try:
        observed = await cache.aget_or_set(
            "buoys", config.TTL_MARINE, lambda: wave_observations("-3h")
        )
    except (FMIError, httpx.HTTPError):
        return None

    candidates = []
    for station in stations.WAVE_BUOYS:
        match = min(
            observed.items(),
            key=lambda kv: haversine_km(station.lat, station.lon, kv[0][0], kv[0][1]),
            default=None,
        )
        if match is None:
            continue
        (blat, blon), readings = match
        # Positions drift slightly between reports; anything within 5 km of a
        # known buoy is that buoy.
        if haversine_km(station.lat, station.lon, blat, blon) > 5.0:
            continue
        if "WaveHs" not in readings:
            continue  # water-temperature-only buoys are not wave buoys today
        candidates.append((station, readings))

    if not candidates:
        return None
    if prefer_fmisid is not None:
        for station, readings in candidates:
            if station.fmisid == prefer_fmisid:
                chosen = (station, readings)
                break
        else:
            chosen = min(candidates, key=lambda c: haversine_km(lat, lon, c[0].lat, c[0].lon))
    elif not auto:
        return None
    else:
        chosen = min(candidates, key=lambda c: haversine_km(lat, lon, c[0].lat, c[0].lon))

    station, readings = chosen
    out: dict[str, Any] = {
        "fmisid": station.fmisid,
        "name": station.name,
        "distance_km": round(haversine_km(lat, lon, station.lat, station.lon), 1),
        "measured": True,
    }
    at: dict[str, str] = {}
    for source, target in _BUOY_FIELDS.items():
        entry = readings.get(source)
        out[target] = entry["value"] if entry else None
        if entry:
            # Wave height reports roughly every 30 min while water temperature
            # reports every 5, so these genuinely differ (RESEARCH.md §4).
            at[target] = entry["time"]
    # Independent of the wave-height `measured` flag above: a buoy's water
    # sensor can simply not be reporting while its wave sensor still is
    # (RESEARCH.md §26) — the caller fills water_temp_c from the hydrodyn
    # model in that case and must know to mark it as such.
    out["water_measured"] = "TWATER" in readings
    out["at"] = at
    newest = max(at.values()) if at else None
    out["observed_at"] = newest
    # Epoch too: the watch ages readings by subtraction and has no ISO parser.
    if newest:
        try:
            out["observed_epoch"] = int(
                datetime.fromisoformat(newest.replace("Z", "+00:00")).timestamp()
            )
        except ValueError:
            out["observed_epoch"] = None
    return out


async def _hydrodyn_water_temp(lat: float, lon: float) -> float | None:
    """Modelled sea temperature at a point, from FMI's NEMO Baltic model.

    Fills the specific gap where a buoy reports wave height but its water-
    temperature sensor isn't (they report independently, RESEARCH.md §26), or
    where there's no buoy at all and the WAM wave fallback already applies.
    Runs ~1-1.5 C warm versus a real buoy reading at the same moment,
    verified against four buoys — a real, systematic offset, which is why a
    measured reading is always preferred and this is only ever a fallback.

    The producer is ``nemo`` and the parameter is ``TemperatureSea`` —
    confirmed live 2026-10-09 against FMI's own stored-query response; an
    earlier name for this model ("hydrodyn") no longer resolves as a
    producer in the timeseries API, only as the underlying WFS stored query
    id, which carries the same parameter name.

    Returns None outside the Baltic grid (inland lake coordinates give NaN,
    which FMI's JSON serialises as null) and on any fetch failure — a
    silent, non-fatal absence, the same pattern the buoy and WAM fallbacks
    already use.
    """
    # A zero-width "-0h"/"-0h" window — the pattern the WAM wave fallback
    # above uses — returns nothing for this producer, found 2026-10-09 while
    # testing this function against the live API: nemo only publishes
    # forward steps from its next model run, not a continuous nowcast, so a
    # window that doesn't reach forward at all can land between runs and
    # come back empty. A 6 h forward window reliably catches the nearest
    # published step; take the first (earliest) row, not the last.
    now = datetime.now(timezone.utc)
    try:
        rows = await cache.aget_or_set(
            f"hydrodyn:{lat:.3f}:{lon:.3f}",
            config.TTL_MARINE,
            lambda: timeseries(
                ["TemperatureSea"],
                producer="nemo",
                latlon=f"{lat},{lon}",
                starttime=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                endtime=(now + timedelta(hours=6)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                precision="double",
            ),
        )
    except (FMIError, httpx.HTTPError):
        return None
    if not rows:
        return None
    return rows[0].get("TemperatureSea")


async def _nearby_temperature(lat: float, lon: float) -> dict | None:
    """Temperature from the nearest FMI station that actually reports one.

    Land stations sometimes publish wind but no temperature — Helsinki
    Kaisaniemi returned `temperature: null` on 2026-10-20 while its wind was
    live — and `/v1/observations` keeps only the single nearest station, so the
    reading stayed empty. Asking for temperature alone makes FMI's
    `numberofstations` skip stations with nothing to say, so the first row is
    the nearest station that has a value. Capped at `TEMP_FALLBACK_KM`: a
    reading from 60 km away presented as local is worse than a dash.
    """
    key_lat, key_lon = road._snap(lat), road._snap(lon)

    async def fetch() -> list[dict]:
        return await timeseries(
            ["stationname", "fmisid", "distance", "temperature"],
            producer="opendata",
            latlon=f"{lat},{lon}",
            numberofstations=config.TEMP_FALLBACK_STATIONS,
            starttime="-60m",
        )

    try:
        rows, _ = await cache.aget_or_set_entry(
            f"obs:temp:{key_lat}:{key_lon}", config.TTL_OBSERVATIONS, fetch
        )
    except (FMIError, httpx.HTTPError):
        return None

    best: dict | None = None
    for row in rows:
        if row.get("temperature") is None or row.get("distance") is None:
            continue
        # Later rows of the same station are newer; across stations the
        # closest wins, newest breaking a tie.
        if (
            best is None
            or row["distance"] < best["distance"]
            or (row["distance"] == best["distance"]
                and (row.get("epochtime") or 0) > (best.get("epochtime") or 0))
        ):
            best = row
    if best is None or best["distance"] > config.TEMP_FALLBACK_KM:
        return None
    return {
        "temperature": best["temperature"],
        "station": best.get("stationname"),
        "distance_km": best["distance"],
        "epochtime": best.get("epochtime"),
    }


async def _road_wind(lat: float, lon: float) -> dict | None:
    """Live wind from the nearest Fintraffic road-weather station, if close.

    Tier 1 of the Land wind fallback (RESEARCH.md §C5j, raised 2026-10-13):
    Lahti Sopenkorpi has a working temperature sensor but no wind sensor, and
    the nearest *weather*-observation station with wind is 46.9 km away —
    verified live against up to 30 candidate stations. But Fintraffic's
    road-weather network has a station 3 km away with live wind, since it's a
    different, denser network than FMI's own observation stations. This is
    the same fetch `/v1/road` already makes for ice risk — reused directly,
    not duplicated — so it costs nothing extra when both endpoints are asked
    about the same point.

    Returns None when no road station has wind within `ROAD_WIND_FALLBACK_KM`
    (a cap exists so a remote area doesn't silently borrow wind from a
    station 100+ km off and present it as local) or on any fetch failure.
    """
    key_lat, key_lon = road._snap(lat), road._snap(lon)

    # Own cache key, not /v1/road's `road:fmi:*` one: that call asks FMI for
    # only the 3 nearest stations, which `numberofstations` can filter down
    # to *zero* results entirely when one of /v1/road's other params (e.g.
    # `precipitationamount`) happens to be null at all 3 — confirmed live
    # 2026-10-13 against Lahti, where stations=3 returned nothing and
    # stations=15 found the 3 km station fine. Sharing a key across two
    # different station counts would also mean whichever endpoint asked
    # first silently decided what the other one sees.
    async def fetch() -> list[dict]:
        return await road.fmi_road_rows(lat, lon, stations=15)

    try:
        rows, _ = await cache.aget_or_set_entry(
            f"road:wind:{key_lat}:{key_lon}", config.TTL_ROAD_OBS, fetch
        )
    except (FMIError, httpx.HTTPError):
        return None
    surface = _latest_road(rows)
    if surface.get("wind_ms") is None or surface.get("distance_km") is None:
        return None
    if surface["distance_km"] > config.ROAD_WIND_FALLBACK_KM:
        return None
    return {
        "windspeedms": surface.get("wind_ms"),
        "winddirection": surface.get("wind_dir_deg"),
        "station": surface.get("station"),
        "distance_km": surface.get("distance_km"),
    }


async def _forecast_wind(lat: float, lon: float) -> dict | None:
    """Current-hour forecast wind at a point.

    Tier 2 of the Land wind fallback, used only when no road station is close
    enough either (`_road_wind` above) — a forecast value is always available
    everywhere in Finland, unlike a nearby sensor of either kind, which makes
    it the fallback of the fallback rather than the first choice: a live
    reading from a different network beats a modelled hour-ahead number
    whenever one exists.
    """
    now = datetime.now(timezone.utc)
    try:
        rows = await cache.aget_or_set(
            f"windfc:{lat:.3f}:{lon:.3f}",
            config.TTL_FORECAST,
            lambda: timeseries(
                ["windspeedms", "hourlymaximumgust", "winddirection", "windcompass8"],
                latlon=f"{lat},{lon}",
                timestep=60,
                starttime=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                endtime=(now + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            ),
        )
    except (FMIError, httpx.HTTPError):
        return None
    if not rows or rows[0].get("windspeedms") is None:
        return None
    row = rows[0]
    return {
        "windspeedms": row.get("windspeedms"),
        "windgust": row.get("hourlymaximumgust"),
        "winddirection": row.get("winddirection"),
        "windcompass8": row.get("windcompass8"),
    }


async def _station_position(fmisid: int | None) -> tuple[float, float] | None:
    """Where an FMI observation station physically is.

    Served so the car can recompute "x km from you" against its live fix. The
    distance the backend computes is correct only for the position it was
    asked about, and the app reloads every 2 km — so a frozen figure can be
    2 km out, which on a 4 km reading is half of it (FIELD-NOTES 2026-09-23).
    """
    if fmisid is None:
        return None
    try:
        xml = await cache.aget_or_set(
            "fmi:stations:positions", config.TTL_STATION_POSITIONS,
            lambda: fmi_wfs_raw(stations.FMI_STATIONS_QUERY),
        )
    except FMIError:
        return None
    return stations.parse_station_positions(xml).get(int(fmisid))


@app.get("/v1/warnings")
async def warnings_and_notices(
    lat: float, lon: float,
    lang: str = Query("en", pattern="^(fi|sv|en)$"),
    radius_km: float = Query(warn.DEFAULT_RADIUS_KM, ge=1, le=100),
) -> dict:
    """Severe-weather warnings and road notices for one point.

    The car client's third tab. Two sources because neither carries the tab
    alone (FIRoadWeather/RESEARCH.md §5.6): FMI's CAP feed is authoritative but
    frequently has nothing on land, while Fintraffic's road works are never
    empty and are what a driver can actually act on.

    Alerts are selected by **point in polygon**, not by event name. That keeps
    marine warnings out of a road app without a keyword list, and it is what
    quality rule WE-1 asks for — content relevant to the driver's location.

    Either source may be absent without failing the request, the same way
    `/v1/road` degrades.

    **Coordinates are never logged and never persisted.**
    """
    if not (59.0 <= lat <= 70.5 and 19.0 <= lon <= 32.0):
        raise HTTPException(status_code=404, detail="outside Finland")

    alerts: list[dict] = []
    try:
        xml = await cache.aget_or_set(f"cap:{lang}", config.TTL_CAP,
                                      lambda: warn.fetch_cap(lang))
        # Language filter, as `_sea_warning` already passes: without it the
        # first <info> block won, which is Finnish, so lang=en/sv got Finnish
        # headlines (found 2026-11-20).
        alerts = warn.alerts_at(warn.parse_cap(xml, warn.CAP_LANG.get(lang)), lat, lon)
    except (road.RoadDataError, httpx.HTTPError, ET.ParseError):
        alerts = []

    notices: list[dict] = []
    try:
        messages = await cache.aget_or_set(
            "dt:traffic", config.TTL_TRAFFIC_MESSAGES, warn.dt_traffic_messages
        )
        notices = warn.notices_near(messages, lat, lon, radius_km)
    except (road.RoadDataError, httpx.HTTPError):
        notices = []

    return {
        "warnings": alerts,
        "road_notices": notices,
        "radius_km": radius_km,
        "retrieved": int(time.time()),
        "attribution": "Finnish Meteorological Institute, CC BY 4.0",
        "attribution_road": road.DIGITRAFFIC_ATTRIBUTION,
    }


@app.get("/v1/road")
async def road_conditions(
    lat: float | None = None,
    lon: float | None = None,
    place: str | None = Query(None, max_length=config.MAX_PLACE_LEN,
                             description="Alternative to lat/lon, geocoded by FMI"),
    lang: str = Query("en", pattern="^(fi|sv|en)$"),
) -> dict:
    """Road surface conditions, ice risk and the hours ahead, for one point.

    The car client's single endpoint — it always sends real GPS coordinates,
    so `lat`/`lon` stay the primary path and behave exactly as before. `place`
    is additive, for callers with a place name instead of a fix (the weather
    demo page's picker, 2026-09-27) — resolved the same way `/v1/forecast`
    resolves one, then handled identically from here on.

    Three upstream sources are merged here so the caller makes one call and
    receives a few hundred bytes:

    * FMI road stations — surface temperature and the numbers the ice risk is
      derived from;
    * the nearest Digitraffic station — the categorical road state FMI does not
      publish, plus freezing point and salt;
    * the nearest Digitraffic road section — 0–12 h road-condition outlook.

    Any of the three may be missing without failing the request. A station that
    reports only air temperature is normal, and a point with no section nearby
    is normal too — the client shows what exists and says what does not, which
    is far better than an error.

    **The caller's coordinates are never logged and never persisted.** Cache
    keys are snapped to a coarse grid. The car app's Play Data safety
    declaration depends on this staying true (FIRoadWeather/PLAY-CONSOLE-SETUP.md §3).
    """
    if lat is None or lon is None:
        if place is None:
            raise HTTPException(status_code=400, detail="need lat+lon or place")
        try:
            lat, lon, _ = await _resolve(place)
        except UnknownPlace as exc:
            raise _fail(exc) from exc
    if not (59.0 <= lat <= 70.5 and 19.0 <= lon <= 32.0):
        # Both data sources are Finland-only. Saying so beats four upstream
        # calls that can only come back empty.
        raise HTTPException(status_code=404, detail="outside Finland")

    key_lat, key_lon = road._snap(lat), road._snap(lon)
    bbox = road._bbox(lat, lon)

    async def fmi_fetch() -> list[dict]:
        return await road.fmi_road_rows(lat, lon)

    try:
        fmi_rows, retrieved = await cache.aget_or_set_entry(
            f"road:fmi:{key_lat}:{key_lon}", config.TTL_ROAD_OBS, fmi_fetch
        )
    except FMIError as exc:
        raise _fail(exc) from exc

    surface = _latest_road(fmi_rows)

    station: dict | None = None
    section: dict | None = None
    try:
        meta = await cache.aget_or_set(
            "road:dt:stations", config.TTL_ROAD_GEOMETRY, road.dt_stations
        )
        nearest = road.nearest_station(meta, lat, lon)
        if nearest is not None and nearest.get("id") is not None:
            data = await cache.aget_or_set(
                f"road:dt:data:{nearest['id']}",
                config.TTL_ROAD_OBS,
                lambda sid=nearest["id"]: road.dt_station_data(sid),
            )
            sensors = road.sensor_map(data, lang)
            keli = sensors.get("KELI_1")
            # A broken sensor is missing data, not a road state. Passing its
            # own error text through put "The sensor has a fault" in the slot
            # where "Dry" belongs, directly under a reassuring ice-risk line —
            # the one presentation FIRoadWeather/SPEC.md §2 rules out.
            keli_faulty = road.is_fault(keli)
            station = {
                "name": nearest.get("name"),
                "distance_km": nearest.get("distance_km"),
                # Same reason as the observation station: let the car keep the
                # distance honest as it drives.
                "lat": nearest.get("lat"),
                "lon": nearest.get("lon"),
                "condition": None if keli_faulty else (keli or {}).get("description"),
                "condition_fault": keli_faulty,
                # The raw KELI code (0-9), so a client can colour or branch on
                # meaning rather than string-matching a localised description —
                # matching text is fragile and breaks silently the moment a
                # translation changes.
                "condition_code": None if keli_faulty else road.keli_code(keli),
                "warning": (sensors.get("VAROITUS_1") or {}).get("description"),
                "freezing_point_c": (sensors.get("JÄÄTYMISPISTE_1") or {}).get("value"),
                "dew_point_margin_c": (sensors.get("KASTEPISTE_ERO_TIE") or {}).get("value"),
                "salt_g_m2": (sensors.get("SUOLAN_MÄÄRÄ_1") or {}).get("value"),
            }

        geometry = await cache.aget_or_set(
            f"road:dt:sections:{bbox['xMin']}:{bbox['yMin']}",
            config.TTL_ROAD_GEOMETRY,
            lambda b=bbox: road.dt_sections(b),
        )
        near_section = road.nearest_section(geometry, lat, lon)
        if near_section is not None:
            forecasts = await cache.aget_or_set(
                f"road:dt:fc:{bbox['xMin']}:{bbox['yMin']}",
                config.TTL_ROAD_FORECAST,
                lambda b=bbox: road.dt_section_forecasts(b),
            )
            section = _shape_section(near_section, forecasts)
    except (road.RoadDataError, httpx.HTTPError):
        # Digitraffic being unavailable (including a timeout, which raises an
        # httpx error rather than RoadDataError) degrades the answer; it does
        # not invalidate the FMI half, which is the part the ice risk rests on.
        station = station or None

    return {
        "surface": surface,
        "station": station,
        "section": section,
        "ice_risk": road.ice_risk(
            surface.get("road_temp_c") if surface else None,
            surface.get("dew_point_c") if surface else None,
            surface.get("air_temp_c") if surface else None,
        ),
        "retrieved": retrieved,
        "attribution": ATTRIBUTION,
        "attribution_road": road.DIGITRAFFIC_ATTRIBUTION,
    }


# Whole-country box, CRS:84 (lon,lat) order — matches the WMS GetMap calls the
# map overlay makes directly against FMI, so the two share one notion of
# "Finland" (verified live 2026-09-27: this exact order and axis convention is
# what makes the radar composite render in the right place at all — CRS:84 is
# defined lon-first regardless of WMS version, unlike EPSG:4326).
_FINLAND_BBOX = "19,59,32,70.5"


async def _flash_rows(hours: float) -> list[dict]:
    """National flash observations for the last ``hours``, cached.

    Shared by ``/v1/lightning`` and ``/v1/bike``: the feed is one request for
    the whole country whichever caller asks, so both read the same cache entry.
    """
    end = datetime.now(timezone.utc)
    start = end - timedelta(hours=hours)
    key = f"flash:{int(hours * 4)}"  # quarter-hour buckets keep the cache small

    async def fetch() -> list[dict]:
        return await timeseries(
            ["longitude", "latitude", "peak_current", "multiplicity"],
            producer="flash",
            bbox=_FINLAND_BBOX,
            starttime=start.strftime("%Y-%m-%dT%H:%M:%SZ"),
            endtime=end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        )

    return await cache.aget_or_set(key, config.TTL_LIGHTNING, fetch)


@app.get("/v1/lightning")
async def lightning(
    hours: float = Query(3, ge=0.25, le=24, description="Look-back window, hours"),
) -> dict:
    """Recent lightning strikes across Finland, as points for a map overlay.

    FMI's open radar WMS has no lightning layer at all — flashes only exist as
    point observations from the ``flash`` producer (verified 2026-09-27:
    ``bbox`` + absolute ``starttime``/``endtime`` returns ``epochtime``,
    ``longitude``, ``latitude``, ``peak_current``, ``multiplicity``). So unlike
    the radar layer, which the browser fetches directly from FMI as WMS tiles,
    lightning is plotted as ordinary map markers — which also sidesteps the
    radar layer's CRS restriction entirely, since marker positions are just
    lat/lon regardless of what projection a basemap tile is in.

    Relative offsets are unreliable on this producer (``starttime=-3h`` returns
    flashes ending hours early — RESEARCH.md §7 for the equivalent FMI issue on
    other producers), so bounds are computed as absolute timestamps here rather
    than left to the query string.
    """
    try:
        rows = await _flash_rows(hours)
    except FMIError as exc:
        raise _fail(exc) from exc

    return {
        "attribution": ATTRIBUTION,
        "hours": hours,
        "strikes": [
            {
                "lat": r["latitude"],
                "lon": r["longitude"],
                "epochtime": r.get("epochtime"),
                "peak_current": r.get("peak_current"),
                "multiplicity": r.get("multiplicity"),
            }
            for r in rows
            if r.get("latitude") is not None and r.get("longitude") is not None
        ],
    }


async def _nowcast(lat: float, lon: float) -> dict:
    """MET Norway Nowcast for a point, parsed and cached per ~1 km cell."""
    rlat, rlon = bike.round_position(lat, lon)

    async def fetch() -> dict:
        response = await fmi_client().get(
            config.MET_NOWCAST, params={"lat": rlat, "lon": rlon}
        )
        if response.status_code != 200:
            raise FMIError(f"nowcast {response.status_code}")
        return bike.parse_nowcast(response.json())

    return await cache.aget_or_set(f"nc:{rlat}:{rlon}", config.TTL_NOWCAST, fetch)


async def _forecast_rows(lat: float, lon: float) -> list[dict]:
    """Hourly FMI forecast for a point, the current hour plus the next three.

    Feeds two things: the fallback when the Nowcast is out (the first row), and
    the device's temperature/rain graph (all of them). One cached fetch serves
    both. The first row is the current clock hour, so it may be a few minutes old.
    """
    rlat, rlon = bike.round_position(lat, lon)

    async def fetch() -> list[dict]:
        now = datetime.now(timezone.utc)
        return await timeseries(
            ["temperature", "windspeedms", "hourlymaximumgust", "winddirection",
             "precipitation1h"],
            latlon=f"{rlat},{rlon}", timestep=60,
            starttime=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            endtime=(now + timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )

    return await cache.aget_or_set(f"bf:{rlat}:{rlon}", config.TTL_FORECAST, fetch)


@app.get("/v1/bike")
async def bike_conditions(
    lat: float, lon: float,
    rain_mmh: float = Query(0.5, ge=0.1, le=20, description="Rain-rate threshold, mm/h"),
    strike_min: int = Query(20, ge=5, le=60, description="Lightning recency, minutes"),
    lang: str = Query("en", pattern="^(fi|sv|en)$"),
) -> dict:
    """Everything an Edge data field shows, for the rider's position, in one call.

    Four numbers (temperature, wind, rain rate, minutes to rain), the nearest
    recent lightning strike, and the most severe official warning at the point.
    The payload is well under a kilobyte; the data field has 128 kB of memory.

    The rain series is also returned, as integer tenths of mm/h in five-minute
    steps, so the device can re-apply a changed threshold without asking again.
    ``mtr`` is minutes until rain reaches ``rain_mmh``: ``0`` means raining now,
    ``null`` with a non-empty ``rain`` means dry for the whole horizon, and
    ``null`` with an empty ``rain`` means no radar data — those must not be
    shown as the same thing.

    Every source is optional. A missing one is ``null`` rather than an error,
    because a bike computer is more use with partial data than with a failure.

    **Coordinates are never logged and never persisted.** Caches hold weather
    keyed by a position rounded to ~1 km, in process memory only.
    """
    if not (59.0 <= lat <= 70.5 and 19.0 <= lon <= 32.0):
        raise HTTPException(status_code=404, detail="outside Finland")

    nowcast: dict | None = None
    try:
        nowcast = await _nowcast(lat, lon)
    except (FMIError, httpx.HTTPError, ValueError, KeyError):
        nowcast = None

    forecast_rows: list[dict] = []
    try:
        forecast_rows = await _forecast_rows(lat, lon)
    except (FMIError, httpx.HTTPError):
        forecast_rows = []
    forecast_row = forecast_rows[0] if forecast_rows else None

    strike: dict | None = None
    try:
        rows = await _flash_rows(strike_min / 60 + 0.25)
        strike = bike.nearest_strike(
            [{"lat": r.get("latitude"), "lon": r.get("longitude"),
              "epochtime": r.get("epochtime")} for r in rows],
            lat, lon, time.time(), strike_min,
        )
    except (FMIError, httpx.HTTPError):
        strike = None

    warning: dict | None = None
    try:
        xml = await cache.aget_or_set(f"cap:{lang}", config.TTL_CAP,
                                      lambda: warn.fetch_cap(lang))
        warning = bike.warning_level(
            warn.alerts_at(warn.parse_cap(xml, warn.CAP_LANG[lang]), lat, lon)
        )
    except (road.RoadDataError, httpx.HTTPError, ET.ParseError):
        warning = None

    return bike.shape(nowcast, forecast_row, strike, warning, rain_mmh, int(time.time()),
                      forecast_rows)


@app.get("/v1/bike/radar")
async def bike_radar(
    lat: float, lon: float,
    radius_km: float = Query(50, ge=10, le=150, description="Snapped to 25, 50 or 100"),
    size: int = Query(360, ge=120, le=480, description="Square tile, pixels"),
) -> Response:
    """Radar tile centred on the rider: a PNG of a few kilobytes.

    FMI's Finnish radar composite over a grey land-and-water basemap, a marker
    at the rider's position and the frame time (Finnish local) in the corner.
    The marker is drawn per request from the true position; only the unmarked
    base image is cached, on a ~5 km grid, so the cache does not grow with
    every step the rider takes.

    Past frames only — FMI publishes no forward radar. The rain in the next two
    hours comes from ``/v1/bike`` as numbers.

    **Coordinates are never logged and never persisted.**
    """
    if not (59.0 <= lat <= 70.5 and 19.0 <= lon <= 32.0):
        raise HTTPException(status_code=404, detail="outside Finland")
    radius = radar.snap_radius(radius_km)
    clat, clon = radar.snap_centre(lat, lon)
    try:
        frame = await cache.aget_or_set("radar:frame", config.TTL_RADAR,
                                        radar.fetch_latest_frame)
        base = await cache.aget_or_set(
            f"radar:{frame:%Y%m%d%H%M}:{clat:.2f}:{clon:.2f}:{radius}:{size}",
            config.TTL_RADAR * 2,
            lambda: radar.fetch_base(clat, clon, radius, size, frame),
        )
    except (FMIError, httpx.HTTPError) as exc:
        raise _fail(exc if isinstance(exc, FMIError) else FMIError(str(exc))) from exc
    px, py = radar.marker_pixel(lat, lon, clat, clon, radius, size)
    png = radar.draw(base, px, py, frame)
    return Response(content=png, media_type="image/png",
                    headers={"Cache-Control": "max-age=120"})


@app.get("/v1/road/radar")
async def road_radar(
    lat: float, lon: float,
    radius_km: float = Query(50, ge=10, le=150, description="Snapped to 25, 50 or 100"),
    size: int = Query(640, ge=240, le=800, description="Square tile, pixels"),
) -> Response:
    """Radar tile centred on the car, for FIRoadWeather's MapWithContentTemplate screen.

    National reflectivity composite (FIRoadWeather/RESEARCH.md §5.5 —
    HydroClass was rejected for v1: it only exists per-radar-site, with no
    national mosaic, so most of a long drive would render blank), but the
    basemap underneath it is Maanmittauslaitos's (National Land Survey of
    Finland) tile service, not FMI's own `naturalearthgray` — that layer is
    too coarse for a close-up car view at any resampling (same RESEARCH.md
    §5.5). Basemap and radar overlay are fetched and cached separately
    (`fetch_mml_basemap` at `TTL_MML_BASEMAP`, far longer than a radar frame
    — MML's docs ask that the open interface not be hit at high volume, and
    the basemap cannot change) and composited fresh per request.

    **Coordinates are never logged and never persisted.**
    """
    if not (59.0 <= lat <= 70.5 and 19.0 <= lon <= 32.0):
        raise HTTPException(status_code=404, detail="outside Finland")
    radius = radar.snap_radius(radius_km)
    clat, clon = radar.snap_centre(lat, lon)
    try:
        frame = await cache.aget_or_set("radar:frame", config.TTL_RADAR,
                                        radar.fetch_latest_frame)
        basemap = await cache.aget_or_set(
            f"mmlbase:{clat:.2f}:{clon:.2f}:{radius}:{size}",
            config.TTL_MML_BASEMAP,
            lambda: radar.fetch_mml_basemap(clat, clon, radius, size),
        )
        overlay = await cache.aget_or_set(
            f"radaroverlay:{frame:%Y%m%d%H%M}:{clat:.2f}:{clon:.2f}:{radius}:{size}",
            config.TTL_RADAR * 2,
            lambda: radar.fetch_radar_overlay(clat, clon, radius, size, frame),
        )
        base = radar.compose_mml(basemap, overlay)
    except (FMIError, httpx.HTTPError) as exc:
        raise _fail(exc if isinstance(exc, FMIError) else FMIError(str(exc))) from exc
    px, py = radar.marker_pixel(lat, lon, clat, clon, radius, size)
    png = radar.draw(base, px, py, frame, max_bytes=radar.CAR_MAX_TILE_BYTES)
    return Response(content=png, media_type="image/png",
                    headers={"Cache-Control": "max-age=120"})


def _day_part_now() -> tuple[str, datetime, datetime]:
    """Current Helsinki day-part: (name, window_start, window_end).

    Two windows a day (revised 2026-11-06, was four): "day" 08:00-16:00,
    "evening" 16:00-08:00 the next morning. "evening" wraps past midnight,
    so it's computed relative to whichever calendar day `now` actually
    falls in rather than a fixed 00:00 anchor — at 02:00 the window is
    "yesterday 16:00 to today 08:00", not the other way round.
    """
    now = datetime.now(_HELSINKI)
    if 8 <= now.hour < 16:
        start = now.replace(hour=8, minute=0, second=0, microsecond=0)
        end = now.replace(hour=16, minute=0, second=0, microsecond=0)
        return "day", start, end
    if now.hour >= 16:
        start = now.replace(hour=16, minute=0, second=0, microsecond=0)
        end = (now + timedelta(days=1)).replace(hour=8, minute=0, second=0, microsecond=0)
    else:
        start = (now - timedelta(days=1)).replace(hour=16, minute=0, second=0, microsecond=0)
        end = now.replace(hour=8, minute=0, second=0, microsecond=0)
    return "evening", start, end


# What's-coming-up teasers per window: "day" gets one (the evening/night
# ahead), "evening" gets two (night, then tomorrow morning) since no new
# window is generated between 16:00 and the next day's 08:00.
_NEXT_PERIODS = {"day": ["evening"], "evening": ["night", "morning"]}


async def _nearest_sea_or_lake(lat: float, lon: float):
    """Nearest marine-or-lake station to a point, pooled together.

    Same pooling the existing Sea box's own nearest-station pick already
    uses client-side (mobile.js/site.js `nearestSeaStation`) — a
    lake-adjacent inland city doesn't get a free pass just because it has
    no marine station; its nearest lake station is checked too, and often
    still isn't close (confirmed for Jyväskylä, MASTERPLAN.md, 61 km to the
    nearest of only 14 lake stations nationwide despite sitting on
    Jyväsjärvi).
    """
    candidates = list(stations.SEA_STATIONS) + list(stations.LAKE_STATIONS)
    if not candidates:
        return None
    best = min(candidates, key=lambda s: haversine_km(lat, lon, s.lat, s.lon))
    return best, haversine_km(lat, lon, best.lat, best.lon)


_FORECAST_TEXT_PROMPT = {
    "fi": (
        "Olet suomalainen säätoimittaja, joka kirjoittaa lyhyen, hauskan "
        "mutta asiallisen sääkatsauksen annetun JSON-datan pohjalta. Sävy: "
        "rento, vähän leikkisä, ei muodollinen — mutta silti täsmällinen ja "
        "hyödyllinen, ei vitsaile tärkeiden varoitusten kustannuksella. "
        "Yhdistä maan ja meren tiedot YHTEEN kappaleeseen, 2-4 lausetta, "
        "enintään noin 70 sanaa — tiivistä, älä luettele jokaista lukua. "
        "Aloita ajankohtaan sopivalla fraasilla ('day_part'-kentän mukaan: "
        "day='Päivän sää näyttää...' tai 'Tänään...', "
        "evening='Illan sää näyttää...') tai vastaavalla luontevalla "
        "vaihtoehdolla — ÄLÄ aloita suoraan paikkakunnan nimellä, mainitse "
        "paikka vasta myöhemmin lauseessa luontevasti. "
        "Lopeta mielellään lyhyellä, käytännöllisellä oivalluksella, jos "
        "data antaa siihen aiheen (esim. mitä kannattaa varoa tai mitä ei "
        "tarvitse murehtia) — ei pakollinen joka kerta, mutta hyvä efekti "
        "kun sopii. Käytä välillä pieniä aistihavaintoja (esim. miltä kostea "
        "ilma tuntuu, miltä tuuli tai valo vaikuttaa) tekstin elävöittämiseen, "
        "mutta vain kun data tukee sitä — ei joka lauseeseen. Lisää lopuksi "
        "YKSI lyhyt, erillinen virke KUTAKIN 'next_periods'-listan jaksoa "
        "kohden, samassa järjestyksessä kuin listassa (lista sisältää yhden "
        "tai kaksi jaksoa) — käytä sanaa 'Illalla' jaksolle 'evening', "
        "'Yöllä' jaksolle 'night' ja 'Huomenna aamulla' jaksolle 'morning' "
        "(esim. 'Yöllä selkenee' tai 'Huomenna aamulla vielä sumuista'). "
        "Pidä kukin virke lyhyenä. Jätä jonkin jakson virke kokonaan pois, "
        "jos forecast_points-datassa ei näy mitään mainitsemisen arvoista "
        "muutosta kyseiselle jaksolle. "
        "Jos 'sea'-kenttä on mukana, tee tekstissä selväksi onko "
        "aaltolukema oikean poijun mittaama (mode: waves) vai mallinnettu "
        "koska poijua ei ole lähellä (mode: model) — älä koskaan esitä "
        "mallinnettua lukemaa mitattuna. Jos 'sea' puuttuu kokonaan, älä "
        "mainitse merta lainkaan. Ei otsikoita, ei listaa, pelkkä leipäteksti "
        "ilman lainausmerkkejä ympärillä."
    ),
    "en": (
        "You are a Finnish weather writer producing a short, witty but "
        "accurate forecast blurb from the given JSON data. Tone: casual, a "
        "bit playful, not formal — but still precise and useful, never "
        "joking at the expense of a real warning. Combine land and sea data "
        "into ONE paragraph, 2-4 sentences, about 70 words max — be concise, "
        "don't list every number. Open with a phrase fitting the time of "
        "day (per the 'day_part' field: day='Today's weather is...' or "
        "'Right now...', evening='Tonight's weather is looking...') or a "
        "similarly natural equivalent — do NOT lead with the place name, "
        "mention the place later in the sentence instead. Feel free to "
        "close with a short, practical takeaway when the data supports "
        "one (e.g. what to watch out for, or what not to worry about) — "
        "not mandatory every time, but a nice touch when it fits. "
        "Sprinkle in the occasional sensory touch (how the damp air "
        "feels, how the wind or light comes across) to bring it to life, "
        "but only when the data supports it — not every sentence. Add "
        "ONE short, separate sentence for EACH entry in the "
        "'next_periods' list, in the same order (the list holds one or "
        "two entries) — use 'Overnight' for 'evening', "
        "'Later tonight' for 'night', and 'Tomorrow morning' for "
        "'morning' (e.g. 'Overnight, clearing up' or 'Tomorrow morning, "
        "still foggy'). Keep each sentence short. Skip any entry's "
        "sentence entirely if forecast_points shows nothing worth "
        "mentioning for that period. If a 'sea' field is present, "
        "make clear in the text whether the wave reading is a measured buoy "
        "value (mode: waves) or a modelled estimate because no buoy is "
        "nearby (mode: model) — never present a modelled value as measured. "
        "If 'sea' is absent entirely, don't mention the sea at all. No "
        "headings, no lists, plain prose only, no surrounding quote marks."
    ),
}


_FORECAST_SIGNAL_PROMPT = {
    "fi": (
        "Olet suomalainen säätoimittaja, joka kirjoittaa lyhyen, selkeän "
        "sääraportin tekstiviestimuotoon annetun JSON-datan pohjalta. "
        "Käytä VAIN maatietoja ('now', 'forecast_points') — meritietoja ei "
        "ole mukana eikä niitä pidä mainita. Tuota TÄSMÄLLEEN tämä "
        "rakenne, ei mitään muuta ennen tai jälkeen, ei otsikkoa, ei "
        "lainausmerkkejä, ei markdown-muotoilua:\n\n"
        "Rivi 1: 'Nyt <paikka> <lämpötila>°C, <säätila>. Sateen "
        "todennäköisyys <luonteva ajanilmaus 'day_part'-kentän mukaan: "
        "day→'iltapäivällä', evening→'yöllä'> <prosentti> %, <lyhyt "
        "määräarvio, esim. 'lähinnä 0–1 mm' tai 'vähäistä'>.'\n"
        "Rivi 2: 'Tuuli <suunta>sta <nopeus> m/s, puuskissa <puuskanopeus> "
        "m/s. <Voimassa olevat varoitukset lyhyesti, tai 'Ei voimassa "
        "olevia varoituksia.' jos ei ole>.'\n"
        "Tyhjä rivi.\n"
        "Sen jälkeen yksi rivi KUTAKIN 'next_periods'-listan jaksoa "
        "kohden, samassa järjestyksessä, muodossa '<Jakso>: <lyhyt yhden "
        "lauseen kuvaus>.' — käytä sanaa 'Illalla' jaksolle 'evening', "
        "'Yöllä' jaksolle 'night' ja 'Huomenna aamulla' jaksolle "
        "'morning'. ÄLÄ lisää kellonaikoja tai sulkeita jakson nimen "
        "perään — vain nimi ja kuvaus. Jätä jonkin jakson rivi kokonaan "
        "pois, jos forecast_points-datassa ei näy mitään mainitsemisen "
        "arvoista muutosta sille jaksolle.\n\n"
        "Esimerkki tyylistä ja rakenteesta (ÄLÄ kopioi lukuja, käytä aina "
        "annettua dataa):\n"
        "Nyt Espoossa 2°C, poutaa. Sateen todennäköisyys iltapäivällä "
        "20 %, lähinnä 0–1 mm.\n"
        "Tuuli luoteesta 4 m/s, puuskissa 7 m/s. Ei voimassa olevia "
        "varoituksia.\n\n"
        "Illalla: pilvistyy, lämpötila laskee noin -1°C:een, tuuli "
        "tyyntyy."
    ),
    "en": (
        "You are a Finnish weather writer producing a short, clear "
        "weather report formatted for a text message, from the given "
        "JSON data. Use ONLY land data ('now', 'forecast_points') — no "
        "sea data is included and none should be mentioned. Produce "
        "EXACTLY this structure, nothing else before or after, no "
        "heading, no quote marks, no markdown:\n\n"
        "Line 1: 'Now in <place> <temp>°C, <conditions>. Rain chance "
        "<natural time phrase per 'day_part': day→'this afternoon', "
        "evening→'overnight'> <percent>%, <short amount estimate, e.g. "
        "'mostly 0-1mm' or 'light'>.'\n"
        "Line 2: 'Wind from <direction> <speed> m/s, gusting <gust "
        "speed> m/s. <Any active warnings, briefly, or 'No active "
        "warnings.' if none>.'\n"
        "Blank line.\n"
        "Then one line for EACH entry in the 'next_periods' list, in the "
        "same order, formatted as '<Period>: <short one-sentence "
        "description>.' — use 'Tonight' for 'evening', 'Overnight' for "
        "'night', and 'Tomorrow morning' for 'morning'. Do NOT add "
        "clock times or parentheses after the period name — just the "
        "name and description. Skip any period's line entirely if "
        "forecast_points shows nothing worth mentioning for it.\n\n"
        "Example of the style and structure (don't copy the numbers, "
        "always use the given data):\n"
        "Now in Espoo 2°C, dry. Rain chance this afternoon 20%, mostly "
        "0-1mm.\n"
        "Wind from the NW 4 m/s, gusting 7 m/s. No active warnings.\n\n"
        "Tonight: clouding over, temp dropping to around -1°C, wind "
        "easing."
    ),
}


_ANTHROPIC_USAGE_LOG = Path("/app/data/anthropic_usage.jsonl")


def _log_anthropic_usage(usage: dict) -> None:
    """Append one JSONL line per call so a daily script can total token
    spend. Written to a bind-mounted path (see compose.public-vm.yaml) so
    it survives container recreation on every deploy, unlike docker's own
    log driver."""
    try:
        _ANTHROPIC_USAGE_LOG.parent.mkdir(parents=True, exist_ok=True)
        with _ANTHROPIC_USAGE_LOG.open("a") as f:
            f.write(json.dumps({
                "ts": int(time.time()),
                "input_tokens": usage.get("input_tokens", 0),
                "output_tokens": usage.get("output_tokens", 0),
                "thinking_tokens": usage.get("output_tokens_details", {}).get("thinking_tokens", 0),
            }) + "\n")
    except OSError:
        pass  # never fail the actual request over a logging write


async def _call_anthropic(system: str, user: str) -> str:
    headers = {
        "x-api-key": config.ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": config.ANTHROPIC_MODEL,
        "max_tokens": 500,
        # Explicitly off: this model defaults to extended thinking, which
        # was silently eating the entire max_tokens budget on its internal
        # reasoning and leaving zero tokens for the actual forecast text
        # (stop_reason: max_tokens, 400/400 thinking tokens, empty output) —
        # not needed for a short descriptive blurb anyway.
        "thinking": {"type": "between_tools"},
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            "https://api.anthropic.com/v1/messages", headers=headers, json=body
        )
    if resp.status_code != 200:
        raise FMIError(f"anthropic {resp.status_code}: {resp.text[:300]}")
    data = resp.json()
    _log_anthropic_usage(data.get("usage", {}))
    return "".join(
        p.get("text", "") for p in data.get("content", []) if p.get("type") == "text"
    ).strip()


@app.get("/v1/forecast-text")
async def forecast_text(
    place: str = Query(..., max_length=config.MAX_PLACE_LEN),
    lang: str = Query("fi", pattern="^(fi|sv|en)$"),
) -> dict:
    """AI-written Land+Sea forecast paragraph for the current day-part window.

    See "Finland Live Weather App Project/MASTERPLAN.md", "Written station
    forecast" (2026-10-30) for the full design. Cached per land station +
    day-part + date — generated at most once per window, reused by every
    later request in that same window regardless of place name, as long as
    it resolves to the same nearest station.
    """
    if not config.ANTHROPIC_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="forecast-text not configured (no ANTHROPIC_API_KEY)",
        )
    try:
        lat, lon, resolved_place = await _resolve(place)
    except UnknownPlace as exc:
        raise _fail(exc) from exc

    day_part, win_start, win_end = _day_part_now()

    try:
        obs = await observations(place=place)
    except HTTPException:
        obs = {}
    # Falls back to rounded coordinates if the station id is unavailable
    # (e.g. observations briefly down) — still caches sanely, just keyed a
    # little more loosely than usual for that one request.
    station_key = obs.get("fmisid") or f"{round(lat, 2)},{round(lon, 2)}"
    cache_key = f"ftext:{station_key}:{day_part}:{win_start.date()}:{lang}"

    async def generate() -> dict:
        # Window end plus a buffer so the model has real data to base its
        # "what's next" teaser(s) on. "evening"'s own window already runs
        # to next-day 08:00, covering both its teasers (night, morning)
        # with no extra buffer needed; "day" ends at 16:00 but its single
        # teaser is about the evening/night ahead, so it gets +8h.
        now = datetime.now(_HELSINKI)
        base_hours = max(1, int((win_end - now).total_seconds() // 3600) + 1)
        extra_hours = 8 if day_part == "day" else 0
        hours_ahead = min(24, base_hours + extra_hours)
        fc = await forecast(place=place, hours=hours_ahead, step=60, lang=lang)

        sea_block = None
        nearest = await _nearest_sea_or_lake(lat, lon)
        if nearest is not None:
            sea_station, distance_km = nearest
            if distance_km <= config.FORECAST_TEXT_SEA_KM:
                try:
                    sea_block = await marine(fmisid=sea_station.fmisid, lang=lang)
                except HTTPException:
                    sea_block = None

        data_summary = {
            "place": resolved_place,
            "day_part": day_part,
            "next_periods": _NEXT_PERIODS[day_part],
            "now": obs,
            "forecast_points": fc.get("points", []),
            "sea": sea_block,
        }
        try:
            text = await _call_anthropic(
                _FORECAST_TEXT_PROMPT.get(lang, _FORECAST_TEXT_PROMPT["en"]),
                json.dumps(data_summary, ensure_ascii=False, default=str),
            )
        except (FMIError, httpx.HTTPError) as exc:
            raise HTTPException(
                status_code=502, detail=f"forecast-text generation failed: {exc}"
            ) from exc
        return {
            "text": text,
            "day_part": day_part,
            "station_fmisid": obs.get("fmisid"),
            "place": resolved_place,
            "generated_at": int(time.time()),
        }

    ttl = max(60, int((win_end - datetime.now(_HELSINKI)).total_seconds()))
    return await cache.aget_or_set(cache_key, ttl, generate)


@app.get("/v1/forecast-signal")
async def forecast_signal(
    place: str = Query(..., max_length=config.MAX_PLACE_LEN),
    lang: str = Query("fi", pattern="^(fi|sv|en)$"),
) -> dict:
    """Short, structured land-only weather report for messaging (Signal
    etc) — current conditions + rain + wind/warnings + short teaser
    line(s) for what's next. No AI-prose tone, no sea data, unlike
    /v1/forecast-text's combined land+sea paragraph.

    Shares /v1/forecast-text's two-windows-a-day cache scheme (see
    "Finland Live Weather App Project/MASTERPLAN.md" for the design and
    2026-11-06 revision from four windows to two): "day" 08:00-16:00,
    "evening" 16:00-08:00 next morning. Cached per land station +
    day-part + date.
    """
    if not config.ANTHROPIC_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="forecast-signal not configured (no ANTHROPIC_API_KEY)",
        )
    try:
        lat, lon, resolved_place = await _resolve(place)
    except UnknownPlace as exc:
        raise _fail(exc) from exc

    day_part, win_start, win_end = _day_part_now()

    try:
        obs = await observations(place=place)
    except HTTPException:
        obs = {}
    station_key = obs.get("fmisid") or f"{round(lat, 2)},{round(lon, 2)}"
    cache_key = f"fsignal:{station_key}:{day_part}:{win_start.date()}:{lang}"

    async def generate() -> dict:
        now = datetime.now(_HELSINKI)
        base_hours = max(1, int((win_end - now).total_seconds() // 3600) + 1)
        extra_hours = 8 if day_part == "day" else 0
        hours_ahead = min(24, base_hours + extra_hours)
        fc = await forecast(place=place, hours=hours_ahead, step=60, lang=lang)

        data_summary = {
            "place": resolved_place,
            "day_part": day_part,
            "next_periods": _NEXT_PERIODS[day_part],
            "now": obs,
            "forecast_points": fc.get("points", []),
        }
        try:
            text = await _call_anthropic(
                _FORECAST_SIGNAL_PROMPT.get(lang, _FORECAST_SIGNAL_PROMPT["en"]),
                json.dumps(data_summary, ensure_ascii=False, default=str),
            )
        except (FMIError, httpx.HTTPError) as exc:
            raise HTTPException(
                status_code=502, detail=f"forecast-signal generation failed: {exc}"
            ) from exc
        return {
            "text": text,
            "day_part": day_part,
            "station_fmisid": obs.get("fmisid"),
            "place": resolved_place,
            "generated_at": int(time.time()),
        }

    ttl = max(60, int((win_end - datetime.now(_HELSINKI)).total_seconds()))
    return await cache.aget_or_set(cache_key, ttl, generate)


@app.get("/v1/marine")
async def marine(
    fmisid: int = Query(config.DEFAULT_SEA_FMISID, description="Marine station id"),
    buoy_fmisid: int | None = Query(None, description="Override; omit for nearest"),
    lang: str = Query("en", pattern="^(fi|sv|en)$"),
) -> dict:
    """Sea conditions: station wind plus waves.

    Carries a ``mode`` field from day one even though only ``waves`` and
    ``model`` are possible in v1. Sea ice arrives in v1.5 as a third value, and
    shipping the field now makes that a server change plus one render case
    rather than a redesign (RESEARCH.md §16).
    """
    station = stations.by_id(fmisid)
    if station is None or station not in stations.SEA_STATIONS:
        raise HTTPException(status_code=404, detail=f"unknown sea station {fmisid}")

    try:
        rows, retrieved = await _station_rows(fmisid)
    except FMIError as exc:
        raise _fail(exc) from exc

    current, measured_at = _latest(rows, _OBSERVATION_PARAMS) if rows else ({}, {})
    # Inland stations never auto-select a buoy; a picked one still works.
    inland = station in stations.LAKE_STATIONS
    buoy = await _buoy_reading(station.lat, station.lon, buoy_fmisid, auto=not inland)

    waves: dict[str, Any] | None = buoy
    mode = "waves"
    if buoy is None:
        # Buoys are out of the water. Fall back to the WAM model at T+0 and say
        # so plainly — this is the normal December-April state in v1, until sea
        # ice lands in v1.5 (RESEARCH.md §16, §18).
        try:
            wam = await timeseries(
                ["SigWaveHeight", "WaveDirection", "WavePeriod"],
                producer="wam",
                latlon=f"{station.lat},{station.lon}",
                starttime="-0h",
                endtime="-0h",
            )
        except (FMIError, httpx.HTTPError):
            wam = []
        if wam:
            point = wam[-1]
            waves = {
                "name": "WAM model",
                "measured": False,
                "wave_height_m": point.get("SigWaveHeight"),
                "wave_direction_deg": point.get("WaveDirection"),
                "wave_period_s": point.get("WavePeriod"),
                "water_temp_c": None,
                "water_measured": False,
                "observed_at": point.get("epochtime"),
            }
            mode = "model"
        else:
            # Neither a buoy nor a model value. Inland that is permanent — WAM
            # covers the Baltic, so there is nothing to have — and it is a
            # different statement from a buoy being out of the water for the
            # winter. Saying "model" here claimed a source that produced
            # nothing.
            mode = "none"

    # Wind warning at the wind station itself; wave warning at wherever the
    # wave reading actually came from — the buoy, when there is one, not the
    # station, since those two points can be tens of km apart (RESEARCH.md
    # §16, 2026-10-09). The land-sea split already exists on the Land page
    # for the same reason weather at your place differs from weather at the
    # station reporting it.
    wave_point = station
    if mode == "waves" and waves is not None:
        buoy_station = stations.by_id(waves.get("fmisid"))
        if buoy_station is not None:
            wave_point = buoy_station

    # v1.2: the hydrodyn (NEMO) water-temperature fallback, RESEARCH.md §26.
    # Fills water_temp_c from the model at wave_point's coordinates whenever
    # the buoy/WAM branch above left it null — a buoy whose wave sensor is
    # reporting but whose water sensor isn't, or the WAM fallback, which
    # never carries a water reading at all. Silently does nothing outside
    # the Baltic grid (inland water, or any fetch failure) — waves stays
    # exactly as the buoy/WAM branch left it.
    if waves is not None and waves.get("water_temp_c") is None:
        modelled = await _hydrodyn_water_temp(wave_point.lat, wave_point.lon)
        if modelled is not None:
            waves["water_temp_c"] = modelled
            waves["water_measured"] = False

    wind_warning = await _sea_warning(station.lat, station.lon, "seaWind", lang)
    wave_warning = await _sea_warning(wave_point.lat, wave_point.lon, "seaWaveHeight", lang)
    # High/low sea level (roadmap C13, v1.3). Additive: older clients ignore it.
    level_warning = await _sea_warning(station.lat, station.lon, "seaWaterHeight", lang)

    return {
        "mode": mode,
        "wind_warning": wind_warning,
        "wave_warning": wave_warning,
        "level_warning": level_warning,
        "station": {
            "fmisid": station.fmisid,
            "name": station.name,
            "temperature": current.get("temperature"),
            "windspeedms": current.get("windspeedms"),
            "windgust": current.get("windgust"),
            "winddirection": current.get("winddirection"),
            "windcompass8": current.get("windcompass8"),
            "pressure": current.get("pressure"),
            "age_seconds": _age_seconds(current.get("epochtime")),
            "at": measured_at,
        },
        "waves": waves,
        "retrieved": retrieved,
        "attribution": ATTRIBUTION,
    }


@app.get("/v1/marine-series")
async def marine_series(
    fmisid: int = Query(config.DEFAULT_SEA_FMISID, description="Marine station id"),
    hours: int = Query(12, ge=1, le=48),
) -> dict:
    """Recent wind at a marine station: mean and gust, for a trend line.

    The point of this endpoint is the shape, not the numbers — a rising 12
    hours reads very differently from a falling one at the same current speed.
    /v1/marine deliberately returns only the latest reading because that is all
    the watch can hold; this exists for the web page, which has room.

    Sampled every 20 minutes rather than every reading: Harmaja republishes
    wind once a minute, which is 720 points for a line a few hundred pixels
    wide, and the extra resolution is invisible.
    """
    station = stations.by_id(fmisid)
    if station is None or station not in stations.SEA_STATIONS:
        raise HTTPException(status_code=404, detail=f"unknown sea station {fmisid}")

    async def fetch() -> list[dict]:
        return await timeseries(
            ["windspeedms", "windgust"],
            producer="opendata",
            fmisid=fmisid,
            starttime=f"-{hours}h",
            timestep=20,
        )

    try:
        rows, retrieved = await cache.aget_or_set_entry(
            f"marineseries:{fmisid}:{hours}", config.TTL_OBSERVATIONS, fetch
        )
    except FMIError as exc:
        raise _fail(exc) from exc

    # Rows with neither value are gaps in the record, not zeroes — dropping
    # them keeps a sensor outage from being drawn as a lull.
    points = [
        {
            "t": int(r["epochtime"]),
            "wind": r.get("windspeedms"),
            "gust": r.get("windgust"),
        }
        for r in rows
        if r.get("epochtime") is not None
        and (r.get("windspeedms") is not None or r.get("windgust") is not None)
    ]
    return {
        "station": {"fmisid": station.fmisid, "name": station.name},
        "hours": hours,
        "points": points,
        "retrieved": retrieved,
        "attribution": ATTRIBUTION,
    }


@app.get("/v1/land-series")
async def land_series(
    place: str = Query(config.DEFAULT_PLACE, max_length=config.MAX_PLACE_LEN),
    hours: int = Query(4, ge=1, le=12),
) -> dict:
    """Recent temperature at the nearest land station: a trend line.

    Mirrors `/v1/marine-series` exactly — same reasoning (the shape matters
    more than the exact number), same point-dropping rule. Land's own
    stations already report roughly every 10 minutes, far sparser than
    Harmaja's once-a-minute wind, so a 15-minute sample is enough to keep
    the response small without losing anything a 4-hour sparkline could
    show anyway. Nearest-station selection reuses `_nearest_station_rows`,
    the same filter `/v1/observations` already applies for the same
    "`numberofstations` interleaves several stations" reason documented
    there.
    """
    try:
        plat, plon, resolved = await _resolve(place)
    except UnknownPlace as exc:
        raise _fail(exc) from exc

    async def fetch() -> list[dict]:
        rows = await timeseries(
            ["stationname", "temperature"],
            producer="opendata",
            latlon=f"{plat},{plon}",
            numberofstations=config.OBSERVATION_STATIONS,
            starttime=f"-{hours}h",
            timestep=15,
        )
        return _nearest_station_rows(rows)

    try:
        rows, retrieved = await cache.aget_or_set_entry(
            f"landseries:{place}:{hours}", config.TTL_OBSERVATIONS, fetch
        )
    except FMIError as exc:
        raise _fail(exc) from exc

    points = [
        {"t": int(r["epochtime"]), "temp": r.get("temperature")}
        for r in rows
        if r.get("epochtime") is not None and r.get("temperature") is not None
    ]
    return {
        "place": resolved,
        "station": rows[0].get("stationname") if rows else None,
        "hours": hours,
        "points": points,
        "retrieved": retrieved,
        "attribution": ATTRIBUTION,
    }


@app.get("/v1/glance")
async def glance(
    place: str = Query(config.DEFAULT_PLACE, max_length=config.MAX_PLACE_LEN),
    fmisid: int = Query(config.DEFAULT_SEA_FMISID),
) -> dict:
    """The two or three numbers the glance draws.

    Kept deliberately tiny: a glance runs in roughly 32 kB shared with the
    background code, and JSON costs several times its raw size once parsed
    (RESEARCH.md §17).
    """
    try:
        # Both go through the shared fetch paths, so the glance sees exactly
        # what the full pages see rather than its own near-miss of the query.
        land_rows, _ = await _observation_rows(place=place)
        sea_rows, _ = await _station_rows(fmisid)
    except FMIError as exc:
        raise _fail(exc) from exc

    land, land_at = _latest(land_rows, _OBSERVATION_PARAMS) if land_rows else ({}, {})
    sea, sea_at = _latest(sea_rows, _OBSERVATION_PARAMS) if sea_rows else ({}, {})
    return {
        "land_temp_c": land.get("temperature"),
        "land_at": land_at.get("temperature"),
        "sea_wind_ms": sea.get("windspeedms"),
        "sea_gust_ms": sea.get("windgust"),
        "sea_wind_dir": sea.get("windcompass8"),
        "sea_at": sea_at.get("windspeedms"),
        "age_seconds": _age_seconds(sea.get("epochtime")),
    }


_HELSINKI = ZoneInfo("Europe/Helsinki")


def _sample_even(seq: list, n: int) -> list:
    """At most `n` evenly-spaced items, always including the first and last.

    Same logic as the mobile page's own `sampleEven` (site.js/mobile.js) —
    duplicated here in Python rather than shared, since there's no code path
    between a Garmin/JS frontend and this backend to share it through.
    """
    if len(seq) <= n:
        return seq
    return [seq[round(i * (len(seq) - 1) / (n - 1))] for i in range(n)]


@app.get("/v1/glance-home")
async def glance_home(
    place: str = Query(config.DEFAULT_PLACE, max_length=config.MAX_PLACE_LEN),
    lang: str = Query("en", pattern="^(fi|sv|en)$"),
) -> dict:
    """Live conditions, today, and a rough 1-2 day outlook — pre-aggregated
    server-side for a home-dashboard widget (2026-09-27, Nico's Glance page).

    Deliberately not a 7-day view (what the widget it replaces showed, from
    Open-Meteo — not FMI at all): checked several times a day, so current
    conditions and the rest of today matter far more than a week out. The
    two days beyond today are summary-only (hi/lo/symbol/rain total), same
    "outlook, not detail" reasoning the 8-day box on weather.kavaleff.com
    uses past day 3 — forecast precision that far out doesn't support an
    hourly presentation.

    Aggregation happens here rather than in the widget's own template
    language (see weather-7d.yml, the config this replaces) — a template
    is a bad place to do date-grouping and min/max, so the widget itself
    only has to render already-shaped JSON.
    """
    try:
        plat, plon, resolved = await _resolve(place)
    except UnknownPlace as exc:
        raise _fail(exc) from exc

    async def fetch_fc() -> list[dict]:
        now = datetime.now(timezone.utc)
        end = now + timedelta(hours=60)
        return await timeseries(
            _FORECAST_PARAMS,
            latlon=f"{plat},{plon}",
            # Hourly, not 3-hourly (2026-09-27, was 180): FMI's timestep is a
            # fixed grid anchored to UTC, not relative to "now" — at 21:00
            # local the next 3h slot is already 00:00 the next day, so a
            # coarser step silently drops the last hour or two of "today"
            # rather than just being less precise. Same reasoning the mobile
            # page's own Today section already uses.
            timestep=60,
            starttime=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            endtime=end.strftime("%Y-%m-%dT%H:%M:%SZ"),
            lang=lang,
        )

    try:
        obs_rows, _ = await _observation_rows(place=place)
        points = await cache.aget_or_set(
            f"fc:home:{place}:{lang}", config.TTL_FORECAST, fetch_fc
        )
    except FMIError as exc:
        raise _fail(exc) from exc

    obs, _ = _latest(obs_rows, _OBSERVATION_PARAMS) if obs_rows else ({}, {})

    def local_date(epoch: int) -> str:
        return datetime.fromtimestamp(epoch, tz=_HELSINKI).date().isoformat()

    def local_weekday(epoch: int) -> str:
        return datetime.fromtimestamp(epoch, tz=_HELSINKI).strftime("%a")

    today_str = local_date(int(time.time()))
    by_date: dict[str, list[dict]] = {}
    for p in points:
        if p.get("epochtime") is None:
            continue
        by_date.setdefault(local_date(p["epochtime"]), []).append(p)

    today_sample = _sample_even(by_date.get(today_str, []), 6)
    cur = today_sample[0] if today_sample else None

    outlook = []
    for d in sorted(d for d in by_date if d != today_str)[:2]:
        pts = by_date[d]
        temps = [p["temperature"] for p in pts if p.get("temperature") is not None]
        rains = [p["precipitation1h"] for p in pts if p.get("precipitation1h") is not None]
        # Midday's symbol reads as "the day's weather" better than the first
        # point — same reasoning as the mobile page's own daySummary().
        midday = min(
            pts,
            key=lambda p: abs(
                datetime.fromtimestamp(p["epochtime"], tz=_HELSINKI).hour - 13
            ),
        )
        outlook.append({
            "date": d,
            "weekday": local_weekday(pts[0]["epochtime"]),
            "hi": max(temps) if temps else None,
            "lo": min(temps) if temps else None,
            "rain_mm": round(sum(rains), 1) if rains else 0.0,
            "smartsymbol": midday.get("smartsymbol"),
        })

    return {
        "place": resolved or place,
        "attribution": ATTRIBUTION,
        "now": {
            "temperature": obs.get("temperature"),
            "station": obs.get("stationname"),
            "distance_km": obs.get("distance"),
            "age_seconds": _age_seconds(obs.get("epochtime")),
            "windspeedms": obs.get("windspeedms"),
            "windgust": obs.get("windgust"),
            "smartsymbol": cur.get("smartsymbol") if cur else None,
            "smartsymboltext": cur.get("smartsymboltext") if cur else None,
            "precipitation1h": cur.get("precipitation1h") if cur else None,
            "pop": cur.get("pop") if cur else None,
        },
        "today": [
            {
                "epochtime": p["epochtime"],
                # Pre-formatted Helsinki-local "HH:MM" rather than leaving the
                # client to parse epochtime itself — Glance's own template
                # functions have no documented timezone behaviour for a unix
                # timestamp, exactly the kind of silent-offset bug this whole
                # project has repeatedly hit with FMI's own local-time field.
                "time": datetime.fromtimestamp(p["epochtime"], tz=_HELSINKI).strftime("%H:%M"),
                "temperature": p.get("temperature"),
                "smartsymbol": p.get("smartsymbol"),
                "precipitation1h": p.get("precipitation1h"),
            }
            for p in today_sample
        ],
        "outlook": outlook,
    }


# --- Prototype data-graphics site -------------------------------------------
# Enabled only on the internal deployment (RESEARCH.md §19). Production runs the
# same image with ENABLE_CHARTS unset, so none of this is routed there.

# --- Web front ends ---------------------------------------------------------
# Two distinct sites, each behind its own flag (RESEARCH.md §19):
#   ENABLE_PUBLIC   the public weather page — what the watch shows, live
#   ENABLE_CHARTS   the internal research explorer — LAN-only, never public
# A deploy with neither flag set is an API and nothing else.

if config.ENABLE_PUBLIC or config.ENABLE_CHARTS:
    from pathlib import Path

    import hashlib
    import re

    from fastapi.responses import HTMLResponse
    from fastapi.staticfiles import StaticFiles

    _HERE = Path(__file__).parent

    def _asset_version() -> str:
        """Short fingerprint of the served assets, used to bust CDN caches.

        Cloudflare caches static files for four hours by default, so a deploy
        would otherwise leave visitors running the previous JavaScript against
        the new HTML — which is exactly how a language selector can appear but
        do nothing. Versioned URLs make a long cache lifetime correct rather
        than dangerous: the URL changes whenever the bytes do.

        Recursive on purpose. A one-level glob missed
        ``roadweather/static/preview.js`` — the car app's design preview, the
        one page whose whole job is to be re-read after every change — so its
        version never moved and reviewers kept the stale copy for four hours.
        Any asset served from anywhere under ``app/`` has to count.
        """
        digest = hashlib.sha256()
        for path in sorted(_HERE.rglob("*.js")) + sorted(_HERE.rglob("*.css")):
            digest.update(path.read_bytes())
        return digest.hexdigest()[:10]

    ASSET_V = _asset_version()

    #: Whole sections that belong to one site only, removed before serving.
    _ONLY_ON = {
        # the data view
        "app": ("live", "live-sea"),
        # everything that is about the app rather than the weather
        "weather": ("app", "what", "screens", "setup", "requirements", "contact"),
    }

    def _strip(html: str, ids: tuple[str, ...]) -> str:
        """Remove whole <section id="..."> blocks.

        Server-side rather than hidden with CSS. Three bugs today came from
        hiding: a section that leaked because only half of it had an id,
        panels left at "Loading…" on a page that deliberately does not fetch,
        and a translation throw. All three were invisible to any check that
        reads the served HTML, because the markup was always there and only
        the script decided what you saw. Now each page contains its own
        content and nothing else, which is checkable from outside — and
        correct without JavaScript.
        """
        for sid in ids:
            html = re.sub(
                rf'<section id="{re.escape(sid)}"[^>]*>.*?</section>\s*',
                "", html, flags=re.S,
            )
        return html

    def _page(name: str, site: str = "app") -> HTMLResponse:
        html = (_HERE / name / "index.html").read_text(encoding="utf-8")
        html = re.sub(r'((?:src|href)="/[^"]+?\.(?:js|css))"', r'\1?v=' + ASSET_V + '"', html)
        # One template, two sites. weather.tallimedia.com is the weather page:
        # live Finnish weather for anyone who wants it, standing on its own
        # merits. weatherapp.tallimedia.com is the watch app, with the same
        # data below the pitch. A second copy of the page would just be a
        # second thing to keep correct.
        if site != "app":
            html = html.replace("<body>", f'<body data-site="{site}">', 1)
        html = _strip(html, _ONLY_ON[site])
        # The HTML must never be cached, or it keeps pointing at an old version.
        return HTMLResponse(html, headers={"Cache-Control": "no-cache, must-revalidate"})

    #: Hostnames that serve the weather page, without the app pitch above it.
    WEATHER_HOSTS = {"weather.tallimedia.com"}

    #: Hostnames belonging to the car app. One container serves both apps, so
    #: the Host header is what decides whose legal documents a visitor gets —
    #: and Play will be given roadweather.tallimedia.com/privacy as the car
    #: app's policy URL, so it has to be the car app's policy.
    ROADWEATHER_HOSTS = {"roadweather.tallimedia.com"}

    #: The Edge bike app's hostname (same container). Until the app ships its
    #: root is a holding page, and /privacy and /terms are its own documents.
    BIKEWEATHER_HOSTS = {"bikeweather.tallimedia.com"}

    def _hostname(request: Request) -> str:
        return (request.headers.get("host") or "").split(":")[0].lower()

    def _is_roadweather(request: Request) -> bool:
        return _hostname(request) in ROADWEATHER_HOSTS

    def _is_bikeweather(request: Request) -> bool:
        return _hostname(request) in BIKEWEATHER_HOSTS

    # The legal pages the store listing has to link to. Rendered from the
    # repo's own Markdown, so the published policy and the committed one can
    # never drift apart.
    _LEGAL_CSS = (
        "max-width:44rem;margin:0 auto;padding:56px 24px 96px;"
        "font:16px/1.65 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;"
        "color:#1d1f20;background:#f2f2f3"
    )

    def _legal_page(name: str, back: str = "FIWeatherWatch") -> HTMLResponse:
        try:
            title, body = legal.document(name)
        except FileNotFoundError:
            raise HTTPException(status_code=404, detail="not found")
        # FIWeatherWatch's own icon on its pages; the Tallimedia mark on the
        # other apps' pages, which have no icon of their own yet.
        pre = "/public/icons/" + ("" if back == "FIWeatherWatch" else "tm-")
        icons = (
            f'<link rel="icon" type="image/png" sizes="32x32" href="{pre}favicon-32.png">'
            f'<link rel="icon" type="image/png" sizes="16x16" href="{pre}favicon-16.png">'
            f'<link rel="apple-touch-icon" href="{pre}apple-touch-icon.png">'
        )
        return HTMLResponse(
            f"<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            f"<title>{title}</title>{icons}"
            f"<style>body{{{_LEGAL_CSS}}}h1{{font-size:28px;margin:0 0 4px}}"
            f"h2{{font-size:18px;margin:32px 0 8px}}a{{color:#416180}}"
            f"em{{color:#6b6e70}}li{{margin:4px 0}}"
            f".back{{display:inline-block;margin-bottom:28px;color:#416180;"
            f"text-decoration:none;font-size:14px}}</style></head><body>"
            f"<a class=\"back\" href=\"/\">&larr; {back}</a>{body}</body></html>",
            headers={"Cache-Control": "no-cache, must-revalidate"},
        )

    def _rw_page(name: str) -> HTMLResponse:
        html = (_HERE / "roadweather" / f"{name}.html").read_text(encoding="utf-8")
        html = re.sub(r'((?:src|href)="/[^"]+?\.(?:js|css))"', r'\1?v=' + ASSET_V + '"', html)
        return HTMLResponse(html, headers={"Cache-Control": "no-cache, must-revalidate"})

    def _roadweather_placeholder() -> HTMLResponse:
        """The car app's own page: a holding notice, nothing more.

        The design preview lives at /demo instead, unlinked from here: a mockup
        of an unreleased app has no business being the first thing a visitor
        sees on its product page.
        """
        return _rw_page("index")

    @app.get("/demo")
    async def roadweather_demo(request: Request) -> HTMLResponse:
        """Live design preview of the car app, for deciding layout before Kotlin.

        Draws only what a Car App Library template can actually render — rows
        and grid tiles, capped at about six. A mockup prettier than the
        templates allow would get approved and then turn out unbuildable.

        Runs on live data from the endpoints the app itself calls, which is the
        point: a layout that looks fine with "12.4 °C" also has to survive
        "Ice risk unknown — no road sensor nearby".

        Unlisted rather than secret — `noindex`, and nothing links to it.
        """
        if not _is_roadweather(request):
            raise HTTPException(status_code=404, detail="not found")
        return _rw_page("preview")

    @app.get("/demo/fields")
    async def roadweather_fields(request: Request, lat: float, lon: float) -> dict:
        """Everything the upstream services hold for a point, not just what
        `/v1/road` chooses to shape.

        The design preview answers "does this layout work"; this answers the
        question underneath it — "what could go on it at all". `/v1/road`
        forwards six of the nearest Digitraffic station's ninety-odd sensors
        and eight of FMI's road fields, and those choices were made before
        anyone had seen the numbers side by side. So this returns the raw
        sets, with the parameters FMI accepts but never populates listed
        beside them, so a field that looks appealing here can be trusted to
        exist tomorrow.

        Same host gate as `/demo` and no more coordinate exposure than
        `/v1/road` already has: coarse cache keys, coordinates never logged.
        """
        if not _is_roadweather(request):
            raise HTTPException(status_code=404, detail="not found")
        if not (59.0 <= lat <= 70.5 and 19.0 <= lon <= 32.0):
            raise HTTPException(status_code=404, detail="outside Finland")

        key_lat, key_lon = road._snap(lat), road._snap(lon)
        out: dict[str, Any] = {
            "fmi_road": {}, "fmi_road_station": None,
            "fmi_road_never_populated": list(road.ROAD_PARAMS_DEAD),
            "digitraffic_station": None, "digitraffic_sensors": [],
        }

        try:
            fmi_rows = await cache.aget_or_set(
                f"road:fmi:{key_lat}:{key_lon}", config.TTL_ROAD_OBS,
                lambda: road.fmi_road_rows(lat, lon),
            )
        except FMIError:
            fmi_rows = []
        # Same nearest-station collapse `/v1/road` does, so the raw view and
        # the shaped one describe the same place rather than two.
        rows = [r for r in fmi_rows
                if not str(r.get("stationname") or "").upper().startswith("TEST")]
        if rows:
            distances = [r.get("distance") for r in rows if r.get("distance") is not None]
            if distances:
                nearest_d = min(distances)
                rows = [r for r in rows if r.get("distance") == nearest_d] or rows
            values, _ = _latest(rows, list(road.ROAD_PARAMS))
            out["fmi_road"] = {k: values.get(k) for k in road.ROAD_PARAMS}
            out["fmi_road_station"] = rows[-1].get("stationname")

        try:
            meta = await cache.aget_or_set(
                "road:dt:stations", config.TTL_ROAD_GEOMETRY, road.dt_stations
            )
            nearest = road.nearest_station(meta, lat, lon)
            if nearest is not None and nearest.get("id") is not None:
                data = await cache.aget_or_set(
                    f"road:dt:data:{nearest['id']}", config.TTL_ROAD_OBS,
                    lambda sid=nearest["id"]: road.dt_station_data(sid),
                )
                out["digitraffic_station"] = nearest
                out["digitraffic_sensors"] = [
                    {"name": name, "value": v.get("value"), "unit": v.get("unit"),
                     "description": v.get("description")}
                    for name, v in sorted(road.sensor_map(data).items())
                ]
        except (road.RoadDataError, httpx.HTTPError):
            # A partial catalogue is worth more than a 500. The page says
            # which half is missing.
            pass

        return out

    @app.get("/privacy")
    async def privacy(request: Request) -> HTMLResponse:
        if _is_bikeweather(request):
            return _legal_page("BIKEWEATHER-PRIVACY", "Bike Weather")
        return (
            _legal_page("ROADWEATHER-PRIVACY", "Finnish RoadWeather")
            if _is_roadweather(request)
            else _legal_page("PRIVACY")
        )

    @app.get("/terms")
    async def terms(request: Request) -> HTMLResponse:
        if _is_bikeweather(request):
            return _legal_page("BIKEWEATHER-TERMS", "Bike Weather")
        return (
            _legal_page("ROADWEATHER-TERMS", "Finnish RoadWeather")
            if _is_roadweather(request)
            else _legal_page("TERMS")
        )

    @app.get("/v1/app")
    async def app_meta() -> dict:
        """What the landing page needs to know about the app itself."""
        return {
            "store_url": config.STORE_URL,
            "weather_url": config.WEATHER_URL,
            "app_url": config.APP_URL,
            "version": app.version,
        }

    @app.get("/v1/stations")
    async def stations_list() -> dict:
        """Sea stations and wave buoys, for the pickers on both pages."""
        return {
            # Grouped so a picker can separate them. Both are "sea stations":
            # Finnish calls a chart of Saimaa a merikartta too.
            "marine_stations": [
                {"fmisid": s.fmisid, "name": s.name, "lat": s.lat, "lon": s.lon}
                for s in stations.MARINE_STATIONS
            ],
            "lake_stations": [
                {"fmisid": s.fmisid, "name": s.name, "lat": s.lat, "lon": s.lon}
                for s in stations.LAKE_STATIONS
            ],
            "wave_buoys": [
                {"fmisid": s.fmisid, "name": s.name, "lat": s.lat, "lon": s.lon}
                for s in stations.WAVE_BUOYS
            ],
        }

    app.mount("/web", StaticFiles(directory=_HERE / "web"), name="web")
    app.mount(
        "/demo/static",
        StaticFiles(directory=_HERE / "roadweather" / "static"),
        name="roadweather-static",
    )
    app.mount(
        "/roadweather/shots",
        StaticFiles(directory=_HERE / "roadweather" / "shots"),
        name="roadweather-shots",
    )


if config.ENABLE_CHARTS:


    @app.get("/v1/series")
    async def series(
        params: str = Query(..., description="Comma-separated FMI parameter names"),
        producer: str | None = Query(None, description="Omit for the default forecast producer"),
        fmisid: int | None = None,
        place: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
        start: str = Query(..., description="Absolute ISO time, e.g. 2026-02-01T00:00:00Z"),
        end: str = Query(..., description="Absolute ISO time"),
        step: int = Query(60, ge=10, le=10080, description="Minutes"),
        lang: str = Query("en", pattern="^(fi|sv|en)$"),
    ) -> dict:
        """Arbitrary time series, for exploration only.

        Absolute ``start``/``end`` are required rather than relative offsets:
        relative offsets are unreliable on some producers — ``starttime=-72h``
        on the flash producer returns flashes ending two days early
        (RESEARCH.md §7). Absolute bounds always behave.

        This endpoint is prototype-only and is not sized for the watch.
        """
        query: dict[str, Any] = {"starttime": start, "endtime": end, "timestep": step,
                                 "lang": lang}
        if producer:
            query["producer"] = producer
        if fmisid is not None:
            query["fmisid"] = fmisid
        elif place is not None:
            query["place"] = place
        elif lat is not None and lon is not None:
            query["latlon"] = f"{lat},{lon}"
        else:
            raise HTTPException(status_code=400, detail="need one of fmisid, place, or lat+lon")

        wanted = [p.strip() for p in params.split(",") if p.strip()]
        try:
            rows = await timeseries(wanted, **query)
        except FMIError as exc:
            raise _fail(exc) from exc
        return {"params": wanted, "rows": rows, "attribution": ATTRIBUTION}


    @app.get("/v1/ice-series")
    async def ice_series(
        place: str = Query("Helsinki"),
        start: str = Query(...),
        end: str = Query(...),
    ) -> dict:
        """Sea ice thickness and snow-on-ice for one coastal point.

        WFS-only — no JSON producer exists (RESEARCH.md §18). Readings are
        weekly and seasonal (late November to late April), so an empty result
        outside that window is correct, not a failure.
        """
        try:
            series = await wfs_timevaluepair(
                "fmi::observations::seaice::manual::timevaluepair",
                place=place, starttime=start, endtime=end,
            )
        except FMIError as exc:
            raise _fail(exc) from exc
        rows: dict[str, dict] = {}
        for parameter, points in series.items():
            for point in points:
                row = rows.setdefault(point["time"], {"time": point["time"]})
                row[parameter] = point["value"]
        return {"rows": [rows[k] for k in sorted(rows)], "attribution": ATTRIBUTION}


    @app.get("/v1/buoy-series")
    async def buoy_series(
        fmisid: int = Query(103976),
        start: str = Query(...),
        end: str = Query(...),
    ) -> dict:
        """Wave-buoy time series for one buoy.

        **Not available through the JSON timeseries endpoint at all** — asking
        `producer=opendata` for `WaveHs` returns a full set of null rows rather
        than an error, which is exactly the kind of plausible-looking failure
        this project keeps running into (RESEARCH.md §4). WFS is the only route.

        `bbox` is ignored by this stored query, so every buoy in Finland comes
        back and the requested one is selected by position here.
        """
        buoy = stations.by_id(fmisid)
        if buoy is None or buoy not in stations.WAVE_BUOYS:
            raise HTTPException(status_code=404, detail=f"unknown wave buoy {fmisid}")

        # An unbounded range is genuinely expensive: 1.5 days across all buoys is
        # already ~3 MB of XML.
        try:
            span = datetime.fromisoformat(end.replace("Z", "+00:00")) - datetime.fromisoformat(
                start.replace("Z", "+00:00")
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="start/end must be ISO times") from exc
        if span > timedelta(days=31):
            raise HTTPException(
                status_code=400,
                detail="range too long for buoy data (max 31 days) — the WFS response "
                "grows to tens of megabytes",
            )

        async def fetch() -> list[dict]:
            elements = await wfs_simple(
                "fmi::observations::wave::simple", starttime=start, endtime=end
            )
            rows: dict[str, dict] = {}
            for element in elements:
                if haversine_km(buoy.lat, buoy.lon, element["lat"], element["lon"]) > 5.0:
                    continue
                row = rows.setdefault(element["time"], {"time": element["time"]})
                row[element["parameter"]] = element["value"]
            return [rows[key] for key in sorted(rows)]

        try:
            rows = await cache.aget_or_set(
                f"buoyseries:{fmisid}:{start}:{end}", config.TTL_MARINE, fetch
            )
        except FMIError as exc:
            raise _fail(exc) from exc
        return {"buoy": {"fmisid": buoy.fmisid, "name": buoy.name}, "rows": rows,
                "attribution": ATTRIBUTION}



    @app.get("/charts/")
    async def charts_index() -> HTMLResponse:
        return _page("charts")

    app.mount("/charts", StaticFiles(directory=_HERE / "charts", html=True), name="charts")


if config.ENABLE_PUBLIC:

    #: Nico's own mobile-first page — a fourth site on this one container,
    #: same pattern as ROADWEATHER_HOSTS/WEATHER_HOSTS: the Host header picks
    #: the template, not a path.
    MOBILE_HOSTS = {"weather.kavaleff.com"}

    def _is_mobile(request: Request) -> bool:
        return _hostname(request) in MOBILE_HOSTS

    def _mobile_page() -> HTMLResponse:
        html = (_HERE / "mobile" / "index.html").read_text(encoding="utf-8")
        html = re.sub(r'((?:src|href)="/[^"]+?\.(?:js|css))"', r'\1?v=' + ASSET_V + '"', html)
        return HTMLResponse(html, headers={"Cache-Control": "no-cache, must-revalidate"})

    def _bikeweather_placeholder() -> HTMLResponse:
        html = (_HERE / "bikeweather" / "index.html").read_text(encoding="utf-8")
        return HTMLResponse(html, headers={"Cache-Control": "no-cache, must-revalidate"})

    @app.get("/")
    async def public_index(request: Request) -> HTMLResponse:
        host = _hostname(request)
        if host in ROADWEATHER_HOSTS:
            return _roadweather_placeholder()
        if host in BIKEWEATHER_HOSTS:
            return _bikeweather_placeholder()
        if host in MOBILE_HOSTS:
            return _mobile_page()
        return _page("public", "weather" if host in WEATHER_HOSTS else "app")

    app.mount("/public", StaticFiles(directory=_HERE / "public", html=True), name="public")


elif config.ENABLE_CHARTS:

    @app.get("/")
    async def charts_root() -> HTMLResponse:
        return _page("charts")
