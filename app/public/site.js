/* Page strings. Weather descriptions are NOT here — FMI returns those already
   localised, so only the page's own chrome is translated (RESEARCH.md §16). */
STR = {
  fi: {
    heroA:"Suomen sää,", heroB:"maalla ja merellä.",
    lede:"Ennusteet, merituuli ja live-aaltodata — suoraan Ilmatieteen laitoksen omasta avoimesta datasta, ei globaalista mallista. Kaikki alla on live-dataa juuri nyt. Nyt saatavilla Connect IQ -kaupassa.",
    tagDev:"v1.3.0", tagArea:"Suomi",
    navLive:"Live-data", navWhat:"Ominaisuudet", navData:"Data",
    onLand:"Maalla", onLandSub:"Havainnot ja loppupäivä lähimmältä asemalta.",
    atSea:"Merellä", atSeaSub:"Tuuli merihavaintoasemalta, aallot Ilmatieteen laitoksen poijuilta.",
    place:"Paikkakunta", station:"Merihavaintoasema", buoy:"Aaltopoiju", nearest:"Lähin havaitseva",
    dirFrom:"{d}-suunnasta", wind:"Tuuli", gust:"Puuska", humidity:"Kosteus", pressure:"Paine",
    air:"Ilma", waveH:"Aallonkorkeus", period:"Jakso", water:"Vesi", waves:"Aallot",
    whatTitle:"Mitä kello näyttää",
    c1t:"Maa", c1:"Lämpötila, tuntuu kuin -lämpötila, tuuli ja puuskat lähimmältä havaintoasemalta, sateen todennäköisyys seuraavalle tunnille ja kolmelle tunnille sekä sateen olomuoto: vesi, räntä, lumi tai jäätävä sade. Kun sade on alkamassa tai loppumassa, sivu kertoo milloin. Ilmatieteen laitoksen varoitukset alueellesi (mustaa jäätä, liukas tie, liikennesää…) näkyvät samalla sivulla, vuorotellen jos niitä on useampi.",
    c5t:"Ennuste", c5:"Tämä päivä, huominen ja ylihuomenna — sää värikuvakkeilla, ylin ja alin lämpötila, tuuli ja koko päivän sademäärä, lumisina päivinä arvioituna lumimääränä senttimetreinä.",
    c2t:"Meri", c2:"Tuuli ja puuskat Harmajalta, Utöstä, Kalbådagrundilta ja 19 muulta merihavaintoasemalta. Tuulivaroitus näkyy samalla sivulla, kun on voimassa.",
    c3t:"Aallot", c3:"Merkitsevä aallonkorkeus, jakso, suunta ja meriveden lämpötila Ilmatieteen laitoksen aaltopoijuilta. Aallokkovaroitus näkyy samalla sivulla, kun on voimassa.",
    c4t:"Omat rajasi", c4:"Aseta omat tuulen, puuskan ja aallonkorkeuden rajat, niin lukema erottuu kun sillä on sinulle merkitystä.",
    dataTitle:"Tietoa datasta",
    d1t:"Tuuli on 10 minuutin keskiarvo", d1:"Meteorologinen standardi ja sama peruste jota Ilmatieteen laitoksen merivaroitukset käyttävät. Puuska on jakson suurin puuska, ei keskiarvo.",
    d2t:"Jokaisella arvolla on aikaleima", d2:"Asemat päivittyvät eri tahtiin — Harmaja julkaisee tuulen minuutin välein, useimmat asemat kymmenen — joten jokainen lukema kertoo milloin se on mitattu.",
    d3t:"Aaltopoijut ovat kausiluonteisia", d3:"Ne nostetaan vedestä suunnilleen joulukuusta huhtikuuhun. Kun yksikään ei havaitse, sivu kertoo sen ja näyttää mallidatan selvästi merkittynä.",
    footData:"Säädata:", footLic:"avointa dataa, lisenssi",
    footNote:"FIWeatherWatch on itsenäinen projekti, ei Ilmatieteen laitoksen eikä Garminin tukema. Ajat Suomen aikaa. Palaute on tervetullutta.",
    unavailable:"Sää ei ole hetkellisesti saatavilla", noPlace:"Paikkakunnalle ei löytynyt havaintoasemaa", tryNearby:"Kokeile lähikaupunkia.",
    noBuoy:"ei havaitsevaa poijua", noBuoyArea:"Ei poijua alueella", modelled:"WAM-malli — ei mitattu", away:"km päässä",
    windRoad:"tiesääasema", windForecast:"ennuste",
    navApp:"Sovellus", navWeather:"Säätiedot", navLiveWeather:"Live-sää", brandWeather:"Sää", tagLive:"Live-data", navApp2:"Sovellus",
    ledeWeather:"Ennusteet, merituuli ja live-aaltodata — suoraan Ilmatieteen laitoksen omasta avoimesta datasta, ei globaalista mallista. Kaikki alla on live-dataa juuri nyt.", hApp:"Ranteessasi",
    appLede:"Sama data kellossasi — maasään ennuste, merituuli rannikkoasemilta ja aaltotiedot Ilmatieteen laitoksen poijuilta. Ei tiliä, ei kirjautumista.",
    p1:"Maa: lämpötila, tuntuu kuin -lämpötila, tuuli, sateen olomuoto ja todennäköisyys; säävaroitukset alueellesi",
    p5:"Ennuste: tämä päivä, huominen ja ylihuomenna, lumi senttimetreinä",
    p2:"Meri: tuuli ja puuskat 40 rannikkoasemalta ja 14 sisävesiasemalta; tuulivaroitus kun on voimassa",
    p3:"Aallot: korkeus, jakso, suunta ja veden lämpötila; aallokkovaroitus kun on voimassa",
    p4:"Omat rajasi tuulelle, puuskalle ja aallonkorkeudelle",
    soon:"Tulossa Connect IQ -kauppaan", getIt:"Hae Connect IQ -kaupasta",
    seeLive:"Katso säätiedot livenä sääsivultamme",
    devices:"Suomeksi, ruotsiksi ja englanniksi. Toimii 80 Garmin-mallissa.",
    hSetup:"Käyttöönotto", hReq:"Vaatimukset", hContact:"Yhteystiedot",
    s1k:"Vaihe 1", s1t:"Asenna sovellus", s1:"Connect IQ -kaupasta Garmin Connect -sovelluksella. Ei tiliä eikä kirjautumista.",
    s2k:"Vaihe 2", s2t:"Valitse paikka ja asema", s2:"Garmin Connect -sovelluksessa: Connect IQ -sovellukset → FIWeatherWatch → Asetukset. Paikkakunta maasäälle, merihavaintoasema merelle.",
    s3k:"Vaihe 3", s3t:"Aseta omat rajasi", s3:"Tuuli, puuska ja aallonkorkeus. Rajan ylittävä lukema korostuu, joten sitä ei tarvitse etsiä.",
    r1t:"Kello", r1:"80 Garmin-mallia, fenix, quatix, epix, Forerunner ja Venu mukaan lukien.",
    r2t:"Yhteys", r2:"Puhelin lähellä tai WiFi. Viimeisin lukema jää näkyviin, jos yhteyttä ei ole.",
    r3t:"Tili", r3:"Ei tiliä, ei kirjautumista, ei mitään tallennettavaa sinusta.",
    r4t:"Kielet", r4:"Suomi, ruotsi ja englanti, kellon oman kieliasetuksen mukaan.",
    r5t:"Alue", r5:"Suomi — Ilmatieteen laitoksen havaintoverkko, rannikko ja sisävedet.",
    cMail:"Palaute ja bugi-ilmoitukset. Kerro versionumero, joka näkyy sovelluksen Tietoja-sivulla.",
    c6t:"Tiesää", c6:"Tienpinnan ja ilman lämpötila sekä tien kunto lähimmältä Fintrafficin tiesääasemalta, asema ja lukeman ikä näkyvissä. Sivu otetaan käyttöön asetuksista.", k6:"Sivu 3", capRoad:"Tiesää",
    p6:"Tiesää: tienpinnan ja ilman lämpötila sekä keli lähimmältä tiesääasemalta",
    k1:"Sivu 1", k5:"Sivu 2", k2:"Sivu 4", k3:"Sivu 5", k4:"Asetukset", hScreens:"Jokainen näyttö", capLand:"Maa", capForecast:"Ennuste", capSea:"Meri", capWaves:"Aallot", capGlance:"Vilkaisu", capAbout:"Tietoja", capSmall:"Forerunner 255s",
    privacy:"Tietosuoja", terms:"Käyttöehdot",
    coast:"Rannikko", lakes:"Sisävedet", trend:"Tuuli, 12 viime tuntia", mean:"Keskituuli", noTrend:"Ei tuulihistoriaa saatavilla", rain:"Sade", rainNone:"ei sadetta", justNow:"juuri nyt", minAgo:"min sitten", hAgo:"h sitten", retrieved:"Haettu", loading:"Ladataan…",
    h3Forecast3:"8 päivän ennuste", h3Radarmap:"Sadetutka ja salamat", h3Road:"Tien sää",
    optRadar:"Sadetutka", optRainrate:"Sateen voimakkuus", optLightning:"Salamat (3 viime tuntia)",
    mapNoteRadar:"Ilmatieteen laitoksen tutkamosaiikki, päivittyy 5 minuutin välein.",
    mapNoteRainrate:"Ilmatieteen laitoksen sateen voimakkuus, päivittyy 5 minuutin välein.",
    mapNoteLightning:"Ilmatieteen laitoksen salamahavainnot. Pilviväläystä ei näytetä erikseen — piste on isku joko pilvestä maahan tai pilvien välillä.",
    mapNoteCloud:"Pilvi-/satelliittikuvaa ei ole saatavilla Ilmatieteen laitoksen avoimessa datassa — vain tutka ja salamat.",
    dayLoading:"Ladataan…", roadStation:"Lähin tieasema", roadCondition:"Tien tila", roadSurface:"Tien pinta",
    roadAir:"Ilma", roadFreezing:"Jäätymispiste", roadNoData:"Tietoja ei juuri nyt saatavilla.",
    IcyRoadWarning:"Liukas tie", BlackIceWarning:"Mustaa jäätä",
    SeaWindModerate:"Kova tuuli", SeaWindSevere:"Myrskyvaroitus",
    SeaWaveModerate:"Suuri aallokko", SeaWaveSevere:"Vaarallinen aallokko",
  },
  sv: {
    heroA:"Finlands väder,", heroB:"på land och till havs.",
    lede:"Prognoser, havsvind och live-vågdata — direkt från Meteorologiska institutets egna öppna data, inte en global modell. Allt nedan är live just nu. Finns nu i Connect IQ Store.",
    tagDev:"v1.3.0", tagArea:"Finland",
    navLive:"Livedata", navWhat:"Funktioner", navData:"Data",
    onLand:"På land", onLandSub:"Observationer och resten av dagen från närmaste station.",
    atSea:"Till havs", atSeaSub:"Vind från en havsstation, vågor från institutets vågbojar.",
    place:"Ort", station:"Havsstation", buoy:"Vågboj", nearest:"Närmaste aktiva",
    dirFrom:"från {d}", wind:"Vind", gust:"By", humidity:"Fuktighet", pressure:"Lufttryck",
    air:"Luft", waveH:"Våghöjd", period:"Period", water:"Vatten", waves:"Vågor",
    whatTitle:"Vad klockan visar",
    c1t:"Land", c1:"Temperatur, upplevd temperatur, vind och byar från närmaste station, risk för nederbörd nästa timme och kommande tre timmar och dess typ: regn, snöblandat regn, snö eller underkylt regn. När nederbörden är på väg att börja eller sluta säger sidan när. Meteorologiska institutets varningar för ditt område (svartis, halt väglag, trafikväder…) visas på samma sida, turvis om det finns flera.",
    c5t:"Prognos", c5:"Idag, imorgon och i övermorgon — väder med färgikoner, högsta och lägsta temperatur, vind och dygnets hela nederbörd, snöiga dagar som uppskattad snömängd i centimeter.",
    c2t:"Hav", c2:"Vind och byar från Harmaja, Utö, Kalbådagrund och 19 andra havsstationer. En vindvarning visas på samma sida när en är i kraft.",
    c3t:"Vågor", c3:"Signifikant våghöjd, period, riktning och havsvattnets temperatur från institutets vågbojar. En vågvarning visas på samma sida när en är i kraft.",
    c4t:"Dina gränser", c4:"Ställ in egna gränser för vind, byar och våghöjd, så att ett värde sticker ut när det betyder något för dig.",
    dataTitle:"Om data",
    d1t:"Vinden är ett 10-minutersmedel", d1:"Den meteorologiska standarden, samma grund som institutets sjövarningar använder. Byn är den högsta byn i perioden, inte ett medelvärde.",
    d2t:"Varje värde har en tidsstämpel", d2:"Stationerna uppdateras olika ofta — Harmaja publicerar vind varje minut, de flesta var tionde — så varje avläsning visar när den mättes.",
    d3t:"Vågbojarna är säsongsbundna", d3:"De tas upp ur vattnet ungefär december till april. När ingen rapporterar säger sidan det och visar modelldata tydligt märkt.",
    footData:"Väderdata:", footLic:"öppna data, licens",
    footNote:"FIWeatherWatch är ett fristående projekt, utan koppling till Meteorologiska institutet eller Garmin. Tider i finsk lokaltid. Återkoppling välkomnas.",
    unavailable:"Vädret är tillfälligt otillgängligt", noPlace:"Ingen väderstation hittades för", tryNearby:"Prova en närliggande ort.",
    noBuoy:"ingen aktiv boj", noBuoyArea:"Ingen boj i området", modelled:"WAM-modell — inte uppmätt", away:"km bort",
    windRoad:"vägstation", windForecast:"prognos",
    navApp:"Appen", navWeather:"Väderdata", navLiveWeather:"Live-väder", brandWeather:"Väder", tagLive:"Live-data", navApp2:"Appen",
    ledeWeather:"Prognoser, havsvind och vågdata i realtid — direkt från Meteorologiska institutets egna öppna data, inte en global modell. Allt nedan är live just nu.", hApp:"På din handled",
    appLede:"Samma data i din klocka — prognos på land, havsvind från kuststationer och vågdata från Meteorologiska institutets bojar. Inget konto, ingen inloggning.",
    p1:"Land: temperatur, upplevd temperatur, vind, nederbördstyp och risk; vädervarningar för ditt område",
    p5:"Prognos: idag, imorgon och i övermorgon, snö i centimeter",
    p2:"Hav: vind och byar från 40 kuststationer och 14 insjöstationer; vindvarning när en är i kraft",
    p3:"Vågor: höjd, period, riktning och vattentemperatur; vågvarning när en är i kraft",
    p4:"Dina egna gränser för vind, byar och våghöjd",
    soon:"Kommer till Connect IQ Store", getIt:"Hämta från Connect IQ Store",
    seeLive:"Se väderdata live på vår vädersida",
    devices:"På finska, svenska och engelska. Fungerar på 80 Garmin-modeller.",
    hSetup:"Kom igång", hReq:"Krav", hContact:"Kontakt",
    s1k:"Steg 1", s1t:"Installera appen", s1:"Från Connect IQ Store via Garmin Connect. Inget konto, ingen inloggning.",
    s2k:"Steg 2", s2t:"Välj ort och station", s2:"I Garmin Connect: Connect IQ-appar → FIWeatherWatch → Inställningar. Ort för land, havsstation för havet.",
    s3k:"Steg 3", s3t:"Ställ in dina gränser", s3:"Vind, by och våghöjd. Ett värde över gränsen framhävs, så du slipper leta efter det.",
    r1t:"Klocka", r1:"80 Garmin-modeller, inklusive fenix, quatix, epix, Forerunner och Venu.",
    r2t:"Anslutning", r2:"Telefon i närheten eller WiFi. Senaste avläsningen står kvar utan anslutning.",
    r3t:"Konto", r3:"Inget konto, ingen inloggning, inget sparat om dig.",
    r4t:"Språk", r4:"Finska, svenska och engelska, enligt klockans eget språk.",
    r5t:"Område", r5:"Finland — Meteorologiska institutets nät, kust och insjöar.",
    cMail:"Återkoppling och buggrapporter. Ange versionsnumret från appens Om-sida.",
    c6t:"Vägväder", c6:"Vägbanans och luftens temperatur och väglag från Fintraffics närmaste vägväderstation, med stationen och avläsningens ålder. Sidan slås på i inställningarna.", k6:"Sida 3", capRoad:"Vägväder",
    p6:"Vägväder: vägbanans och luftens temperatur och väglag från närmaste vägväderstation",
    k1:"Sida 1", k5:"Sida 2", k2:"Sida 4", k3:"Sida 5", k4:"Inställningar", hScreens:"Varje skärm", capLand:"Land", capForecast:"Prognos", capSea:"Hav", capWaves:"Vågor", capGlance:"Överblick", capAbout:"Om appen", capSmall:"Forerunner 255s",
    privacy:"Integritet", terms:"Villkor",
    coast:"Kusten", lakes:"Insjöar", trend:"Vind, senaste 12 timmarna", mean:"Medelvind", noTrend:"Ingen vindhistorik tillgänglig", rain:"Nederbörd", rainNone:"inget regn", justNow:"just nu", minAgo:"min sedan", hAgo:"h sedan", retrieved:"Hämtad", loading:"Laddar…",
    h3Forecast3:"8 dagars prognos", h3Radarmap:"Regnradar och blixtar", h3Road:"Väderdata för vägen",
    optRadar:"Regnradar", optRainrate:"Nederbördsintensitet", optLightning:"Blixtar (senaste 3 h)",
    mapNoteRadar:"Meteorologiska institutets radarmosaik, uppdateras var 5:e minut.",
    mapNoteRainrate:"Meteorologiska institutets nederbördsintensitet, uppdateras var 5:e minut.",
    mapNoteLightning:"Meteorologiska institutets blixtobservationer. Molnblixtar visas inte separat — en punkt är antingen ett moln-till-mark- eller ett moln-till-moln-utslag.",
    mapNoteCloud:"Moln-/satellitbild finns inte i Meteorologiska institutets öppna data — endast radar och blixtar.",
    dayLoading:"Laddar…", roadStation:"Närmaste vägstation", roadCondition:"Väglag", roadSurface:"Vägbanans temperatur",
    roadAir:"Luft", roadFreezing:"Fryspunkt", roadNoData:"Ingen data tillgänglig just nu.",
    IcyRoadWarning:"Halt väglag", BlackIceWarning:"Svart is",
    SeaWindModerate:"Hård vind", SeaWindSevere:"Stormvarning",
    SeaWaveModerate:"Hög sjö", SeaWaveSevere:"Mycket hög sjö",
  },
  en: {
    heroA:"Finnish weather,", heroB:"land and sea.",
    lede:"Forecasts, marine wind and live wave data — from the Finnish Meteorological Institute's own open data, not a global model. Everything below is live right now. Available now on the Connect IQ Store.",
    tagDev:"v1.3.0", tagArea:"Finland",
    navLive:"Live data", navWhat:"Features", navData:"Data",
    onLand:"On land", onLandSub:"Current conditions and the rest of today, from the nearest reporting station.",
    atSea:"At sea", atSeaSub:"Wind from a Finnish marine station, waves from FMI's wave buoys.",
    place:"Place", station:"Sea station", buoy:"Wave buoy", nearest:"Nearest reporting",
    dirFrom:"from {d}", wind:"Wind", gust:"Gust", humidity:"Humidity", pressure:"Pressure",
    air:"Air", waveH:"Wave height", period:"Period", water:"Water", waves:"Waves",
    whatTitle:"What the watch shows",
    c1t:"Land", c1:"Temperature, feels-like temperature, wind and gusts from the nearest reporting station, the chance of precipitation for the next hour and the next three, and its type: rain, sleet, snow or freezing rain. When precipitation is about to start or stop, the page says when. FMI warnings for your area (black ice, icy roads, traffic weather…) appear on the same page, taking turns when there are several.",
    c5t:"Forecast", c5:"Today, tomorrow and the day after — weather with colour icons, high and low, wind and the whole day's precipitation, shown as expected snowfall in centimetres on snowy days.",
    c2t:"Sea", c2:"Wind and gusts from Harmaja, Utö, Kalbådagrund and 19 other Finnish marine stations. A wind warning appears on this same page when one is in effect.",
    c3t:"Waves", c3:"Significant wave height, period, direction and sea water temperature from FMI's wave buoys. A wave warning appears on this same page when one is in effect.",
    c4t:"Your limits", c4:"Set your own wind, gust and wave thresholds, so a reading stands out when it matters to you.",
    dataTitle:"About the data",
    d1t:"Wind is a 10-minute mean", d1:"The meteorological standard, and the same basis FMI's own marine warnings use. Gust is the highest gust in that window, not an average.",
    d2t:"Every value is timestamped", d2:"Stations update at different rates — Harmaja republishes wind every minute, most stations every ten — so each reading shows when it was measured rather than assuming.",
    d3t:"Wave buoys are seasonal", d3:"They are lifted out of the water roughly December to April. When none is reporting, the page says so and falls back to model output, clearly labelled.",
    footData:"Weather data:", footLic:"open data, licensed",
    footNote:"FIWeatherWatch is an independent project, not affiliated with or endorsed by the Finnish Meteorological Institute or Garmin. Times in Finnish local time. Feedback welcome.",
    unavailable:"Weather is briefly unavailable", noPlace:"No weather station found for", tryNearby:"Try a nearby town.",
    noBuoy:"no buoy reporting", noBuoyArea:"No buoy in this area", modelled:"WAM model — not measured", away:"km away",
    windRoad:"road-weather station", windForecast:"forecast",
    navApp:"The app", navWeather:"Weather data", navLiveWeather:"Live weather", brandWeather:"Weather", tagLive:"Live data", navApp2:"The app",
    ledeWeather:"Forecasts, marine wind and live wave data — from the Finnish Meteorological Institute\u2019s own open data, not a global model. Everything below is live right now.", hApp:"On your wrist",
    appLede:"The same data on your watch — land forecasts, marine wind from the coastal stations, and live wave height from FMI's own buoys. No account, no sign-in.",
    p1:"Land: temperature, feels-like, wind, precipitation type and chance; weather warnings for your area",
    p5:"Forecast: today, tomorrow and the day after, snow in centimetres",
    p2:"Sea: wind and gusts from 40 coastal and 14 inland lake stations; a wind warning when one is in effect",
    p3:"Waves: height, period, direction and water temperature; a wave warning when one is in effect",
    p4:"Your own limits for wind, gust and wave height",
    soon:"Coming to the Connect IQ Store", getIt:"Get it on the Connect IQ Store",
    seeLive:"View weather data live from our weather page",
    devices:"In Finnish, Swedish and English. Runs on 80 Garmin models.",
    hSetup:"Setup", hReq:"Requirements", hContact:"Contact",
    s1k:"Step 1", s1t:"Install it", s1:"From the Connect IQ Store through Garmin Connect. No account, no sign-in.",
    s2k:"Step 2", s2t:"Set your place and station", s2:"In Garmin Connect: Connect IQ Apps → FIWeatherWatch → Settings. A place for land, a marine station for sea.",
    s3k:"Step 3", s3t:"Set your limits", s3:"Wind, gust and wave height. A reading over your limit stands out, so you do not have to look for it.",
    r1t:"Watch", r1:"80 Garmin models, including fenix, quatix, epix, Forerunner and Venu.",
    r2t:"Connection", r2:"Phone nearby or WiFi. The last reading stays on screen when there is neither.",
    r3t:"Account", r3:"No account, no sign-in, nothing stored about you.",
    r4t:"Languages", r4:"Finnish, Swedish and English, following your watch's own language.",
    r5t:"Area", r5:"Finland — the Finnish Meteorological Institute's network, coast and inland lakes.",
    cMail:"Feedback and bug reports. Include the version number from the app's About page.",
    c6t:"Road", c6:"Road surface temperature, air temperature and road condition from the nearest Fintraffic road weather station, with the station and the reading's age. Switch the page on in settings.", k6:"Page 3", capRoad:"Road",
    p6:"Road: road surface and air temperature and road condition from the nearest road weather station",
    k1:"Page 1", k5:"Page 2", k2:"Page 4", k3:"Page 5", k4:"Settings", hScreens:"Every screen", capLand:"Land", capForecast:"Forecast", capSea:"Sea", capWaves:"Waves", capGlance:"Glance", capAbout:"About", capSmall:"Forerunner 255s",
    privacy:"Privacy", terms:"Terms",
    coast:"Coast", lakes:"Inland lakes", trend:"Wind, last 12 hours", mean:"Mean", noTrend:"No wind history available", rain:"Rain", rainNone:"no rain", justNow:"just now", minAgo:"min ago", hAgo:"h ago", retrieved:"Retrieved", loading:"Loading…",
    h3Forecast3:"8-day forecast", h3Radarmap:"Rain radar & lightning", h3Road:"On the road",
    optRadar:"Rain radar", optRainrate:"Rain rate", optLightning:"Lightning (last 3 h)",
    mapNoteRadar:"FMI's national radar composite, updates every 5 minutes.",
    mapNoteRainrate:"FMI's rain-rate composite, updates every 5 minutes.",
    mapNoteLightning:"FMI's own lightning detections. Cloud-to-cloud strikes aren't shown separately — a point is either a cloud-to-ground or cloud-to-cloud flash.",
    mapNoteCloud:"Cloud/satellite imagery isn't available in FMI's open data — only radar and lightning are.",
    dayLoading:"Loading…", roadStation:"Nearest road station", roadCondition:"Road condition", roadSurface:"Road surface",
    roadAir:"Air", roadFreezing:"Freezing point", roadNoData:"No data available right now.",
    IcyRoadWarning:"Icy road warning", BlackIceWarning:"Black ice warning",
    SeaWindModerate:"Strong wind warning", SeaWindSevere:"Gale warning",
    SeaWaveModerate:"Rough seas", SeaWaveSevere:"High wave warning",
  },
};
function storedLang() { try { return localStorage.getItem("fiw-lang"); } catch (_) { return null; } }

/* Public weather page. Deliberately not the internal data explorer: this shows
   what the watch shows, in the same shape, with none of the research framing
   (RESEARCH.md §19). */

const $ = (s) => document.querySelector(s);

async function jget(path) {
  const r = await fetch(path);
  if (!r.ok) {
    const detail = (await r.json().catch(() => ({}))).detail || r.statusText;
    const err = new Error(detail);
    err.status = r.status;
    throw err;
  }
  return r.json();
}

function rainCell(mm) {
  if (mm === null || mm === undefined) return `<div class="r">${RAIN_ICON}—</div>`;
  const wet = mm >= 0.05;
  return `<div class="r${wet ? " wet" : ""}" title="${T("rain")} ${mm.toFixed(1)} mm"
    >${RAIN_ICON}${mm.toFixed(1)}<span class="u">mm</span></div>`;
}

/* Small inline glyphs for the facts row and the hourly strip — plain currentColor
   SVGs so they inherit each context's own text colour, same as the weather
   icons in common.js but simpler: these mark a category, not a condition. */
const WIND_ICON = `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor"
  stroke-width="2" stroke-linecap="round" aria-hidden="true">
  <path d="M3 8h10a3 3 0 1 0-3-3"/><path d="M3 12h14a3 3 0 1 1-3 3"/><path d="M3 16h8"/></svg>`;
const RAIN_ICON = `<svg class="ic" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
  <path d="M12 2C8 8 5 11.5 5 15a7 7 0 0 0 14 0c0-3.5-3-7-7-13z"/></svg>`;
const CLOCK_ICON = `<svg class="ci" viewBox="0 0 24 24" fill="none" stroke="currentColor"
  stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg>`;
const THERMO_ICON = `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor"
  stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path d="M10 13.5V5a2 2 0 1 1 4 0v8.5a4 4 0 1 1-4 0Z"/></svg>`;
const WARN_ICON = `<svg class="ic" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
  <path d="M12 3 2 20h20L12 3Z"/></svg>`;

/* One line: FMI's own road-ice or marine warning, when one is active — same
   pairing of icon + plain-language label as the watch app (RESEARCH.md §16),
   never colour alone. Absent entirely when `level` is null/"none"/"low"/
   "unknown" — "moderate"/"high" (road) and "Moderate"/"Severe"/"Extreme"
   (marine, FMI's own CAP severity scale) are the only levels that render. */
function warnLine(level, moderateKey, severeKey) {
  const severe = level === "high" || level === "Severe" || level === "Extreme";
  const moderate = level === "moderate" || level === "Moderate";
  if (!severe && !moderate) return "";
  const text = T(severe ? severeKey : moderateKey);
  // Road warnings get the dedicated icy-road illustration (2026-10-30 data-
  // metric set) instead of the generic triangle — distinguished by key,
  // since this function doesn't otherwise know road from sea.
  const ic = moderateKey === "IcyRoadWarning" ? metricIcon("icy_road", 18) : WARN_ICON;
  return `<p class="warn${severe ? " severe" : ""}">${ic}${text}</p>`;
}

/* Evenly-spaced sample of at most `n` items, always including the first and
   last — used to turn "every hour left today" into a fixed-width strip
   regardless of how many hours that actually is. */
function sampleEven(arr, n) {
  if (arr.length <= n) return arr;
  const out = [];
  for (let i = 0; i < n; i += 1) {
    out.push(arr[Math.round((i * (arr.length - 1)) / (n - 1))]);
  }
  return out;
}

function ageText(seconds) {
  if (seconds === null || seconds === undefined) return "";
  if (seconds < 90) return T("justNow");
  if (seconds < 5400) return `${Math.round(seconds / 60)} ${T("minAgo")}`;
  return `${Math.round(seconds / 3600)} ${T("hAgo")}`;
}

async function loadNow(place) {
  const host = $("#widget");
  try {
    const [obs, fc] = await Promise.all([
      jget(`/v1/observations?place=${encodeURIComponent(place)}`),
      jget(`/v1/forecast?place=${encodeURIComponent(place)}&hours=24&step=60&lang=${LANG}`),
    ]);
    const now = Math.floor(Date.now() / 1000);
    // The rest of today, and only today — tomorrow onward is the 8-day box's
    // job now (2026-09-27). Bounded by the calendar date, so the *span*
    // covered always ends at midnight, whatever time this loads. But holding
    // the *count* fixed at 6 rather than the span is what actually avoids
    // the 1am problem (~23 h remaining): six points spread evenly from now
    // to midnight, at 14:00 that's roughly hourly, at 01:00 roughly every
    // four hours — the strip never grows wider than six columns, so it never
    // needs a scrollbar, and it always genuinely spans the rest of today
    // rather than an arbitrary cut-off point partway through it.
    const todayStr = localDate(now);
    const todayPoints = (fc.points || [])
      .filter((p) => p.epochtime >= now - 1800 && localDate(p.epochtime) === todayStr);
    const ahead = sampleEven(todayPoints, 6);
    const sym = symbolInfo(ahead.length ? ahead[0].smartsymbol : null);
    const text = ahead.length && ahead[0].smartsymboltext
      ? ahead[0].smartsymboltext.replace(/^./, (m) => m.toUpperCase())
      : (sym ? sym.t : "—");
    // No precipitation field on the observation station itself — the nearest
    // forecast point is the closest thing to "rain right now" available.
    const rainNow = ahead.length ? ahead[0].precipitation1h : null;

    // Fetched separately from obs/fc above and never allowed to fail the Land
    // box: a road-ice hiccup should not blank out the temperature and wind
    // that box exists to show.
    let iceLevel = null;
    try {
      const r = await jget(`/v1/road?place=${encodeURIComponent(place)}&lang=${LANG}`);
      iceLevel = r.ice_risk ? r.ice_risk.level : null;
    } catch (err) { iceLevel = null; }

    host.innerHTML = `
      <div class="now">
        <div>${icon(sym ? sym.c : "unknown", sym ? sym.night : false, 70)}</div>
        <div>
          <div class="temp">${fmt(obs.temperature, 1)}°C</div>
          <div class="desc">${text}</div>
          <div class="where">${obs.stationname ?? "—"} · ${fmt(obs.distance, 1)} km ·
            ${ageText(obs.age_seconds)}</div>
        </div>
        <div class="facts">
          <div>${WIND_ICON}${T("wind")}<b>${fmt(obs.windspeedms, 1)} m/s</b>
            <span class="at">${dirArrow(obs.winddirection, 15)}
              ${dirLabel(obs.winddirection) || (obs.windcompass8 ?? "")} ·
              ${obs.wind_source === "road" ? T("windRoad") + " · " + fmt(obs.wind_distance_km, 1) + " " + T("away")
                : obs.wind_source === "forecast" ? T("windForecast")
                : at(obs, "windspeedms")}</span></div>
          <div>${T("gust")}<b>${fmt(obs.windgust, 1)} m/s</b>
            <span class="at">${at(obs, "windgust")}</span></div>
          <div>${metricIcon("rain_amount", 14)}${T("rain")}<b>${fmt(rainNow, 1)} mm</b>
            <span class="at">${ahead.length ? localTime(ahead[0].epochtime) : "–"}</span></div>
          <div>${T("humidity")}<b>${fmt(obs.humidity, 0)}%</b>
            <span class="at">${at(obs, "humidity")}</span></div>
          <div>${T("pressure")}<b>${fmt(obs.pressure, 0)} hPa</b>
            <span class="at">${at(obs, "pressure")}</span></div>
        </div>
        ${warnLine(iceLevel, "IcyRoadWarning", "BlackIceWarning")}
      </div>
      <div class="today">
        ${ahead.map((p) => {
          const i = symbolInfo(p.smartsymbol);
          return `<div class="h" title="${i ? i.t : ""}">
            <div class="t">${CLOCK_ICON}${localHour(p.epochtime)}</div>
            ${icon(i ? i.c : "unknown", i ? i.night : false, 30)}
            <div class="v">${THERMO_ICON}${fmt(p.temperature, 0)}°</div>
            <div class="w">${WIND_ICON}${fmt(p.windspeedms, 0)}<span style="opacity:.6">/${fmt(p.hourlymaximumgust, 0)}</span></div>
            ${rainCell(p.precipitation1h)}
          </div>`;
        }).join("")}
      </div>`;
  } catch (err) {
    // A place FMI does not know is the visitor's typo, not an outage — say so.
    host.innerHTML = err.status === 404
      ? `<p class="msg">${T("noPlace")} “${place}”. ${T("tryNearby")}</p>`
      : `<p class="msg">${T("unavailable")} (${err.message}).</p>`;
  }
}

async function loadMarine(fmisid, buoy) {
  const host = $("#marine");
  try {
    const m = await jget(`/v1/marine?fmisid=${fmisid}&lang=${LANG}` + (buoy ? `&buoy_fmisid=${buoy}` : ""));
    const s = m.station, w = m.waves;
    // `mode` says whether waves are measured or modelled; never present a model
    // value as if a buoy had reported it (RESEARCH.md §16).
    // Two different absences: no buoy serves this water at all (inland, and
    // permanent), or the buoys are lifted out for the winter. Same dash, and
    // the caption is the only thing that tells them apart.
    const wavesBlock = !w ? `<div><span>${T("waves")}</span><b>—</b>
        <span class="at">${m.mode === "none" ? T("noBuoyArea") : T("noBuoy")}</span></div>`
      : `<div><span>${T("waveH")}</span><b>${fmt(w.wave_height_m, 1)} m</b>
           <span class="at">${w.measured ? w.name : T("modelled")}</span></div>
         <div><span>${T("period")}</span><b>${fmt(w.wave_period_s, 1)} s
             ${dirArrow(w.wave_direction_deg, 22)}</b>
           <span class="at">${w.wave_direction_deg != null
             ? dirLabel(w.wave_direction_deg) + " (" + Math.round(w.wave_direction_deg) + "°)"
             : ""}</span></div>
         <div><span>${T("water")}</span><b>${fmt(w.water_temp_c, 1)}°C</b>
           <span class="at">${w.water_measured === false ? T("modelled")
             : (w.measured && w.distance_km != null ? w.distance_km + " " + T("away") : "")}</span></div>`;
    host.innerHTML = `
      <div class="grid">
        <div><span>${T("wind")}</span><b>${fmt(s.windspeedms, 1)} m/s
            ${dirArrow(s.winddirection, 22)}</b>
          <span class="at">${dirLabel(s.winddirection) || (s.windcompass8 ?? "")} ·
            ${at(s, "windspeedms")}</span></div>
        <div><span>${T("gust")}</span><b>${fmt(s.windgust, 1)} m/s</b>
          <span class="at">${at(s, "windgust")}</span></div>
        <div><span>${T("air")}</span><b>${fmt(s.temperature, 1)}°C</b>
          <span class="at">${at(s, "temperature")}</span></div>
        ${wavesBlock}
      </div>
      ${warnLine(m.wind_warning, "SeaWindModerate", "SeaWindSevere")}
      ${warnLine(m.wave_warning, "SeaWaveModerate", "SeaWaveSevere")}
      <p class="note">${s.name}${w && w.measured ? ` · waves from ${w.name}` : ""}.
         ${T("retrieved")} ${m.retrieved ? localTime(m.retrieved) : "—"}.</p>`;
  } catch (err) {
    host.innerHTML = `<p class="msg">Sea conditions are briefly unavailable (${err.message}).</p>`;
  }
}

/* --- Next 3 days, then a 5-day overview (8 days total) -------------------
   Reuses /v1/forecast at a wide window (200h ≈ 8 days) rather than a new
   endpoint — B6 (FI-WEATHER-ROADMAP.md) used to cap every request at 24h
   regardless of the `hours` value asked for; fixed backend-side 2026-09-27
   by using explicit start/end bounds instead of the parameter FMI ignores,
   verified live to return the full 8-day horizon at a 3h step.

   Today is dropped deliberately (2026-09-27) — it is already shown in full,
   at finer resolution, by the current-conditions strip above; repeating its
   tail end here just to fill a first, partial column added noise without
   adding information. The next three FULL days get the detailed columns, at
   a 6h step (00/06/12/18) rather than every 3h — coarser on purpose, so
   three columns of four rows each stay glanceable rather than needing a
   scroll. The five days after that are a single compact overview row: a
   daily hi/lo summary only, deliberately without hourly detail — a forecast
   eight days out is not precise enough to defend an hour-by-hour presentation,
   so implying otherwise would be more confidence than the source justifies. */

function groupIntoDays(points) {
  const byDate = new Map();
  for (const p of points) {
    const d = localDate(p.epochtime);
    if (!byDate.has(d)) byDate.set(d, []);
    byDate.get(d).push(p);
  }
  return byDate;   // Map, insertion order == chronological order
}

function daySummary(pts) {
  const temps = pts.map((p) => p.temperature).filter((v) => v != null);
  const midday = pts.reduce((best, p) =>
    Math.abs(Number(localHour(p.epochtime)) - 13) < Math.abs(Number(localHour(best.epochtime)) - 13) ? p : best,
    pts[0]);
  return {
    hi: temps.length ? Math.max(...temps) : null,
    lo: temps.length ? Math.min(...temps) : null,
    symbol: symbolInfo(midday.smartsymbol),
  };
}

function renderSlot(p) {
  const i = symbolInfo(p.smartsymbol);
  return `<div class="slot" title="${i ? i.t : ""}">
    <span class="st">${localHour(p.epochtime)}</span>
    ${icon(i ? i.c : "unknown", i ? i.night : false, 20)}
    <span class="sv">${fmt(p.temperature, 0)}°</span>
    <span class="sw">${fmt(p.windspeedms, 0)}</span>
    <span class="sr2">${fmt(p.precipitation1h, 1)}</span>
  </div>`;
}

/* Column-header icons (2026-09-28) label what sv/sw/sr2 mean once per card,
   so renderSlot no longer repeats a thermometer/wind/droplet glyph on every
   single row. 00:00 dropped on purpose — three rows (06/12/18) rather than
   four, less crowded and 00:00 is the least useful of the four for a page
   checked during the day. */
function renderDay(date, pts) {
  const s = daySummary(pts);
  const slots = pts.filter((p) => [6, 12, 18].includes(Number(localHour(p.epochtime))));
  return `<div class="d">
    <div class="wd">${localWeekday(pts[0].epochtime)}
      <span class="hilo">${fmt(s.hi, 0)}°<span class="lo"> ${fmt(s.lo, 0)}°</span></span>
    </div>
    <div class="slothead">
      <span class="sh-t"></span>
      <span class="sh-i"></span>
      <span class="sh-v">${THERMO_ICON}</span>
      <span class="sh-w">${WIND_ICON}</span>
      <span class="sh-r">${RAIN_ICON}</span>
    </div>
    ${slots.map(renderSlot).join("")}
  </div>`;
}

function renderOverviewDay(date, pts) {
  const s = daySummary(pts);
  const i = s.symbol;
  // Daily total, not the hourly rate — sums the 3h-step points' precipitation1h
  // across the day, same approach the /v1/glance-home backend uses for its
  // own daily outlook (2026-09-28: mm/day here, deliberately not a pop %,
  // which this endpoint doesn't even carry).
  const rains = pts.map((p) => p.precipitation1h).filter((v) => v != null);
  const rainSum = rains.length ? rains.reduce((a, b) => a + b, 0) : null;
  return `<div class="o" title="${i ? i.t : ""}">
    <div class="otop">
      <span class="ow">${localWeekday(pts[0].epochtime)}</span>
      ${icon(i ? i.c : "unknown", false, 22)}
      <span class="ohl">${fmt(s.hi, 0)}°<span class="lo">/${fmt(s.lo, 0)}°</span></span>
    </div>
    <div class="orain">${RAIN_ICON}${rainSum !== null ? rainSum.toFixed(1) : "0.0"}<span class="u">mm</span></div>
  </div>`;
}

async function loadForecast3(place) {
  const host = $("#forecast3");
  if (!host) return;
  try {
    const fc = await jget(`/v1/forecast?place=${encodeURIComponent(place)}&hours=200&step=180&lang=${LANG}`);
    const byDate = groupIntoDays(fc.points || []);
    byDate.delete(localDate(Math.floor(Date.now() / 1000)));   // scrap today
    const entries = [...byDate.entries()];
    const detailed = entries.slice(0, 3);
    const overview = entries.slice(3, 8);
    host.innerHTML = detailed.length
      ? `<div class="days">${detailed.map(([d, p]) => renderDay(d, p)).join("")}</div>
         ${overview.length ? `<div class="ovrow">${overview.map(([d, p]) => renderOverviewDay(d, p)).join("")}</div>` : ""}`
      : `<p class="msg">${T("unavailable")}.</p>`;
  } catch (err) {
    host.innerHTML = err.status === 404
      ? `<p class="msg">${T("noPlace")} “${place}”. ${T("tryNearby")}</p>`
      : `<p class="msg">${T("unavailable")} (${err.message}).</p>`;
  }
}

/* --- On the road ----------------------------------------------------------
   Follows the same place picker as the land box above, via /v1/road's new
   `place=` parameter (2026-09-27) — the same endpoint FIRoadWeather's car
   app calls with lat/lon, extended to also resolve a place name the way
   /v1/forecast already does, so this box tracks whatever place is selected
   rather than a fixed point. */
async function loadRoad(place) {
  const host = $("#roadbox");
  if (!host) return;
  try {
    const r = await jget(`/v1/road?place=${encodeURIComponent(place)}&lang=${LANG}`);
    const s = r.surface || {};
    const st = r.station || {};
    const distance = st.distance_km ?? s.distance_km;
    host.innerHTML = `
      <div class="grid">
        <div><span>${T("roadAir")}</span><b>${fmt(s.air_temp_c, 1)}°C</b></div>
        <div><span>${T("roadSurface")}</span><b>${fmt(s.road_temp_c, 1)}°C</b></div>
        <div><span>${T("wind")}</span><b>${fmt(s.wind_ms, 1)} m/s</b></div>
        <div><span>${T("roadCondition")}</span><b>${st.condition ?? "—"}</b></div>
        <div><span>${T("roadFreezing")}</span><b>${fmt(st.freezing_point_c, 1)}°C</b></div>
      </div>
      <p class="note">${T("roadStation")}: ${st.name ?? s.station ?? "—"}
        ${distance != null ? `(${fmt(distance, 1)} ${T("away")})` : ""} ·
        ${T("footData")} ${r.attribution_road || r.attribution}</p>`;
  } catch (err) {
    host.innerHTML = err.status === 404 && /place/.test(err.message || "")
      ? `<p class="msg">${T("noPlace")} “${place}”. ${T("tryNearby")}</p>`
      : `<p class="msg">${T("roadNoData")}</p>`;
  }
}

/* --- Rain radar & lightning map --------------------------------------------
   Two very different mechanisms behind one selector:
   - Radar/rain-rate are FMI's own WMS tiles, fetched directly by the browser
     as a Leaflet tileLayer.wms. FMI's capabilities only declare EPSG:3067 and
     CRS:84 support, but GeoServer reprojects on the fly — EPSG:3857 (what
     every slippy-map basemap uses) was verified live 2026-09-27 to return
     real (non-exception) tiles, so no reprojection plugin is needed.
   - Lightning has no WMS layer at all (FMI's radar service carries no such
     product), so it comes from /v1/lightning as point coordinates and is
     drawn as ordinary Leaflet markers — which sidesteps the CRS question
     entirely, since a marker's lat/lon means the same thing regardless of
     what projection the basemap tiles are in.
   Cloud/satellite imagery was asked for too, but FMI's open WMS has no such
   layer (checked against the full capabilities document, 2026-09-27) — the
   note under the map says so rather than silently omitting the option. */
let radarMap = null, radarLayer = null, rainrateLayer = null, lightningLayer = null;

const FMI_WMS = "https://openwms.fmi.fi/geoserver/Radar/wms";
const FMI_WMS_ATTR = "FMI, CC BY 4.0";

function initRadarMap() {
  const el = document.getElementById("radar-map");
  if (!el || !window.L || radarMap) return;
  radarMap = L.map(el, { scrollWheelZoom: false }).setView([60.3, 25.0], 8);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "&copy; OpenStreetMap contributors", maxZoom: 12,
  }).addTo(radarMap);

  radarLayer = L.tileLayer.wms(FMI_WMS, {
    layers: "Radar:suomi_dbz_eureffin", format: "image/png", transparent: true,
    opacity: 0.75, attribution: FMI_WMS_ATTR,
  });
  rainrateLayer = L.tileLayer.wms(FMI_WMS, {
    layers: "Radar:suomi_rr_eureffin", format: "image/png", transparent: true,
    opacity: 0.75, attribution: FMI_WMS_ATTR,
  });
  lightningLayer = L.layerGroup();
  radarLayer.addTo(radarMap);

  const sel = document.getElementById("map-layer");
  if (sel) sel.addEventListener("change", () => setMapLayer(sel.value));
}

function setMapLayer(which) {
  if (!radarMap) return;
  for (const layer of [radarLayer, rainrateLayer, lightningLayer]) {
    if (layer && radarMap.hasLayer(layer)) radarMap.removeLayer(layer);
  }
  if (which === "rainrate") rainrateLayer.addTo(radarMap);
  else if (which === "lightning") { lightningLayer.addTo(radarMap); loadLightning(); }
  else radarLayer.addTo(radarMap);
  updateMapNote();
}

function updateMapNote() {
  const note = $("#map-note");
  const sel = $("#map-layer");
  if (!note) return;
  const which = sel ? sel.value : "radar";
  note.textContent = which === "rainrate" ? T("mapNoteRainrate")
    : which === "lightning" ? T("mapNoteLightning") : T("mapNoteRadar");
}

async function loadLightning() {
  if (!lightningLayer) return;
  lightningLayer.clearLayers();
  try {
    const data = await jget("/v1/lightning?hours=3");
    for (const s of data.strikes || []) {
      L.circleMarker([s.lat, s.lon], { radius: 4, color: "#c2410c", weight: 1, fillOpacity: 0.7 })
        .bindTooltip(`${localTime(s.epochtime)}${s.peak_current != null ? " · " + Math.round(s.peak_current) + " kA" : ""}`)
        .addTo(lightningLayer);
    }
  } catch (_) {
    // The note under the map already says what this layer is; a failed fetch
    // just leaves it empty rather than needing its own error message.
  }
}

/* Direction label — Finnish suffixes the compass point, the others prefix a
   preposition, so the whole phrase is a per-language format string. */
function dirLabel(degreesFrom) {
  const c = fromCompass(degreesFrom);
  return c ? T("dirFrom").replace("{d}", c) : "";
}

/* The store button, or an honest placeholder.
   STORE_URL is unset until the app is published, and a dead "Get it" link is
   worse than saying it is not out yet. */
let STORE_URL = null;
let WEATHER_URL = "https://weather.tallimedia.com";
let APP_URL = "https://weatherapp.tallimedia.com";

function renderNavCta() {
  const host = $("#nav-cta");
  if (!host) return;
  host.innerHTML = STORE_URL
    ? `<a class="btn btn-primary blueprint" href="${STORE_URL}"
         style="color:var(--color-bg);text-transform:uppercase;letter-spacing:0.06em">${T("getIt")}
         <i class="corner tl"></i><i class="corner tr"></i>
         <i class="corner bl"></i><i class="corner br"></i></a>`
    : WEATHER_ONLY
      ? `<a class="btn blueprint" href="${APP_URL}"
           style="text-transform:uppercase;letter-spacing:0.06em">${T("navApp2")}
           <i class="corner tl"></i><i class="corner tr"></i>
           <i class="corner bl"></i><i class="corner br"></i></a>`
      : `<span class="btn blueprint" style="text-transform:uppercase;
           letter-spacing:0.06em;color:var(--color-neutral-600);cursor:default">${T("soon")}
           <i class="corner tl"></i><i class="corner tr"></i>
           <i class="corner bl"></i><i class="corner br"></i></span>`;
}

function renderCta() {
  renderNavCta();
  const host = $("#app-cta");
  if (!host) return;
  const live = `<a class="cta ${STORE_URL ? "cta-quiet" : "cta-primary"}"
     href="${WEATHER_URL}">${T("seeLive")}</a>`;
  host.innerHTML = STORE_URL
    ? `<a class="cta cta-primary" href="${STORE_URL}">${T("getIt")}</a>${live}`
    : `<span class="cta cta-quiet" style="cursor:default">${T("soon")}</span>${live}`;
}

/* The weather page hides the app pitch: someone who came for the weather
   should get the weather, not a watch app above it. */
const WEATHER_ONLY = document.body.dataset.site === "weather";

/* Click-to-enlarge for the settings thumbnails.
   A thumbnail that 404s removes itself, and the column goes with the last one:
   the images live outside the repo until they are dropped in, and an empty
   grid of broken-image icons is worse than no column at all. */
function wireThumbnails() {
  const box = document.getElementById("setup-shots");
  const lb = document.getElementById("lightbox");
  const lbImg = document.getElementById("lb-img");
  if (!box || !lb || !lbImg) { return; }

  const close = () => { lb.hidden = true; lbImg.removeAttribute("src"); };
  lb.addEventListener("click", close);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") { close(); } });

  const thumbs = box.querySelectorAll(".thumb");
  let alive = thumbs.length;
  for (const t of thumbs) {
    const img = t.querySelector("img");
    img.addEventListener("error", () => {
      t.remove();
      alive -= 1;
      if (alive <= 0) { box.remove(); }
    });
    t.addEventListener("click", () => {
      lbImg.src = t.dataset.src;
      lb.hidden = false;
    });
  }
}

function applyStrings() {
  document.documentElement.lang = LANG;
  // Declared before anything uses it. It used to sit further down, after the
  // per-site blocks below already called it — a temporal dead zone, so
  // applyStrings threw on the weather page and every element after the throw
  // kept whatever language it had. That read as "translation half works".
  const set = (id, k) => { const e = $(id); if (e) e.textContent = T(k); };
  // The live data lives only under the weather hostname, and the app pitch
  // only under the app one. Each page hides the other's half rather than
  // being a separate template.
  // The data view is two sections, land and sea. Hiding only the first left
  // the sea half on the app page, stuck at "Loading…" forever because that
  // page deliberately does not fetch.
  const hide = WEATHER_ONLY
    ? ["#app", "#screens", "#nav-app", "#tag-dev", "#nav-what", "#nav-cta"]
    : ["#live", "#live-sea"];
  for (const id of hide) {
    const e = $(id);
    if (e) e.style.display = "none";
  }
  // The weather page is not the app and should not wear its clothes: no app
  // name in the nav, no "Connect IQ widget" tag, and a lede that does not end
  // by advertising a watch.
  if (WEATHER_ONLY) {
    set("#nav-brand", "brandWeather");
    set("#tag-kind", "tagLive");
    set("#lede", "ledeWeather");
  }
  set("#nav-live","navLive"); set("#nav-what","navWhat"); set("#nav-data","navData");
  set("#tag-dev","tagDev"); set("#tag-area","tagArea");
  set("#hero-a","heroA"); set("#hero-b","heroB");
  // The weather page's lede must not be overwritten by the app's (which ends
  // "Available now on the Connect IQ Store").
  set("#lede", WEATHER_ONLY ? "ledeWeather" : "lede");
  set("#h-land","onLand"); set("#sub-land","onLandSub");
  set("#h-sea","atSea"); set("#sub-sea","atSeaSub");
  set("#l-place","place"); set("#l-station","station"); set("#l-buoy","buoy");
  set("#h-what","whatTitle"); set("#h-data","dataTitle"); set("#foot-note","footNote");
  set("#nav-app","navApp"); set("#h-app","hApp"); set("#app-lede","appLede");
  set("#app-devices","devices");
  set("#h-screens","hScreens");
  set("#h-setup","hSetup"); set("#h-req","hReq"); set("#h-contact","hContact");
  for (const i of [1,2,3]) { set(`#s${i}k`,`s${i}k`); set(`#s${i}t`,`s${i}t`); set(`#s${i}`,`s${i}`); }
  for (const i of [1,2,3,4,5]) { set(`#r${i}t`,`r${i}t`); set(`#r${i}`,`r${i}`); }
  set("#h-forecast3","h3Forecast3"); set("#h-radarmap","h3Radarmap"); set("#h-road","h3Road");
  set("#opt-radar","optRadar"); set("#opt-rainrate","optRainrate"); set("#opt-lightning","optLightning");
  updateMapNote();
  set("#c-mail","cMail");
  set("#cap-land","capLand"); set("#cap-forecast","capForecast"); set("#cap-sea","capSea"); set("#cap-waves","capWaves");
  set("#cap-glance","capGlance"); set("#cap-road","capRoad"); set("#cap-about","capAbout");
  set("#foot-privacy","privacy"); set("#foot-terms","terms");
  const pts = $("#app-points");
  if (pts) pts.innerHTML = ["p1","p5","p6","p2","p3","p4"].map((k) => `<li>${T(k)}</li>`).join("");
  // Last, deliberately: the generic set() pass below would otherwise put
  // "Live data" back over this and point it at an anchor on a page that no
  // longer has one.
  if (!WEATHER_ONLY) {
    const nav = $("#nav-live");
    if (nav) { nav.href = WEATHER_URL; nav.textContent = T("navLiveWeather"); }
  }
  // Number the sections in document order, like VolvoWatch. Computed rather
  // than written into the markup because the two sites serve different
  // sections — hardcoded numbers would skip on whichever page lacks one.
  const nums = document.querySelectorAll(".sec-num");
  for (let i = 0; i < nums.length; i += 1) {
    nums[i].textContent = String(i + 1).padStart(2, "0");
  }
  renderCta();
  for (const i of [1,2,3,4,5,6]) {
    set(`#c${i}t`,`c${i}t`); set(`#c${i}`,`c${i}`); set(`#k${i}`,`k${i}`);
  }
  for (const i of [1,2,3])   { set(`#d${i}t`,`d${i}t`); set(`#d${i}`,`d${i}`); }
  const b = $("#buoy");
  if (b && b.options.length) b.options[0].textContent = T("nearest");
}

/* Wind trend: mean and gust over the last 12 hours, from the same station
   record as the sea box above — same producer, same fmisid, same two
   parameters, just more rows.

   Mean and gust are not two independent categories; the gust is the upper
   envelope of the same wind. So the band between them is filled: its height
   is the gust headroom, which is the part a sailor reads. Both lines are
   still drawn and labelled, because the ask was for both.

   Blue against rust, not two blues. Steps of the site's own accent ramp were
   distinguishable on paper but read as one family on screen — the eye had to
   work out which line was which. Warm against cool is the standard
   colourblind-safe pairing, and these two were measured rather than picked:
   lightness band, chroma floor, CVD separation (protan dE 22.2, tritan 30.9),
   normal vision dE 28.9, and contrast against the panel all pass. The band
   takes the gust hue because that is the region it describes. */
const TREND = { mean: "#2b6cb0", gust: "#c2410c", band: "#c2410c", w: 720, h: 190 };

function trendPath(points, key, x, y) {
  let d = "", pen = false;
  for (const p of points) {
    const v = p[key];
    if (v == null) { pen = false; continue; }   // a gap stays a gap
    d += `${pen ? "L" : "M"}${x(p.t).toFixed(1)} ${y(v).toFixed(1)} `;
    pen = true;
  }
  return d.trim();
}

function renderTrend(data) {
  const pts = (data.points || []).filter((p) => p.wind != null || p.gust != null);
  if (pts.length < 2) return `<p class="msg">${T("noTrend")}</p>`;

  const { w, h } = TREND;
  const pad = { t: 16, r: 54, b: 26, l: 34 };
  const t0 = pts[0].t, t1 = pts[pts.length - 1].t;
  const peak = Math.max(...pts.map((p) => Math.max(p.gust ?? 0, p.wind ?? 0)));
  // Round the top up to a whole number of m/s so the gridlines are readable
  // values rather than whatever the maximum happened to be.
  const top = Math.max(4, Math.ceil(peak + 0.5));
  const x = (t) => pad.l + ((t - t0) / Math.max(1, t1 - t0)) * (w - pad.l - pad.r);
  const y = (v) => pad.t + (1 - v / top) * (h - pad.t - pad.b);

  // Band between mean and gust, closed back along the mean.
  const withBoth = pts.filter((p) => p.wind != null && p.gust != null);
  const band = withBoth.length > 1
    ? "M" + withBoth.map((p) => `${x(p.t).toFixed(1)} ${y(p.gust).toFixed(1)}`).join(" L")
      + " L" + withBoth.slice().reverse().map((p) => `${x(p.t).toFixed(1)} ${y(p.wind).toFixed(1)}`).join(" L") + " Z"
    : "";

  const step = top <= 8 ? 2 : top <= 16 ? 4 : 5;
  let grid = "";
  for (let v = 0; v <= top; v += step) {
    grid += `<line x1="${pad.l}" y1="${y(v).toFixed(1)}" x2="${w - pad.r}" y2="${y(v).toFixed(1)}"
               stroke="var(--color-divider)" stroke-width="1"></line>
             <text x="${pad.l - 6}" y="${(y(v) + 4).toFixed(1)}" text-anchor="end"
               font-size="11" fill="var(--color-neutral-600)">${v}</text>`;
  }

  // Hour marks every three hours, on the hour.
  let ticks = "";
  for (const p of pts) {
    const d = new Date(p.t * 1000);
    if (d.getMinutes() !== 0 || d.getHours() % 3 !== 0) continue;
    ticks += `<text x="${x(p.t).toFixed(1)}" y="${h - 8}" text-anchor="middle"
                font-size="11" fill="var(--color-neutral-600)">${String(d.getHours()).padStart(2, "0")}</text>`;
  }

  const last = pts[pts.length - 1];
  const endLabel = (v, colour, dy) => v == null ? "" :
    `<text x="${w - pad.r + 6}" y="${(y(v) + dy).toFixed(1)}" font-size="12" font-weight="600"
       fill="${colour}" font-variant-numeric="tabular-nums">${v.toFixed(1)}</text>`;

  return `
    <div class="trend-head">
      <span class="trend-title">${T("trend")}</span>
      <span class="trend-key"><i style="background:${TREND.mean}"></i>${T("mean")}</span>
      <span class="trend-key"><i style="background:${TREND.gust}"></i>${T("gust")}</span>
      <span class="trend-read" id="trend-read"></span>
    </div>
    <svg viewBox="0 0 ${w} ${h}" class="trend-svg" role="img"
         aria-label="${T("trend")}, ${T("mean")} ${fmt(last.wind, 1)} m/s, ${T("gust")} ${fmt(last.gust, 1)} m/s">
      ${grid}${ticks}
      ${band ? `<path d="${band}" fill="${TREND.band}" opacity=".13"></path>` : ""}
      <path d="${trendPath(pts, "gust", x, y)}" fill="none" stroke="${TREND.gust}" stroke-width="2"
            stroke-linejoin="round" stroke-linecap="round"></path>
      <path d="${trendPath(pts, "wind", x, y)}" fill="none" stroke="${TREND.mean}" stroke-width="2"
            stroke-linejoin="round" stroke-linecap="round"></path>
      ${endLabel(last.gust, TREND.gust, -6)}${endLabel(last.wind, TREND.mean, 14)}
      <line id="trend-cross" x1="0" y1="${pad.t}" x2="0" y2="${h - pad.b}"
            stroke="var(--color-neutral-600)" stroke-width="1" opacity="0"></line>
      <rect x="${pad.l}" y="0" width="${w - pad.l - pad.r}" height="${h}" fill="transparent"
            id="trend-hit"></rect>
    </svg>
    <p class="note">${data.station.name} · ${T("footData")} ${data.attribution}</p>`;
}

async function loadMarineTrend(fmisid) {
  const host = $("#marine-trend");
  if (!host) return;
  try {
    const data = await jget(`/v1/marine-series?fmisid=${fmisid}&hours=12`);
    host.innerHTML = renderTrend(data);
    wireTrendHover(host, data);
  } catch (err) {
    host.innerHTML = `<p class="msg">${T("noTrend")}</p>`;
  }
}

/* Hover readout. An SVG line chart with no way to interrogate a point makes
   the reader guess at values between the gridlines. */
function wireTrendHover(host, data) {
  const svg = host.querySelector(".trend-svg");
  const hit = host.querySelector("#trend-hit");
  const cross = host.querySelector("#trend-cross");
  const read = host.querySelector("#trend-read");
  if (!svg || !hit || !read) return;
  const pts = (data.points || []).filter((p) => p.wind != null || p.gust != null);
  const t0 = pts[0].t, t1 = pts[pts.length - 1].t;
  const { w } = TREND, pad = { l: 34, r: 54 };

  function at(evt) {
    const box = svg.getBoundingClientRect();
    const sx = ((evt.clientX - box.left) / box.width) * w;      // client px -> viewBox units
    const frac = (sx - pad.l) / (w - pad.l - pad.r);
    const target = t0 + frac * (t1 - t0);
    let best = pts[0];
    for (const p of pts) if (Math.abs(p.t - target) < Math.abs(best.t - target)) best = p;
    return best;
  }
  function show(evt) {
    const p = at(evt);
    const px = pad.l + ((p.t - t0) / Math.max(1, t1 - t0)) * (w - pad.l - pad.r);
    cross.setAttribute("x1", px); cross.setAttribute("x2", px);
    cross.setAttribute("opacity", ".35");
    read.textContent = `${localHour(p.t)} · ${T("mean")} ${fmt(p.wind, 1)} · ${T("gust")} ${fmt(p.gust, 1)} m/s`;
  }
  function hide() { cross.setAttribute("opacity", "0"); read.textContent = ""; }
  hit.addEventListener("mousemove", show);
  hit.addEventListener("mouseleave", hide);
  hit.addEventListener("touchmove", (e) => { show(e.touches[0]); }, { passive: true });
  hit.addEventListener("touchend", hide);
}

function refresh() {
  // The app page does not show the data, so it should not fetch it — that
  // would be four upstream calls per visit for something nobody sees.
  if (!WEATHER_ONLY) { return; }
  const place = $("#place").value.trim() || "Tapiola";
  loadNow(place);
  loadForecast3(place);
  loadMarine($("#station").value, $("#buoy").value);
  loadMarineTrend($("#station").value);
  loadRoad(place);
  if (radarMap && $("#map-layer").value === "lightning") loadLightning();
}

/* Dark is the default look (2026-09-28, index.html's :root); this toggle is
   purely an opt-OUT into light, the reverse of weather.kavaleff.com's
   system-preference-first model. Remembered in localStorage; a fresh visit
   with nothing stored is dark. */
function initTheme() {
  const btn = $("#theme-toggle");
  if (!btn) return;
  let stored = null;
  try { stored = localStorage.getItem("fiw-site-theme"); } catch (_) {}
  const apply = (light) => {
    if (light) document.documentElement.setAttribute("data-theme", "light");
    else document.documentElement.removeAttribute("data-theme");
    btn.setAttribute("aria-pressed", String(!!light));
  };
  apply(stored === "light");
  btn.addEventListener("click", () => {
    const light = document.documentElement.getAttribute("data-theme") !== "light";
    try {
      if (light) localStorage.setItem("fiw-site-theme", "light");
      else localStorage.removeItem("fiw-site-theme");
    } catch (_) {}
    apply(light);
  });
}

(async function init() {
  initTheme();
  // The language control is wired first, before any network call or any
  // element that might not be on this page. It used to come last, after the
  // station pickers — and once those were stripped from the app page, the
  // picker setup threw on a null element and the listener was never attached,
  // so changing the language silently did nothing.
  const lang = $("#lang");
  if (lang) {
    lang.value = LANG;
    lang.addEventListener("change", (e) => {
      LANG = e.target.value;
      try { localStorage.setItem("fiw-lang", LANG); } catch (_) {}
      applyStrings();
      refresh();
    });
  }
  applyStrings();

  try {
    const meta = await jget("/v1/app");
    STORE_URL = meta.store_url || null;
    if (meta.weather_url) WEATHER_URL = meta.weather_url;
    if (meta.app_url) APP_URL = meta.app_url;
    renderCta();
  } catch (_) { STORE_URL = null; }

  // Only the weather page has the pickers, and only it needs the station list.
  const stationSel = $("#station");
  if (stationSel) {
    try {
      const reg = await jget("/v1/stations");
      // Grouped: coast and lakes are both "sea stations" here, but a reader
      // scanning 54 names wants to know which water they are looking at.
      const opt = (s) =>
        `<option value="${s.fmisid}"${s.fmisid === 100996 ? " selected" : ""}>${s.name}</option>`;
      stationSel.innerHTML =
        `<optgroup label="${T("coast")}">${reg.marine_stations.map(opt).join("")}</optgroup>` +
        `<optgroup label="${T("lakes")}">${(reg.lake_stations || []).map(opt).join("")}</optgroup>`;
      const buoy = $("#buoy");
      if (buoy) {
        buoy.innerHTML = `<option value="">${T("nearest")}</option>` + reg.wave_buoys
          .map((s) => `<option value="${s.fmisid}">${s.name}</option>`).join("");
      }
    } catch (_) { /* the panels show their own error */ }
    for (const id of ["#place", "#station", "#buoy"]) {
      const e = $(id);
      if (e) e.addEventListener("change", refresh);
    }
  }

  wireThumbnails();
  if (WEATHER_ONLY) initRadarMap();
  refresh();
  setInterval(refresh, 300000);   // matches the observation cache TTL
})();
