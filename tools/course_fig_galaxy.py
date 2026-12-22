#!/usr/bin/env python3
"""Two figures for the course lesson m6-l1-milky-way.

  python3 tools/course_fig_galaxy.py disc > /tmp/disc.svg     # face-on and edge-on sketch (f2)
  python3 tools/course_fig_galaxy.py s2   > /tmp/s2.svg       # the orbit of S2 around Sagittarius A* (f3)

disc: a schematic. Sun at 8.275 kpc from the centre (GRAVITY 2021, the app's value), disc about 30 kpc across,
      bar about 8 kpc long tilted 27 degrees to the Sun-centre line (the app's Sgr A* card), two log-spiral arms
      (pitch 12 degrees) only to suggest the pattern. Not a map.
s2:   the true shape of S2's orbit in its own plane, from GRAVITY Collaboration (2020, A&A 636, L5):
      semi-major axis 0.1251 arcsec, eccentricity 0.885, period 16.05 yr; at R0 = 8,275 pc (GRAVITY 2021), a = 1,035 AU.
"""
import math, sys

def disc():
    W, H = 400, 372
    cx, cy, k = 200, 122, 6.0           # 6 units per kpc
    o = []; A = o.append
    A('<svg class="dg" viewBox="0 0 %d %d" role="img" aria-labelledby="f2-t f2-d">' % (W, H))
    A('<title id="f2-t">The Milky Way face-on and edge-on</title>')
    A('<desc id="f2-d">Top: the disc seen from above, about 30 kpc across, with a central bar and spiral arms. The Sun sits 8.3 kpc from the centre. '
      'Bottom: the same galaxy from the side: a thin disc about 0.3 kpc thick with a central bulge, inside a roughly spherical halo of globular clusters.</desc>')
    A('<text class="dg-lbl dg-dim" x="%d" y="14">Face-on (from above)</text>' % cx)
    A('<circle class="dg-scaf" cx="%d" cy="%d" r="%g"/>' % (cx, cy, 15 * k))
    # two arms, log spirals r = r0 exp(b theta), drawn as a model
    b = math.tan(math.radians(12))
    for ph in (0, math.pi):
        pts = []
        t = 0.0
        while True:
            r = 3.2 * math.exp(b * t)
            if r > 14.5: break
            th = t + ph + 0.5
            pts.append((cx + k * r * math.cos(th), cy + k * r * math.sin(th)))
            t += 0.12
        A('<path class="dg-model" d="M%s"/>' % "L".join("%.1f %.1f" % p for p in pts))
    # bar: 8 kpc long, 27 degrees to the Sun-centre line (the Sun is straight below the centre)
    ang = math.radians(90 - 27); hx, hy = 4 * k * math.cos(ang), 4 * k * math.sin(ang)
    A('<path class="dg-line" d="M%.1f %.1fL%.1f %.1f"/>' % (cx - hx, cy - hy, cx + hx, cy + hy))
    A('<circle class="dg-node" cx="%d" cy="%d" r="4"/>' % (cx, cy))
    A('<text class="dg-lbl-s" x="%d" y="%d">bar and centre</text>' % (cx + 30, cy - 10))
    sx, sy = cx, cy + 8.275 * k
    A('<path class="dg-scaf dg-dash" d="M%d %dV%.1f"/>' % (cx, cy + 5, sy - 5))
    A('<g class="dg-focus"><circle cx="%d" cy="%.1f" r="4.5"/><text class="dg-lbl-s" x="%d" y="%.1f">Sun: 8.3 kpc</text></g>' % (sx, sy, sx + 10, sy + 5))
    A('<text class="dg-lbl-s t-model" x="%d" y="%d">arms (a model)</text>' % (cx + 60, cy + 92))
    # scale bar 10 kpc
    A('<path class="dg-line" d="M20 %dh%g"/><text class="dg-lbl" x="%g" y="%d">10 kpc</text>' % (cy + 82, 10 * k, 20 + 5 * k, cy + 100))
    # edge-on
    ey = 312
    A('<text class="dg-lbl dg-dim" x="%d" y="%d">Edge-on (from the side)</text>' % (cx, ey - 62))
    gl = [(-9, -6), (-5, 4.5), (2, -7.5), (8, 6), (11, -3), (-13.5, 4), (4, 8.5), (-2, -9), (6.5, -5), (-7.5, 7.5), (13, 1.5), (-13, -6.5)]
    A('<g class="dg-dim">' + "".join('<circle cx="%.1f" cy="%.1f" r="2"/>' % (cx + 4.6 * x, ey + 4.6 * y) for x, y in gl) + "</g>")
    A('<ellipse class="dg-fill-light" cx="%d" cy="%d" rx="%g" ry="3"/>' % (cx, ey, 15 * k))
    A('<ellipse class="dg-fill-light" cx="%d" cy="%d" rx="16" ry="10"/>' % (cx, ey))
    A('<g class="dg-focus"><circle cx="%.1f" cy="%d" r="4"/></g>' % (cx - 8.275 * k, ey))
    A('<text class="dg-lbl-s" x="%d" y="%d">thin disc,</text><text class="dg-lbl-s" x="%d" y="%d">0.3 kpc thick</text>' % (cx + 15 * k + 6, ey - 4, cx + 15 * k + 6, ey + 14))
    A('<text class="dg-lbl t-focus" x="%.1f" y="%d">Sun</text>' % (cx - 8.275 * k, ey - 14))
    A('<text class="dg-lbl-s" x="%d" y="%d">bulge</text>' % (cx + 4, ey - 16))
    A('<text class="dg-lbl-s dg-dim" x="%d" y="%d">halo of globular clusters</text>' % (cx - 30, ey + 58))
    A("</svg>")
    return "".join(o)

def s2():
    a, e = 1035.0, 0.884
    b = a * math.sqrt(1 - e * e)
    W, H = 400, 236
    s = 0.158                          # units per AU
    fx, fy = 44 + a * (1 - e) * s, 112  # focus (Sgr A*)
    cx = fx + a * e * s
    o = []; A = o.append
    A('<svg class="dg" viewBox="0 0 %d %d" role="img" aria-labelledby="f3-t f3-d">' % (W, H))
    A('<title id="f3-t">The orbit of the star S2 around Sagittarius A*</title>')
    A('<desc id="f3-d">A long thin ellipse, about 2,070 AU end to end, with the black hole at one focus near the left end. '
      'S2 comes within about 120 AU of it, and swings out to about 1,950 AU, once every 16 years. Neptune\'s orbit, drawn to the same scale, is a dot.</desc>')
    A('<defs><marker id="f3-ah" viewBox="0 0 10 7" refX="9" refY="3.5" markerWidth="10" markerHeight="7" orient="auto-start-reverse"><path class="dg-ah-obs" d="M0 0L10 3.5 0 7z"/></marker></defs>')
    A('<ellipse class="dg-obs" cx="%.1f" cy="%d" rx="%.1f" ry="%.1f"/>' % (cx, fy, a * s, b * s))
    # direction arrow along the upper arc
    t0, t1 = math.radians(110), math.radians(80)
    p0 = (cx + a * s * math.cos(t0), fy - b * s * math.sin(t0)); p1 = (cx + a * s * math.cos(t1), fy - b * s * math.sin(t1))
    A('<path class="dg-obs" d="M%.1f %.1fL%.1f %.1f" marker-end="url(#f3-ah)"/>' % (p0[0], p0[1] - 8, p1[0], p1[1] - 8))
    A('<circle class="dg-scaf" cx="%.1f" cy="%d" r="%.1f"/>' % (fx, fy, 30 * s))
    A('<g class="dg-focus"><circle cx="%.1f" cy="%d" r="2"/><text class="dg-lbl-s" x="%.1f" y="%d">Sgr A*</text></g>' % (fx, fy, fx + 12, fy + 5))
    A('<text class="dg-lbl-s t-obs" x="%.1f" y="%d">S2</text>' % (p1[0] + 8, p1[1] - 12))
    A('<path class="dg-scaf" d="M%.1f %dV%d"/>' % (44, fy - 6, fy + 50))
    A('<text class="dg-lbl-s" x="20" y="%d">closest: about 120 AU</text>' % (fy + 68))
    A('<text class="dg-lbl-s dg-dim" x="20" y="%d">(2002 and 2018)</text>' % (fy + 86))
    A('<text class="dg-lbl-e" x="%.1f" y="%d">farthest: about 1,950 AU</text>' % (cx + a * s, fy + 104))
    A('<text class="dg-lbl-s dg-dim" x="%.1f" y="%d">ring: Neptune\'s orbit, to scale</text>' % (fx + 12, fy + 26))
    A('<path class="dg-line" d="M%.1f %dh%.1f"/><text class="dg-lbl" x="%.1f" y="%d">500 AU</text>' % (cx + 50, fy - 26, 500 * s, cx + 50 + 250 * s, fy - 34))
    A("</svg>")
    return "".join(o)

if __name__ == "__main__":
    sys.stdout.write({"disc": disc, "s2": s2}[sys.argv[1]]() + "\n")
