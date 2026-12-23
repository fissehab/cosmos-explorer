# Cosmos explorer

A realistic 3D explorer of space in six levels: the solar system at true scale with live planet positions, 109,000 real nearby stars, the Milky Way, the Local Group of galaxies, the local universe, and the observable universe.

**Live site:** https://fissehab.github.io/cosmos-explorer/

## Run locally

```sh
python3 -m http.server 8000
# open http://localhost:8000
```

No build step, and nothing is loaded from other servers. The explorer is `index.html` with three.js r128 (`vendor/`), the data in `data/`, pictures in `tex/` and 3D models in `models/`. The course is in `course/`, Natural Contemplation in `glory/`, the pages behind shared links in `share/`, and the scripts that build and check it all in `tools/`.

## Data and image credits

Full sources are listed in the app's **Sources** dialog. In short:

- Orbits come from JPL's approximate Keplerian elements.
- Stars come from the HYG database v4.1 (CC BY-SA 4.0).
- Galaxies and globular clusters come from the Local Volume Database (CC0).
- Planet textures come from Solar System Scope (CC BY 4.0) and Celestia contributors.
- The Pluto and Charon textures are CC BY-NC-SA 3.0, **non-commercial use only**.
- The Sun (SDO/STEREO), Moon (LRO), Earth at night (Black Marble) and the cosmic background (WMAP) maps come from NASA and are public domain.
- 3D shapes of asteroids, the comet 67P, Phobos and Deimos come from spacecraft data (NASA, JAXA, ESA; 67P is CC BY-SA 3.0 IGO, Psyche CC BY 4.0). Spacecraft and nebula models come from NASA 3D Resources and Chandra (public domain).
- The Gaia sky, face-on Milky Way and Magellanic Cloud maps are ESA/Gaia/DPAC, CC BY-SA 3.0 IGO. The Andromeda and Triangulum photos are NOIRLab, CC BY 4.0.
- Level 5 galaxies come from the 2MASS Redshift Survey and Cosmicflows-4; level 6 quasars from SDSS DR16Q. Spacecraft paths come from JPL Horizons.
- Nebula photos: Orion (NASA/ESA/Hubble Orion Treasury), Ring (ESA/Webb) and Helix (ESO/VISTA), all CC BY 4.0. Exoplanets come from the NASA Exoplanet Archive.
- Constellation illustrations are by Johan Meuris, from the Stellarium western sky culture (Free Art License); the constellation lines and data are CC BY-SA. See `CREDITS.md`.
- Constellation lines come from Stellarium's western sky culture (CC BY-SA). The zodiac crossings use IAU boundaries via d3-celestial (BSD). Name stories come from the sources listed on each card. The Radcliffe Wave is from Konietzka et al. 2024 (CC0) and the measured arms from Reid et al. 2019.
- `tools/` rebuilds `data/stars.json`, `data/figures.json` and `data/craft_orbits.json` from their public sources.
