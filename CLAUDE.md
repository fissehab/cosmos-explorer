# Cosmos explorer

A static, zero-build 3D explorer of space in six levels: (1) the solar system at true scale with live ephemerides, (2) ~109k real nearby stars, (3) the Milky Way, (4) the Local Group, (5) the local universe, (6) the observable universe. Published with GitHub Pages from `main` (repo root = site root).

## Run it
- `python3 -m http.server 8000` in this folder, then open http://localhost:8000. Opening `index.html` via `file://` breaks `fetch()` of `data/`.
- No build, no package manager, no dependencies to install.

## Layout
- `index.html` — everything: CSS, DOM, and all JS in one `"use strict"` IIFE. Line ranges (approximate; re-check with grep for the `/* ---------- ... ---------- */` section markers):
  - CSS 7-82, DOM + Sources `<dialog>` 84-149, three.js `<script>` 151-152
  - Vector helpers and orbit maths 159-181 (`kepler`, `orbitPoint`, `elemsAt`)
  - Level-1 body catalogue `B[]` 182-248, state 249-272 (`gst`, `moonAngle`, `compute`)
  - three.js scene, textures, orbits, belts 273-323; labels 324-346; formatting 347-353
  - Card 354-399, navigation and sunbeam 400-421, controls 422-450, frame loop 451-476
  - Levels 2-6 477-680 (`mkLevel`, `addObj`, per-level builders, `cosmo()` for level 6)
  - Level engine 681-698 (`deepSelect`, `goLevel`, `renderDeepCard`), catalogue loading + startup 699-711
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

## Conventions
- Match the existing dense style. No frameworks, no bundler, no new network dependencies.
- Don't upgrade three.js past r128 casually: r160+ drops the UMD build, and `outputEncoding`/`sRGBEncoding` and the legacy light units change.
- Free GPU resources (`geometry.dispose()`, `material.dispose()`) when rebuilding scene objects.
- Pluto/Charon textures are CC BY-NC-SA (non-commercial). HYG-derived `stars.json` is CC BY-SA.

## Testing
No automated tests yet. Manual checklist before pushing:
1. Each of the six levels loads; zoom out across every level boundary and back in.
2. Level 1: True scale toggle, Orbits, Labels, time rates, Today, Ride a sunbeam, size comparison.
3. Select objects from the list and by clicking labels in each level.
4. Phone width (<760px): nav strip and card sheet don't overlap.
5. Browser console has no errors.

## Backlog
`docs/IMPROVEMENTS.md` holds the ranked findings from a five-reviewer audit (bugs, foundations, features).
