# Cosmos explorer

A static, zero-build 3D explorer of space in six levels: (1) the solar system at true scale with live ephemerides, (2) ~109k real nearby stars, (3) the Milky Way, (4) the Local Group, (5) the local universe, (6) the observable universe. Published with GitHub Pages from `main` (repo root = site root).

## Run it
- `python3 -m http.server 8000` in this folder, then open http://localhost:8000. Opening `index.html` via `file://` breaks `fetch()` of `data/`.
- No build, no package manager, no dependencies to install.

## Layout
- `index.html` — everything: CSS, DOM, and all JS in one `"use strict"` IIFE. Line ranges (approximate; grep for the `/* ---------- ... ---------- */` section markers):
  - CSS 6-134, DOM 136-246 (`#brand`, scale rail `#rail`, tools `#tools` with the Play, Search and View popovers, time pill `#time` with the date-picker button, `#card`, caption bar `#cap`, `#foot` with ruler, caveat chip and −/+ zoom, Sources `<dialog>`), three.js `<script>` 248-249
  - Vector helpers and orbit maths 260-282 (`kepler`, `orbitPoint`, `elemsAt`); level-1 body catalogue `B[]` 283-349
  - State, `gst`, Moon theory `moonPos` (Meeus ch.47) and `moonNode` (tilted orbit ring), `compute` 350-387
  - three.js scene, textures, orbits, belts 388-442; labels (`placeLabels`, Key/All/None) 443-466; formatting 467-474
  - Card (compact rows, "You here", "More" with "Getting there") 475-530, navigation and sunbeam 531-552
  - Controls 553-631: pointer and tap-to-pick, keyboard, rail, popovers (`POPS`), search, View menu and `setCompressed`, time pill, level headlines `HEAD` and caveat chips `CHIP`
  - Frame loop 632-660; levels 2-6 661-864; level engine 865-883 (`deepSelect`, `goLevel`, `renderDeepCard`)
  - Play 884-1087: `ready` promise, `store` (one localStorage key `cosmos.v1`), speech, card rows `youRows`/`travelRows`, `birthday()`, the scripts `TOUR`/`G_*`/`FIND`/`ACT`, the step engine (`goTo`, `playStart`, `show`, `playExit`, `onPick`), Play popover, deep links (`linkHere`/`applyHash`), date picker
  - Catalogue loading and startup 1088-1109
- `vendor/three.min.js` — three.js **r128** (UMD, global `THREE`). The page loads r128 from cdnjs first and falls back to this copy.
- `data/catalog.json` — `{stars:[129 named], galaxies:[713], globulars:[155]}`. Star fields: `n` name, `p` galactic xyz (ly), `d` distance (ly), `m` apparent mag, `M` abs mag, `sp` spectral type, `con` constellation, `lum` (visual luminosity, Sun=1), `bv` B−V.
- `data/stars.json` — `{pos, col}` base64-packed binary: float32 x,y,z,absmag per star + uint8 RGB. Decoded in `buildStars()`. There is no generator script yet (source: HYG v4.1, stars within 1,000 pc with measured distance).
- `tex/` — planet/moon textures (see Sources dialog for credits and licences).

## Invariants
- Level 1 is heliocentric **ecliptic** coordinates in AU (x,y in the plane, z north). Levels 2-6 are **galactic** (x toward the Galactic centre, z to the north galactic pole) in each level's `unitLy` (1, 1e3, 1e6, 1e6, 1e9).
- `t3(v)` is the only conversion to three.js's y-up frame: `(x, z, -y)`.
- Level 1 renders relative to `focus` (floating origin) in doubles before handing float32 to the GPU. Keep it that way, or true-scale views jitter.
- `pos` is the true position; `dpos` is the display position (differs when the "True scale" toggle is off).
- `window.__cosmos` is a debug/test seam (`compute`, `select`, `goLevel`, `cosmo`, `time` setter, and for Play: `ready`, `play`, `tour(n)`, `answer(j)`, `next`, `exit`, `playState`, `birthday(age)`, `hash`, `moonNode`, `copy()`). Don't remove it.
- Line 1 (light `color-scheme` preamble) and the `claude:*` meta tags come from the original artifact host. Leave them alone.

## Content rules (the point of the project is honesty)
- Every object carries an imagery/data `tag` (photo `PH`, radar `RA`, illustration `IL`, data `DA`), plus `how` ("How we know") and `unk` ("Still unknown") text where it has a card.
- Mark anything approximate as approximate. Dated facts (moon counts, records, spacecraft distances) carry their date.
- When data or sources change, update the **Sources** dialog in the same change.
- Don't hard-code the current year; derive it from `simMs` / `Date`.

## UI principles (agreed in the 2026-12 design review)
- Scene first, text on demand: with nothing selected, the 3D view gets at least 85% of the screen. The card opens only when the user picks something; detail sits behind "More".
- The level and the way back are always visible (the scale rail; a level pill on phones).
- Honesty is layered, not deleted: the provenance tag on every card, a caveat chip per level, the full sentence one tap or hover away.
- Phones (<= 760px): the card is a bottom sheet, and `--sheet` (set by a ResizeObserver) lifts the time pill and footer above it.

## Play rules (agreed in the 2026-12 panel; full spec in `docs/PLAY-SPEC.md`)
- Captions: one idea, at most 15 words a sentence and 25 a caption, no "!", never "Wrong", "about" for anything approximate. Numbers come from live data wherever the app has them. `__cosmos.copy()` returns every caption so a lint can check them.
- No points, streaks, counts, badges or timers. Nothing advances on its own.
- Privacy: ask for age as a number only. Keep it in `cosmos.v1` on the device, never in the URL. Jump height, never weight.
- Every activity exits with Esc or ✕ and restores level, selection, camera, time, rate and scale.
- The engine moves the camera only through `goTo` (with `driving=true`). Never `deepSelect` a zone object or an object from another level.

## Conventions
- Match the existing dense style. No frameworks, no bundler, no new network dependencies.
- Don't upgrade three.js past r128 casually: r160+ drops the UMD build, and `outputEncoding`/`sRGBEncoding` and the legacy light units change.
- Free GPU resources (`geometry.dispose()`, `material.dispose()`) when rebuilding scene objects.
- Pluto/Charon textures are CC BY-NC-SA (non-commercial). HYG-derived `stars.json` is CC BY-SA.

## Testing
No automated tests yet. Manual checklist before pushing:
1. Each of the six levels loads; zoom out across every level boundary and back in.
2. Level 1: View menu (True scale, Orbits, Labels Key/All/None), time pill (slower/backwards, pause, faster, Today), Ride a sunbeam (Sun or Earth card), Compare.
3. Select objects by tapping the scene, clicking labels, the Search list, and searching across levels (for example "andro").
4. Phone width (<760px): the rail pill opens the levels; the card sheet doesn't cover the time pill or the ruler.
5. Play: run Journey out to the end (Finish keeps level 6) and press Esc midway (everything restored); answer a guess; find a mission; enter an age and open a planet card; Light-birthday star; Copy link and open it.
6. Browser console has no errors.

## Backlog
`docs/IMPROVEMENTS.md` holds the ranked findings from a five-reviewer audit (bugs, foundations, features).
