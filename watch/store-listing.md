# Connect IQ Store listing copy — v1.3.0

Paste-ready text for <https://apps-developer.garmin.com>. Keep in sync with
`../CHANGELOG.md`.

**Current: v1.3.0, "the winter release" (2026-12-10).** Description (EN/FI) gained a
Road section, the Land/Forecast/Warnings sections were rewritten for feels-like,
precipitation type, nowcast, area warnings and snow in cm, and the attribution line
credits Fintraffic (road weather data, CC BY 4.0). The gallery is one Finnish set of
five (see Screenshots). Older history follows.

The beta (v0.1.x, v1.1.x, v1.2.x and v1.3.0x pre-release) is unlisted and needs no copy. This
was the copy for the public listing as updated for the v1.2.3 release (removed the
plain Enduro, which crashed on launch; added Venu X1, Instinct 3 AMOLED 45/50mm,
Instinct Crossover AMOLED, Marq 3, D2 Mach 2, D2 Mach 2 Pro and D2 Air X10; added two
Sea stations, Kaskinen Sälgrund and Kotka Haapasaari, 2026-10-24) on top of v1.2.2
(Enduro/Enduro 3/Enduro 4 device support, a redesigned thermometer icon, the
rain-chance line on Land replaced by a drop/snowflake icon, Forecast's today row
getting wind and rain icons, and a shortened glance caption, 2026-10-21), v1.2.1
(Land rain likelihood, Today/Tomorrow/+2 Forecast with wind, coloured icons and the
temperature fallback, 2026-10-20), v1.2.0 (Forecast page and the Land wind fallback,
2026-10-14) and v1.1.0 (road-ice and marine warnings).

**v1.2.3 changes the MEA/SEA station count (40 → 42 coastal) and is otherwise
device-compatibility only** — new supported watches, one device dropped for a
crash. Nothing else a device description needs updating for.

**v1.2.2 is visual/device-compatibility only, no section or structure change** —
new supported watches, a redrawn icon, and the rain-chance line swapping its text
label for an icon. Nothing a device description needs updating for.

**v1.2.1 changes two existing sections, not the structure** — MAA / LAND loses the
six-hourly strip for a rain-likelihood line, and ENNUSTE / FORECAST starts from today
instead of tomorrow. No new section.

**v1.2.0 adds a page, so the description gets a section for it** — ENNUSTE / FORECAST,
right after MAA / LAND, matching where the page sits on the watch. The wind fallback is
one sentence inside MAA / LAND rather than its own section: it is a quiet improvement
to an existing reading, not a new thing to look at.

**v1.1.0 is the first release where the listing has something concrete to put
first.** FMI's own warnings, shown directly on the page they're about, are the
single biggest capability jump since launch — nothing else in the description
changed, but the WARNINGS section and the What's New block both lead with it
rather than burying it in a bullet list.

**Live on the Connect IQ Store since 2026-09-22** (submitted 2026-09-21, approved in
a day). Public listing:
<https://apps.garmin.com/apps/172c2042-7cc8-4125-a0f6-9ba109be3a8a> — the locale-less
form, so the store follows the viewer's own language rather than pinning fi-FI. That URL
is set as `STORE_URL` in the backend `.env` on public-vm, which is what turns the site's
button into "Get it on Connect IQ".

Dashboard (sign-in only, not a public link):
<https://apps-developer.garmin.com/fi-FI/apps/172c2042-7cc8-4125-a0f6-9ba109be3a8a>.

---

## Listing language

The Connect IQ store takes a **separate description per language**, and the app
already declares `eng`, `fin` and `swe`. **Finnish is the primary listing** — the data is
Finland-only and so is most of the audience. English is the fallback everyone else sees.

The dashboard offers **a name and a description, nothing else** — no short-description
field, no feature bullets, no subtitle. Everything the listing says has to live in those
two boxes.

Rewritten 2026-09-23, shorter: the v1.0.0 launch text ran 2 795 characters and read like
documentation. These run 1583 (fi) and 1788 (en). Nothing load-bearing was cut —
COVERAGE and the CC BY attribution are both still here, for the reasons noted below.

---

## App name

**Decided 2026-09-23.** The name is set per language, same as the description, and the
**limit is 50 characters** (confirmed in the dashboard). Both names below are 47, so there
are three characters of headroom and no room for a fourth word.

**Finnish:**

```
Suomen sää, tuuli ja aallot — maalla ja vesillä
```
(47)

**English:**

```
Finnish weather, wind and waves, land and water
```
(47)

**Why these.** The dashboard has two fields only — a name and a description — so the name
is the whole short pitch, and it is what store search matches on. A bare product name
would waste it. Both forms say *on the water* rather than *at sea*: `vesillä` covers sea
and lakes alike, `merellä` does not, and 14 of the 56 stations are on lakes, so the
distinction is real rather than stylistic. "land and water" carries the same sense in
English.

**This replaces the v1.0.0 name** `Finnish weather for land and sea with waves`, which was
English-only and excluded the lake stations. Changing it is a dashboard edit, not a new
build.

**The launcher name on the watch is a different string and does not change.**
`AppName` is `FIWeatherWatch` in all three language packs
(`watch/resources*/strings/strings.xml`), which is what appears on the device, in the
glance carousel and in settings. The store name and the on-device name are allowed to
differ and here they should: the store name sells, the launcher label identifies. Every
other surface — the site, the repo, the artwork, the About page — says FIWeatherWatch, so
that stays the product name.

---

## Description — Finnish (3172 chars, v1.3.0)

Nico's wording, 2026-09-23. Two changes from the first draft: the *"ei globaalin mallin
arvausta Suomesta"* clause is gone, and `Garmin IQ Connect Mobilessa` was corrected to
`Connect IQ -sovelluksessa`. Connect IQ is both the platform and the name of the
companion app, so the app reference is right — only the word order was wrong
(`Garmin IQ Connect` → `Connect IQ`), and a transposed product name reads as an error to
exactly the Finnish audience this listing is for. The English body uses "the Connect IQ
app" to match.

```
Suomen sää, maalla ja merellä.

FIWeatherWatch näyttää sen, mitä Ilmatieteen laitoksen omat mittarit raportoivat juuri nyt.

Jos pidät tästä sääapista, toivon että ehdit antaa sille hyvän arvosanan ja kommentin, kiitos!

MAA
Lämpötila, tuntuu kuin -lämpötila ja tuuli lähimmältä havaintoasemalta, asema näkyvissä. Sateen todennäköisyys seuraavalle tunnille ja kolmelle tunnille sekä sateen olomuoto: vesi, räntä, lumi tai jäätävä sade. Kun sade on alkamassa tai loppumassa lähiaikoina, sivu kertoo milloin. Lumensyvyys, kun asema ilmoittaa lunta maassa. Jos asemalla ei ole tuulianturia tai lämpömittaria, lukema haetaan lähimmältä asemalta ja merkitään sen mukaan.

ENNUSTE
Tämä päivä, huominen ja ylihuomenna — sää, ylin ja alin lämpötila, tuuli ja koko päivän sademäärä, tälle päivälle myös sateen todennäköisyys. Lumisina päivinä sademäärä näytetään arvioituna lumimääränä senttimetreinä.

TIESÄÄ
Tienpinnan ja ilman lämpötila sekä tien kunto (kuiva, märkä, lumi, jää…) lähimmältä Fintrafficin tiesääasemalta, asema ja lukeman ikä näkyvissä. Sivu otetaan käyttöön asetuksista.

MERI
Tuuli, puuskat ja suunta 42 rannikkoasemalta ja 14 sisävesiasemalta — Harmajasta Märketiin, Saimaalta Näsijärvelle. Tuulivaroitus näkyy samalla sivulla, kun on voimassa.

AALLOT
Merkitsevä aallonkorkeus, jakso, suunta ja veden lämpötila Ilmatieteen laitoksen aaltopoijuilta. Poijut nostetaan talveksi pois vedestä; silloin sovellus kertoo sen ja näyttää mallidataa selvästi merkittynä. Aallokkovaroitus näkyy samalla sivulla, kun on voimassa.

VAROITUKSET
Ilmatieteen laitoksen viralliset varoitukset näkyvät suoraan sillä sivulla, jota ne koskevat: alueesi säävaroitukset (mustaa jäätä, liukas tie, jäätävä sade, liikennesää, lumisade, kova pakkanen…) Maasää- ja Tiesää-sivuilla, tuulivaroitus Merellä ja aallokkovaroitus Aalloilla. Jos voimassa on useampi varoitus, ne näkyvät vuorotellen. Ei erillistä varoitussivua selattavaksi — varoitus on siinä missä lukemakin, eikä näy ollenkaan kun ei ole mitään varoitettavaa. Varoitus näkyy myös vilkaisunäkymässä.

OMAT RAJASI
Aseta tuulen, puuskan ja aallonkorkeuden rajat, niin lukema korostuu kun raja ylittyy.

VILKAISU
Valitse kaksi arvoa vilkaisunäkymään ja lue ne avaamatta sovellusta. Jokaisen sivun voi kytkeä päälle tai pois asetuksista.

Jokaisen lukeman ikä näkyy erikseen — asemat raportoivat eri tahtiin, eikä sovellus teeskentele muuta. Jos puhelin ei ole kantamalla, viimeisin lukema jää näkyviin ja kertoo olevansa viimeisin.

Suomi, ruotsi ja englanti kellon oman kieliasetuksen mukaan. Tuuli m/s, solmuina tai boforeina; etäisyys kilometreinä tai meripeninkulmina.

KATTAVUUS
Vain Suomi. Data tulee Ilmatieteen laitoksen omasta havaintoverkosta, joten paikat, rannikkoasemat ja poijut ovat suomalaisia. Suomenlahti, Saaristomeri, Selkämeri ja Ahvenanmaan vedet kyllä — Tukholman tai Tallinnan sää ei.

Vaatii puhelinyhteyden tai WiFin. Ei tiliä eikä kirjautumista. Asetukset Connect IQ -sovelluksessa.

Säädata: Ilmatieteen laitos, CC BY 4.0 -lisenssillä. Tiesäädata: Fintraffic / digitraffic.fi, CC BY 4.0 -lisenssillä. FIWeatherWatch on itsenäinen projekti, ei Ilmatieteen laitoksen, Fintrafficin eikä Garminin tukema.
```

---

## Description — English (3292 chars, v1.3.0)

```
Finnish weather, land and sea.

FIWeatherWatch shows what the Finnish Meteorological Institute's own instruments are reporting right now — not a global model's guess at Finland.

LAND
Temperature, feels-like temperature and wind from the nearest reporting station, with the station shown. Chance of precipitation for the next hour and the next three, and its type: rain, sleet, snow or freezing rain. When precipitation is about to start or stop, the page says when. Snow depth whenever the station reports snow on the ground. Where that station has no wind sensor or thermometer, the reading comes from the nearest station that has one, and is marked as borrowed.

FORECAST
Today, tomorrow and the day after — weather, high and low, wind and the whole day's precipitation, plus the chance of rain for today. On snowy days the precipitation is shown as the expected snowfall in centimetres.

ROAD
Road surface temperature, air temperature and road condition (dry, wet, snow, ice…) from the nearest Fintraffic road weather station, with the station and the reading's age shown. Switch the page on in settings.

SEA
Wind, gusts and direction from 42 coastal and 14 inland lake stations — Harmaja to Märket, Saimaa to Näsijärvi. A wind warning appears on this same page when one is in effect.

WAVES
Significant wave height, period, direction and water temperature from FMI's wave buoys. The buoys are lifted out for the winter; when none is reporting the app says so and falls back to model output, clearly labelled. A wave warning appears on this same page when one is in effect.

WARNINGS
Official FMI warnings appear right on the page they're about: weather warnings for your area (black ice, icy roads, freezing rain, traffic weather, snowfall, severe cold…) on Land and Road, a wind warning on Sea, a wave warning on Waves. When several are in effect they take turns. No separate warnings tab to check — the warning sits next to the reading it qualifies, and is simply absent when there's nothing to warn about. Warnings also show in the glance.

YOUR OWN LIMITS
Set the wind, gust and wave heights that matter to you, and a reading is highlighted when it crosses one.

GLANCE
Pick two values for the glance carousel and read them without opening the app. Each page can be switched on or off in settings.

Every reading shows its own age — stations report at different rates and the app does not pretend otherwise. If the phone is out of range, the last reading stays on screen and says that it is the last one.

Finnish, Swedish and English, following your watch's language. Wind in m/s, knots or Beaufort; distance in kilometres or nautical miles.

COVERAGE
Finland only. The data comes from FMI's own observation network, so the places, coastal stations and buoys are Finnish. The Gulf of Finland, the Archipelago Sea, the Bothnian Sea and the Åland waters yes — the weather at home in Stockholm or Tallinn no.

Needs a phone connection or WiFi. No account, no sign-in. Settings are edited in the Connect IQ app.

Weather data: Finnish Meteorological Institute, licensed CC BY 4.0. Road weather data: Fintraffic / digitraffic.fi, licensed CC BY 4.0. FIWeatherWatch is an independent project, not affiliated with or endorsed by the Finnish Meteorological Institute, Fintraffic or Garmin.
```

**Do not cut COVERAGE for length.** Availability and coverage are different claims and the
store only lets you set the first. The app sells in nine countries and shows Finnish data
only; a German or Swedish buyer who discovers that after installing leaves an accurate
one-star review. Those four lines are the cheapest review insurance in the listing.

**Do not cut the attribution line.** CC BY 4.0 requires it, and it is the one legal
obligation the listing carries.

---

## Prepared: the "what differs by watch" paragraph

**Not for use yet.** This goes in *with* the release that adds the monochrome Instinct
family, never before — the app does not support those devices today and the paragraph
would be a false claim (same rule as the Syke copy, `SYKE-RESEARCH.md` §12).

**Why it is needed.** The store serves **one description per language to every device**;
there is no per-device text. A fenix owner and an Instinct owner read the same words, so
the words have to be true on a colour round screen and on a 1-bit 176×176 semi-octagon.
The rest of the description already is — *korostuu* / *highlighted* never says "orange" —
but a buyer with an Instinct still deserves to know before installing what their screen
will actually do.

**What genuinely differs:** only how a reading past your limit is emphasised. Same data,
same four pages, same stations, same settings, same three languages.

**Finnish** — insert after the OMAT RAJASI block:

```
NÄYTÖT
Sama data ja samat sivut kaikilla tuetuilla kelloilla. Mustavalkonäyttöisissä
malleissa (Instinct, Descent G1) rajan ylittävä lukema korostuu käänteisenä
värin sijaan. Muuta eroa ei ole.
```

**English** — insert after the YOUR OWN LIMITS block:

```
ACROSS WATCHES
The same data and the same pages on every supported watch. On black-and-white
models (Instinct, Descent G1) a reading past your limit is highlighted in
inverse rather than in colour. Nothing else differs.
```

**Screenshots matter more than this paragraph.** All four current captures are colour
fenix screens. Ship at least one monochrome capture in the same release, so nobody buys
on the strength of a picture their watch cannot draw. Confirm in the dashboard whether
screenshots can be attached **per device** or are a single shared set — that decides
whether Instinct gets its own or the shared set has to include one.

---

## What's new — paste into Store (cumulative, newest first)

**Policy (CLAUDE.md, 2026-10-20):** the Store's "What's new" field is overwritten on
every upload and Garmin keeps no history, so the text pasted there is always the full
history, newest first. Each paragraph below is deliberately one single unbroken line —
the Store textarea does not re-wrap pasted text, so a hard line break inside a paragraph
shows up as a forced break. Only the blank lines between versions are real breaks. For
the next release: write the new version's paragraph and prepend it. Keep each language
under 4000 characters (v1.3.0: about 3780 EN / 3870 FI — the next release will need older entries trimmed).

### Paste into Store — English

```
v1.3.0 — the winter release
A new Road page with road surface temperature, air temperature and road condition from the nearest Fintraffic road weather station; switch it on in the app settings. FMI weather warnings for your area on the Land and Road pages, taking turns when more than one is in effect, and in the glance. Land now shows the feels-like temperature, whether precipitation is rain, sleet, snow or freezing rain, and when it is about to start or stop; the weather icon follows the forecast, with night versions on AMOLED watches. The Forecast page's daily precipitation is now the whole day's total, and on snowy days it shows the expected snow in centimetres. Each page can be switched on or off in the settings.

v1.2.43
Fixed a crash on launch on the vívoactive 5.

v1.2.4
Richer graphics on AMOLED watches — a gradient temperature gauge, full-colour weather icons and a redesigned Land, Sea, Waves, Forecast and About page; MIP watches keep the existing look unchanged. Added current snow depth to the Land page, from the same FMI weather-station network as the rest of the page's readings, shown whenever a station is actually reporting snow on the ground.

v1.2.3
Removed support for the Garmin Enduro (original) after finding it could crash on launch; Enduro 3 and Enduro 4 are unaffected. Added support for the Venu X1, Instinct 3 AMOLED (45mm and 50mm), Instinct Crossover AMOLED, Marq 3, D2 Mach 2, D2 Mach 2 Pro and D2 Air X10. Added two Sea stations: Kaskinen Sälgrund and Kotka Haapasaari.

v1.2.2
Added support for the Garmin Enduro, Enduro 3 and Enduro 4. Fixed the rain-chance line on Land overlapping the icy-road warning when both were showing. The thermometer icon is redesigned with a visible temperature fill and scale ticks. The rain-chance line now shows a raindrop or, below freezing, a snowflake icon instead of its text label. The Forecast page's today row now shows a wind icon and a rain icon, and no longer shows dashes when the latest hourly forecast isn't ready yet. The land-temperature label in the glance is shorter.

v1.2.1
The Land page now shows the chance of rain for the next hour and the next three ("Rain chance 1h 0% 3h 0%"), replacing the six-hourly forecast strip. The Forecast page now starts from today (with its chance of rain), then tomorrow and the day after, and shows wind for each day. Weather icons are coloured: yellow sun, blue rain, pale snow, grey cloud. When the nearest station has no thermometer, the temperature now comes from the nearest station that has one and is marked with an asterisk (*). The sea wind in the glance now shows its unit.

v1.2.0
A new Forecast page: tomorrow in detail (weather, high and low, wind and rain) and the two days after in brief. Wind for stations without a wind sensor now comes from the nearest road-weather station, labelled as such. Wind direction has its own row with an arrow on the Land page. Water temperature falls back to FMI's sea model when a buoy's temperature sensor isn't reporting, labelled. A warning triangle shows in the glance when a warning is in effect. New launcher icon.

v1.1.0
Official FMI warnings, right on the page they're about: an icy-road warning on Land, a wind warning on Sea and a wave warning on Waves. The warning sits next to the reading it qualifies, with no separate tab to check. Clearer page titles in Finnish: Maasää and Merisää.

v1.0.0
First public release. Land forecast and current conditions from the nearest reporting station, marine wind and gusts from 40 coastal and 14 inland lake stations, and wave height, period, direction and water temperature from FMI wave buoys. Your own wind, gust, wave and temperature limits, a configurable glance with two values, Finnish, Swedish and English, and wind in m/s, knots or Beaufort.
```

### Paste into Store — Finnish

```
v1.3.0 — talviversio
Uusi Tiesää-sivu: tienpinnan ja ilman lämpötila sekä tien kunto lähimmältä Fintrafficin tiesääasemalta; sivun saa käyttöön sovelluksen asetuksista. Ilmatieteen laitoksen säävaroitukset alueellesi Maasää- ja Tiesää-sivuilla, vuorotellen jos voimassa on useampi, sekä vilkaisunäkymässä. Maasää-sivulla näkyy nyt tuntuu kuin -lämpötila, sateen olomuoto (vesi, räntä, lumi tai jäätävä sade) sekä milloin sade alkaa tai loppuu; sääkuvake seuraa ennustetta, AMOLED-kelloissa myös yöversiona. Ennuste-sivun päivän sademäärä on nyt koko päivän summa, ja lumisina päivinä se näytetään arvioituna lumimääränä senttimetreinä. Jokaisen sivun voi kytkeä päälle tai pois asetuksista.

v1.2.43
Korjattu sovelluksen kaatuminen käynnistettäessä vívoactive 5 -kellossa.

v1.2.4
Entistä näyttävämmät grafiikat AMOLED-kelloille — liukuväriasteikko lämpötilalle, täysvärikuvakkeet ja uudistettu Maa-, Meri-, Aallot-, Ennuste- ja Tietoja-sivu; MIP-kellot säilyttävät nykyisen ulkoasun ennallaan. Maa-sivulle lisätty ajantasainen lumensyvyys samalta Ilmatieteen laitoksen sääasemaverkolta kuin sivun muutkin lukemat, näkyvissä aina kun asema ilmoittaa lunta olevan maassa.

v1.2.3
Poistettu tuki Garmin Enduro (alkuperäinen) -kellolta, koska sovellus saattoi kaatua sitä käynnistettäessä; Enduro 3 ja Enduro 4 toimivat normaalisti. Tuki lisätty Garmin Venu X1-, Instinct 3 AMOLED (45 mm ja 50 mm)-, Instinct Crossover AMOLED-, Marq 3-, D2 Mach 2-, D2 Mach 2 Pro- ja D2 Air X10 -kelloille. Lisätty kaksi uutta merisääasemaa: Kaskinen Sälgrund ja Kotka Haapasaari.

v1.2.2
Tuki Garmin Enduro-, Enduro 3- ja Enduro 4 -kelloille. Korjattu sateen todennäköisyysrivi Maa-sivulla menemästä päällekkäin liukkaan tien varoituksen kanssa, kun molemmat näkyivät samaan aikaan. Lämpömittarikuvake on uudistettu: siinä näkyy nyt täyttyvä lämpötilapylväs ja asteikon viivat. Sateen todennäköisyysrivi näyttää nyt tekstin sijaan sadepisara- tai, pakkasella, lumihiutalekuvakkeen. Ennuste-sivun tämän päivän rivillä näkyy nyt tuuli- ja sadekuvake, eikä rivi enää näytä viivoja, kun tuorein tuntiennuste ei ole vielä valmis. Vilkaisunäkymän maan lämpötilan otsikko on lyhyempi.

v1.2.1
Maa-sivu näyttää nyt sateen todennäköisyyden seuraavalle tunnille ja kolmelle tunnille ("Sateen tod. näk. 1h 0% 3h 0%") kuuden tunnin ennustekaistan tilalla. Ennuste-sivu alkaa nyt tästä päivästä (sateen todennäköisyyden kanssa), sitten huominen ja ylihuomenna, ja kullekin päivälle näkyy tuuli. Sääkuvakkeet ovat värillisiä: keltainen aurinko, sininen sade, vaalea lumi, harmaa pilvi. Jos lähimmällä asemalla ei ole lämpömittaria, lämpötila haetaan lähimmältä asemalta jolla on, ja se merkitään tähdellä (*). Merituuli näkyy vilkaisunäkymässä nyt yksikön kanssa.

v1.2.0
Uusi Ennuste-sivu: huominen tarkemmin (sää, ylin ja alin lämpötila, tuuli ja sade) sekä kaksi seuraavaa päivää lyhyesti. Asemille, joilla ei ole tuulianturia, tuuli haetaan nyt lähimmältä tiesääasemalta ja merkitään sen mukaan. Tuulen suunta näkyy nuolella omalla rivillään Maasää-sivulla. Veden lämpötila haetaan Ilmatieteen laitoksen merimallista, kun poijun lämpöanturi ei raportoi, merkittynä. Vilkaisunäkymässä näkyy varoituskolmio, kun varoitus on voimassa. Uusi kuvake.

v1.1.0
Viralliset FMI-varoitukset suoraan sillä sivulla, jota ne koskevat: liukkaan tien varoitus Maalla, tuulivaroitus Merellä ja aallokkovaroitus Aalloilla. Varoitus näkyy siinä missä lukemakin, ei erillistä välilehteä. Selkeämmät otsikot: Maasää ja Merisää.

v1.0.0
Ensimmäinen julkinen versio. Ennuste ja nykyhetken sää lähimmältä havaintoasemalta, merituuli ja puuskat 42 rannikko- ja 14 sisävesiasemalta sekä aallonkorkeus, jakso, suunta ja veden lämpötila Ilmatieteen laitoksen aaltopoijuilta. Omat tuuli-, puuska-, aalto- ja lämpötilarajat, vilkaisunäkymään kaksi valittavaa arvoa, suomi, ruotsi ja englanti sekä tuuli m/s, solmuina tai boforeina.
```

---

## Per-version notes (reference — the blocks above are what gets pasted)

## What's new — v1.3.0

The winter release, promoted from the v1.3 beta (1.3.0–1.3.02). Road page off by
default, so the text tells users where to switch it on. Nowcast described as "when
it is about to start or stop" rather than in minutes, since it only shows when
precipitation starts or stops within 2 h. Station source named Fintraffic (Digitraffic
road weather stations).

## What's new — v1.2.43

Short on purpose (Nico, 2026-11-23): an emergency fix, one line. The crash was
found in Garmin's ERA reports; vívoactive 5 and Instinct 3 AMOLED 45 mm now use
the MIP pages. Only the vívoactive 5 is named, since it's the one that crashed.

## What's new — v1.2.4

**Leads with the AMOLED graphics tier** — the headline feature of this release, and
the thing the hero/cover art now shows instead of the Forecast page. Snow depth is
the second new thing, explicitly sourced (FMI's weather-station network) since
the app already surfaces two other sources of winter data (road-ice risk from
Fintraffic's road stations, precipitation-phase snow from the forecast) and this
is neither of those.

**Finnish:**

```
Uudet grafiikat AMOLED-kelloille ja lumensyvyys.

• Entistä näyttävämmät grafiikat AMOLED-kelloille — liukuväriasteikot ja täysvärikuvakkeet Maa-, Meri-, Aallot-, Ennuste- ja Tietoja-sivuilla; MIP-kellojen ulkoasu ennallaan
• Lumensyvyys Maa-sivulle, Ilmatieteen laitoksen sääasemaverkolta
```

**English:**

```
New AMOLED graphics and snow depth.

• Richer graphics on AMOLED watches — gradient gauges and full-colour icons on Land, Sea, Waves, Forecast and About; MIP watches unchanged
• Snow depth added to the Land page, from FMI's weather-station network
```

---

## What's new — v1.2.3

**Leads with the removed device** — a crash is the one thing in this release that
actually matters to someone affected by it; the new devices are additions nobody
was blocked on before.

**Finnish:**

```
Kaatumiskorjaus ja seitsemän uutta kelloa.

• Poistettu tuki Garmin Enduro (alkuperäinen) -kellolta — saattoi kaatua käynnistettäessä
• Tuki Venu X1-, Instinct 3 AMOLED-, Instinct Crossover AMOLED-, Marq 3-, D2 Mach 2-, D2 Mach 2 Pro- ja D2 Air X10 -kelloille
• Kaksi uutta merisääasemaa: Kaskinen Sälgrund ja Kotka Haapasaari
```

**English:**

```
A crash fix and seven new watches.

• Removed support for the Garmin Enduro (original) — could crash on launch
• Added support for the Venu X1, Instinct 3 AMOLED, Instinct Crossover AMOLED, Marq 3, D2 Mach 2, D2 Mach 2 Pro and D2 Air X10
• Two new Sea stations: Kaskinen Sälgrund and Kotka Haapasaari
```

---

## What's new — v1.2.2

**Leads with the new devices** — the most concrete, checkable thing in this release;
everything else is a visual refinement to pages existing users already know.

**Finnish:**

```
Tuki uusille kelloille ja selkeämmät kuvakkeet.

• Tuki Garmin Enduro-, Enduro 3- ja Enduro 4 -kelloille
• Korjattu sateen todennäköisyysrivin ja liukkaan tien varoituksen päällekkäisyys Maa-sivulla
• Uudistettu lämpömittarikuvake: täyttyvä pylväs ja asteikon viivat
• Sateen todennäköisyysrivillä nyt sadepisara- tai lumihiutalekuvake tekstin sijaan
• Ennusteen tämän päivän rivillä tuuli- ja sadekuvake, ei enää viivoja illalla
• Lyhyempi lämpötilan otsikko vilkaisunäkymässä
```

**English:**

```
Support for new watches, and clearer icons.

• Added support for the Garmin Enduro, Enduro 3 and Enduro 4
• Fixed the rain-chance line on Land overlapping the icy-road warning
• Redesigned thermometer icon with a visible fill and scale ticks
• Rain-chance line now shows a raindrop or snowflake icon instead of text
• Forecast's today row shows wind and rain icons, no more dashes in the evening
• Shorter land-temperature label in the glance
```

---

## What's new — v1.2.1

**Leads with the rain line on Land** — it's the first thing on the first page that
changed, and it answers the question people actually open a weather watch to ask.

**Finnish:**

```
Sateen todennäköisyys ja värikkäät kuvakkeet.

• Maasää: sateen todennäköisyys seuraavalle tunnille ja kolmelle tunnille
• Ennuste: tämä päivä, huominen ja ylihuomenna, tuulella ja sateen todennäköisyydellä
• Värilliset sääkuvakkeet: aurinko, sade, lumi, pilvi
• Jos lähimmällä asemalla ei ole lämpömittaria, lämpötila haetaan lähimmältä asemalta ja merkitään tähdellä
• Merituuli vilkaisunäkymässä näkyy yksikön kanssa
```

**English:**

```
Chance of rain and colour icons.

• Land: chance of rain for the next hour and the next three
• Forecast: today, tomorrow and the day after, with wind and the chance of rain
• Coloured weather icons: sun, rain, snow, cloud
• If the nearest station has no thermometer, the temperature comes from the nearest one that has, marked with an asterisk
• Sea wind in the glance now shows its unit
```

---

## What's new — v1.2.0

**Leads with the new page** — it's the one thing an existing user will notice on
opening the app, and it's on by default, so they should know what it is before they
see it.

**Finnish:**

```
Uusi Ennuste-sivu.

• Ennuste-sivu: huominen tarkemmin — sää, ylin ja alin lämpötila, tuuli ja sade — sekä kaksi seuraavaa päivää lyhyesti
• Tuuli myös asemille, joilla ei ole tuulianturia: lähimmältä tiesääasemalta, merkittynä
• Tuulen suunta nuolella omalla rivillään Maasää-sivulla
• Veden lämpötila Ilmatieteen laitoksen mallista, kun poijun lämpöanturi ei raportoi — merkittynä
• Varoituskolmio vilkaisunäkymässä, kun varoitus on voimassa
• Uusi kuvake ja paremmin luettava ennusterivi
```

**English:**

```
New Forecast page.

• Forecast page: tomorrow in detail — weather, high and low, wind and rain — and the two days after in brief
• Wind for stations without a wind sensor: from the nearest road-weather station, labelled
• Wind direction with an arrow on its own row on the Land page
• Water temperature from FMI's sea model when a buoy's temperature sensor isn't reporting — labelled
• A warning triangle in the glance when a warning is in effect
• New launcher icon and an easier-to-read forecast strip
```

---

## What's new — v1.1.0

**Leads with the warnings, not buried as a bullet** — it's the biggest capability
jump since launch, and the "what's new" text is read by existing users deciding
whether to update, which is exactly who most needs to know about it.

**Finnish:**

```
Viralliset FMI-varoitukset, suoraan oikealla sivulla.

• Liukkaan tien varoitus Maa-sivulla — Ilmatieteen laitoksen oma jäätymisriskiarvio lähimmälle tielle
• Tuulivaroitus Meri-sivulla, aallokkovaroitus Aallot-sivulla — Ilmatieteen laitoksen viralliset merivaroitukset
• Varoitus näkyy siinä missä lukemakin — ei erillistä varoitussivua selattavaksi
• Selkeämmät otsikot: Maasää ja Merisää
```

**English:**

```
Official FMI warnings, right on the page they're about.

• Icy-road warning on the Land page — FMI's own ice-risk assessment for the nearest road
• Wind warning on Sea, wave warning on Waves — FMI's official marine warnings
• The warning sits next to the reading it qualifies — no separate tab to check
• Clearer page titles: Maasää and Merisää in Finnish
```

---

## What's new — v1.0.0

**Finnish:**

```
Ensimmäinen julkinen versio.

• Maasää ja ennuste lähimmältä havaintoasemalta
• Merituuli ja puuskat 40 rannikko- ja 14 sisävesiasemalta
• Aallonkorkeus, jakso, suunta ja veden lämpötila poijuilta
• Omat tuuli-, puuska-, aalto- ja lämpötilarajat
• Vilkaisunäkymä kahdella itse valitulla arvolla
• Suomi, ruotsi ja englanti kellon kieliasetuksen mukaan
• Tuuli m/s, solmuina tai boforeina; etäisyys km tai mpk
```

**English:**

```
First public release.

• Land forecast and current conditions from the nearest reporting station
• Marine wind and gusts from 40 coastal and 14 inland lake stations
• Wave height, period, direction and water temperature from FMI wave buoys
• Your own wind, gust, wave and temperature limits
• Configurable glance with two values of your choosing
• Finnish, Swedish and English, following the watch's language
• Wind in m/s, knots or Beaufort; distance in km or nautical miles
```

---

## Availability

Nordics, Baltics and Germany: Finland, Sweden, Norway, Denmark, Iceland, Estonia,
Latvia, Lithuania, Germany.

**Availability and coverage are different things, and the listing has to say so.**
The restriction is about who can install the app; the data is Finnish wherever
you are. A German buyer cruising the Baltic is exactly the intended reader — a
German buyer wanting German weather is not, and would leave a one-star review
saying the app does not work. The COVERAGE paragraph above exists for that
reason and should not be cut for length.

## Artwork

`store/make_store_art.py` renders both images:

- `store/hero-1440x720.png`
- `store/cover-500x500.png`

The watch screen in both is a **real capture** pasted into the SDK's device skin,
so the artwork cannot drift from the product. Re-run the script after any UI
change, and retake the capture first.

**Since v1.2.0** both languages show the Forecast page (`Screenshots/pg-fc-eng.png`,
`pg-fc-fin.png`), and the first bullet reads "Live observations and a 3-day
forecast" / "Reaaliaikaiset havainnot ja 3 päivän ennuste". Each language also has
its own `-fi` hero and cover.

**Before the v1.0.0 upload**, retake that capture from a v1.0.0 build — the
current one shows `v0.1.4` in the footer, which would ship a beta version number
into the store artwork.

---

## Screenshots

**One set per app, not per device, and the count is capped** — every watch sees the same
images, so each slot has to earn its place. From `Screenshots/framed/`, framed in the
device skin, already under the store's 150 kB limit (confirmed directly against the
dashboard's upload page 2026-11-06 — an earlier note here said 300 kB, which was wrong):

| File | Shows |
|---|---|
**TODO v1.2.1: retake the two rows below from the 1.2.1 build — Land (rain-likelihood lines, no forecast strip) and Forecast (Today/Tomorrow/+2 with wind, coloured icons). The old ones still show the six-hourly strip and Tomorrow/+2/+3.**

| `pg-fc-eng.png` / `pg-fc-fin.png` | **Forecast — tomorrow in detail, day +2/+3 (new in v1.2.0)** |
| `pg1-eng-v120.png` / `pg1-fin-v120.png` | Land — temperature, wind, direction arrow, forecast strip (1.2.0) |
| `pg2.png` | Sea — station wind, gust, direction, **gale warning live** |
| `pg3.png` | Waves — height, period, direction, water temperature, **wave warning live** |
| `glance.png` | Glance carousel |

**Updated for v1.1.0, 2026-10-09**: `pg2.png` and `pg3.png` now show a live
warning row (Hammarland Märket, Severe wind / Moderate wave — real FMI data, not
staged) rather than an unremarkable reading. Source captures are
`Screenshots/pg2-eng-warning.png` / `pg3-eng-warning.png`, reframed over the
previous pg1/pg2/pg3 set via `python3 Screenshots/frame.py`. A warning row is
the single biggest thing this release adds, so the gallery preview (image one,
`pg2.png`) should be the one showing it, not a quiet default reading.

### v1.3.0 gallery (2026-12-10) — one Finnish set

The Store shows the same images for every listing language (confirmed by Nico,
2026-12-10), so the gallery is one language throughout: Finnish, the listing's
primary language. Upload in this order from `dist/screenshots/`:
`1-land`, `2-forecast`, `3-road`, `4-sea`, `5-waves`. **The Store takes 5 images
at most** (Nico, 2026-12-10), so those five are the whole gallery; glance, About and
the MIP `8-forerunner255s` are no longer uploaded. All AMOLED captures are from the Espoo snowstorm session
on the 1.3.0/1.3.02 build, with live warnings. The English captures are kept in
`dist/archive/screenshots-1.3.0-en/`. Hero and cover stay per language.

### Priority order, so the cap decides itself

Take the top N for whatever N the dashboard allows. Colour first — it is the large
majority of supported devices and the gallery preview shows image one.

**Updated for v1.2.0, 2026-10-14**: the Forecast page goes first — it's the
release's headline, and the gallery preview is image one.

1. **`pg-fc-eng.png` Forecast** (`pg-fc-fin.png` for the Finnish listing, if the
   dashboard allows per-language images) — the new page, first image a browser sees
2. **`pg2.png` Sea, warning live** — FMI marine stations nobody else serves, with
   the warning feature showing
3. **`pg3.png` Waves, warning live** — the unique data, live buoys, same warning
   row shown on its other page
4. **`pg1-eng-v120.png` Land** — the everyday page, and the one that says "this is a
   weather app". Retaken from the 1.2.0 build (direction on its own arrow row); the
   older `pg1.png` shows the pre-1.2 inline compass and should no longer be uploaded
5. **`glance.png` Glance** — convenience, and the feature most users will actually live in
6. **Monochrome capture** — *add with the Instinct release, not before.* See below
7. **About page** — lowest priority, and **not** an attribution requirement: CC BY is
   satisfied by the description line *"Säädata: Ilmatieteen laitos, CC BY 4.0"*, which is
   text and already there. Drop this before dropping anything above it

### The monochrome slot

When the Instinct family is added, one image has to show a black-and-white screen, or
buyers on eight devices choose on the strength of a picture their watch cannot draw.

**Make it the Sea or Waves page with a value over the user's limit**, so the one capture
does two jobs: it shows the monochrome rendering honestly, and it demonstrates the
inverse-video highlight that replaces colour there. A mono screenshot of an unremarkable
reading wastes the slot.

Keep it late in the order — a colour image should stay first for the gallery preview.

### Open

An About-page capture has never been taken. Given the priority above it is optional, but
`Screenshots/` should still hold one for the site and for documentation.
