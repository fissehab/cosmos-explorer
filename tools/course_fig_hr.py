#!/usr/bin/env python3
"""HR diagram for the course lesson m5-l2-colour-hr, computed from the app's own data.

  python3 tools/course_fig_hr.py > /tmp/hr.svg      # paste the <svg> into course/m5-l2-colour-hr.html

Data:
  - data/catalog.json: the 129 named stars (B-V `bv`, absolute magnitude `M`), drawn as rings.
  - data/stars.json: every star within 20 pc (HYG v4.1) that has a measured colour, drawn as small dots.
    stars.json stores a blackbody RGB, not B-V, so B-V is recovered by inverting the build step
    (tools/build_catalog.py: B-V -> T by Ballesteros 2012 -> RGB from tools/star_color_lut.json).
    Stars without a measured B-V were packed as pure white; those are left out (mostly faint red dwarfs).
  - The Sun: B-V 0.65, M 4.83 (textbook values; not in the catalogue).
Output is classes only (course.css .dg system). Dots snap to a 2-unit grid (overlaps merge) and are written as one path of
relative moves, so the SVG stays near 14 KB.
"""
import array, base64, json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIM_PC = 20.0
W, H = 400, 470
X0, X1, Y0, Y1 = 58, 388, 40, 400            # plot box
BV0, BV1, M0, M1 = -0.4, 2.1, -8.0, 17.0      # axes (M increases downward)

def X(bv): return X0 + (bv - BV0) / (BV1 - BV0) * (X1 - X0)
def Y(m): return Y0 + (m - M0) / (M1 - M0) * (Y1 - Y0)
def ballesteros(bv): return 4600 * (1 / (0.92 * bv + 1.7) + 1 / (0.92 * bv + 0.62))

def bv_of_T(t):                                 # invert Ballesteros by bisection (T falls as B-V rises)
    lo, hi = -0.4, 2.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if ballesteros(mid) > t: lo = mid
        else: hi = mid
    return (lo + hi) / 2

lut = json.load(open(os.path.join(ROOT, "tools", "star_color_lut.json")))
LT, LRGB = lut["T"], lut["rgb_sun_white"]

def T_of_rgb(c):                                # nearest point on the piecewise-linear LUT curve
    best = (1e9, 0, 0.0)
    for k in range(len(LT) - 1):
        a, b = LRGB[k], LRGB[k + 1]
        d = [b[i] - a[i] for i in range(3)]; dd = sum(x * x for x in d) or 1e-9
        f = max(0.0, min(1.0, sum((c[i] - a[i]) * d[i] for i in range(3)) / dd))
        e = sum((c[i] - a[i] - f * d[i]) ** 2 for i in range(3))
        if e < best[0]: best = (e, k, f)
    _, k, f = best
    return math.exp(math.log(LT[k]) + f * (math.log(LT[k + 1]) - math.log(LT[k])))

def nearby():
    j = json.load(open(os.path.join(ROOT, "data", "stars.json")))
    P = array.array("f"); P.frombytes(base64.b64decode(j["pos"])); C = base64.b64decode(j["col"])
    out = set()
    for i in range(len(P) // 4):
        x, y, z, M = P[4 * i:4 * i + 4]
        if math.sqrt(x * x + y * y + z * z) / 3.26156 > LIM_PC: continue
        c = tuple(C[3 * i:3 * i + 3])
        if c == (255, 255, 255): continue
        bv = bv_of_T(T_of_rgb(c))
        if not (BV0 <= bv <= BV1 and M0 <= M <= M1): continue
        out.add((2 * round(X(bv) / 2), 2 * round(Y(M) / 2)))   # 2-unit grid: overlapping dots merge
    return sorted(out)

def main():
    cat = json.load(open(os.path.join(ROOT, "data", "catalog.json")))["stars"]
    named = {s["n"]: s for s in cat}
    dots = nearby()
    o = []; A = o.append
    A('<svg class="dg" viewBox="0 0 %d %d" role="img" aria-labelledby="f3-t f3-d">' % (W, H))
    A('<title id="f3-t">HR diagram of the stars in the explorer</title>')
    A('<desc id="f3-d">Absolute magnitude against B−V colour. Nearby stars form a diagonal main sequence from hot bright blue stars to cool dim red dwarfs. '
      'Giants sit above it on the right, supergiants across the top, and white dwarfs low on the left. The Sun is on the main sequence.</desc>')
    # frame and ticks
    A('<path class="dg-scaf" d="M%d %dV%dH%d"/>' % (X0, Y0, Y1, X1))
    for bv in (0, 0.5, 1.0, 1.5, 2.0):
        x = round(X(bv)); A('<path class="dg-grid" d="M%d %dV%d"/>' % (x, Y0, Y1))
        A('<text class="dg-lbl dg-dim" x="%d" y="%d">%s</text>' % (x, Y1 + 20, ("%g" % bv).replace("-", "−")))
    for m in (-5, 0, 5, 10, 15):
        y = round(Y(m)); A('<path class="dg-grid" d="M%d %dH%d"/>' % (X0, y, X1))
        A('<text class="dg-lbl-e dg-dim" x="%d" y="%d">%s</text>' % (X0 - 6, y + 5, ("%+d" % m if m else "0").replace("-", "−")))
    # temperature scale along the top (same Ballesteros relation as the app's star colours)
    for t, lab in ((10000, "10,000 K"), (5800, "5,800 K"), (3500, "3,500 K")):
        x = round(X(bv_of_T(t))); A('<path class="dg-scaf" d="M%d %dv-6"/>' % (x, Y0))
        A('<text class="dg-lbl dg-dim" x="%d" y="%d">%s</text>' % (x, Y0 - 10, lab))
    A('<text class="dg-lbl" x="%d" y="%d">B−V colour: bluer and hotter ← → redder and cooler</text>' % ((X0 + X1) // 2 - 4, Y1 + 44))
    A('<text class="dg-lbl" transform="translate(16 %d) rotate(-90)">Absolute magnitude (brighter ↑)</text>' % ((Y0 + Y1) // 2))
    # nearby stars (dots)
    # one path of short dashes; relative moves between dots (sorted by x, then y) keep the numbers small
    parts, px, py = [], None, None
    for x, y in dots:
        parts.append("M%d %d" % (x, y) if px is None else ("m%d %d" % (x - px, y - py)).replace(" -", "-"))
        parts.append("h1"); px, py = x + 1, y
    d = "".join(parts)
    A('<path class="dg-line" stroke-linecap="round" d="%s"/>' % d)
    # named stars (rings)
    A('<g class="dg-fill-light">' + "".join('<circle cx="%d" cy="%d" r="3"/>' % (round(X(s["bv"])), round(Y(s["M"]))) for s in cat if BV0 <= s["bv"] <= BV1) + "</g>")
    # region labels
    A('<text class="t-obs" font-style="italic" transform="translate(%d %d) rotate(%d)">Main sequence</text>' % (round(X(0.42)), round(Y(7.6)), 42))
    A('<text class="t-obs dg-lbl" font-style="italic" x="%d" y="%d">Giants</text>' % (round(X(1.45)), round(Y(2.6))))
    A('<text class="t-obs dg-lbl" font-style="italic" x="%d" y="%d">Supergiants</text>' % (round(X(1.2)), round(Y(-7.2))))
    A('<text class="t-obs dg-lbl" font-style="italic" x="%d" y="%d">White dwarfs</text>' % (round(X(0.3)), round(Y(16.2))))
    # labelled named stars: (name, label, anchor, dx, dy)
    for n, lab, anc, dx, dy in (("Rigel", "Rigel", "e", -6, 5), ("Deneb", "Deneb", "s", 6, 5), ("Betelgeuse", "Betelgeuse", "e", -6, 5),
                                ("Vega", "Vega", "e", -6, 2), ("Sirius", "Sirius", "s", 6, 8), ("Arcturus", "Arcturus", "e", -6, 5),
                                ("Proxima Centauri", "Proxima", "e", -6, 5), ("Van Maanen's Star", "Van Maanen's", "s", 6, 5)):
        s = named[n]
        A('<text class="dg-lbl-%s" x="%d" y="%d">%s</text>' % (anc, round(X(s["bv"])) + dx, round(Y(s["M"])) + dy, lab.replace("'", "’")))
    sx, sy = round(X(0.65)), round(Y(4.83))
    A('<g class="dg-focus"><circle cx="%d" cy="%d" r="5"/><text class="dg-lbl-s" x="%d" y="%d">Sun</text></g>' % (sx, sy, sx + 9, sy + 5))
    A("</svg>")
    svg = "".join(o)
    sys.stdout.write(svg + "\n")
    print(f"<!-- {len(dots)} dots, {len(cat)} named, {len(svg)} bytes -->", file=sys.stderr)

if __name__ == "__main__":
    main()
