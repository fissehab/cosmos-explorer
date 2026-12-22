#!/usr/bin/env python3
"""Course figure for m2-l1-rocky-worlds: mean temperature against distance from the Sun for the rocky planets.

Data: NASA Goddard Planetary Fact Sheet (https://nssdc.gsfc.nasa.gov/planetary/factsheet/, updated 13 Nov 2026),
rows "Distance from Sun (10^6 km)" and "Mean Temperature (C)". Prints the inner SVG markup (course .dg classes only)
to paste into the lesson's <svg class="dg" viewBox="0 0 400 360">.

  python3 tools/course_fig_temps.py
"""
DATA = [("Mercury", 57.9, 167), ("Venus", 108.2, 464), ("Earth", 149.6, 15), ("Mars", 228.0, -65)]
X0, X1, XMAX = 70, 380, 250          # px for 0 and XMAX million km
Y0, Y1, TMIN, TMAX = 300, 40, -150, 500

def X(d): return X0 + (X1 - X0) * d / XMAX
def Y(t): return Y0 - (Y0 - Y1) * (t - TMIN) / (TMAX - TMIN)
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")

def main():
    o = []
    for t in range(-100, TMAX + 1, 100):
        o.append(f'<line class="dg-grid" x1="{X0}" y1="{f(Y(t))}" x2="{X1}" y2="{f(Y(t))}"/>'
                 f'<text class="dg-lbl-e dg-dim" x="{X0 - 6}" y="{f(Y(t) + 5)}">' + f"{t:,} °C".replace("-", "−") + '</text>')
    for d in (0, 100, 200):
        o.append(f'<text class="dg-lbl dg-dim" x="{f(X(d))}" y="{Y0 + 22}">{d}</text>')
    o.append(f'<line class="dg-scaf" x1="{X0}" y1="{Y0}" x2="{X1}" y2="{Y0}"/>')
    o.append(f'<text class="dg-lbl dg-dim" x="{f((X0 + X1) / 2)}" y="{Y0 + 44}">Distance from the Sun, million km</text>')
    o.append(f'<text class="dg-lbl-s dg-title" x="4" y="18">Average temperature</text>')
    others = [p for p in DATA if p[0] != "Venus"]
    o.append('<path class="dg-wrong" d="M' + "L".join(f"{f(X(d))} {f(Y(t))}" for _, d, t in others) + '"/>')
    o.append(f'<text class="dg-lbl-s t-wrong" x="{f(X(150) + 8)}" y="{f(Y(80))}">closer, hotter?</text>')
    for n, d, t in DATA:
        x, y = X(d), Y(t)
        if n == "Venus":
            o.append(f'<g class="dg-focus"><circle cx="{f(x)}" cy="{f(y)}" r="8"/><text class="dg-lbl-s" x="{f(x + 14)}" y="{f(y + 5)}">Venus · 464 °C</text></g>')
            continue
        o.append(f'<circle class="dg-fill-obs" cx="{f(x)}" cy="{f(y)}" r="6"/>')
        lab = f"{n} · {t:,} °C".replace("-", "−")
        if n == "Mars":
            o.append(f'<text class="dg-lbl-e" x="{f(x + 20)}" y="{f(y + 26)}">{lab}</text>')
        else:
            o.append(f'<text class="dg-lbl-s" x="{f(x + 12)}" y="{f(y - 6)}">{lab}</text>')
    print("\n".join(o))

if __name__ == "__main__":
    main()
