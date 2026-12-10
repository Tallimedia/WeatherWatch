# Changelog

Watch app versions are what the Connect IQ store tracks and what the app draws in
its own footer. The store refuses a repeated version number, so **every upload gets
a new one** — including a rebuild of something never published, because otherwise
two different binaries share a number and a tester's report cannot be placed.

Design reasoning lives in `RESEARCH.md` (owned by the `claude-docs` repo).

## Watch app

### v1.3.0 — 2026-12-10 (public) — the winter release
Promoted from `beta/v1.3-winter` after its 1.3.0, 1.3.01 and 1.3.02 beta builds
were confirmed on Nico's quatix 8 (Inari black ice 2026-11-23, Espoo snowstorm
2026-12-10). Roadmap: FI-WEATHER-ROADMAP.md C11–C16, C22, C23, C26.
- **Road page** (off by default, Settings → Road page): road surface
  temperature, air temperature and road condition from the nearest
  Fintraffic road weather station, with the station name and reading age.
- **FMI land warnings** on Land and Road (black ice, icy road, freezing rain,
  pedestrian slipperiness, traffic weather, snowfall, severe cold…), rotating
  once a second when several are in effect; short names in the glance.
- **Land:** feels-like temperature under the reading; precipitation type
  (rain, sleet, snow, freezing rain) on the 1h/3h row; nowcast (minutes until
  precipitation starts, or the time it stops); the place name moved to the
  footer next to the age; the weather icon follows the current forecast
  symbol, with night versions (AMOLED).
- **Forecast:** daily precipitation is the whole day's total from hourly
  amounts (the old 6-hourly sum counted 4 hours a day); days that are mostly
  snow show an estimated snow amount ("~13 cm"); columns fit above the page
  dots on AMOLED.
- **Settings:** each page can be switched on or off.
- Waves (AMOLED): unit shown as "m", not "M".
- Backend: opt-in `/v1/observations?winter=1` and
  `/v1/forecast?daily_rain=1` (`daily_rain_mm`, `daily_snow_cm`), so older
  app versions get unchanged responses.

### v1.2.43 — 2026-11-23 (public)
Emergency fix, nothing else changed.
- **vívoactive 5 crashed on every launch in v1.2.42.** Found in Garmin's ERA
  crash reports (Symbol Not Found at `AmoledLand.mc` line 127, the first scaled
  icon on Land; 3 reports 2026-11-16…20), not in the simulator, which had
  passed the same build. v1.2.42 kept vívoactive 5 and Instinct 3 AMOLED 45 mm
  on the AMOLED tier because neither crashed in the simulator; both lack
  `drawScaledBitmap`. Both now use the MIP pages, like the five devices moved
  in v1.2.42. Instinct 3 AMOLED 45 mm had no reports — moved because it has the
  same missing capability.

### v1.2.42 — 2026-11-06 (public)
Emergency fix, same day, hours after v1.2.41 went live.
- **Crash fix: 5 devices classified AMOLED actually lack `drawScaledBitmap`.**
  `descentg2`, `fr165`, `fr165m`, `fr70` and `instinct3amoled50mm` all have
  `displayType=amoled` in the SDK's own `compiler.json`, but not the
  `enhancedGraphicSupport` the AMOLED rendering tier assumes — the app
  crashed with "Symbol Not Found: drawScaledBitmap" on literally the first
  icon draw, every single launch. Found live on `instinct3amoled50mm`
  hardware shortly after the v1.2.41 upload, then confirmed in sim on the
  other four. Fixed by routing all five to the MIP rendering tier instead
  (`monkey.jungle`), the same tier any other capability-limited device
  already uses — verified crash-free on all five afterward.
  `instinct3amoled45mm` and `vivoactive5`, the other two devices also
  missing `enhancedGraphicSupport`, were individually tested and do NOT
  crash, so they stay on the AMOLED tier. The lesson from the MIP
  `drawScaledBitmap` crash found earlier the same release (see v1.2.4)
  should have prompted testing the AMOLED side just as thoroughly before
  that upload, not after.

### v1.2.41 — 2026-11-06 (public)
Same-day fix on top of v1.2.4, before that build was ever uploaded.
- **"Update available" notice turned off.** Land's footer icon and the
  About page pill (`var updateAvailable`) were still reading a hardcoded
  `true` — a sim-only test fake from when C5i's visual was first built,
  never wired to real data and never reverted. Found live on the
  production info page. No real `latest_version` field exists on the
  backend yet, so both spots are hardcoded off instead of permanently
  nagging every user — revisit once C5i's backend half is actually built.

### v1.2.4 — 2026-11-06 (public)
Promoted from `beta/amoled-graphics` after beta builds 1.2.8–1.2.10 were
confirmed on real hardware (quatix 8) and across the full MIP capability
spread in the simulator. Public versioning is independent of the number of
beta iterations, same as every prior release.
- **AMOLED graphics tier.** A richer rendering tier for AMOLED devices —
  gradient temperature/wind/wave gauges, full-colour icons, and redesigned
  Land, Sea, Waves, Forecast and About pages — built against 46 of this
  app's 80 supported devices. MIP devices (the other 34) keep the exact
  `Pages.mc` rendering shipped since v1.0.0, unchanged. The split happens at
  build time: `AmoledX.mc` modules and `Pages.mc`'s MIP draw functions each
  carry a `:amoledTheme`/`:mipTheme` tag, and `monkey.jungle` excludes one
  or the other per device, classified by the installed SDK's own
  `compiler.json` `displayType` field. Confirmed via a fenix7 (MIP) sim
  rebuild (regression-free) and real quatix 8 AMOLED hardware, including a
  live road-ice warning rendering correctly alongside the new design.
- **Snow depth on the Land page, both tiers.** FMI's `snow_aws` observation
  parameter, hidden whenever the reading is ≤ 0 cm so it doesn't show on a
  bare-ground day. AMOLED shows a full-colour icon cluster after the wind
  row; MIP shows the same icon (where the device supports it) inline on the
  compass row next to the direction label. Backend guards a real `-1` "no
  snow" sentinel on this endpoint, confirmed live against Helsinki
  Kaisaniemi — the same convention the Digitraffic road-station snow field
  already used, but not something this endpoint had needed before.
- **A real crash found and fixed before it shipped.** `drawScaledBitmap`
  doesn't exist at all on 19 of this app's 34 MIP devices (the whole
  fenix 6 line, every Marq, the fr255 line) — found via a sim spot-check on
  `fr255s`, not assumed from SDK docs. `Pages.drawSnowDepth()` now tries
  `drawScaledBitmap`, falls back to a fixed-size plain `drawBitmap` (a
  separately-sized 18px icon, confirmed via a live sim probe that this
  older call survives where the scaled one doesn't), and falls back again
  to `Icons.ice()`'s hand-drawn 6-spoke vector if even that's unavailable —
  not `Icons.snowflake()`, whose 4-arm cross reads as a plain "+" at
  row-icon size.
- **Small-screen header fix.** `Pages.mc`'s `fit()` was truncating Land's
  "place · distance" line into unreadable noise ("1....") on the smallest
  screens (218px, `fr255s`) — it now drops the distance suffix outright and
  fits just the place name, rather than truncating through the suffix
  character by character.
- Store listing, hero/cover art and the public website
  (weatherapp.tallimedia.com) all updated to lead with the AMOLED graphics
  tier and snow depth as this release's headline features.

### v1.2.1 — 2026-10-20 (public)
Promoted from `beta/land-forecast-redesign` after beta builds 1.2.6–1.2.67 were
checked on real hardware (quatix 8) and in the simulator. Public versioning is
independent of the number of beta iterations.
- **Land: rain likelihood.** The old four-slot forecast strip is replaced by two
  lines, "Rain chance / 1h xx% 3h xx%" (Finnish "Sateen tod. näk."), from FMI's
  `pop` at 15-minute resolution. A live temperature sparkline was tried and
  dropped — on the watch it read as noise and, sitting under Wind, as wind data.
- **Forecast page: Today / Tomorrow / +2 days.** Today (rest of day, with its
  rain probability) replaces day +3; Tomorrow and +2 now also show wind
  (mean/gust). Late in the evening Today borrows high/low/rain from the
  15-minute data instead of showing dashes; once even that is past midnight the
  page shifts a day (Tomorrow big, +2/+3 below).
- **Coloured weather icons** (yellow sun, blue rain, pale snow, grey cloud), and
  the cloud glyph redrawn as three overlapping bumps instead of a blob.
- **Temperature fallback.** A Land station that reports wind but no temperature
  (Helsinki Kaisaniemi did, 2026-10-20) now borrows from the next reporting FMI
  station within 25 km. A borrowed value is marked `*` on Land and in the glance.
- **Glance:** the sea-wind slot shows mean wind plus its unit ("9 m/s"). The
  unit had been missing, then clipped away when the mean/gust pair was too wide
  for the column.
- **Backend** (`weatherapp.tallimedia.com`, deployed 2026-10-15 and 2026-10-20):
  `/v1/forecast` accepts `step` down to 15 minutes; `/v1/land-series` added
  (currently unused by the watch); `/v1/observations` gains `temp_source`,
  `temp_station`, `temp_distance_km`.

### v1.2.0 — 2026-10-14 (public)
Promoted from `beta/v1.2` after beta builds 1.2.0–1.2.5 were confirmed on real
hardware (quatix 8) in all three languages. Public versioning is independent of
how many beta iterations it took, same as 1.1.0.
- **Forecast page (new, on by default).** A fifth page after Land: tomorrow in
  detail (icon, hi/lo, wind, rain) and day +2/+3 in two compact columns.
  Toggle in Settings → Display. Existing installs of this app id never had the
  setting, so they pick up the on default too.
- **Wind on Land when the nearest station has no wind sensor.** Lahti's
  nearest station (Sopenkorpi) measures temperature but not wind. The backend
  now fills wind from a Fintraffic road-weather station within 25 km
  (live-measured), else from the forecast — and the page says so:
  "· tieasema"/"· vägstation"/"· road station", or "· Ennuste"/"· Prognos"/
  "· Forecast". Gust stays blank from a road station (they don't measure it)
  rather than borrowing a modelled value.
- **Land's wind direction on its own row with an arrow**, same as Sea and
  Waves — the inline compass letter read ambiguously after "m/s" ("m/s S").
- **Buoy page error message fixed.** A network or server failure showed "no
  buoy in your area"; it now shows the real connection/server message.
- Everything in the 1.2.0 beta below also ships here.

### v1.2.0 — 2026-10-09 (beta)
- **Forecast-strip contrast fix.** `Theme.FAINT` (the hour labels, clock icon,
  station pin, page dots) was `Graphics.COLOR_DK_GRAY` — too dark to read under
  anything less than full brightness. Replaced with a custom mid-grey
  (`0x888888`). Column layout itself (4 slots, 6 h steps, 24 h span) was
  considered and explicitly kept as-is — already matches "spread evenly over
  12–24 h," so no redesign needed there.
- **Glance warning icons.** A warning triangle prefixes the caption of any
  configured glance slot with an active warning — Land-temp (road ice), Sea-
  wind/gust and Wave (marine warnings). Blue for road ice (matches the app's
  existing cold-temperature blue, since there's no icon shape left once the
  distinct snowflake glyph proved illegible at this size); orange/red by
  severity for marine warnings, same mapping the full pages use. Reads from
  already-cached data — no new network call in the glance itself.
- **Hydrodyn water-temperature fallback.** `/v1/marine`'s `waves.water_temp_c`
  now falls back to FMI's NEMO Baltic model (`producer=nemo`,
  `TemperatureSea`) whenever a buoy's wave sensor is reporting but its water
  sensor isn't, or the WAM wave fallback already applies. New
  `water_measured` flag, independent of the wave-height `measured` flag — a
  buoy's two sensors report at different rates and one can go quiet without
  the other. Watch, `weather.tallimedia.com` and `weather.kavaleff.com` all
  show a silent-unless-modelled "· Modelled" marker on the water row
  specifically, separate from the header's own marker for wave height.
- **New launcher icon.** The old one — a blue circle with an orange dot — read
  as a target/bullseye, not weather-related. Replaced with a sun-behind-
  cloud, the standard weather pictogram, in the same blue/orange brand
  colours. Checked legible at 65/32/24 px.
- Confirmed on real hardware (quatix 8) the same day: contrast fix, both
  warning-icon colours (via live "Kova tuuli"/"Suuri aallokko" warnings),
  and sub-zero forecast values rendering correctly in blue at the coldest
  end of the scale (Utsjoki, -1 °C).

### v1.1.0 — 2026-10-09
- **Official FMI warnings, shown on the page they're about.** An icy-road warning
  on the Land page (FMI's own ice-risk assessment for the nearest road), a wind
  warning on Sea and a wave warning on Waves (FMI's marine CAP feed, matched to
  the station/buoy by point-in-polygon). No separate warnings tab — the warning
  sits next to the reading it qualifies, and is absent entirely when there isn't
  one.
- Each warning row pairs a dedicated icon (a snowflake for ice, a triangle for
  the marine warnings — never colour alone, so it still reads on a 1-bit screen)
  with a plain-language label the watch owns per language, not FMI's own prose.
  Two severity tiers: orange for Moderate, red for Severe/Extreme.
- Promoted from `beta/v1.1-road-ice` after a full simulator and real-hardware
  pass across all three severity/language combinations.
- Finnish page titles corrected: **Maasää** / **Merisää**, not the ambiguous
  "Maa" ("land" as in *ground*, not as in *country* vs. *sea*).

### v0.1.4 — 2026-09-20
- **About page**, carrying the FMI attribution CC BY 4.0 requires in the app itself,
  plus the app name and build. Page count goes from 3 to 4; About is last in both
  page orders.
- Failures name themselves: 404 → place not found, 5xx or `BLE_REQUEST_TOO_LARGE` →
  service unavailable, anything else → no connection. Previously every non-200 read
  as "No connection", blaming the phone for a typo.
- A cached reading shown after a failed refresh says so instead of looking live.
- The three fetches chain from each other's callbacks rather than firing at once and
  overrunning Connect IQ's request queue; Select is debounced to 30 s.
- Page-order arrays hoisted out of `onUpdate`; six glance strings superseded by
  `Labels.mc` removed.

### v0.1.3 — 2026-09-20
- The version stopped colliding with the last-updated row. They sat at 0.855h and
  0.895h — about 18 px apart on a 454 px screen, against a font taller than that —
  so they drew on top of each other and the version, whose whole job is telling a
  tester which build they are on, was unreadable. Now one row: `12 min · v0.1.3`.

### v0.1.2 — 2026-09-20
- Glance captions to white. `LT_GRAY` measured fine against black in the simulator
  but the carousel dims the whole glance strip on AMOLED. The caption stays
  subordinate by font size instead.

### v0.1.1 — 2026-09-20
- **Finnish and Swedish strings.** The manifest had declared `eng`/`fin`/`swe` since
  the first build but both resource folders were empty, so every device fell back to
  English. No setting is involved — Connect IQ picks the folder from the device's
  system language.
- Glance captions from `DK_GRAY` to `LT_GRAY` (~2.9:1 → ~9:1 against black).
- Build outputs carry the version: `fiweatherwatch-<version>.iq`, and an optional
  device argument also builds `fiweatherwatch-<version>-<device>.prg`. An undated
  `.prg` left in `bin/` is indistinguishable from a current one, and sideloading a
  stale build looks exactly like a fix that did not work.

### v0.1.0 — 2026-09-20
- First beta for the Connect IQ store. Land, Sea and Waves pages, configurable
  glance, thresholds, Finnish marine stations and wave buoys.

## Backend

### 2026-10-05
- **`/v1/bike` and `/v1/bike/radar`** for the FIBikeWeather Edge apps (`kavaleff/fibikeweather`), on the
  `bikeweather.tallimedia.com` host. `/v1/bike` returns temperature, wind, gust, rain rate, minutes to rain,
  the nearest recent lightning strike and the most severe FMI warning at the point, from MET Norway
  Nowcast (5-minute steps for ~2 h) with the FMI forecast as fallback. `/v1/bike/radar` returns a small
  palette PNG of FMI's radar composite centred on the rider, drawn per request.
- **`fc`** — the next hours of hourly forecast (temperature, wind, rain tenths of mm/h) as parallel arrays
  with a clock (`t0`, `step`). Additive; the watch app ignores it.
- Both endpoints answer **404 outside Finland**. Coordinates are never logged or persisted; caches key on a
  position rounded to ~1 km.
- `/v1/warnings`'s CAP parser takes a language, so the warning text arrives in `fi`, `sv` or `en`
  (`/v1/warnings` itself is unchanged and still returns Finnish).
- A placeholder page and own privacy/terms texts on the `bikeweather.` host
  (`BIKEWEATHER-PRIVACY.md`, `BIKEWEATHER-TERMS.md`).

### 2026-09-24
- **`/v1/observations` no longer 404s next to a single-purpose station.** Given a bare
  `latlon`, FMI returns whichever station is *geometrically* nearest regardless of what
  it measures — so a precipitation-only station a few kilometres away produced an empty
  response and a 404, while a full station slightly further would have answered.
  **`place=Kerava` and `place=Järvenpää` both failed this way in production**, which is two
  commuter-belt towns of roughly 37 000 and 45 000 people seeing no current conditions at
  all. The query now asks for several candidate stations (`numberofstations`, default 5,
  `OBSERVATION_STATIONS`) and `_nearest_station_rows` keeps the closest one that actually
  answered.
- Narrowing to a single station before collapsing the series is the point, not a detail:
  `numberofstations` interleaves rows from several stations, and coalescing across them
  would build a composite reading from stations tens of kilometres apart and present it as
  one place. `_latest_road` already had this problem and solved it the same way.
- `/v1/glance` gets the fix for free — it shares `_observation_rows`.
- Verified against production across 16 place names: identical station chosen everywhere
  that already worked, plus the two that were broken now answering.

### 2026-09-20
- `/v1/marine-series` — mean and gust for the last 12 hours from the same station
  record `/v1/marine` reads, sampled every 20 minutes. For the public page; the
  watch cannot hold a series.
- Public page: hourly precipitation in the forecast strip, and the 12-hour wind
  trend chart.
- Cache bounded. Expired entries were dropped only when their own key was read
  again, and keys embed caller-supplied place names, so memory grew monotonically.
  Now swept on write, capped at 512.
- `/v1/glance` and `/v1/observations` no longer build the same cache key from
  separate code — the queries behind it had drifted, one resolving the place name to
  coordinates and the other asking by name.
- One `httpx.AsyncClient` for the process instead of one per request.
- Single-flight on cache misses; negative caching for unknown places (37 ms → 0.8 ms
  on repeat); `place` capped at 64 characters.
