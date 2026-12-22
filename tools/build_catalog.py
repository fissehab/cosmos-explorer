"""Build data/stars.json from the HYG database v4.1 (CC BY-SA 4.0, https://codeberg.org/astronexus/hyg).

usage: python3 tools/build_catalog.py hyg_v41.csv data/stars.json [western/index.json data/constellations.json]

Keeps every star with a measured distance below 1,000 parsecs (HYG order), converts HYG's equatorial
x,y,z (parsecs) to galactic coordinates in light-years (IAU J2000 rotation, x 3.26156), and packs
float32 x,y,z,absmag plus uint8 RGB as base64. Colour: temperature from B-V (Ballesteros 2012),
then the blackbody colour from tools/star_color_lut.json with the Sun as white.

With the two optional arguments it also writes data/constellations.json from Stellarium's western sky
culture (github.com/Stellarium/stellarium-skycultures, western/index.json; data CC BY-SA): the
Hipparcos number of every star the stick figures and the illustration anchors use, mapped to its
index in stars.json, and for each figure drawn in the app its illustration file and three anchors
[pixel x, pixel y, star index]. The illustrations themselves (Johan Meuris, Free Art License) are
copied unchanged to tex/constellations/.
"""
import base64, csv, json, math, os, sys

M = [[-0.0548755604, -0.8734370902, -0.4838350155],
     [0.4941094279, -0.4448296300, 0.7469822445],
     [-0.8676661490, -0.1980763734, 0.4559837762]]
LY = 3.26156
lut = json.load(open(os.path.join(os.path.dirname(__file__), "star_color_lut.json")))
T, RGB = lut["T"], lut["rgb_sun_white"]

def colour(ci):
    if ci == "":
        return (255, 255, 255)
    bv = min(2.0, max(-0.4, float(ci)))
    t = min(T[-1], max(T[0], 4600 * (1 / (0.92 * bv + 1.7) + 1 / (0.92 * bv + 0.62))))
    k = max(i for i in range(len(T) - 1) if T[i] <= t) if t < T[-1] else len(T) - 2
    f = (math.log(t) - math.log(T[k])) / (math.log(T[k + 1]) - math.log(T[k]))
    return tuple(round(RGB[k][c] + (RGB[k + 1][c] - RGB[k][c]) * f) for c in range(3))

def gal(x, y, z):
    return [LY * (M[i][0] * x + M[i][1] * y + M[i][2] * z) for i in range(3)]

import struct
pos, col, named, hipIdx = bytearray(), bytearray(), {}, {}
for r in csv.DictReader(open(sys.argv[1])):
    d = float(r["dist"])
    if not 0 < d < 1000:
        continue
    p = gal(float(r["x"]), float(r["y"]), float(r["z"]))
    if r["hip"]:
        hipIdx[int(r["hip"])] = len(col) // 3
    pos += struct.pack("<4f", *p, float(r["absmag"]))
    col += bytes(colour(r["ci"]))
    if r["proper"] in ("Sirius", "Alcyone"):
        named[r["proper"]] = [round(v, 2) for v in p]
json.dump({"pos": base64.b64encode(pos).decode(), "col": base64.b64encode(col).decode()}, open(sys.argv[2], "w"), separators=(",", ":"))
print(len(col) // 3, "stars;", named)

if len(sys.argv) > 4:
    W = json.load(open(sys.argv[3]))
    # the figures the app draws: Ptolemy's 48 (Argo whole, its picture is Stellarium's Argo Navis on Carina) and Crux
    FIGS = "And Aqr Aql Ara Ari Aur Boo Cnc CMa CMi Cap Cas Cen Cep Cet CrA CrB Crv Crt Cyg Del Dra Equ Eri Gem Her Hya Leo Lep Lib Lup Lyr Oph Ori Peg Per PsA Psc Sge Sgr Sco Ser Tau Tri UMa UMi Vir Cru".split()
    con = {c["iau"]: c for c in W["constellations"]}
    art, skipped, need = {}, [], set()
    for c in W["constellations"]:
        need |= {h for l in c["lines"] for h in l if isinstance(h, int)}
    for k in FIGS + ["Argo"]:
        c = con["Car" if k == "Argo" else k]
        im = c.get("image")
        if not im:
            skipped.append((k, "no illustration in the set"))
            continue
        miss = [a["hip"] for a in im["anchors"] if a["hip"] not in hipIdx]
        if miss:
            skipped.append((k, "anchor star HIP %s not in stars.json" % miss))
            continue
        need |= {a["hip"] for a in im["anchors"]}
        art[k] = {"f": im["file"].split("/")[-1], "s": im["size"], "a": [[a["pos"][0], a["pos"][1], hipIdx[a["hip"]]] for a in im["anchors"]]}
    out = {"_about": "Constellation illustrations by Johan Meuris, from the Stellarium western sky culture (github.com/Stellarium/stellarium-skycultures, western/, commit 2d80ce7 of 3 Nov 2026, copied 22 Dec 2026), Free Art License 1.3; lines and data CC BY-SA. art: figure -> illustration file, size, three anchors [pixel x, pixel y, index in stars.json]. hip: Hipparcos number -> index in stars.json for the stars the figures use.",
           "art": art, "hip": {str(h): hipIdx[h] for h in sorted(need) if h in hipIdx}, "skipped": skipped}
    json.dump(out, open(sys.argv[4], "w"), separators=(",", ":"))
    print(len(art), "figures with art; skipped:", skipped, "; HIP stars:", len(out["hip"]))
