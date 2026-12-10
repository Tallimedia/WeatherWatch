import Toybox.Lang;
import Toybox.System;

//! The Land page's warnings, merged and in priority order (v1.3, roadmap C13 +
//! C22): the backend's compact FMI list (Api.land "wC"/"wS", already sorted:
//! freezing rain first, then FMI's land warnings) with the road-ice risk from
//! /v1/road slotted in second, right after freezing rain (Nico, 2026-11-22).
//!
//! Several warnings share the one chip slot and take turns, one second each
//! (`current()`); PageView runs a redraw timer only while `count() > 1`.
(:glance)
module Warnings {

    const ROTATE_MS = 1000;

    //! `[[code, severity 0-3], …]`, highest priority first.
    function list() as Array {
        var out = [];
        var codes = Api.v(Api.land, "wC");
        var sevs = Api.v(Api.land, "wS");
        var road = roadIce();
        var roadDone = road == null;
        if (codes instanceof Array && sevs instanceof Array) {
            for (var i = 0; i < codes.size() && i < sevs.size(); i += 1) {
                if (!roadDone && !"freezingRain".equals(codes[i])) {
                    out.add(road);
                    roadDone = true;
                }
                out.add([codes[i], sevs[i]]);
            }
        }
        if (!roadDone) { out.add(road); }
        return out;
    }

    //! The road-ice risk as a warning, or null below "moderate".
    function roadIce() as Array? {
        var level = Api.v(Api.road, "level");
        if (level == null) { return null; }
        if (level.equals("high")) { return ["blackIce", 2]; }
        if (level.equals("moderate")) { return ["icyRoad", 1]; }
        return null;
    }

    function count() as Number { return list().size(); }

    //! Which of `n` warnings is on screen right now, rotating once a second.
    function index(n as Number) as Number {
        return (System.getTimer() / ROTATE_MS) % n;
    }

    //! The warning to show right now, or null.
    function current() as Array? {
        var all = list();
        if (all.size() == 0) { return null; }
        return all[index(all.size())];
    }

    //! Severe/Extreme in red, everything else in orange — the same mapping the
    //! Sea page has always used for marine warnings.
    function colour(sev as Number) as Number {
        return sev >= 2 ? Theme.HOT : Theme.OVER;
    }

    //! Ice-type warnings get the snowflake icon on MIP, the rest the triangle.
    function isIce(code as String) as Boolean {
        return code.equals("blackIce") || code.equals("icyRoad")
            || code.equals("iceCoveredRoads") || code.equals("freezingRain");
    }
}
