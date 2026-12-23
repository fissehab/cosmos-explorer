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
- Constellation boundaries for the zodiac crossings: d3-celestial by Olaf Frohn, BSD licence.

## Public domain and open data

- NASA imagery and 3D models: Sun (SDO/STEREO), Moon (LRO), Earth at night, WMAP, spacecraft, asteroid and nebula models (NASA 3D Resources, NASA VTAD, Chandra/CXC).
- JPL Horizons and Small-Body Database. NASA Exoplanet Archive: this research has made use of the NASA Exoplanet Archive, which is operated by the California Institute of Technology under contract with NASA.
- Local Volume Database (CC0). Radcliffe Wave model: Konietzka et al. 2024 (CC0).
- 2MASS Redshift Survey, Cosmicflows-4, SDSS DR16Q.

## Scripture and texts (Natural Contemplation, `glory/`)

- Scripture quotations are from the Revised Standard Version of the Bible, copyright © 1946, 1952, and 1971 the Division of Christian Education of the National Council of the Churches of Christ in the United States of America. Used by permission. All rights reserved. (The copyright notice requires written approval from the National Council of Churches for quotations of more than 500 verses; `python3 tools/glory_check.py --count` keeps the total under that.)
- 1 Enoch and Jubilees: R. H. Charles, *The Book of Enoch* (SPCK, 1917) and *The Book of Jubilees* in *The Apocrypha and Pseudepigrapha of the Old Testament* (Clarendon Press, 1913), public domain.
- Further passages on each page: the Septuagint in Sir Lancelot C. L. Brenton's translation (1851) and the American Standard Version (1901), both public domain, from eBible.org's USFM files.
- The Church Fathers and liturgical texts: public-domain translations (Nicene and Post-Nicene Fathers, Ante-Nicene Fathers, 1885-1900, and others published before 1929), each named with its translator and edition on the page that quotes it.

## Texts in the course side module "Stars, omens and fate" (`course/sf-*`)
- Scripture: Revised Standard Version (notice above); the site's RSV quotations, course and Natural Contemplation together, stay under 500 verses (`python3 tools/glory_check.py --count`).
- Translations of MUL.APIN, the Assyrian astrological reports (H. Hunger, State Archives of Assyria 8, 1992) and E. Robson's essay are quoted from Oracc (CAMS/GKAB and SAAo), licensed CC BY-SA 3.0; each quotation names its source on the page.
- D. Greenbaum and A. Jones, ISAW Papers 12 (2017), NYU Ancient World Digital Library: quoted under its CC BY licence.
- Public-domain translations: Cicero (C. D. Yonge, 1853), Aulus Gellius (J. C. Rolfe, Loeb 1927), Tacitus (Church and Brodribb), Hesiod (Evelyn-White, 1914), Homer, Aratus (Mair, 1921), the Epinomis (Lamb, 1927), Hippolytus and the Fathers (Ante-Nicene and Nicene and Post-Nicene Fathers, 1885–1900), Origen's Philocalia (G. Lewis, 1911), R. H. Charles's 1 Enoch and Jubilees (1913), Rolleston (1862), Seiss (1882), Bullinger (1893), Allen (1899). Short credited excerpts from modern studies (Carlson 1985, Ertel 2009, Forer 1949, Dean and Kelly 2003, Faulkner 2007) are quoted for comment.

## Code

- three.js r128, MIT licence (`vendor/`), including its GLTF and Draco loaders.
