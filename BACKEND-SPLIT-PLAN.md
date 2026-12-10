# Plan: split `app/main.py` into per-area route modules

_Written 2026-12-10. Status: **planned, not started.**_

Prompted by public feedback on the v1.3.0 release post: `app/main.py` is 2,708
lines, several times larger than any other module (`road.py`, the next largest,
is 384). The helpers were already split out (`fmi.py`, `road.py`, `winter.py`,
`warnings.py`, `radar.py`, `bike.py`, `stations.py`…), but all 30 HTTP endpoints,
their private helpers, the LLM prompt text and the website serving still live in
one file.

## Goal and limits

**Goal:** `main.py` becomes a short entry point (≈100 lines: app, lifespan,
logging filter, router registration). Each area of the API lives in its own module.

**Explicitly out of scope — this is a move, not a rewrite:**
- No URL, parameter, response field, status code or header changes.
- No logic changes, even where something looks wrong. Anything found along the way
  is written down under "Findings" below and fixed in a separate commit after the
  split is live.
- No watch-app change and no Connect IQ release. The watch, Road Weather (Google
  Play), the bike beta and the four websites keep calling the same URLs.

Why so strict: this one container serves every client at once. A refactor that
also changes behaviour can't be verified by comparing before and after.

## Target layout

```
app/
  main.py              FastAPI app, lifespan, _RedactCoordinates, /healthz, /version,
                       include_router() for each module below, site registration
  common.py            shared by several routers: ATTRIBUTION, _HELSINKI, _resolve,
                       _fail, _age_seconds, _latest, _nearest_station_rows,
                       _FORECAST_PARAMS, _OBSERVATION_PARAMS, _observation_rows,
                       _station_rows, _station_position
  routes/
    __init__.py
    land.py            /v1/forecast (+ _hourly_precip), /v1/geocode,
                       /v1/observations (+ _winter_extras, _nearby_temperature,
                       _road_wind, _forecast_wind), /v1/land-series
    marine.py          /v1/marine (+ _BUOY_FIELDS, _SEVERITY_RANK, _sea_warning,
                       _buoy_reading, _hydrodyn_water_temp), /v1/marine-series,
                       _nearest_sea_or_lake
    alerts.py          /v1/warnings, /v1/lightning (+ _FINLAND_BBOX, _flash_rows)
                       — not "warnings.py": that name is the CAP parser module
    road.py            /v1/road (+ _latest_road, _shape_section), /v1/road/radar
                       — routes/road.py imports app.road as a module, no clash
    bike.py            /v1/bike, /v1/bike/radar (+ _nowcast, _forecast_rows)
    forecast_text.py   /v1/forecast-text, /v1/forecast-signal, _day_part_now,
                       _NEXT_PERIODS, the Anthropic call and usage log
    prompts.py         _FORECAST_TEXT_PROMPT, _FORECAST_SIGNAL_PROMPT (≈135 lines
                       of prompt text, the biggest single block in main.py today)
    glance.py          /v1/glance, /v1/glance-home (+ _sample_even)
    series.py          /v1/app, /v1/stations, /v1/series, /v1/ice-series,
                       /v1/buoy-series — registered only when a site flag is on,
                       exactly as today
    web.py             site pages and host routing (weatherapp, weather,
                       roadweather, bikeweather, mobile), /privacy, /terms, /demo,
                       /demo/fields, /charts/, "/", the /public static mount —
                       a register(app) function called under the same
                       ENABLE_PUBLIC / ENABLE_CHARTS conditions as today
```

Rules that keep it from turning into a tangle:
- Routers import from `app.common` and the existing helper modules, **never from
  `app.main`**. That rules out circular imports.
- A helper used by one router lives in that router. Only helpers used by two or
  more go to `common.py`.
- Each module keeps its existing comments and docstrings verbatim. They record why
  decisions were made, and they move with the code.

Rough sizes after the move: `land.py` ≈ 600 lines (observations alone is large),
`marine.py` ≈ 350, `web.py` ≈ 450, `forecast_text.py` + `prompts.py` ≈ 400, the
rest 100–250 each.

## Safety net, built before anything moves

There are 123 unit tests, but none of them call the HTTP endpoints, so they can't
show that every route survived the move. Three checks are added first, on the
untouched code, so the "before" state is recorded:

1. **Route table snapshot.** A test that lists every registered route (method,
   path, name) with each feature flag combination and compares against a stored
   snapshot. Catches a dropped, duplicated or mis-conditioned route.
2. **OpenAPI diff.** `app.openapi()` before and after must be identical. Catches
   any change to parameters, defaults, types or response models.
3. **Live response comparison** (`scripts/compare_endpoints.py`). Calls a fixed
   list of URLs, one or more per client, on two servers at the same moment and
   compares the answers:
   - byte-identical: `/privacy` and `/terms` on each host, `/v1/app`,
     `/v1/stations`, and the HTML pages, ignoring the `?v=` asset hash
   - same JSON structure and keys, values allowed to differ by a minute's
     weather: the data endpoints, including `observations?winter=1`,
     `forecast?daily_rain=1`, `marine`, `road`, `warnings`, `glance`,
     `glance-home`, `bike`, the radar endpoints and the series endpoints
   - `forecast-text` / `forecast-signal`: status and keys only (the LLM text
     differs per call; these are called once each to limit cost)

The existing tests that import private helpers from `app.main` (`test_shaping.py`,
`test_road.py`, `test_web_assets.py`, the `_RedactCoordinates` test) get their
imports pointed at the new modules in the same commit that moves the helper.

## Steps

1. **Branch** `refactor/split-main` from `main`. Backend only. No beta channel or
   app id involved.
2. **Safety net** (above), committed on its own and passing on the unchanged code.
3. **Move one area per commit**, in this order: `common.py`, then `prompts.py` +
   `forecast_text.py` (the largest and most self-contained block), `glance`,
   `bike`, `alerts`, `road`, `marine`, `land`, `series`, `web`. After each commit,
   run the unit tests, the route snapshot and the OpenAPI diff. Pyflakes/ruff
   catches unused or missing imports left behind.
4. **Staging run on public-vm.** Build the new image under a separate tag and run
   it as a second container on a spare local port, not exposed through the tunnel,
   with the same environment as production. Run `compare_endpoints.py` against
   production and staging side by side. Every difference is explained or fixed
   before going further.
5. **Deploy** using the usual procedure: check the live files match `main`, then
   `docker tag fiweatherwatch-backend:latest fiweatherwatch-backend:rollback`,
   copy only the changed files, `docker compose build && up -d`.
6. **Smoke test** each client's URLs on the live hosts: the watch (observations,
   forecast, marine, road, warnings, glance), Road Weather (road, forecast-text,
   forecast-signal, road radar), bike, and the four sites' `/`, `/privacy` and
   `/terms`.
7. **Watch for 24 hours:** container logs for 5xx responses and Python
   tracebacks, and any Uptime Kuma monitors on these hosts.
8. **Merge** to `main` (squash), push both remotes, and update the README's
   "Repository layout" table to list the new modules.

**Rollback**, at any point after step 5:
`docker tag fiweatherwatch-backend:rollback fiweatherwatch-backend:latest && docker compose up -d`.
The app has no database migrations or stored state that the split touches, so
rolling back is instant and complete.

**Effort:** about half a day, most of it the safety net and the staging comparison.
The moves themselves are mechanical.

## Findings to handle after the split, not during it

- `main.py` ends with `if config.ENABLE_PUBLIC or config.ENABLE_CHARTS: … elif
  config.ENABLE_CHARTS: …`. The `elif` can never run, because the first condition
  already covers `ENABLE_CHARTS`. This only affects the LAN-only charts
  deployment, never production. Check what the charts-only root page is supposed
  to be, then fix it in its own commit.
- `/v1/app`, `/v1/stations` and the `/v1/*series` endpoints are only registered
  when a site flag is on. That's correct for production today, but it isn't
  obvious from their URLs. Worth a comment in `series.py`, or a decision to
  register them always.
