#!/usr/bin/env python3
"""Build tex/sun171.jpg: the whole Sun in extreme ultraviolet at 171 Å on 12 April 2014, as a Carrington map.

Three spacecraft saw the Sun at nearly the same moment that day: SDO from Earth's side, and STEREO-A and STEREO-B
from almost behind it. Together they cover every longitude. Their pictures come from Helioviewer (helioviewer.org,
ESA and NASA) as JPEG 2000 files with their FITS headers:
  SDO/AIA 171       2014-04-12 00:00:11  image id 34336936
  STEREO-A/EUVI 171 2014-04-12 00:36:00  image id 120792951  (the 00:00 frame lacks a block of data)
  STEREO-B/EUVI 171 2014-04-12 00:14:40  image id 124672502
NASA data, public domain. The SDO frame is the same moment as the first frame of tex/sun_sdo171_1024.mp4, so the
map's near side matches the video the explorer shows on Earth's side.

Each map pixel (Carrington longitude and latitude on a sphere of 696,000 km) is projected into each picture from that
spacecraft's position (CRLN_OBS, CRLT_OBS, DSUN_OBS, gnomonic helioprojective), and the pictures are blended with
weights that favour the one seeing it most face-on. The two STEREO pictures are matched to SDO's brightness
distribution on the disc, and grey is turned into the gold of the video with a colour curve read from the video's
first frame against the SDO picture. Polar regions are seen edge-on by all three and are blurred; two slivers near
the poles that none saw (0.6% of the map) are filled with a blur of their surroundings.

Map: u = Carrington longitude / 360 (0 at the left edge), north at the top. The explorer turns the Sun by the IAU
prime meridian W = 84.176° + 14.1844°·d, so the map shows the right longitudes on any date.

Usage: python3 tools/build_sun_map.py [--work DIR]   (downloads with curl; needs numpy, scipy, Pillow with JPEG 2000)
"""
import argparse, math, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IDS = {"sdo": 34336936, "sta": 120792951, "stb": 124672502}
API = "https://api.helioviewer.org/v2/"
R_SUN = 6.96e8           # m, the reference radius Helioviewer and SunPy use
W, H = 2048, 1024
ARC = math.pi / 180 / 3600


def fetch(work):
    out = {}
    for k, i in IDS.items():
        j, x = os.path.join(work, f"{k}.jp2"), os.path.join(work, f"{k}.xml")
        for f, ep in ((j, "getJP2Image"), (x, "getJP2Header")):
            if not os.path.exists(f):
                subprocess.run(["curl", "-sSfL", "-o", f, f"{API}{ep}/?id={i}"], check=True)
        hdr = open(x).read()
        g = lambda key: float(re.search(rf"<{key}>([^<]*)</{key}>", hdr).group(1))
        img = np.asarray(Image.open(j)).astype(np.float32)
        rot = g("CROTA2") if "<CROTA2>" in hdr else g("CROTA")
        assert abs(rot) < .01, (k, rot)
        out[k] = dict(img=img, L0=g("CRLN_OBS"), B0=g("CRLT_OBS") * math.pi / 180, D=g("DSUN_OBS"),
                      cx=g("CRPIX1") - 1, cy=g("CRPIX2") - 1, dx=g("CDELT1"), dy=g("CDELT2"))
        print(k, img.shape, "L0 %.2f B0 %.2f" % (out[k]["L0"], g("CRLT_OBS")))
    return out


def project(o, lon, lat):
    """Pixel position (col, row) of each surface point in picture o, and how face-on it is seen (mu; <= 0 hidden)."""
    dl = lon - o["L0"] * math.pi / 180
    B0, D = o["B0"], o["D"]
    x = R_SUN * np.cos(lat) * np.sin(dl)
    y = R_SUN * (np.sin(lat) * math.cos(B0) - np.cos(lat) * np.cos(dl) * math.sin(B0))
    z = R_SUN * (np.sin(lat) * math.sin(B0) + np.cos(lat) * np.cos(dl) * math.cos(B0))
    dz = D - z
    dist = np.sqrt(x * x + y * y + dz * dz)
    mu = (z * D / R_SUN - R_SUN) / dist          # cosine of the angle between the surface normal and the line of sight
    tx, ty = np.arctan2(x, dz) / ARC, np.arcsin(y / dist) / ARC
    n = o["img"].shape[0]
    col = o["cx"] + tx / o["dx"]
    row = (n - 1) - (o["cy"] + ty / o["dy"])     # Helioviewer's JPEG 2000 rows run from north to south
    return col, row, mu


def sample(img, col, row):
    return ndimage.map_coordinates(img, [row, col], order=1, mode="constant", cval=0)


def match(src, ref):
    """Map src values so their distribution matches ref's."""
    s, r = np.sort(src), np.sort(ref)
    q = np.linspace(0, 1, 1024)
    return np.interp(np.linspace(0, 255, 256), np.quantile(s, q), np.quantile(r, q))


def gold_curve(sdo, video):
    """Grey level (Helioviewer's SDO scaling) -> RGB of the video, read pixel by pixel from the video's first frame."""
    f0 = os.path.join(os.path.dirname(video), ".f0.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", video, "-frames:v", "1", f0], check=True)
    v = np.asarray(Image.open(f0).convert("RGB")).astype(np.float32); os.remove(f0)
    g = sdo["img"]
    k = g.shape[0] // v.shape[0]
    g = g.reshape(v.shape[0], k, v.shape[1], k).mean(axis=(1, 3))
    yy, xx = np.mgrid[:v.shape[0], :v.shape[1]]
    c = (v.shape[0] - 1) / 2
    disc = np.hypot(xx - c, yy - c) < .37 * v.shape[0]
    gb, vb = ndimage.gaussian_filter(g, 1.2), np.stack([ndimage.gaussian_filter(v[..., i], 1.2) for i in range(3)], -1)
    gi = np.clip(gb[disc].round().astype(int), 0, 255)
    lut = np.zeros((256, 3), np.float32); have = np.zeros(256, bool)
    for i in range(256):
        m = gi == i
        if m.sum() >= 20:
            lut[i] = np.median(vb[disc][m], axis=0); have[i] = True
    idx = np.nonzero(have)[0]
    for ch in range(3):
        lut[:, ch] = np.interp(np.arange(256), idx, lut[idx, ch])
    for ch in range(3):                                   # keep it rising, as a colour table does
        lut[:, ch] = np.maximum.accumulate(lut[:, ch])
    print("colour curve from", have.sum(), "grey levels; residual %.1f" % np.abs(lut[gi] - vb[disc]).mean())
    return lut


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default=os.path.join(tempfile.gettempdir(), "cosmos-sunmap"))
    ap.add_argument("--out", default=os.path.join(ROOT, "tex", "sun171.jpg"))
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    obs = fetch(a.work)
    obs["sdo"]["img"] = ndimage.zoom(ndimage.gaussian_filter(obs["sdo"]["img"], 1), .5, order=1)
    for k in ("cx", "cy"):
        obs["sdo"][k] = obs["sdo"][k] / 2 - .25
    for k in ("dx", "dy"):
        obs["sdo"][k] *= 2
    lon = (np.arange(W) + .5) / W * 2 * math.pi
    lat = (.5 - (np.arange(H) + .5) / H) * math.pi
    LON, LAT = np.meshgrid(lon, lat)
    vals, wts = {}, {}
    for k, o in obs.items():
        col, row, mu = project(o, LON, LAT)
        v = sample(o["img"], col, row)
        ok = (mu > .02) & (v > 0)
        vals[k], wts[k] = v, np.where(ok, np.clip(mu, 0, 1) ** 4, 0)
        print(k, "covers %.0f%% of the map" % (ok.mean() * 100))
    ref = vals["sdo"][wts["sdo"] > .3 ** 4]
    for k in ("sta", "stb"):
        lut = match(vals[k][wts[k] > .3 ** 4], ref)
        vals[k] = np.interp(vals[k], np.arange(256), lut)
    tw = sum(wts.values())
    grey = sum(vals[k] * wts[k] for k in obs) / np.maximum(tw, 1e-9)
    gap = tw == 0
    print("uncovered pixels: %.3f%%" % (gap.mean() * 100))
    if gap.any():   # slivers near the poles that no spacecraft saw: a blur of what surrounds them (wrapping in longitude)
        cov = (~gap).astype(np.float32)
        pad = lambda x: np.concatenate([x[:, -W // 4:], x, x[:, :W // 4]], 1)
        num = ndimage.gaussian_filter(pad(grey * cov), 12)[:, W // 4:-W // 4]
        den = ndimage.gaussian_filter(pad(cov), 12)[:, W // 4:-W // 4]
        grey = np.where(gap, num / np.maximum(den, 1e-6), grey)
    lut = gold_curve(fetch(a.work)["sdo"], os.path.join(ROOT, "tex", "sun_sdo171_1024.mp4"))
    gi = np.clip(grey, 0, 255)
    rgb = np.stack([np.interp(gi, np.arange(256), lut[:, ch]) for ch in range(3)], -1)
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(a.out, quality=88, optimize=True, progressive=True)
    print(a.out, os.path.getsize(a.out) // 1024, "KB")


if __name__ == "__main__":
    sys.exit(main())
