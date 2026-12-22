#!/usr/bin/env python3
"""Rotation curve of the spiral galaxy NGC 3198 for the course lesson m6-l2-dark-matter.

  python3 tools/course_fig_rotation.py > /tmp/rot.svg

Data: SPARC (Lelli, McGaugh & Schombert 2016, AJ 152, 157), file NGC3198_rotmod.dat from
http://astroweb.cwru.edu/SPARC/ (Rotmod_LTG.zip), copied below: radius (kpc), observed speed and its error (km/s),
and the speeds the gas and the stellar disc alone would give (km/s, disc for 1 solar mass per solar luminosity at 3.6 um).
Distance used by SPARC: 13.8 Mpc.
"Expected" = speed from the visible matter only: sqrt(Vgas|Vgas| + 0.5 Vdisk^2), with the usual 0.5 M_sun/L_sun at 3.6 um.
"Kepler" = the fall-off if all that visible mass sat inside 10 kpc: Vexp(10 kpc) * sqrt(10 / r).
"""
import math, sys

# (R kpc, Vobs, errV, Vgas, Vdisk)
D = [(0.32, 24.4, 35.9, 0.0, 63.28), (0.64, 43.3, 16.3, 0.0, 73.66), (0.96, 45.5, 16.1, 0.0, 78.98), (1.28, 58.5, 15.4, 0.35, 82.7),
     (1.61, 68.8, 7.61, 0.15, 84.22), (1.93, 76.9, 10.3, -0.05, 83.17), (2.24, 82.0, 8.09, -0.47, 87.04), (2.57, 86.9, 7.6, -0.95, 88.91),
     (2.89, 97.6, 3.03, -1.43, 88.98), (3.21, 100.0, 5.31, -1.14, 93.81), (3.54, 107.0, 7.51, -0.39, 101.22), (3.85, 113.0, 7.32, 0.36, 108.53),
     (4.17, 117.0, 5.21, 1.52, 115.51), (4.5, 119.0, 5.67, 3.07, 120.51), (4.82, 127.0, 5.39, 4.63, 125.42), (5.15, 132.0, 4.34, 6.02, 129.4),
     (5.46, 134.0, 2.36, 7.16, 133.15), (5.78, 137.0, 0.89, 8.31, 136.45), (6.1, 140.0, 2.84, 9.46, 139.41), (6.43, 142.0, 0.88, 10.61, 141.85),
     (6.74, 144.0, 1.23, 11.77, 142.32), (7.06, 146.0, 1.57, 12.87, 140.94), (8.04, 147.0, 3.0, 16.39, 135.68), (9.04, 148.0, 3.0, 20.03, 130.79),
     (10.04, 152.0, 2.0, 23.68, 128.1), (11.04, 155.0, 2.0, 27.08, 126.67), (12.05, 156.0, 2.0, 30.11, 124.98), (14.05, 157.0, 2.0, 34.48, 118.12),
     (16.07, 153.0, 2.0, 36.43, 108.22), (18.13, 153.0, 2.0, 37.76, 101.1), (20.05, 154.0, 2.0, 39.83, 96.4), (22.12, 153.0, 2.0, 40.92, 91.56),
     (24.03, 150.0, 2.0, 41.77, 87.03), (26.1, 149.0, 2.0, 43.71, 82.67), (28.16, 148.0, 2.0, 45.41, 79.06), (30.08, 146.0, 2.0, 45.29, 76.07),
     (32.14, 147.0, 2.0, 44.56, 73.27), (34.06, 148.0, 2.0, 44.81, 70.91), (36.12, 148.0, 2.0, 45.9, 68.62), (38.19, 149.0, 2.0, 46.75, 66.59),
     (40.1, 150.0, 2.0, 47.48, 64.84), (42.17, 150.0, 3.0, 48.93, 63.1), (44.08, 149.0, 3.0, 47.84, 61.63)]
UPS = 0.5
W, HT = 400, 300
X0, X1, Y0, Y1 = 58, 388, 20, 236
R1, V1 = 46.0, 180.0

def X(r): return X0 + r / R1 * (X1 - X0)
def Y(v): return Y1 - v / V1 * (Y1 - Y0)
def vexp(g, d): return math.sqrt(max(0.0, g * abs(g) + UPS * d * d))

def main():
    o = []; A = o.append
    A('<svg class="dg" viewBox="0 0 %d %d" role="img" aria-labelledby="f2-t f2-d">' % (W, HT))
    A('<title id="f2-t">Rotation curve of the galaxy NGC 3198</title>')
    A('<desc id="f2-d">Orbital speed against distance from the centre. The measured speeds rise to about 150 km/s by 8 kpc and stay flat out to 44 kpc. '
      'The speed expected from the stars and gas we can see peaks near 7 kpc and then falls, to about 65 km/s at 44 kpc.</desc>')
    for r in (10, 20, 30, 40):
        x = X(r); A('<path class="dg-grid" d="M%.1f %dV%d"/>' % (x, Y0, Y1))
        A('<text class="dg-lbl dg-dim" x="%.1f" y="%d">%d</text>' % (x, Y1 + 20, r))
    for v in (50, 100, 150):
        y = Y(v); A('<path class="dg-grid" d="M%d %.1fH%d"/>' % (X0, y, X1))
        A('<text class="dg-lbl-e dg-dim" x="%d" y="%.1f">%d</text>' % (X0 - 6, y + 5, v))
    A('<text class="dg-lbl-e dg-dim" x="%d" y="%d">0</text>' % (X0 - 6, Y1 + 5))
    A('<path class="dg-scaf" d="M%d %dV%dH%d"/>' % (X0, Y0, Y1, X1))
    A('<text class="dg-lbl" x="%d" y="%d">Distance from the centre (kpc)</text>' % ((X0 + X1) // 2, Y1 + 44))
    A('<text class="dg-lbl" transform="translate(16 %d) rotate(-90)">Orbital speed (km/s)</text>' % ((Y0 + Y1) // 2))
    # expected from visible matter
    A('<path class="dg-model" d="M%s"/>' % "L".join("%.1f %.1f" % (X(r), Y(vexp(g, d))) for r, _, _, g, d in D))
    # Kepler fall-off beyond 10 kpc
    r10 = [row for row in D if row[0] > 10][0]; v10 = vexp(r10[3], r10[4])
    A('<path class="dg-scaf dg-dash" d="M%s"/>' % "L".join("%.1f %.1f" % (X(r), Y(v10 * math.sqrt(r10[0] / r))) for r in [r10[0] + i for i in range(0, 35, 2)]))
    # observed, with error bars
    A('<path class="dg-obs" d="%s"/>' % "".join("M%.1f %.1fV%.1f" % (X(r), Y(min(V1, v + e)), Y(max(0, v - e))) for r, v, e, _, _ in D if e > 2.5))
    A('<g class="dg-fill-obs">' + "".join('<circle cx="%.1f" cy="%.1f" r="2.4"/>' % (X(r), Y(v)) for r, v, _, _, _ in D) + "</g>")
    # labels
    A('<text class="dg-lbl-s t-obs" x="%.1f" y="%.1f">Measured: flat</text>' % (X(17), Y(150) - 12))
    A('<text class="dg-lbl-s t-model" x="%.1f" y="%.1f">Expected from stars and gas</text>' % (X(14.5), Y(vexp(47.5, 64.8)) - 34))
    A('<text class="dg-lbl-s dg-dim" x="%.1f" y="%.1f">Kepler: 1/√r</text>' % (X(30), Y(v10 * math.sqrt(r10[0] / 44)) + 22))
    A("</svg>")
    sys.stdout.write("".join(o) + "\n")
    print("Vexp at %.1f kpc = %.0f km/s; at 44 kpc = %.0f km/s" % (r10[0], v10, vexp(47.84, 61.63)), file=sys.stderr)

if __name__ == "__main__":
    main()
