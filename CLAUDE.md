# Cosmos explorer

A static, zero-build 3D explorer of space in six levels: (1) the solar system at true scale with live ephemerides, (2) ~109k real nearby stars, (3) the Milky Way, (4) the Local Group, (5) the local universe, (6) the observable universe. Published with GitHub Pages from `main` (repo root = site root).

## Run it
- `python3 -m http.server 8000` in this folder, then open http://localhost:8000. Opening `index.html` via `file://` breaks `fetch()` of `data/`.
- No build, no package manager, no dependencies to install.

## Layout
- `index.html` — everything: CSS, DOM, and all JS in one `"use strict"` IIFE. Line ranges (approximate; grep for the `/* ---------- ... ---------- */` section markers):
  - CSS 6-188 (layout blocks: touch targets, compact chrome, portrait phones, tablets in portrait, short screens, narrow screens, narrow portrait phones with the 2×2 view buttons), DOM 189-336 (`#brand`, scale rail `#rail`, tools `#tools` with the Play, Search and View popovers, time pill `#time` with the date-picker button, `#card`, caption bar `#cap`, `#foot` with ruler, caveat chip and the view controls `#zoomer` (⌖ Reset/compass `#zHome`, `#zPad` opening the Turn/Move arrow pad `#pad`, −/+), Sources `<dialog>` with "How to move"), three.js `<script>` 314-315
  - Vector helpers and orbit maths 349-371 (`kepler`, `orbitPoint`, `elemsAt`); level-1 body catalogue `B[]` 372-490 (planets, moons, dwarf planets, `kind:"small"` asteroids and the comet, spacecraft)
  - State, `gst`, Moon theory `moonPos` (Meeus ch.47) and `moonNode`, `compute`, `craftPos` (Horizons table and orbital elements) 491-550
  - three.js scene, textures, night lights 551-584; models (`loadModel`/`attachModel`/`craftPose`) 585-625; orbits, heliosphere, spacecraft trails, belts to 673; labels 674-698; formatting 699-708
  - Card 709-764, navigation and sunbeam 765-791; controls 792-967 (pointer, pinch-or-move, wheel, Safari gestures, `zoom`, `pan`/`panOff`, Turn/Move pad, `resetView` and `compassTick`, `camTick` coast, keyboard; then rail, popovers, search with aliases and the Myths list, View menu, time pill, `HEAD`, `CHIP`); frame loop 968-1004
  - Levels 2-4 1005-1127; imagery, nebula photos and 3D models for levels 1-4 (Gaia sky, `attachDeep` with `cutBase`, `attachPhoto`, Milky Way map, galaxy discs, Radcliffe Wave) 1128-1222; level 5 with 2MRS galaxies 1223-1275; level 6 with the CMB map (`showCmb`, off by default; the wireframe edge shows instead) and quasars 1276-1337
  - Figures and stories 1338-1460 (`buildFigures`, zodiac `sunLon`/`zodAt`/`zodDates`, `mythHtml`, `loadMyths`, `buildExo`/`loadExo`, `buildArms`); constellation art 1461-1506 (`artBuild`, `artTick`, `setArt`, `artShow`, `FIGS_HOW`); level engine 1507-1531
  - Play 1532-1768 (`TOUR`, `STORIES`, `ACT`; read-aloud `pickVoice`/`voiceScore`, `forEar`, `earChunks`, `speakNow` near 1540); catalogue loading and startup 1769-end
- `vendor/three.min.js` — three.js **r128** (UMD, global `THREE`). The page loads r128 from cdnjs first and falls back to this copy.
- `data/catalog.json` — `{stars:[129 named], galaxies:[713], globulars:[155]}`. Star fields: `n` name, `p` galactic xyz (ly), `d` distance (ly), `m` apparent mag, `M` abs mag, `sp` spectral type, `con` constellation, `lum` (visual luminosity, Sun=1), `bv` B−V.
- `data/stars.json` — `{pos, col}` base64-packed binary: float32 x,y,z,absmag per star + uint8 RGB. Decoded in `buildStars()`. Built by `tools/build_catalog.py` from HYG v4.1 (stars within 1,000 pc with measured distance, HYG order; colour = blackbody colour from B−V via `tools/star_color_lut.json`, Sun white).
- `tex/` — textures (see Sources dialog for credits and licences): planets and moons, `sun.jpg` (SDO/STEREO 30.4 nm, real data), `moon.jpg` + `moon_bump.jpg` (LRO, no baked shading), `earth_night.jpg`, `sky_gaia_4k/2k.jpg` (Gaia sky, galactic equirectangular, l increasing to the left), `milky_way_gaia.jpg` (face-on, an illustration), `m31.jpg`/`m33.jpg`/`lmc.jpg` (deprojected onto each disc), `smc.jpg`, `cmb_wmap.jpg` (galactic, l increasing to the right; drops onto a SphereGeometry with no rotation). Deep-level textures load the first time their level is shown (`lazyMap`).
- `models/` — glTF models, loaded on demand (`loadModel`, `attachModel` for level 1, `attachDeep` for levels 2-3). Level-1 small-body models are in km with +Y the spin pole and +X the prime meridian (they go inside the unit sphere `b.mesh`, scaled by `1/b.r`). Spacecraft models are in metres (`model:{f,m,ax}`: file, size in m, the axis aimed at Earth, or `sun:1` for away from the Sun). The NASA spacecraft GLBs need Draco: `vendor/GLTFLoader.js`, `vendor/DRACOLoader.js` and `vendor/draco/` (all three.js r128), injected the first time a model is needed.
- `data/craft_paths.json` — JPL Horizons heliocentric ecliptic positions (AU) every 30 days per craft; `craftPos()` interpolates, and extrapolates from each craft's 21 Dec 2026 state vector outside the table. `data/galaxies_2mrs.json` (level 5) and `data/quasars.json` (level 6) are base64 Int16 xyz × `q`, loaded when their level is first shown.
- `data/craft_orbits.json` — Horizons osculating elements, thinned, per craft (`craft.orb`); `orbRow`/`orbRel` propagate the nearest earlier row. Built by `tools/build_craft_orbits.py`. Craft patterns in `B[]`: `craft.orb` (elements; `cen` for Juno around Jupiter), `craft.leo` (Earth orbit: height, tilt, node, period), `craft.moon` (fixed site on the Moon, model mounted on the Moon's mesh with `model.on`).
- `data/figures.json` — constellation (`con`, Ptolemy's 48 with Argo whole, plus Crux) and asterism (`ast`) stick figures as index pairs into `stars` (`[name,x,y,z,d,m]`, galactic ly), clusters (`clu`), and the ecliptic's constellation crossings (`zod`, J2000 longitudes). Each figure's `rel` sentence says whether its stars move together, computed in `tools/build_figures.py` (plus a short list of published memberships in `KNOWN`).
- `data/myths.json` — name origins and stories: `b` (level-1 bodies by id), `s` (stars by name), `c` (constellations, asterisms, clusters by key). Each entry has `culture`, `story`/`nameOrigin`, `sources` and `confidence`; loaded on first need (`loadMyths`). Objects find theirs through `mk` ("s:Name"/"c:Key") or the body id.
- `data/constellations.json` — from Stellarium's western `index.json`, built by `tools/build_catalog.py`: `art` (figure → illustration file, size, three anchors `[px, py, star index in stars.json]`), `hip` (Hipparcos number → star index, for every star the lines and anchors use), `skipped` (figures with no picture: Serpens, which shows Ophiuchus's). `tex/constellations/` holds the 48 illustrations (Johan Meuris, Free Art License), copied unchanged, with a README giving the credit and licence.
- `data/exo_notable.json` (systems with planet tables, merged into level-2 stars) and `data/exo_hosts.json` (3,922 host points, loaded when "Planet hosts" is first switched on): NASA Exoplanet Archive, 21 Dec 2026.
- `course/` — the course "How We Know the Cosmos" (static pages, no build): `index.html` (course home, generated from the LESSONS list), one HTML file per lesson named by its slug, `glossary.html` (built by `tools/course_glossary.py` from `course/terms/*.json`), `course.css` (the design system), `course.js` (the `LESSONS` array, the contents column, "Mark as read" progress in localStorage `cosmos.course.v1`, and read-aloud: a Listen button under each title and a player bar with back, pause, skip, speed and stop; same voice ranking and ear-tidying as the app, extended for course notation; it reads headings, text, callouts, captions, equations by their aria-label and check questions, never answers, sources, tables or SVG; test hook `COURSE.reader`), `img/` (WebP screenshots of the app and the per-writer manifests `shots-W*.json`). The lesson skeleton is `docs/course-template.html`.
- `tools/` — the builders above. Their inputs (HYG CSV, Stellarium index.json, d3-celestial bounds, Horizons element files) are downloaded by hand; each script's docstring says from where.

## Links into the app (`applyHash`, read once at load; no hashchange listener)
- `#l=<1-6>&o=<id or name>`; level 1 also `t=<UTC ISO>`, `s=e` (enlarged scale), `cmp=<id>` (compare), `alt=1` (Venus radar map). `#play=<ACT key>|find:N|bday` (bday only opens Play with the age box focused; the age never travels in a link).
- Course parameters: `v=con,zod,art,exo,cmb,arms,orb` (`-x` switches off; each applies only on its own level, through the existing toggles; sky figures fly to the Sun via `skyHere`), `z=<zone name or prefix>` (`zoneGo`: frames a zone, pulses its label, no card), `d=<distance>` (clamped, applied last), `el=`/`az=` (camera tilt and turn in degrees, applied last), `side=1` (constellations: `flySide`), `more=1`, `h0=73.5|67.4` (level 6), `ret=<lesson-slug>[.fN]` (the gold "← Back to lesson" pill; validated by `/^[a-z0-9-]{1,80}(\.f\d{1,2})?$/`, always a relative `course/` link, so never an open redirect). `linkHere()` never writes `ret`.
- Course links rely on these names: change an object's name, a zone's name or a parameter only together with the lessons (`python3 tools/course_check.py --links` opens every link).

## Invariants
- Level 1 is heliocentric **ecliptic** coordinates in AU (x,y in the plane, z north). Levels 2-6 are **galactic** (x toward the Galactic centre, z to the north galactic pole) in each level's `unitLy` (1, 1e3, 1e6, 1e6, 1e9).
- `t3(v)` is the only conversion to three.js's y-up frame: `(x, z, -y)`.
- Level 1 renders relative to `focus` (floating origin) in doubles before handing float32 to the GPU. Keep it that way, or true-scale views jitter.
- `pos` is the true position; `dpos` is the display position (differs when the "True scale" toggle is off).
- `window.__cosmos` is a debug/test seam (`compute`, `select`, `goLevel`, `cosmo`, `time` setter, and for Play: `ready`, `play`, `tour(n)`, `answer(j)`, `next`, `exit`, `playState`, `birthday(age)`, `hash`, `moonNode`, `copy()`; for the figures: `figures()`, `myths()`, `loadMyths`, `setFig(con,zod)`, `flySide`, `sunCon`, `sunLon`, `zodDates(year)`, `figSel`; art: `setArt(on)`, `artShow(key)`, `art` (per-figure opacity, shown, loaded), `artData()`; `showCmb` getter/setter; navigation: `nav` (panOff, az, el, dist, homeV, away, coast, pad, padMode, fly, panOK), `resetView()`; read-aloud: `ear(text)` (chosen voice and spoken chunks), `voices()` (ranked English voices); course: `cardRows()` (the card's rows as [label, value]), `zoneGo(level,name)`). Don't remove it.
- Navigation: the camera always circles `focus = sel.dpos + panOff`. `panOff` (level units) is capped at 0.8·dist (at level 1 also `dist − minDist()`, so never inside a planet), shrinks by k² on zoom-in, and is zeroed by every fly, `goLevel`, `deepSelect(jump)`, `setCompressed` and Reset; Play saves and restores it. Moving is off at level 2 on constellation cards (`sel.fromSun`) and within 0.08 ly of the Sun (the sky view), because the art only fits from the Sun: there it turns instead. `homeV` (dist, az, el) is marked when a trip lands; Reset clears the move first, then flies back to `homeV`. No roll, free-fly, zoom-to-cursor, auto-spin, letter shortcuts, or zoom inertia (the level hops depend on distance to the selection).
- Line 1 (light `color-scheme` preamble) and the `claude:*` meta tags come from the original artifact host. Leave them alone.

## Content rules (the point of the project is honesty)
- Every object carries an imagery/data `tag` (photo `PH`, radar `RA`, illustration `IL`, data `DA`), plus `how` ("How we know") and `unk` ("Still unknown") text where it has a card.
- Mark anything approximate as approximate. Dated facts (moon counts, records, spacecraft distances) carry their date.
- When data or sources change, update the **Sources** dialog in the same change, and `CREDITS.md` when a licence requires credit.
- Don't hard-code the current year; derive it from `simMs` / `Date`.
- Stories are culture, not science. Myths sit under More in "The name and the story" with the `story` tag, never in the science rows. No myth from memory: each entry in `data/myths.json` carries its sources; say "in one version" where versions differ, and give dates for modern names. Constellation and asterism cards say plainly which stars are related (computed) and which only line up.
- Constellation art (View → Constellation art, or "Show the figure" on a card) is an illustration: tag it `illus`, call it a modern drawing in the classical tradition, and keep it off by default. It is pinned by three anchor stars as seen from the Sun (Stellarium's linear map, pushed onto a sphere of radius `ART_R`) and fades out as the camera leaves the Sun (offset over the nearest anchor's distance: full under 1%, gone by 5%), while the 3D lines stay. Pictures load only when in view and are all disposed when the art is switched off. Switching on Constellations, Zodiac band or Constellation art from far away flies the camera to the Sun (`skyHere`), because the figures exist only as seen from there. Never invent artwork (the Pleiades get a ring on the Taurus picture, not a picture). Any new art or sky culture: check its licence and add it to the Sources dialog and `CREDITS.md`.

## UI principles (agreed in the 2026-12 design review)
- Opening view: the whole observable universe (level 6, no card), with a hint to zoom in. Zooming in walks down the six levels to Earth. Links (`#l=…`, `#play=…`) open their own view instead.
- Scene first, text on demand: with nothing selected, the 3D view gets at least 85% of the screen. The card opens only when the user picks something; detail sits behind "More".
- The level and the way back are always visible (the scale rail; a level pill on phones).
- Honesty is layered, not deleted: the provenance tag on every card, a caveat chip per level, the full sentence one tap or hover away.
- Layouts (checked at 360-1366 px, portrait and landscape):
  - **Portrait phones** (≤ 760 px wide, > 500 px tall): the card is a bottom sheet, and `--sheet` (set by a ResizeObserver, only when `SHEET` matches) lifts the time pill, caption and footer above it. With More open, the sheet stops below the top buttons.
  - **Short screens** (≤ 500 px tall, i.e. phones on their side): compact top bar, the card is a 260 px side panel ending above the zoom buttons, the time pill sits above the ruler on the left.
  - **Tablets in portrait** (761-1080 px): the time pill sits above the ruler on the left, clear of the card.
  - During an activity (`body.playing`) the caption replaces the time pill everywhere except wide desktops.
  - Touches and wheel events that start on a label still turn and zoom the scene (`ptrDown`/`onWheel` are also attached to `#labels`), because the opening view puts a label at the centre.
  - Touch screens get 40-44 px targets. Widths are content-box, so a `max-height` must also leave room for padding.

## Play rules (agreed in the 2026-12 panel; full spec in `docs/PLAY-SPEC.md`)
- Captions: one idea, at most 15 words a sentence and 25 a caption, no "!", never "Wrong", "about" for anything approximate. Numbers come from live data wherever the app has them. `__cosmos.copy()` returns every caption so a lint can check them.
- No points, streaks, counts, badges or timers. Nothing advances on its own.
- Privacy: ask for age as a number only. Keep it in `cosmos.v1` on the device, never in the URL. Jump height, never weight.
- Every activity exits with Esc or ✕ and restores level, selection, camera, time, rate and scale.
- The engine moves the camera only through `goTo` (with `driving=true`). Never `deepSelect` a zone object or an object from another level.

## Course rules (Fish's ruling, 2026-12-22)
- One reading column (66ch, body 17/18 px Inter, headings Space Grotesk, numbers JetBrains Mono) on the app's dark palette; paper colours only in print. Callouts by type: Predict ◇, Key idea ◆, Try it in 3D ▶ (green button into the app, always with `ret=`), Common idea ✕, Deeper ∑ (closed), Check ? (answers in `<details>`, never scored). No points, streaks or badges: only "Mark as read".
- Every lesson ends with "How we know" and "What we don't know" and a numbered Sources list (never Wikipedia alone). Every figure carries a provenance tag (photo/radar/data/illus/story); live numbers carry their date. Myths only from `data/myths.json`. App values first (the horizon: "about 45–46 Gly").
- Reading level by track: Beginner ≤15 words a sentence, no maths; Intermediate ≤20, equations with a worked example; Advanced ≤25, derivations in Deeper. No "!", never "wrong".
- Screenshots: `python3 tools/course_shots.py` (Playwright + swiftshader, server on port 8765) renders `course/img/<id>-<width>.webp` from the manifests; each shot links to the same view in the app. SVG diagrams are inline, classes from `course.css` only (so print recolours them), with a text version. Check with `python3 tools/course_check.py [--links]`.

## Conventions
- Match the existing dense style. No frameworks, no bundler, no new network dependencies.
- Don't upgrade three.js past r128 casually: r160+ drops the UMD build, and `outputEncoding`/`sRGBEncoding` and the legacy light units change.
- Free GPU resources (`geometry.dispose()`, `material.dispose()`) when rebuilding scene objects.
- Pluto/Charon textures are CC BY-NC-SA (non-commercial). HYG-derived `stars.json` is CC BY-SA. Gaia/ESA images and the 67P model are CC BY-SA 3.0 IGO. The sharper Planck CMB map was rejected because it is non-commercial (CC BY-NC); WMAP is used instead.
- New 3D models: keep each under about 3 MB, put real sizes and orientation notes in the object, tag what is real (spacecraft shape data, simulations fitted to data, models from engineering drawings), and lazy-load. Deep-level objects with a model set `near` (closest zoom, level units) and `view`; galaxies with a disc set `fromHome` so the camera first shows them as seen from Earth.

## Testing
No automated tests yet. Manual checklist before pushing:
1. Each of the six levels loads; zoom out across every level boundary and back in.
2. Level 1: View menu (True scale, Orbits, Labels Key/All/None), time pill (slower/backwards, pause, faster, Today), Ride a sunbeam (Sun or Earth card), Compare.
3. Select objects by tapping the scene, clicking labels, the Search list, and searching across levels (for example "andro").
4. Phones and tablets: check 360×780, 390×844, 667×375, 844×390, 820×1180 and 1180×820 with a card open, More open, the Play popover, and a guess. No control may overlap another or leave the screen.
5. Play: run Journey out to the end (Finish keeps level 6) and press Esc midway (everything restored); answer a guess; find a mission; enter an age and open a planet card; Light-birthday star; Copy link and open it.
6. Level 2: Constellations, Zodiac band, Constellation art and Planet hosts toggles; pick Orion (view from the Sun, the art fits), Fly sideways (the art fades, the lines distort), Show the figure; the Pleiades' Taurus button; Stories in the sky tour with Esc. Level 6: Background light map toggle (off by default).
7. Navigation: Shift-drag, right-drag and two-finger drag move (a sloppy pinch never moves); the compass button and Home undo the move, then return to the arrival view; the arrow pad turns 15° per tap and repeats when held, Move mode moves, Esc closes it, and it reopens on Turn; double-tap zooms in; a fast drag coasts briefly (never with reduced motion); moving is off on Orion. Read a card aloud: the voice is the best one the device has, and long cards are read to the end.
8. Browser console has no errors.

## Backlog
`docs/IMPROVEMENTS.md` holds the ranked findings from a five-reviewer audit (bugs, foundations, features).
