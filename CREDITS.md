# Credits

The app's **Sources** dialog (the ⓘ button) lists every dataset, image and model with its licence. This file lists the credits that a licence requires us to show.

## Constellation illustrations

Constellation illustrations by Johan Meuris, from the Stellarium western sky culture, Free Art License 1.3 (https://artlibre.org/licence/lal/en/); constellation lines and data CC BY-SA. Source: https://github.com/Stellarium/stellarium-skycultures (folder `western/`, commit 2d80ce7 of 3 November 2026), copied 22 December 2026. The pictures are unchanged; see `tex/constellations/README.md`.

## Share-alike data and images

- Stars: HYG database v4.1, CC BY-SA 4.0 (https://codeberg.org/astronexus/hyg). `data/stars.json`, `data/catalog.json` and `data/figures.json` are derived from it and are CC BY-SA too.
- Constellation lines, asterisms and anchors: Stellarium western sky culture, CC BY-SA.
- Gaia sky, face-on Milky Way and Magellanic Cloud maps: ESA/Gaia/DPAC, CC BY-SA 3.0 IGO. Comet 67P shape: ESA/Rosetta/NAVCAM, CC BY-SA 3.0 IGO.
- Pluto and Charon textures: CC BY-NC-SA 3.0, **non-commercial use only**.

## Attribution (CC BY)

- Planet textures: Solar System Scope, CC BY 4.0.
- Andromeda and Triangulum photos: NOIRLab, CC BY 4.0.
- Orion Nebula: NASA, ESA, M. Robberto (STScI/ESA) and the Hubble Space Telescope Orion Treasury Project Team, CC BY 4.0.
- Ring Nebula: ESA/Webb, NASA, CSA, M. Barlow, N. Cox, R. Wesson, CC BY 4.0.
- Helix Nebula: ESO/VISTA/J. Emerson, acknowledgement Cambridge Astronomical Survey Unit, CC BY 4.0.
- Psyche shape model: CC BY 4.0.
- Carina Nebula: ESO, acknowledgement VPHAS+ Consortium/Cambridge Astronomical Survey Unit, "The Carina Nebula captured by the VLT Survey Telescope" (eso1250a, 2012), CC BY 4.0, https://www.eso.org/public/images/eso1250a/, copied 22 December 2026, resized to 2048 px WebP.
- NGC 300: ESO, "Wide Field Imager view of the southern spiral NGC 300" (eso1037a, 2010), CC BY 4.0, https://www.eso.org/public/images/eso1037a/, copied 22 December 2026, turned face-on onto the disc's measured tilt (Westmeier et al. 2011) with `tools/deproject_galaxy.py`.
- Constellation boundaries for the zodiac crossings: d3-celestial by Olaf Frohn, BSD licence.

## Public domain and open data

- NASA imagery and 3D models: Sun (SDO/STEREO), Moon (LRO), Earth at night, WMAP, spacecraft, asteroid and nebula models (NASA 3D Resources, NASA VTAD, Chandra/CXC). Lutetia shape: Farnham, T. L., "Plate shape model of asteroid Lutetia V1.0" (RO-A-OSINAC/OSIWAC-5-LUTETIA-SHAPE-V1.0, 2013, NASA Planetary Data System, Small Bodies Node, `lutetia_098k_cart.wrl`), copied 22 December 2026, converted with `tools/build_shape.py`.
- JPL Horizons and Small-Body Database. NASA Exoplanet Archive: this research has made use of the NASA Exoplanet Archive, which is operated by the California Institute of Technology under contract with NASA.
- Local Volume Database (CC0). Radcliffe Wave model: Konietzka et al. 2024 (CC0).
- 2MASS Redshift Survey, Cosmicflows-4, SDSS DR16Q.

## Code

- three.js r128, MIT licence (`vendor/`), including its GLTF and Draco loaders.
