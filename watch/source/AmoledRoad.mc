import Toybox.Graphics;
import Toybox.Lang;
import Toybox.WatchUi;

//! AMOLED Road page (v1.3, roadmap C16) — opt-in via Config.showRoad(). The
//! nearest FMI road station from /v1/road, which Land already fetches for its
//! ice warning, so this page costs no extra request:
//!
//!   title + the shared warning chip
//!   road surface temperature (hero, on Land's temperature gauge)
//!   air temperature
//!   the station's own condition text (FMI, already in the user's language)
//!   footer: station · age
//!
//! The 2/4/6/12 h outlook row was built and dropped after the first
//! simulator look (Nico, 2026-11-23): not needed, and its one-decimal
//! temperatures ran into each other.
//!
//! Reuses AmoledLand's scaling and drawing helpers rather than copying them.
(:amoledTheme)
module AmoledRoad {

    var _roadBmp = null;

    function roadBmp() as WatchUi.BitmapResource {
        if (_roadBmp == null) { _roadBmp = WatchUi.loadResource(Rez.Drawables.IconRoadSurfaceBitmap); }
        return _roadBmp;
    }

    function draw(dc as Graphics.Dc, pageIndex as Number, pageCount as Number) as Void {
        var w = dc.getWidth();
        var cx = w / 2.0;
        var cy = dc.getHeight() / 2.0;
        var s = w / 480.0;

        dc.setColor(Theme.INK, Theme.BG);
        dc.clear();
        AmoledLand.rim(dc, cx, cy, s);
        var titleBottom = AmoledLand.title(dc, cx, cy, s, Pages.res(Rez.Strings.PageRoad));

        var r = Api.road;
        var rt = Api.v(r, "rTemp");
        if (r == null || rt == null) {
            if (!Pages.loading(dc, Api.roadState)) {
                dc.setColor(Theme.DIM, Graphics.COLOR_TRANSPARENT);
                dc.drawText(cx.toNumber(), cy.toNumber(), Graphics.FONT_XTINY,
                    Pages.res(Rez.Strings.NoRoadStation),
                    Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
            }
            Pages.drawPager(dc, pageIndex, pageCount);
            return;
        }

        AmoledLand.arcGauge(dc, cx, cy, s, rt);
        AmoledLand.warningChip(dc, cx, s, titleBottom);

        var readingTop = AmoledLand.SY(cy, s, 128);
        var readingH = dc.getFontHeight(Graphics.FONT_NUMBER_MILD);
        dc.setColor(Theme.tempColour(rt), Graphics.COLOR_TRANSPARENT);
        dc.drawText(AmoledLand.SX(cx, s, 240), readingTop, Graphics.FONT_NUMBER_MILD,
            Fmt.tempValue(rt) + "°", Graphics.TEXT_JUSTIFY_CENTER);
        var iconH = (readingH * 0.55).toNumber();
        AmoledLand.bmpAt(dc, roadBmp(), AmoledLand.SX(cx, s, 92), readingTop + (readingH - iconH) / 2, iconH);
        var y = readingTop + readingH + AmoledLand.SZ(s, 2);

        var rowH = dc.getFontHeight(Graphics.FONT_XTINY);
        var at = Api.v(r, "aTemp");
        // Same as the Sea page's air row — thermometer + "Air 1.0 °C" (Nico,
        // 2026-11-23: the two pages should match).
        if (at != null) {
            var airText = Pages.res(Rez.Strings.AirTemp) + " " + Fmt.temp(at);
            var airIconH = (rowH * 0.85).toNumber();
            var airTw = dc.getTextWidthInPixels(airText, Graphics.FONT_XTINY);
            var tb = AmoledLand.tempBmp();
            var airIconW = (airIconH * tb.getWidth() / tb.getHeight()).toNumber();
            var airLeft = AmoledLand.SX(cx, s, 240) - (airIconW + AmoledLand.SZ(s, 6) + airTw) / 2;
            dc.drawScaledBitmap(airLeft, y, airIconW, airIconH, tb);
            dc.setColor(Theme.DIM, Graphics.COLOR_TRANSPARENT);
            dc.drawText(airLeft + airIconW + AmoledLand.SZ(s, 6), y, Graphics.FONT_XTINY, airText,
                Graphics.TEXT_JUSTIFY_LEFT);
        }
        y += rowH + AmoledLand.SZ(s, 4);

        // The station's own reading of the surface, in the user's language
        // (FMI). Coloured by the ice risk so "slippery" doesn't read as calm.
        var cond = Api.v(r, "rCond");
        if (cond != null) {
            var level = Api.v(r, "level");
            var colour = Theme.DIM;
            if (level != null && level.equals("high")) { colour = Theme.HOT; }
            else if (level != null && level.equals("moderate")) { colour = Theme.OVER; }
            dc.setColor(colour, Graphics.COLOR_TRANSPARENT);
            dc.drawText(AmoledLand.SX(cx, s, 240), y, Graphics.FONT_XTINY,
                Pages.fit(dc, cond, Graphics.FONT_XTINY, AmoledLand.SZ(s, 330)), Graphics.TEXT_JUSTIFY_CENTER);
        }
        y += rowH + AmoledLand.SZ(s, 8);

        dc.setColor(Theme.FAINT, Graphics.COLOR_TRANSPARENT);
        dc.drawLine(AmoledLand.SX(cx, s, 90), y, AmoledLand.SX(cx, s, 390), y);
        y += AmoledLand.SZ(s, 8);

        // Station name on its own row, then the age (Nico, 2026-11-23): shared
        // with the age on one footer line it was cut to "Hki La…"; here it has
        // the screen's full width, freed by dropping the outlook row.
        var name = Pages.roadStationName(Api.v(r, "rName"));
        if (name != null) {
            dc.setColor(Theme.DIM, Graphics.COLOR_TRANSPARENT);
            dc.drawText(AmoledLand.SX(cx, s, 240), y, Graphics.FONT_XTINY,
                Pages.fit(dc, name, Graphics.FONT_XTINY, AmoledLand.SZ(s, 330)), Graphics.TEXT_JUSTIFY_CENTER);
            y += rowH;
        }
        dc.setColor(Theme.FAINT, Graphics.COLOR_TRANSPARENT);
        dc.drawText(AmoledLand.SX(cx, s, 240), y, Graphics.FONT_XTINY, Fmt.age(Api.v(r, "rAt")),
            Graphics.TEXT_JUSTIFY_CENTER);

        Pages.drawPager(dc, pageIndex, pageCount);
    }
}
