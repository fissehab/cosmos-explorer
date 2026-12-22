"""Build data/stars.json from the HYG database v4.1 (CC BY-SA 4.0, https://codeberg.org/astronexus/hyg).

usage: python3 tools/build_catalog.py hyg_v41.csv data/stars.json

Keeps every star with a measured distance below 1,000 parsecs (HYG order), converts HYG's equatorial
x,y,z (parsecs) to galactic coordinates in light-years (IAU J2000 rotation, x 3.26156), and packs
float32 x,y,z,absmag plus uint8 RGB as base64. Colour: temperature from B-V (Ballesteros 2012),
then the blackbody colour from tools/star_color_lut.json with the Sun as white.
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
pos, col, named = bytearray(), bytearray(), {}
for r in csv.DictReader(open(sys.argv[1])):
    d = float(r["dist"])
    if not 0 < d < 1000:
        continue
    p = gal(float(r["x"]), float(r["y"]), float(r["z"]))
    pos += struct.pack("<4f", *p, float(r["absmag"]))
    col += bytes(colour(r["ci"]))
    if r["proper"] in ("Sirius", "Alcyone"):
        named[r["proper"]] = [round(v, 2) for v in p]
json.dump({"pos": base64.b64encode(pos).decode(), "col": base64.b64encode(col).decode()}, open(sys.argv[2], "w"), separators=(",", ":"))
print(len(col) // 3, "stars;", named)
