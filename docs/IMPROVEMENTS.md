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
1. Shareable deep links and Back-button history (hash state).
2. Continuous level transitions: use `physLy` at `:686`, add a crossfade and a scale ladder.
3. Guided "Powers of Ten" tour and presenter mode. It also gives first-run onboarding, which phone users currently don't get.
4. Render on demand, and lazy-load textures by on-screen size.
5. Real Moon (Meeus ch. 47) and real moon phases and spin angles (Meeus ch. 44/46, IAU WGCCRE).
6. "How long to get there" rows, object search, light-birthday star.
7. Events and time jumps (oppositions, conjunctions), spacecraft from Horizons state vectors.
8. Star proper motion over time (HYG has vx/vy/vz), real galaxies in level 5 (2MRS or Cosmicflows-4).

## Bold ideas
- Stand on any star and look back (first-person sky, constellations warping).
- "Past light cone" mode: show where things were when the light now arriving left them.
- One HDR photometric pipeline for all six levels.
