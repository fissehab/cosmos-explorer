#!/usr/bin/env python3
"""Computed figures for Module 7 of the course (W4): the Hubble diagram and the three distances.

The cosmology is the app's own level-6 model (index.html, `cosmo()`): flat, Omega_m = 0.315,
Omega_rad = 9.2e-5, Omega_Lambda = 1 - Omega_m - Omega_rad, D_H = 977.8 / H0 in Gly.

  python3 tools/course_fig_cosmo.py numbers                  # the model values quoted in the lessons
  python3 tools/course_fig_cosmo.py hubble PANTHEON+SH0ES.dat  # Hubble-diagram SVG (stdout)
  python3 tools/course_fig_cosmo.py three                    # three-distances SVG (stdout)

Data for the Hubble diagram: the Pantheon+SH0ES distance table (Scolnic et al. 2022; Brout et al. 2022;
Riess et al. 2022), file Pantheon+_Data/4_DISTANCES_AND_COVAR/Pantheon+SH0ES.dat from
https://github.com/PantheonPlusSH0ES/DataRelease . We plot the supernovae flagged USED_IN_SH0ES_HF
(the Hubble-flow sample, 0.023 < z < 0.15), one point per supernova, with distances from MU_SH0ES.
"""
import math, sys

OM, ORAD = 0.315, 9.2e-5
C_KMS = 299792.458
MLY_PER_MPC = 3.26156


def E(a):
    OL = 1 - OM - ORAD
    return math.sqrt(ORAD / a**4 + OM / a**3 + OL)


def integ(a0, a1, f, n=4000):
    """Simpson's rule in ln a, exactly as the app does it."""
    l0 = math.log(a0); h = (math.log(a1) - l0) / n; s = 0.0
    for i in range(n + 1):
        a = math.exp(l0 + i * h); w = 1 if i in (0, n) else (4 if i % 2 else 2)
        s += w * f(a) * a
    return s * h / 3


def cosmo(z, H0=67.4):
    DH = 977.8 / H0
    a = 1 / (1 + z)
    return {"dc": DH * integ(a, 1, lambda x: 1 / (x * x * E(x))),      # proper distance today, Gly
            "look": DH * integ(a, 1, lambda x: 1 / (x * E(x))),        # lookback time, Gyr (= light-travel distance, Gly)
            "age": DH * integ(1e-9, a, lambda x: 1 / (x * E(x))),      # age of the universe then, Gyr
            "DH": DH, "eh": DH * integ(1, 1e5, lambda x: 1 / (x * x * E(x)))}


def numbers():
    for H0 in (67.4, 73.5):
        c0, cm = cosmo(0, H0), cosmo(1089, H0)
        ph = 977.8 / H0 * integ(1e-12, 1, lambda x: 1 / (x * x * E(x)), 20000)
        print(f"H0={H0}: age {c0['age']:.3f} Gyr | CMB now {cm['dc']:.2f} Gly | CMB at emission {cm['dc']*1e3/1090:.1f} Mly | "
              f"light travelled {cm['look']:.3f} Gyr | recombination at {cm['age']*1e6:.0f} kyr | Hubble radius {cm['DH']:.2f} | "
              f"event horizon {cm['eh']:.2f} | particle horizon {ph:.2f} Gly")
    best = max(((cosmo(z)["dc"] / (1 + z), z) for z in [i / 100 for i in range(50, 400)]))
    print(f"distance at emission peaks at {best[0]:.2f} Gly near z = {best[1]:.2f}")
    for z in (0.0231, 0.158, 1, 2, 10.6, 14.18, 14.44):
        k = cosmo(z)
        print(f"z={z}: now {k['dc']:.2f} Gly | travel {k['look']:.2f} | then {k['dc']/(1+z)*1e3:.0f} Mly | age then {k['age']*1e3:.0f} Myr")
    for H0 in (67.4, 73.5):
        print(f"Coma cz/H0 at {H0}: {0.0231*C_KMS/H0:.1f} Mpc = {0.0231*C_KMS/H0*MLY_PER_MPC:.0f} Mly")
    # where does the recession speed equal c? (D = D_H)
    lo, hi = 0.1, 5
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cosmo(mid)["dc"] < cosmo(0)["DH"] else (lo, mid)
    print(f"galaxies recede at c (today) from z = {lo:.2f}")


def fmt(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def hubble(path):
    rows = [l.split() for l in open(path)]
    h, rows = rows[0], rows[1:]
    ix = {k: h.index(k) for k in ("CID", "zHD", "MU_SH0ES", "USED_IN_SH0ES_HF")}
    sn = {}
    for r in rows:
        if r[ix["USED_IN_SH0ES_HF"]] != "1": continue
        sn.setdefault(r[ix["CID"]], []).append((float(r[ix["zHD"]]), float(r[ix["MU_SH0ES"]])))
    pts = []
    for v in sn.values():
        z = sum(p[0] for p in v) / len(v); mu = sum(p[1] for p in v) / len(v)
        pts.append((10 ** (mu / 5 - 5), C_KMS * z))       # luminosity distance (Mpc), cz (km/s)
    X0, X1, Y0, Y1 = 62, 384, 34, 262          # plot box in SVG units
    XM, YM = 700.0, 45000.0
    sx = lambda d: X0 + (X1 - X0) * d / XM
    sy = lambda v: Y1 - (Y1 - Y0) * v / YM
    o = ['<svg class="dg" viewBox="0 0 400 330" role="img" aria-labelledby="f1-t f1-d">',
         '<title id="f1-t">Hubble diagram of nearby supernovae</title>',
         f'<desc id="f1-d">{len(pts)} Type Ia supernovae from the Pantheon+ survey. Recession speed rises in step with distance. '
         'The points follow the steeper line for a Hubble constant of 73.5 rather than the line for 67.4.</desc>']
    for d in range(0, 701, 100):
        o.append(f'<line class="dg-grid" x1="{sx(d):.0f}" y1="{Y0}" x2="{sx(d):.0f}" y2="{Y1}"/>')
        if d % 200 == 0: o.append(f'<text class="dg-lbl dg-dim" x="{sx(d):.0f}" y="{Y1+20}">{d}</text>')
    for v in range(0, 45001, 10000):
        o.append(f'<line class="dg-grid" x1="{X0}" y1="{sy(v):.0f}" x2="{X1}" y2="{sy(v):.0f}"/>')
        o.append(f'<text class="dg-lbl-e dg-dim" x="{X0-6}" y="{sy(v)+5:.1f}">{v//1000 if v else 0}{"k" if v else ""}</text>')
    o.append(f'<path class="dg-scaf" d="M{X0} {Y0}V{Y1}H{X1}"/>')
    o.append(f'<text class="dg-lbl" x="{(X0+X1)/2:.0f}" y="{Y1+44}">Luminosity distance (megaparsecs)</text>')
    o.append(f'<text class="dg-lbl-s" x="4" y="18">Recession speed cz (km/s)</text>')
    o.append('<g class="dg-obs">' + "".join(f'<circle cx="{sx(d):.0f}" cy="{sy(v):.0f}" r="2.2"/>' for d, v in sorted(pts)) + '</g>')
    # model curves: cz against luminosity distance d_L = (1+z) D_C, from the app's cosmology
    for H0, cls, lab in ((67.4, "dg-model", "67.4"), (73.5, "dg-focus", "73.5")):
        seg = []
        for i in range(0, 61):
            z = 0.16 * i / 60
            dl = (1 + z) * cosmo(z, H0)["dc"] * 1e3 / MLY_PER_MPC
            if dl > XM or C_KMS * z > YM: break
            seg.append(f'{sx(dl):.1f} {sy(C_KMS*z):.1f}')
        o.append(f'<path class="{cls}" d="M{"L".join(seg)}"/>')
    # labels at the curve ends
    o.append(f'<text class="dg-lbl-e t-focus" x="{sx(520):.0f}" y="{sy(41500):.0f}">H₀ = 73.5</text>')
    o.append(f'<text class="dg-lbl-s t-model" x="{sx(600):.0f}" y="{sy(33000):.0f}">67.4</text>')
    o.append('</svg>')
    print("\n".join(o))
    import statistics
    hs = [v / d for d, v in pts]
    print(f"<!-- {len(pts)} SNe; d range {min(p[0] for p in pts):.0f}-{max(p[0] for p in pts):.0f} Mpc; median cz/d_L {statistics.median(hs):.1f} -->", file=sys.stderr)


def three():
    """Three distances against redshift, on a log(1+z) axis from z = 0 to 1089."""
    X0, X1, Y0, Y1 = 50, 384, 34, 262
    LMAX = math.log10(1090)
    YMAX = 50.0
    sx = lambda z: X0 + (X1 - X0) * math.log10(1 + z) / LMAX
    sy = lambda d: Y1 - (Y1 - Y0) * d / YMAX
    zs = [10 ** (LMAX * i / 160) - 1 for i in range(161)]
    ks = [(z, cosmo(z)) for z in zs]
    o = ['<svg class="dg" viewBox="0 0 400 330" role="img" aria-labelledby="f2-t f2-d">',
         '<title id="f2-t">Three distances against redshift</title>',
         '<desc id="f2-d">Computed from the app\'s model with a Hubble constant of 67.4. Distance today climbs to about 45 billion light-years. '
         'Light-travel distance levels off at 13.8. Distance when the light left peaks near 5.8 at redshift 1.6, then falls to 0.04.</desc>']
    for d in range(0, 51, 10):
        o.append(f'<line class="dg-grid" x1="{X0}" y1="{sy(d):.1f}" x2="{X1}" y2="{sy(d):.1f}"/>')
        o.append(f'<text class="dg-lbl-e dg-dim" x="{X0-6}" y="{sy(d)+5:.1f}">{d}</text>')
    for z, lab in ((0, "0"), (1, "1"), (10, "10"), (100, "100"), (1089, "1089")):
        o.append(f'<line class="dg-grid" x1="{sx(z):.1f}" y1="{Y0}" x2="{sx(z):.1f}" y2="{Y1}"/>')
        o.append(f'<text class="dg-lbl dg-dim" x="{sx(z):.1f}" y="{Y1+20}">{lab}</text>')
    o.append(f'<path class="dg-scaf" d="M{X0} {Y0}V{Y1}H{X1}"/>')
    o.append(f'<text class="dg-lbl" x="{(X0+X1)/2:.0f}" y="{Y1+44}">Redshift z (log scale of 1 + z)</text>')
    o.append('<text class="dg-lbl-s" x="4" y="18">Billion light-years</text>')
    curves = (("dc", "dg-focus", lambda z, k: k["dc"]),
              ("look", "dg-light", lambda z, k: k["look"]),
              ("then", "dg-model", lambda z, k: k["dc"] / (1 + z)))
    for _, cls, f in curves:
        o.append(f'<path class="{cls}" d="M' + "L".join(f"{sx(z):.1f} {sy(f(z, k)):.2f}" for z, k in ks) + '"/>')
    o.append(f'<text class="dg-lbl-e t-focus" x="{sx(1089)-4:.0f}" y="{sy(45.2)-8:.0f}">Distance today 45</text>')
    o.append(f'<text class="dg-lbl-e t-light" x="{sx(1089)-4:.0f}" y="{sy(13.8)-8:.0f}">Light-travel 13.8</text>')
    o.append(f'<text class="dg-lbl-s t-model" x="{sx(2.2):.0f}" y="{sy(8.2):.0f}">When it left: peak 5.8</text>')
    o.append('</svg>')
    print("\n".join(o))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "numbers"
    if cmd == "numbers": numbers()
    elif cmd == "hubble": hubble(sys.argv[2])
    elif cmd == "three": three()
    else: print(__doc__)
