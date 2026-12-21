# Cosmos explorer

A static, zero-build 3D explorer of space in six levels: (1) the solar system at true scale with live ephemerides, (2) ~109k real nearby stars, (3) the Milky Way, (4) the Local Group, (5) the local universe, (6) the observable universe. Published with GitHub Pages from `main` (repo root = site root).

## Run it
- `python3 -m http.server 8000` in this folder, then open http://localhost:8000. Opening `index.html` via `file://` breaks `fetch()` of `data/`.
- No build, no package manager, no dependencies to install.

## Layout
- `index.html` — everything: CSS, DOM, and all JS in one `"use strict"` IIFE. Line ranges (approximate; grep for the `/* ---------- ... ---------- */` section markers):
  - CSS 6-120, DOM 122-200 (`#brand`, scale rail `#rail`, tools `#tools` with the Search and View popovers, time pill `#time`, `#card`, `#foot` with ruler and caveat chip, Sources `<dialog>`), three.js `<script>` 202-203
  - Vector helpers and orbit maths 211-233 (`kepler`, `orbitPoint`, `elemsAt`); level-1 body catalogue `B[]` 234-300
  - State, `gst`, Moon theory `moonPos` (Meeus ch.47), `compute` 301-334
  - three.js scene, textures, orbits, belts 335-389; labels (`placeLabels`, Key/All/None) 390-413; formatting 414-421
  - Card (compact rows + "More") 422-474, navigation and sunbeam 475-496
  - Controls 497-571: pointer and tap-to-pick, keyboard, rail, search, View menu, time pill, level headlines `HEAD` and caveat chips `CHIP`
  - Frame loop 572-599; levels 2-6 600-803; level engine 804-822 (`deepSelect`, `goLevel`, `renderDeepCard`); catalogue loading and startup 823-835
- `vendor/three.min.js` — three.js **r128** (UMD, global `THREE`). The page loads r128 from cdnjs first and falls back to this copy.
- `data/catalog.json` — `{stars:[129 named], galaxies:[713], globulars:[155]}`. Star fields: `n` name, `p` galactic xyz (ly), `d` distance (ly), `m` apparent mag, `M` abs mag, `sp` spectral type, `con` constellation, `lum` (visual luminosity, Sun=1), `bv` B−V.
- `data/stars.json` — `{pos, col}` base64-packed binary: float32 x,y,z,absmag per star + uint8 RGB. Decoded in `buildStars()`. There is no generator script yet (source: HYG v4.1, stars within 1,000 pc with measured distance).
- `tex/` — planet/moon textures (see Sources dialog for credits and licences).

## Invariants
- Level 1 is heliocentric **ecliptic** coordinates in AU (x,y in the plane, z north). Levels 2-6 are **galactic** (x toward the Galactic centre, z to the north galactic pole) in each level's `unitLy` (1, 1e3, 1e6, 1e6, 1e9).
- `t3(v)` is the only conversion to three.js's y-up frame: `(x, z, -y)`.
- Level 1 renders relative to `focus` (floating origin) in doubles before handing float32 to the GPU. Keep it that way, or true-scale views jitter.
- `pos` is the true position; `dpos` is the display position (differs when the "True scale" toggle is off).
- `window.__cosmos` is a debug/test seam (`compute`, `select`, `goLevel`, `cosmo`, `time` setter...). Don't remove it.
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
5. Browser console has no errors.

## Backlog
`docs/IMPROVEMENTS.md` holds the ranked findings from a five-reviewer audit (bugs, foundations, features).
