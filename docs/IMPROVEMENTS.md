# Improvement backlog

From a five-reviewer audit on 2026-12-21. The reviewers were graphics/performance, astrophysics accuracy, UX/accessibility, architecture, and product/education. Line numbers refer to `index.html` as of the first commit.

**Status: ⬜ open · ✅ done**

## Tier 1: Bugs

| | Bug | Where |
|---|---|---|
| ✅ | Level 2-6 labels overlap. Each label's width is measured while it is still `hidden`, so `offsetWidth` returns 0 and the fallback is 60 px, which breaks decluttering. | `:340`, `:486` |
| ✅ | GPU memory leak: `dispose()` is never called. `buildOrbits()` runs every 20 sim-years, and `build6()` runs on every Hubble-constant toggle. | `:297`, `:665` |
| ✅ | Hard-coded year 2026 in "light left in about …". It goes wrong from 1 Jan 2027. | `:520` |
| ✅ | Voyager 1 `r0:173.14` is its distance from Earth, but the code treats it as distance from the Sun. The Sun distance should be about 172.38 AU. | `:236` |
| ✅ | Pluto spins the wrong way. Its pole is the IAU positive pole, so `rotH` should be positive. It is also not tidally locked to Charon. | `:224` |
| ✅ | Nothing warns or stops the clock outside 1800-2050, the range where the Standish elements are valid. | rate control, `:120` |
| ✅ | `#card` is `aria-live`, and `updateLive()` rewrites it every 500 ms, so screen readers keep talking. | `:106`, `:469` |
| ✅ | Zooming in only drops a level when the selected object is the level's home object (`sel===L.home`). | `:433` |
| ✅ | Wrong spectral types (Capella, Dubhe, Izar, Almach). Gl 65B has a wrong B−V. "Light output" is visual luminosity, not bolometric. | `catalog.json`, `:521` |
| ✅ | No handling for WebGL being unavailable, WebGL context loss, an exception inside `frame()`, or a failed `fetch` (`r.ok` not checked). | `:275`, `:455`, `:701` |
| ✅ | The Moon uses its mean longitude only (about 6-8° error, no latitude). | `:257` |
| ✅ | Sun equatorial rotation is about 24.5 days; 25.4 days is the Carrington period. | `:187` |
| ✅ | Sedna's elements are about 2.4° off; refresh them from JPL SBDB. | `:235` |

## Tier 2: Foundations
- ✅ git + CLAUDE.md
- ✅ (2026-12-23) Self-host the fonts and load `vendor/three.min.js` directly (drop the CDN-first `document.write`).
- ✅ (2026-12-23) Golden tests through `window.__cosmos`, compared against JPL Horizons snapshots: `tools/app_check.py`.
- ⬜ Reproducible data pipeline: `tools/build_data.py` plus `data/README.md`. Optionally ship `stars.bin` instead of base64.
- ✅ `CREDITS.md`; ⬜ a `LICENSE` for the project's own code and text (the owner's choice) (the Pluto/Charon textures are non-commercial).
- ⬜ Make label ownership explicit (`addObj` currently swaps the global `labels`).

## Tier 3: Features
1. ✅ Shareable deep links (`#l=…&o=…&t=…`, `#play=tour`). Back-button history done 2026-12-23.
2. Continuous level transitions: use `physLy` at `:686`, add a crossfade and a scale ladder.
3. ✅ Guided "Journey out" tour (see Play below). Still open: presenter mode. It also gives first-run onboarding, which phone users currently don't get.
4. ✅ (2026-12-23) Draws about 10 times a second when nothing moves; level-1 maps load when level 1 is shown. Still open: picking a map's size by its size on screen.
5. Real Moon (Meeus ch. 47) and real moon phases and spin angles (Meeus ch. 44/46, IAU WGCCRE).
6. ✅ "Getting there" rows, object search, light-birthday star.
7. Events and time jumps (oppositions, conjunctions), spacecraft from Horizons state vectors.
8. Star proper motion over time (HYG has vx/vy/vz), real galaxies in level 5 (2MRS or Cosmicflows-4).

## Bold ideas
- Stand on any star and look back (first-person sky, constellations warping).
- "Past light cone" mode: show where things were when the light now arriving left them.
- One HDR photometric pipeline for all six levels.

## UX redesign: what three designers agreed (2026-12-21)
The designers were interaction, content and information architecture. They agreed on **scene first, text on demand**. With nothing selected, the 3D view gets at least 85% of the screen. Honesty stays, but as short chips and one tap deeper, not as paragraphs.

**Phase 1: shipped**
- ✅ No card at launch, with a one-time gesture hint. The first view was a sunlit Earth; since 2026-12-21 it is the whole observable universe, and you zoom in to Earth.
- ✅ Compact card: width, orbit, and "from Earth now · light time". Everything else (data, live numbers, How we know, Still unknown, Compare) sits behind **More**. The card closes with ✕.
- ✅ The footer paragraph is replaced by a caveat chip per level (tap it for the full note) and a headline toast on entering each level.
- ✅ Zone labels cut to 1-3 words, with the full sentence on hover. Moon labels only appear near their planet. The ruler shows distance only, with light time on hover.
- ✅ Object list closed by default; Moons collapsed. Title hidden on phones.

**Phase 2: shipped**
- ✅ Scale rail replaces the level `<select>`: six named rungs, outermost on top, with a progress bar under the current rung that fills as you zoom out. Clicking the current rung returns to its whole view. On phones the rail is a level pill. Level changes fade in, show a headline toast, and are announced to screen readers.
- ✅ Top-right tools: Search (the level's object list, plus search across all six levels; `/` opens it), View (True scale and Orbits on level 1; Labels Key/All/None) and ⓘ (Sources).
- ✅ Time pill (level 1 only): ◀◀ ❚❚ ▶▶ (down to −1 year/s), date, rate, Today. A toast warns when the date leaves 1800-2050. Sunbeam is now an action on the Sun and Earth cards. Removed: the bar, the `.l1` reflow and "Back to …".
- ✅ Tap-to-pick on the canvas (nearest body within 24 px, including culled labels), larger label hit areas, Esc closes popovers and then the card.
- ✅ Phone bottom sheet (grows to 80% when More is open); the time pill and footer rise above it.

**Phase 3: next**
- ⬜ Content: a hook sentence per object, a "Getting there" line (light · Voyager), and curated highlights (6-10 per level) at the top of the Search list.
- ⬜ Remove the boilerplate on dwarf-galaxy and cluster cards.
- ⬜ Swipe gestures on the phone sheet (peek, half, full).

**Later**
- ✅ "Journey out" tour: shipped as part of Play (below).

## Play: fun and educational for children to adults (2026-12-21)
Five panellists (children's game designer, secondary science teacher, planetarium director, inclusive-learning specialist, creative technologist) argued over two rounds. A sixth senior then ruled on the disputes and wrote the build spec: `docs/PLAY-SPEC.md` holds the rulings, all the copy rules and the acceptance checks.

**Shipped (v1)**: everything sits in one **Play** popover, one caption bar and the card; the scene gets no new clutter.
- ✅ One step engine that moves only on Next (no timers). ✕ or Esc undoes everything it changed; Finish keeps the view. It climbs one level at a time, waits for the catalogues, and jumps instead of flying under reduced motion.
- ✅ **Journey out**: 13 stops from Earth to the cosmic background, with two guesses. Every number is computed from the app's own data.
- ✅ **Guess first**: sunlight, Jupiter, seasons, a message to Mars. The choices are shuffled; feedback is "Yes." or "Not quite. Look.", never "Wrong".
- ✅ **Find it**: six missions shown as a list with ticks only. No counts, points or badges.
- ✅ **About you**: you enter an age only, which stays on the device. Cards gain "Your age here" and the height of a 30 cm Earth jump (never weight). **Light-birthday star**: a gold sphere shows how far your birth-day light has gone, plus the star it is reaching now.
- ✅ **Getting there** rows (walking, car, airliner, Voyager speed) on levels 1-3 only; beyond that, cosmic expansion makes them meaningless.
- ✅ Read aloud for captions and cards, Copy link, a date picker on the time pill, − / + zoom buttons, a readable date, focus moves to the card after picking from a list.
- ✅ Honesty fix: the Moon's orbit ring is now tilted 5.1° and turns with its 18.6-year node cycle.

**v2 candidates**: a "Seen from Earth" inset (phases, eclipses), motion traces (retrograde, equal areas), more investigations as data, next birthday per planet (needs a date-of-birth decision), Back-button history, an Auto toggle for the tour, Prev/Next stepping, plain-word image tags, sound.

## Visuals and 3D: five astronomers' research (2026-12-22)

Five research agents (planetary science, missions, stars, the Galaxy, cosmology) searched for openly licensed data and 3D models. Built:

- Level 1: real 3D shapes of Bennu, Ryugu, Didymos and Dimorphos, Psyche (radar), comet 67P and Arrokoth on their real orbits; Phobos and Deimos; NASA models of Voyager, New Horizons, Pioneer 10/11 and Webb at L2. Spacecraft positions and trails from JPL Horizons (New Horizons was 4.5° off, Voyager 2 about 1.5°). A heliosphere fitted to the Voyager crossings and IBEX. A real SDO/STEREO Sun (the old map was an artist's map tagged as a photo), an LRO Moon with relief, Earth's night lights, and the Gaia sky behind everything.
- Level 2: Gaia sky background that fades as you leave the Sun; the Cygnus Loop in 3D.
- Level 3: ESA's face-on Gaia map of the Milky Way (fades edge-on); 3D Cassiopeia A, Crab Nebula core and Eta Carinae; the Magellanic Clouds as Gaia maps at their real tilt.
- Level 4: Andromeda and Triangulum as photographs re-projected onto their measured tilts.
- Level 5: 43,000 real galaxies (2MRS) replace the illustrative clouds; cluster distances from Cosmicflows-4 (Centaurus 130, not 170 million light-years; Coma 303, not 330). Ho'oleilana marked as debated.
- Level 6: the real WMAP cosmic background on the edge; 60,000 SDSS quasars; GHZ2 and UHZ1 added; MoM-z14's exact position; quasar J0313−1806's right ascension fixed (48.43°, was 48.30°).

Built in the second pass (2026-12-22):
- The exoplanet host overlay (View → Planet hosts) and planet tables for 37 notable systems.
- Star colours from each star's B−V via a blackbody table (Sun white), with a reproducible builder, `tools/build_catalog.py`. Point sizes are unchanged.
- Hubble, Webb and VISTA photos of the Orion, Ring and Helix nebulae, laid flat at their real width and sky orientation. Parker Solar Probe, Juno, Europa Clipper, JUICE, Lucy and Psyche on Horizons orbital elements. Hubble and the ISS in Earth orbit, and Apollo 11's lander at Tranquility Base. Vesta, Eros, Itokawa, Mimas and Hyperion in 3D. The Pillars of Creation and G292.0+1.8 in 3D.
- Reid et al. 2019 arms, solid where masers measured them (View → Measured arms), and the Radcliffe Wave.

Still not built:
- Cosmicflows 3D basins of attraction (Laniakea): CC BY on Sketchfab, but downloading needs an account.
- Magnitude-to-flux star point sizes.

## Names, stories and the sky's figures (2026-12-22)

Built from the mythology brief and its addendum:
- `data/myths.json`: 51 bodies, 274 stars and 66 figures, each with its sources and a confidence level. Shown under More as "The name and the story" with a `story` tag. Fact-check corrections are recorded in the entries' notes. For example, Titan was named by John Herschel in 1847, and Charon was adopted by the IAU in 1986.
- View → Constellations: the 48 Ptolemaic figures (Argo whole) plus Crux, drawn as 3D lines between real stars. Nine asterisms and the Pleiades and Hyades as clusters. Selecting a figure flies to the view from the Sun; "Fly sideways" turns 90° to show the distances. Each card says which stars move together, computed from HYG motions plus published memberships (Ursa Major group, Orion OB1, Sco-Cen, α Per), and which only line up.
- View → Zodiac band: the ecliptic ring, the 13 constellations it crosses (with Ophiuchus) and a marker for the Sun's direction today. The card lists the dates the Sun passes each one, computed from Earth's orbit for the year on the clock; they match the published IAU-boundary dates to within a day. It also explains the shift of about a month since the signs were fixed, caused by precession.
- Search finds objects by the names in their stories (Zeus → Jupiter, Seven Sisters → Pleiades). "Myths and names" lists every story, grouped by culture.
- Play → "Stories in the sky" tour.
- Drawn figures were first left out. They were added later from Stellarium (see the next section). Unchecked: a few IAU names from 2024-2026 (Stephanos, Protome, Garnet Star, Blaze Star) rest on one source (Ridpath).

## Constellation art (2026-12-22)

- View → Constellation art, and "Show the figure" on each constellation card. It uses Johan Meuris's illustrations from Stellarium's western sky culture (Free Art License), 48 pictures for the app's 49 figures. Serpens uses the Ophiuchus picture, which includes the serpent. No figure was skipped.
- Placement follows Stellarium's method. A linear map takes each picture's three anchor pixels to the three anchor stars' directions from the Sun, and a 10×10 grid over the picture is pushed out onto a sphere. Checked: Regulus at the lion's heart, Betelgeuse at Orion's shoulder, Antares at the scorpion's heart, and Aldebaran at the bull's eye.
- The art fades out once the camera moves away from the Sun by more than 1% to 5% of the distance to the figure's nearest anchor star. The 3D stick figure stays. Only pictures in view are loaded and drawn, and all of them are freed when the art is switched off.
- Available but not added:
  - The 37 pictures for modern constellations (they need the modern stick figures first). Camelopardalis could not be placed: its anchor α Cam has no measured distance in HYG.
  - The repository's 38 other sky cultures (as of 3 November 2026), each with its own figures and lines, and some with art. Among them: Egyptian, Arabic (al-Sufi, ancient, lunar stations), Chinese, Korean, Indian, Norse, Sami, Maori, Hawaiian, Tongan, Aztec, Navajo, Blackfoot, Inuit, Boorong, Kamilaroi, Tupi and Tukano, plus H.A. Rey's and other variants of the western figures. Check each one's licence in its description.md before use.
- The observable universe: the WMAP background map is dimmer, and View → "Background light map" switches it on. It is off by default (owner's choice, 2026-12-22).

## Moving around: three engineers and a principal (2026-12-22)

Three senior engineers (UX, 3D camera, accessibility and education) argued over two rounds. The principal then ruled, after checking their claims against the code.
- Already there: drag to turn, pinch, scroll and −/+ to zoom, and arrow and +/− keys.
- Added:
  - **Moving left, right, up and down.** Two fingers on touch (two fingers pinch *or* move, decided after 12 px by whichever is larger, so a sloppy pinch never drifts), Shift-drag or right-drag with a mouse, Shift with the arrow keys, and Move on the arrow pad. Moving stays near the selection: it is capped at 0.8 × the viewing distance, shrinks as you zoom in, and clears on every trip and level change. It is off while you look out from the Sun in Nearby stars, where the art only fits from the Sun.
  - **⌖ Reset, always visible, which is also a compass.** The first press undoes moving, the next returns to the view the last trip arrived at. The Home key does the same. The needle points to the Sun at level 1, the Galaxy's centre at levels 2-3, and home farther out. The button turns gold when you are away from that view.
  - **An arrow pad behind one button,** closed by default. It turns 15° per tap and repeats when held, has a Turn/Move switch that resets to Turn, and announces once after you stop. It is the single-pointer alternative WCAG 2.2 asks for (2.5.7 Dragging, 2.5.1 Pointer Gestures).
  - **Double-tap or double-click to zoom in.** The first tap still picks at once.
  - **A short coast after a fast drag** (about 0.3 s), never with reduced motion.
  - **Device fixes.** Labels no longer let a pinch zoom the page. Buttons no longer double-tap-zoom on iOS. Safari trackpad pinch works. Chrome and Firefox trackpad pinch is faster and clamped. The wheel pauses for 0.4 s after a level change, so a coasting scroll stops at the edge. Line-mode wheels are normalised.
  - **A first-visit hint** for the kind of device, read aloud to screen readers, and a "How to move" section in the Sources dialog.
- Not doing:
  - Roll and free-fly: they get people lost.
  - Zoom-to-cursor: it fights the level hops.
  - Rotation lock.
  - Continuous auto-spin or a kiosk mode: motion sickness, and WCAG 2.2.2.
  - Spring-back after moving.
  - Two-finger tap to zoom out.
  - Pan or zoom inertia.
  - Letter or digit shortcuts, and Alt+arrows (Alt+← is the browser's Back).
  - Camera moves in browser history.
- Later: a "See the depth" rock (a slow ±15° sway, started by the user) on constellation cards and in the Stories tour, to show by parallax that a figure's stars lie at different distances.

## Read-aloud voice (2026-12-22)

- The app speaks with the best English voice the device has. In order: neural "Natural" or "Neural" voices (Edge on Windows and macOS), Apple "Premium", "Enhanced" and Siri voices, Google voices (Chrome), then clear standard voices (Samantha, Daniel and others). Novelty voices are never chosen. Natural voices speak at normal speed, others slightly slower.
- The text is tidied for the ear: "AU" becomes "astronomical units", "km/s" becomes "kilometres per second", and "×", "°", "·" and "c." are read as words. It is spoken a few sentences at a time, so Chrome no longer stops long cards after about 15 seconds.
- How good it sounds depends on the device. On iPhone and iPad, a Premium or Enhanced English voice downloaded in Settings → Accessibility → Spoken Content → Voices is picked up automatically.
- Done 2026-12-23 (see "Recorded voice" below) for every fixed text: recordings made in advance. The three options were:
  - audio files generated in advance, which only works for fixed text, and most captions include live numbers;
  - a neural voice model run in the browser (for example Kokoro-82M, Apache 2.0), which is a download of about 80 to 300 MB and slow on phones;
  - a paid cloud voice service, which a static site cannot call without exposing its key.

## Fixes (2026-12-22, later)

- The tour's "dashed blue ring" (our radio reach, about 100 light-years) was three thin 1-pixel dashed circles at half opacity, lost among the stars. Seen from outside, it is now one dashed band about 3 px wide: the sphere's edge, turned to face the camera and drawn over the stars, with its label riding on top. From inside the sphere the three great circles remain. On narrow screens the tour step steps back so the ring fits.
- A line comment in `figTick` had swallowed two statements. The gold zodiac ring showed in Nearby stars even with the Zodiac band off, and the zodiac figures never turned gold. Fixed.
- The orange-shell tour caption now says where the oldest light set off: from gas only about 41 million light-years away at the time, now about 46 billion light-years away because space stretched (the next step).

## The course: "How We Know the Cosmos" (2026-12-22)
Three senior educators (a professor, a museum educator, an instructional designer) each proposed an outline; Fish adjudicated one plan: 23 lessons in three tracks (Beginner, Intermediate, Advanced) plus a capstone and a glossary, every lesson built on views in the explorer. Four writers wrote whole modules in parallel; three independent fact-checkers then verified every number against primary sources and the app's live cards, fixing about 45 points in the lessons and finding four in the app.
- **Pages:** static HTML in `course/`, one reading column on the app's dark palette, Inter 17/18 px body text, a colour per callout type (Predict, Key idea, Try it in 3D, A common mix-up, Deeper, Check), SVG diagrams that recolour for print, each with a text version. Progress ("Mark as read") stays on the device. Read-aloud with the app's voice ranking, a player bar and passage highlighting.
- **Into the app and back:** every Try-it button and screenshot opens the exact view (new link parameters `v`, `z`, `d`, `el`, `az`, `side`, `more`, `cmp`, `alt`, `h0`, `play=bday`); `ret=` adds a gold "Back to lesson" pill, validated so it can only point at a course page. A Course button (book icon) sits after View in the top bar, so the controls for the scene come first.
- **Screenshots** are rendered from the app by `tools/course_shots.py` and link to the same live view; data figures (HR diagram from the app's stars, Planck curves, NGC 3198 rotation curve from SPARC, Pantheon+SH0ES Hubble diagram, three cosmic distances) are computed by scripts in `tools/`.
- **App fixes found by the fact-checkers:** the Hubble tension is "about 5 to 7 standard errors, depending on the data compared" (was "more than 7"); Virgo's galaxies move at "hundreds of km/s, some at over 1,000"; planet gravity rows say "(equator)", as NASA's values are equatorial; exoplanet widths not measured by transits say "estimated from its mass". Jupiter has 115 known moons and Saturn 293 (NASA, mid-2026; were 101 and 285); sunlight near 1 AU reads "0.97 ×", not "1/1.0".
- **Open:** the Radcliffe Wave's closest point (app 850 ly; Alves et al. 2020 about 300 pc); Betelgeuse's catalogue B−V (1.50, Hipparcos; most sources about 1.85); Voyager 1 passes Jupiter about 7 million km away in the app because its path table has one point every 30 days (the real pass was about 349,000 km from the centre); Proxima's distance is HYG's Hipparcos 2007 value (4.23 ly; Gaia DR3 gives about 4.25); the app's "Radius of the observable universe" row is the CMB surface (45.2 Gly), with the particle horizon at 46.1 Gly in the same model.

## Visual richness pass (2026-12-22)

Done (approved plan: all three tiers; about 45 MB of new files, all lazy-loaded):
- **Pictures** at true size and sky orientation, one fade rule (`photoTick`): 31 nebulae, clusters and star-forming regions (Gaia-checked placements), 25 galaxies (16 turned face-on onto their measured discs, 9 facing Earth), the EHT black holes at true size (Sgr A* at level 3, M87* at level 5, each with its polarised picture as a second view), 4 galaxy clusters, 10 deep fields and lenses (level 6 by redshift and angle), 6 photographed planetary systems at their stars, 5 star-surface pictures (Betelgeuse, Antares, R Doradus, π1 Gruis, Mira).
- **Models from measurements**: 158 stars as spheres at their measured size and temperature (7 fast rotators squashed and gravity-darkened), 12 double stars with the companion on its ORB6 orbit, 557 dwarf galaxies as glows at their LVDB size and shape, up to 110 nearby 2MRS galaxies as type illustrations at their measured size and tilt, the Milky Way's thick disc, halo, dust lanes and 1,433 WISE H II regions with measured distances.
- **Solar system**: 24 small-body shape models, Lutetia, 9 moon maps (Cassini, Voyager 2: unseen parts left black), Haumea's measured ellipsoid and ring, Quaoar's two rings, Gonggong and Orcus, 4 spacecraft models (Europa Clipper, JUICE, Lucy, Psyche).
- **Honesty**: new tags `model` and `ir`; radio pictures tagged as rebuilt from data; every file in `tools/visuals/*.json`, CREDITS.md and the Sources dialog.

Stayed a dot (and why):
- About 109,000 catalogue stars: no measured diameter. Only stars with a measured (or carefully estimated) radius get a sphere.
- 156 Local Group dwarfs: the Local Volume Database has no half-light radius for them.
- 2MRS galaxies past the cap (110, phones 40) or with no matched shape: they stay points until they are among the nearest; the far universe (level 6) and the 3,922 planet hosts stay points.
- Quasars: true point sources at any telescope's resolution.
- Most globular clusters (all but 6) and most nebulae: no checked, freely licensed picture placed yet.
- Rejected pictures: Praesepe and M80 (sky metadata did not match Gaia), Witch Head and M22 (need plate-solving), W Hydrae's ALMA surface (annotation drawn on the star), CHARA star-surface images (journal copyright; spheres from the same papers instead), Mathilde (the only model has "purely esthetic" edits). Cas A, Eta Carinae's Homunculus and the Cygnus Loop keep their 3D models instead of a flat photo.

Open:
- Capella's companion side depends on an ω convention (ORB6 lists the primary's value; +180° applied). Check against a published relative position.
- Betelgeuse and Deneb sizes depend on contested distances (shown as ranges or "uncertain").
- Maffei 1 and 2 have no picture; M31/M33 keep their earlier images.
- Phones: Saturn's view now draws about 60k triangles (13 more moons); shape models show only above 5 px.

## Natural Contemplation (2026-12-22)
- `glory/`: 16 meditations (four parts, Earth to the Transfiguration), each joining a view of the explorer with Scripture (incl. the Orthodox deuterocanon and the Ethiopian 1 Enoch and Jubilees), the Fathers and monastics, Ponder, unscored check questions and a prayer. Quiet reading mode (on by default) and read-aloud from `course.js`.
- Verification: `tools/glory_fetch.py` stores every source text (Fathers from CCEL's unrevised NPNF/ANF, since New Advent's copies are re-edited); `tools/glory_check.py` compares every quotation with its source and checks structure, links, style, and theology phrases.
- Theme (user): our awe at God's glory grows as our knowledge of the cosmos grows; no patristic quotation that rests on corrected science.
- App: the `#bGlory` link after Course; on phones ≤ 480 px both fold into a Learn popover. `ret=nc-…` returns to `glory/` ("← Back to meditation"). The Back pill on portrait tablets (761-1080 px) moved left of the tools (it overlapped them at 768-820 px); Course and Contemplation are icon-only below 1281 px so the pill always fits.
- Open: a reader's review by Orthodox clergy (Eastern and Oriental) before wider sharing.
- Self-contained pages (user): every passage a meditation mentions is shown in full in its "More from Scripture" section (before the prayer) (`tools/glory_verses.py`). References in the text link to their passage.
- Reviews: two independent theology reviewers and one science/UX reviewer; their fixes are in the pages.

## Course side module "Stars, omens and fate" (2026-12-22)
- Eleven lessons (`course/sf-l1`…`sf-l11`): sky stories, planets as gods, Mesopotamian omens, the turn to fate and horoscopes, the birth chart (with a date tool, `course/sf-sun.js`, that stores nothing), reasoning with every number shown (lesson 6), the tests and the question of freedom (lesson 7), then Scripture, the Church Fathers and canons, the "gospel in the stars" theory, and a pastoral page, labelled as a faith perspective.
- Quotations checked against stored sources by `tools/course_check.py` (shared stores with Natural Contemplation). Written by five writers from one brief, then an independent review.
- Open points for a human reader: the meaning of "genealogy" in Trullo 61; whether the Oriental Orthodox canon collections (Fetha Nagast) name astrology; the identification of Gregory of Nyssa's "metropolis of Bithynia"; Pingree's against Mak's date for the Yavanajātaka.

## Bookmarks (2026-12-22)
Built (the user's brief, items 2 and 3 only, plus a plain Save button): the Bookmarks panel (thumbnail, name, level, date, note; open, rename, note, reorder, delete with Undo, copy link, Open at today's date on level 1) and rename in place (double-click, long press, Rename button, F2, screen-reader labels). Links and bookmarks now share one capture (`viewQ`) and one restore (`applyView`); links gained `run`, `lab`, `s=t`, `card=0`, and `alt` and the `d` floor were fixed. Round trip checked on all six levels.

Not built yet (by the user's choice):
- Item 1, the full Save control: an always-visible ☆ button with a name box (suggested name selected, Enter accepts). Today Save sits in the View menu and saves at once under the suggested name.
- Item 4, the smooth flight across levels: within a level the trip is flown; a change of level still jumps.
- Item 6 (search and filter in the panel); item 7 (Export and import between devices, with the panel line "Use Export to copy them to another device"); item 8 (bookmarks from course lessons).
- Settings links still cannot restore: a move off the object (`panOff`), level 6 "See the observable universe from here" (`L6.obs`), the second picture of the EHT black holes and PDS 70, and a zone framed with `z=` (a bookmark of a zone view reopens the level home at the same camera).

## Quieter guide lines (2026-12-23)
- The user saw "unnecessary circular ring lines" on zooming into the Milky Way: the measured spiral arms (Reid et al. 2019), on by default at 0.6 opacity, which look like rings close up. Now off by default (View → Measured arms; course links with `v=arms` still switch them on) and fainter (0.28 solid, 0.12 dashed).
- Same pass over every level: level 6 edge wireframe 0.07 → 0.028 (fewer segments) and its three horizon circles 0.45-0.5 → 0.22-0.24; Local Group edge 0.4 → 0.11; level 5 circles 0.3 → 0.18; catalogue-limit circles 0.45 → 0.18; double-star orbits 0.35 → 0.16; Radcliffe Wave 0.95 → 0.3 (0.8 when picked); chosen constellation figure 0.9 white → 0.5 pale blue; level 1 dwarf and small-body orbits 0.75 → 0.45, spacecraft paths 0.55 → 0.32, heliosphere outline 0.55 → 0.2. The radio-signal sphere is unchanged (the user asked for it to be visible).
- Star-forming clouds at level 3 (1,433 WISE HII regions, real data): dots 2.4 px at 0.8 → 1.9 px at 0.62, graded by distance quality (parallax 153 full, complex membership 69 at 0.62, kinematic 1,211 at 0.36), since kinematic errors smear clouds into chains along our line of sight. The level note says so.

## Sharing (2026-12-22)
Built (the user's brief, in Neptic Fathers' pattern): ↗ Share in the top bar (also Play → Share and each bookmark row) opens a small panel: Share… (the device's sheet, link only), Copy link, Save picture (the current frame with a caption strip, shared as a file or downloaded), and on computers plain links to Facebook, WhatsApp, Telegram, X and Email. Shared links put the view after `?` and leave out defaults; the app reads `?` and `#` (old links unchanged). Opening one shows "Shared view: …" with how to move, Today's date on level 1, and what could not be restored. 332 static share pages (17.7 MB) (`share/<slug>/`, `tools/build_share.py`) give each notable object and each level opening its own preview card, rendered from the app; index.html has a site-wide card. No og:url anywhere, so a post keeps the view.

Limits and ideas:
- A preview picture of the sender's exact camera is impossible on a static site: the card shows the object, the link restores the view, Save picture posts the exact view.
- Objects without a page (most level-2 stars, level-4 dwarf galaxies, zones) share the plain app link and the site-wide card. A small "which share pages" list in the build tool decides; add names to `FAMOUS` there.
- Whatever links cannot restore (see Bookmarks above: `panOff`, `L6.obs`, second pictures, zones) cannot be shared either.
- Facebook keeps a card for an address it has seen. Shared links carry their own camera, so almost every share is a new address with a fresh card; only a link already posted keeps its old card until Facebook looks again (about a month). `build_share.py` prints a Debugger link for each changed card, for that rare case.

## Wikipedia links on constellation cards (2026-12-23)

- Each constellation card (all 49: Ptolemy's 48 with Argo whole, plus Crux) has a "<Name> on Wikipedia ↗" link under its buttons. It opens in a new tab (`target=_blank`, `rel=noopener noreferrer`), so the app stays where it was. The titles were checked against Wikipedia on 2026-12-23. Read-aloud does not speak the link.
- Not yet: asterisms, the zodiac band and stars. Asterism titles need care ("Sickle (asterism)", "Teapot (asterism)" and so on).

## Seven-reviewer review (2026-12-23)
103 findings, all worked through; `docs/REVIEW-2026-12.md` keeps the list, the evidence and what was done. Still open, because they need the owner or new sources:
- ⬜ A licence for the project's own code and text.
- ⬜ A priest's or theologian's reading of the reworded meditation passages (nc-03, 04, 08, 09, 14, 16).
- ✅ Modern English (user, 2026-12-23): every Bible verse on the site is now the World English Bible Updated (public domain), replacing the RSV, Brenton's Septuagint, the King James Apocrypha and the ASV. Sentences and questions that leaned on the old wording were adjusted; notes mark where the Greek Old Testament differs.
- ⬜ Published distances for the star-forming clouds still marked "estimated".

## Recorded voice (2026-12-23)
- The user found the device voices robotic and chose Kokoro-82M's af_heart (a warm young American woman) from four samples. Every passage of the course and the meditations, and every sentence Play can say, is recorded in advance at speed 0.92: one MP3 (mono, 24 kHz, 48 kbit/s) per passage in `audio/`, named by `CosmosVoice.key()`, a hash of the passage as heard. About 3,400 passages and sentences, 9.7 hours, 210 MB, loaded one passage at a time with the next one fetched ahead. Kokoro rushes long inputs (passages over about 400 characters came out 15-20% faster), so the tool feeds it about 200 characters at a time; the 367 longer passages were recorded again that way.
- `audio/keys.json` lists the recordings, so a page never asks for a file that is missing; `audio/manifest.json` keeps each passage's text and pages for the tool.
- The course player pauses a recording where it is (the device voice still restarts its passage) and changes speed without restarting.
- Play (user: "make sure the audio in play is also the same high quality"): recorded a sentence at a time, so captions built from parts play in the same voice: all six orders of each guess's options, "Yes." and "Not quite. Look.", the light-year note, the missions, and live numbers (Voyager's age and distance, the Sun's constellation, Mars's delay, the most distant craft) every 10 days from 1980 to 2080, and the light-birthday captions for ages 0 to 130. About 820 sentences. A caption with any sentence unrecorded is read whole by the device's voice.
- Still the device's voice: explorer cards (live values on thousands of objects), Play outside those dates and ages, and any passage edited since the last recording run. Running Kokoro in the browser would cover these, at a download of about 90 MB plus the ONNX runtime.
- After editing a lesson, a meditation or a caption: `tools/voice_record.py collect`, `record`, `prune` (docstring has the setup).

## The Sun close up (2026-12-23)
- The user asked for NASA's high-definition footage of the Sun, with sound when zoomed in. Video: SDO/AIA 171 Å from SVS #4963 (12 April 2014), 12 hours looped in 12 s, 1024 px (4.1 MB) or 512 px on phones (0.7 MB), mapped onto the Earth-facing half with solar north up, with the loops past the edge on a sheet facing Earth. Sound: Stanford's SOHO/MDI sonification (A. Kosovichev, 40 days sped up 42,000 times, 480 KB), louder as you come closer, quieter under read-aloud, off with a button on the Sun's card, which says space carries no sound.
- Picking the Sun now arrives on Earth's side, since SDO saw only that side.
- Limits: 1024 px blurs when zoomed far in (NASA's 2048 px file is 7 GB; a 2048 cut would be about 12 MB). Safari starts the sound at the next tap after zooming in. 
- The whole Sun in gold (user, 2026-12-23: the far side was still the old red 30.4 nm map from 2012): `tex/sun171.jpg` (261 KB) is a Carrington map at 171 Å from SDO, STEREO-A and STEREO-B, all on 12 April 2014 (Helioviewer), built by `tools/build_sun_map.py`. The Sun now turns by the IAU prime meridian (`sunSpin`), so the map's longitudes are right on any date: the longitude facing Earth on 12 April 2014 comes out 298.6°, against 298.8° in SDO's header. The video gives way to the map near its edge (no seam, same colour). Poles are blurred, and 0.6% near them, seen by no craft, is filled with a blur.

## The zodiac's date (2026-12-24)
- The user's brief: pick any date on level 2 and see which constellation the Sun was really in front of. With the Zodiac band on, the time pill shows as a date pill (date, picker, Today; no speed controls) in the same place as on level 1: bottom centre on computers, above the card on phones. Same clock, so a date carries between levels both ways (before, level 2 could only read the date set on level 1). The label, the card's first row and the Stories caption say "Sun today" only on today's date. The card adds the traditional sign for the same date, with the fixed sign dates and the axis-wobble note under More. Links and bookmarks of a zodiac view carry `t`.
- Checked: 21 Dec 2026 Sagittarius; 21 Jun 2026 the Sun crosses from Taurus into Gemini at 21:22 UTC (a picked date means noon UTC, so it reads Taurus); 1 Dec 2025 and 2019 Ophiuchus, traditional sign Sagittarius. `app_check.py zodiac` covers it.
- Left out: play and speed controls on level 2. The clock does not run there.

## New objects with clear pictures (2026-12-24)
- The user asked five agents to research objects with clear visualizations that the app lacked, then approved the shortlist ("yes and deploy it"). Research reports covered the solar system, nearby stars, the Milky Way, galaxies, and the deep universe with real 3D models; five build agents then added 54 objects, each with a published distance, credit and licence, and every photo checked against Gaia DR3 stars (mirrored, turned and random placements fail).
- Level 1: Apophis (radar shape; 13 April 2029 pass), Moshup with its moon Squannit, Mathilde, Pallas, Hygiea, and Chariklo with its two rings.
- Level 2: Dumbbell (M27), Serpens Nebula, NGC 1333, Hourglass protostar (L1527), HH 211, Owl (M97), HL Tauri disc, Ghost of Cassiopeia (IC 63), NGC 1514, Barnard 68 (estimated distance), R Coronae Australis cloud. The Flame Nebula (NGC 2024) went to level 3, onto the existing marker, so search shows one entry.
- Level 3: Westerlund 1, NGC 602 and NGC 346 (SMC), V838 Mon light echo, Sagittarius C, Mystic Mountain, WR 124 (distance disputed: range shown), SN 1006 and Tycho (Chandra X-ray; Tycho's distance debated), Pismis 24, Trumpler 14, NGC 3603, WR 140.
- Levels 4–5: photos for IC 1613 and WLM (on the existing glows); Arp 273, Spindle (NGC 5866), NGC 2207 with IC 2163, Hoag's Object, Tadpole, the Mice, Cartwheel, NGC 1052-DF2 (both argued distances), and discs for the Phantom Galaxy (M74), NGC 1097, NGC 6744 and M66.
- Level 6: El Gordo, Earendel and the Sunrise Arc (2025 spectrum: z 5.926), Abell 370 and the Dragon, Spiderweb protocluster, Hercules A, Cosmic Gems arc (z 9.625, spectroscopic), Phoenix Cluster (its AVM is mirrored; placed by the stars), Abell S1063.
- Card wording: approximate galaxy distances show their written text; radio-over-visible and X-ray pictures say so.
- Not done, from the research: Hera (model needs assembling), Rosetta, Perseverance, 3D SN 1987A and measured Cas A (files of tens of MB), the Local Bubble shell, 3I/ATLAS (needs open-orbit drawing), the Leo Triplet group picture (would show M66 twice), and MeerKAT's Galactic-centre mosaic (no sky placement, non-commercial licence). Reports: research agents' notes, not kept in the repo.
