# Releases

**Everything shippable lives here.** Not the Desktop, not a temp folder — one
place, so there is never a question of which file is current.

**Only the current release's files sit at this top level.** Every previous
release's `.iq`/`.prg`/`-settings.json` moves to `archive/` the moment a new
one lands here — `git mv`, not delete, so history is still there if an old
build is ever needed again, but a listing of this folder never makes you
guess which file is the one to upload today.

| File | What |
|---|---|
| `FIWeatherWatch-v1.3.0.iq` | the store upload |
| `FIWeatherWatch-v<version>.prg` | sideload, when built — copy to `GARMIN/APPS/` |
| `FIWeatherWatch-v<version>-settings.json` | its settings — copy to `GARMIN/APPS/SETTINGS/` |
| `hero-1440x720.png` / `-fi` | store banner, English / Finnish |
| `cover-500x500.png` / `-fi` | store tile, English / Finnish |
| `screenshots/` | the store gallery, framed in the device — 5 images max, one Finnish set since v1.3.0 (`1-land` … `5-waves`) |
| `archive/` | every superseded release — nothing current lives here |

**Binaries (`.iq`/`.prg`/`-settings.json`) are gitignored as of 2026-10-27** —
found during a public-repo audit that this `tallimedia` remote is public, and
a public repo handing out the installable app bypasses the Connect IQ Store
entirely (no review visibility, no install tracking, and it defeats any
future paid unlock). `build-release.sh` still writes them here locally for
upload exactly as before; they're just not tracked in git anymore. Pre-cutoff
versions remain in the private `origin` remote's git history. If a from-
scratch clone ever needs an old binary back, pull it from `origin`'s history
or rebuild from the matching source tag — don't re-add it to `dist/` here.

The listing copy is in [`../watch/store-listing.md`](../watch/store-listing.md).

`watch/bin/` follows the same rule but is gitignored (it's raw build output,
not a release) — the current build's files sit at its top level, everything
older is in `watch/bin/archive/`.

`.prg` files are built for `fenix847mm`, which covers quatix 8 — the two are
API-identical and quatix has no separate simulator profile.

## Screenshots

Captured from the simulator, framed by `Screenshots/frame.py` in whichever
device they came from, and kept under the store's 300 kB limit.

They carry no version number: the build number lives on the About page only, so
the artwork does not expire with each release. That was not true before v1.0.0.

## Per-tester builds

Defaults are compiled in, so a build for someone else means editing
`watch/resources/settings/properties.xml`, building, and **putting it back**:

```bash
cp watch/resources/settings/properties.xml /tmp/properties.orig.xml
# edit landPlace / seaStation / seaBuoy
cd watch && monkeyc -d fenix847mm -o bin/fiweatherwatch-<ver>-<who>-fenix847mm.prg \
  -f monkey.jungle -y ~/.garmin-ciq/developer_key.der -w
cp /tmp/properties.orig.xml resources/settings/properties.xml
```

Check the defaults landed before sending — the generated `*-settings.json` lists
them. A build whose defaults silently stayed at Helsinki looks fine until the
tester opens it.
