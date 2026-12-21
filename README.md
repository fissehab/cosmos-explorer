# Cosmos explorer

A realistic 3D explorer of space in six levels: the solar system at true scale with live planet positions, 109,000 real nearby stars, the Milky Way, the Local Group of galaxies, the local universe, and the observable universe.

**Live site:** https://fissehab.github.io/cosmos-explorer/

## Run locally

```sh
python3 -m http.server 8000
# open http://localhost:8000
```

No build step. Everything is in `index.html`, using three.js r128.

## Data and image credits

Full sources are listed in the app's **Sources** dialog. In short:

- Orbits come from JPL's approximate Keplerian elements.
- Stars come from the HYG database v4.1 (CC BY-SA 4.0).
- Galaxies and globular clusters come from the Local Volume Database (CC0).
- Planet textures come from Solar System Scope (CC BY 4.0) and Celestia contributors.
- The Pluto and Charon textures are CC BY-NC-SA 3.0, **non-commercial use only**.
