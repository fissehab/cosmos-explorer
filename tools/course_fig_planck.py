#!/usr/bin/env python3
"""Planck curves for the course lesson m5-l2-colour-hr (3,600 K, 5,772 K, 12,000 K), with the visible band.

  python3 tools/course_fig_planck.py > /tmp/planck.svg

Model: Planck's law B(lambda, T) = 2hc^2 / lambda^5 / (exp(hc / (lambda k T)) - 1), per unit surface area,
divided by the peak of the 5,772 K curve (the Sun's effective temperature, IAU 2015 Resolution B3).
Peaks from Wien's law, lambda_max = 2.898e6 nm K / T. Log vertical axis so all three curves fit.
"""
import math, sys

H, C, K = 6.62607015e-34, 2.99792458e8, 1.380649e-23
W, HT = 400, 318
X0, X1, Y0, Y1 = 60, 388, 26, 250
L0, L1 = 100.0, 2000.0                 # nm
LG0, LG1 = -2.0, 2.0                   # log10 of relative brightness
WIEN = 2.897771955e6                   # nm K

def B(lam_nm, T):
    l = lam_nm * 1e-9
    x = H * C / (l * K * T)
    return 2 * H * C * C / l ** 5 / math.expm1(x) if x < 700 else 0.0

REF = B(WIEN / 5772, 5772)
def X(l): return X0 + (l - L0) / (L1 - L0) * (X1 - X0)
def Y(v): return Y1 - (math.log10(v) - LG0) / (LG1 - LG0) * (Y1 - Y0)

def curve(T):
    pts = []
    l = L0
    while l <= L1 + 1e-9:
        v = B(l, T) / REF
        if 10 ** LG0 <= v <= 10 ** LG1: pts.append((X(l), Y(v)))
        elif v > 10 ** LG1 and pts: break
        l += 5 if l < 600 else 20
    return "M" + "L".join("%.1f %.1f" % p for p in pts)

def main():
    o = []; A = o.append
    A('<svg class="dg" viewBox="0 0 %d %d" role="img" aria-labelledby="f1-t f1-d">' % (W, HT))
    A('<title id="f1-t">Planck curves for three star temperatures</title>')
    A('<desc id="f1-d">Light given off per square metre against wavelength, for 12,000, 5,772 and 3,600 kelvin. The hotter curve is higher at every wavelength '
      'and peaks further to the blue: at about 241, 502 and 805 nanometres.</desc>')
    # visible band
    A('<rect class="dg-fill-light" x="%.1f" y="%d" width="%.1f" height="%d"/>' % (X(380), Y0, X(750) - X(380), Y1 - Y0))
    A('<text class="dg-lbl t-light" x="%.1f" y="%d">Visible</text>' % ((X(380) + X(750)) / 2, Y1 - 8))
    # grid, ticks
    for l in (500, 1000, 1500, 2000):
        x = X(l); A('<path class="dg-grid" d="M%.1f %dV%d"/>' % (x, Y0, Y1))
        A('<text class="dg-lbl dg-dim" x="%.1f" y="%d">%s</text>' % (x, Y1 + 20, format(l, ",")))
    for e, lab in ((-2, "0.01"), (-1, "0.1"), (0, "1"), (1, "10"), (2, "100")):
        y = Y(10 ** e); A('<path class="dg-grid" d="M%d %.1fH%d"/>' % (X0, y, X1))
        A('<text class="dg-lbl-e dg-dim" x="%d" y="%.1f">%s</text>' % (X0 - 6, y + 5, lab))
    A('<path class="dg-scaf" d="M%d %dV%dH%d"/>' % (X0, Y0, Y1, X1))
    A('<text class="dg-lbl" x="%d" y="%d">Wavelength (nanometres)</text>' % ((X0 + X1) // 2, Y1 + 44))
    A('<text class="dg-lbl" transform="translate(16 %d) rotate(-90)">Light per m² (Sun’s peak = 1)</text>' % ((Y0 + Y1) // 2))
    # curves, each with a peak tick and a label
    spec = ((12000, "dg-light", "t-light", "12,000 K", 1050, -9), (5772, "dg-focus", "t-focus", "5,772 K: the Sun", 1180, -9), (3600, "dg-line", "", "3,600 K: Betelgeuse", 1060, 26))
    for T, cls, tcls, lab, lx, dy in spec:
        A('<path class="%s" d="%s"/>' % (cls, curve(T)))
        lp = WIEN / T; vp = B(lp, T) / REF
        A('<path class="dg-scaf dg-dash" d="M%.1f %.1fV%d"/>' % (X(lp), Y(vp), Y1))
        ly = Y(B(lx, T) / REF) + dy
        A('<text class="dg-lbl-s %s" x="%.1f" y="%.1f">%s</text>' % (tcls, X(lx), ly, lab))
    A("</svg>")
    sys.stdout.write("".join(o) + "\n")
    for T, *_ in spec: print("peak %d K: %.0f nm" % (T, WIEN / T), file=sys.stderr)

if __name__ == "__main__":
    main()
