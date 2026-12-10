import Toybox.Lang;
import Toybox.System;

//! Glance captions.
//!
//! The glance process cannot reach `Rez` — loading a resource there fails with
//! "Could not access symbol 'Rez'". These few words are therefore held in code
//! rather than in strings.xml, so the glance stays translated. Everything
//! outside the glance uses resources as normal.
(:glance)
module Labels {

    function isFi() as Boolean {
        return System.getDeviceSettings().systemLanguage == System.LANGUAGE_FIN;
    }

    function isSv() as Boolean {
        return System.getDeviceSettings().systemLanguage == System.LANGUAGE_SWE;
    }

    function pick(en as String, fi as String, sv as String) as String {
        if (isFi()) { return fi; }
        if (isSv()) { return sv; }
        return en;
    }

    // Shortened from "Land temp"/"Maan lämpö"/"Landtemp" — Nico's call,
    // 2026-10-21: the glance column already clipped it to "Maan lämp",
    // which read oddly, and the slot the user picked already tells them
    // it's the land reading, not the sea one below it.
    function land() as String     { return pick("Temp", "Lämpö", "Temp"); }
    function landWind() as String { return pick("Land wind", "Tuuli maalla", "Vind land"); }
    function seaWind() as String  { return pick("Sea wind", "Merituuli", "Havsvind"); }
    function seaGust() as String  { return pick("Sea gust", "Puuska", "Havsby"); }
    function wave() as String     { return pick("Waves", "Aallot", "Vågor"); }
    function water() as String    { return pick("Water", "Vesi", "Vatten"); }

    //! Short warning names for the rotating chip and the glance caption (v1.3,
    //! roadmap C13). Held here, not in strings.xml, because the glance shows
    //! them too and can't reach Rez. FMI's CAP event codes, plus two of the
    //! app's own: `freezingRain` (derived from the forecast by the backend) and
    //! `blackIce`/`icyRoad` (the road-ice risk from /v1/road). Kept short —
    //! the chip is one line on a round screen.
    function warn(code as String) as String {
        if (code.equals("freezingRain"))      { return pick("Freezing rain", "Jäätävä sade", "Underkylt regn"); }
        if (code.equals("blackIce"))          { return pick("Black ice", "Mustaa jäätä", "Svart is"); }
        if (code.equals("icyRoad"))           { return pick("Icy road", "Liukas tie", "Halt väglag"); }
        if (code.equals("iceCoveredRoads"))   { return pick("Icy roads", "Jäiset tiet", "Isiga vägar"); }
        if (code.equals("pedestrianSafety"))  { return pick("Slippery paths", "Jalankulkusää", "Halka"); }
        if (code.equals("trafficWeather"))    { return pick("Traffic weather", "Liikennesää", "Trafikväder"); }
        if (code.equals("snowOrSleet"))       { return pick("Snowfall", "Lumisade", "Snöfall"); }
        if (code.equals("coldWeather"))       { return pick("Severe cold", "Pakkanen", "Köld"); }
        if (code.equals("wind"))              { return pick("Wind", "Tuuli", "Vind"); }
        if (code.equals("thunderstorm"))      { return pick("Thunder", "Ukkonen", "Åska"); }
        if (code.equals("rain"))              { return pick("Heavy rain", "Rankkasade", "Skyfall"); }
        if (code.equals("floodLevel"))        { return pick("Flood", "Tulva", "Översvämning"); }
        if (code.equals("forestFireWeather")) { return pick("Forest fire risk", "Metsäpalovaara", "Skogsbrandsrisk"); }
        if (code.equals("grassFireWeather"))  { return pick("Grass fire risk", "Ruohikkopalovaara", "Gräsbrandsrisk"); }
        if (code.equals("hotWeather"))        { return pick("Heat", "Helle", "Hetta"); }
        if (code.equals("uvNote"))            { return "UV"; }
        if (code.equals("seaWaterHeight"))    { return pick("Sea level", "Merenkorkeus", "Vattenstånd"); }
        return pick("Warning", "Varoitus", "Varning");
    }

    //! Glance names: the glance column holds ~10 characters, so the chip's
    //! names don't fit ("Mustaa jäätä" was clipped to "Mustaa"). Each entry
    //! is [name, fallback]: the glance uses the name when it fits and the
    //! one-word fallback when it doesn't. Finnish names are Nico's
    //! (2026-11-23: Jäistä, Jääsade, Tiesää, Lumisade, Pakkanen). Codes not listed use the chip name, word-clipped.
    function warnGlance(code as String) as Array<String>? {
        if (code.equals("blackIce"))          { return [pick("Ice", "Jäätä", "Is"), pick("Ice", "Jäätä", "Is")]; }
        if (code.equals("icyRoad") || code.equals("iceCoveredRoads")) {
            return [pick("Icy road", "Jäistä", "Halt väg"), pick("Icy", "Jäistä", "Halka")];
        }
        if (code.equals("freezingRain"))      { return [pick("Freezing rain", "Jääsade", "Underkylt regn"), pick("Freezing", "Jääsade", "Isregn")]; }
        if (code.equals("pedestrianSafety"))  { return [pick("Slippery", "Liukasta", "Halka"), pick("Slippery", "Liukasta", "Halka")]; }
        if (code.equals("trafficWeather"))    { return [pick("Traffic weather", "Tiesää", "Trafikväder"), pick("Traffic", "Tiesää", "Trafik")]; }
        if (code.equals("snowOrSleet"))       { return [pick("Snowfall", "Lumisade", "Snöfall"), pick("Snow", "Lumisade", "Snö")]; }
        if (code.equals("coldWeather"))       { return [pick("Severe cold", "Pakkanen", "Sträng köld"), pick("Cold", "Pakkanen", "Köld")]; }
        return null;
    }
}
