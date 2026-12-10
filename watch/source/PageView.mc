import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.Timer;
import Toybox.WatchUi;

//! One view that renders whichever page is active.
//!
//! A single view with an index, rather than three pushed views: it keeps the
//! memory footprint flat and makes page order a one-line change (RESEARCH.md
//! §17) instead of a navigation-stack rewrite.
class PageView extends WatchUi.View {

    hidden var _page as Number = 0;

    //! Redraws once a second while 2+ warnings take turns in the chip (v1.3,
    //! roadmap C22). Never runs otherwise — no wasted redraws, no battery cost
    //! on a quiet day.
    hidden var _rotate as Timer.Timer? = null;

    function initialize() {
        View.initialize();
        _page = 0;
    }

    // Page ids: 0 Land, 1 Sea, 2 Waves, 3 About, 4 Forecast, 5 Road.
    // Fixed order with every page switchable on/off (v1.3, roadmap C15) —
    // Garmin Connect Mobile can't reorder, so only Land- or Sea-first is a
    // choice. Forecast and Road ride with Land ("the Land story"); About is
    // always last and always there, so the list is never empty.
    function order() as Array<Number> {
        var land = [];
        if (Config.showLand()) { land.add(0); }
        if (Config.showForecast()) { land.add(4); }
        if (Config.showRoad()) { land.add(5); }
        var sea = [];
        if (Config.showSea()) { sea.add(1); }
        if (Config.showWaves()) { sea.add(2); }
        var out = Config.seaFirst() ? sea.addAll(land) : land.addAll(sea);
        out.add(3);
        return out;
    }

    function pageCount() as Number { return order().size(); }

    function next() as Void { _page = (_page + 1) % pageCount(); WatchUi.requestUpdate(); }
    function prev() as Void { _page = (_page + pageCount() - 1) % pageCount(); WatchUi.requestUpdate(); }

    //! Maps the carousel position to a page. The modulo also keeps a stale
    //! index valid after a settings change turned pages off.
    hidden function pageAt(index as Number) as Number {
        var o = order();
        return o[index % o.size()];
    }

    function onShow() as Void {
        Api.refreshAll();
    }

    function onHide() as Void {
        stopRotate();
    }

    hidden function manageRotate(which as Number) as Void {
        var needed = (which == 0 || which == 5) && Warnings.count() > 1;
        if (needed && _rotate == null) {
            _rotate = new Timer.Timer();
            _rotate.start(method(:onRotate), Warnings.ROTATE_MS, true);
        } else if (!needed) {
            stopRotate();
        }
    }

    hidden function stopRotate() as Void {
        if (_rotate != null) { _rotate.stop(); _rotate = null; }
    }

    function onRotate() as Void {
        WatchUi.requestUpdate();
    }

    function onUpdate(dc as Graphics.Dc) as Void {
        // API 3.2.0, below this app's own 3.4.0 floor — safe on every
        // supported device. Smooths every hand-drawn icon in Icons.mc
        // (polygons/circles/rectangles), off by default otherwise.
        // FI-WEATHER-ROADMAP.md C5s.
        if (dc has :setAntiAlias) { dc.setAntiAlias(true); }
        var which = pageAt(_page);
        drawPage(dc, which);
        manageRotate(which);
    }

    // Device-tier split (C5s): drawPage() is defined twice, each tagged for
    // exactly one tier, same pattern as FILiigaWatch/Theme.mc's colour/mono
    // split. monkey.jungle's excludeAnnotations means only one definition
    // ever survives compilation per device, so neither tier's build ever
    // references the other tier's symbols (AmoledX.mc modules are
    // themselves :amoledTheme-tagged, and Pages.mc's drawLand/drawSea/
    // drawBuoy/drawForecast/drawAbout are :mipTheme-tagged) — this function
    // is the only place the choice is made.

    //! AmoledX.mc modules draw their own clear()/drawPager(), so each
    //! branch returns early rather than falling through to a shared one.
    (:amoledTheme)
    hidden function drawPage(dc as Graphics.Dc, which as Number) as Void {
        if (which == 0) { AmoledLand.draw(dc, _page, pageCount()); return; }
        if (which == 1) { AmoledSea.draw(dc, _page, pageCount()); return; }
        if (which == 2) { AmoledWaves.draw(dc, _page, pageCount()); return; }
        if (which == 4) { AmoledForecast.draw(dc, _page, pageCount()); return; }
        if (which == 5) { AmoledRoad.draw(dc, _page, pageCount()); return; }
        AmoledAbout.draw(dc, _page, pageCount());
    }

    (:mipTheme)
    hidden function drawPage(dc as Graphics.Dc, which as Number) as Void {
        dc.setColor(Theme.INK, Theme.BG);
        dc.clear();
        if (which == 0) { Pages.drawLand(dc); }
        else if (which == 1) { Pages.drawSea(dc); }
        else if (which == 2) { Pages.drawBuoy(dc); }
        else if (which == 4) { Pages.drawForecast(dc); }
        else if (which == 5) { Pages.drawRoad(dc); }
        else { Pages.drawAbout(dc); }
        Pages.drawPager(dc, _page, pageCount());
    }
}

//! Swipe up/down and the up/down buttons move between pages.
class PageDelegate extends WatchUi.BehaviorDelegate {
    hidden var _view as PageView;

    function initialize(view as PageView) {
        BehaviorDelegate.initialize();
        _view = view;
    }

    function onNextPage() as Boolean { _view.next(); return true; }
    function onPreviousPage() as Boolean { _view.prev(); return true; }

    function onSelect() as Boolean {
        Api.refreshNow();
        WatchUi.requestUpdate();
        return true;
    }
}
