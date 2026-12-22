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
- ⬜ Self-host the fonts and load `vendor/three.min.js` directly (drop the CDN-first `document.write`).
- ⬜ Golden tests through `window.__cosmos`, compared against JPL Horizons snapshots.
- ⬜ Reproducible data pipeline: `tools/build_data.py` plus `data/README.md`. Optionally ship `stars.bin` instead of base64.
- ⬜ `LICENSE` and `CREDITS.md` (the Pluto/Charon textures are non-commercial).
- ⬜ Make label ownership explicit (`addObj` currently swaps the global `labels`).

## Tier 3: Features
1. ✅ Shareable deep links (`#l=…&o=…&t=…`, `#play=tour`). Still open: Back-button history.
2. Continuous level transitions: use `physLy` at `:686`, add a crossfade and a scale ladder.
3. ✅ Guided "Journey out" tour (see Play below). Still open: presenter mode. It also gives first-run onboarding, which phone users currently don't get.
4. Render on demand, and lazy-load textures by on-screen size.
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
- The observable universe: the WMAP background map is dimmer, and View → "Background light map" switches it off. It is on by default until the owner picks a default.
