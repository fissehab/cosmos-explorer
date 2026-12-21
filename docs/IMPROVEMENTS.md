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
