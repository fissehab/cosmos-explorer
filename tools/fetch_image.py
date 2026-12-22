"""Fetch a press image from ESO, ESA/Hubble, ESA/Webb or NOIRLab, read where it sits on the sky from its embedded
AVM metadata (Astronomy Visualization Metadata: centre, scale, rotation), convert it to WebP, and print the values
index.html needs to place it (photo:{...} for a nebula or cluster, or the arguments of galaxyPlane for a galaxy).

  python3 tools/fetch_image.py eso:eso0936a tex/m8.webp --max 2048 --ly 4100
  python3 tools/fetch_image.py hubble:heic1501a tex/pillars.webp --max 1600 --ly 5700
  python3 tools/fetch_image.py webb:weic2209a tex/smacs0723.webp
  python3 tools/fetch_image.py url:https://example.org/x.jpg tex/x.webp --ra 83.8 --dec -5.4 --fov 30x20 --rot 0

--ly: distance in light-years; with it the tool also prints the picture's width in light-years.
--max: longest side of the WebP in pixels (size it for the largest it appears on screen).
--ra/--dec/--fov (arcmin, WxH)/--rot (degrees east of north of the image's up direction): give these when the file has
no AVM metadata (NASA and Chandra files often have none; take them from the image page).

The credit, licence line and source URL are printed too: copy them to CREDITS.md and the Sources dialog.
Needs: curl, Pillow (python3 -m pip install pillow).
"""
import argparse, html, io, math, re, subprocess, sys
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
CDN = {"eso": "https://cdn.eso.org/images/{k}/{i}.jpg", "hubble": "https://cdn.esahubble.org/archives/images/{k}/{i}.jpg",
       "webb": "https://cdn.esawebb.org/archives/images/{k}/{i}.jpg", "noirlab": "https://noirlab.edu/public/media/archives/images/{k}/{i}.jpg"}
PAGE = {"eso": "https://www.eso.org/public/images/{i}/", "hubble": "https://esahubble.org/images/{i}/",
        "webb": "https://esawebb.org/images/{i}/", "noirlab": "https://noirlab.edu/public/images/{i}/"}


def curl(url):
    r = subprocess.run(["curl", "-sfL", "--max-time", "600", url], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def xmp_field(x, tag):
    r = re.search(r'%s="([^"]*)"' % tag, x) or re.search(r"<%s>(.*?)</%s>" % (tag, tag), x, re.S)
    if r:
        return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.group(1))).strip())


def main():
    a = argparse.ArgumentParser()
    a.add_argument("src"); a.add_argument("out")
    a.add_argument("--max", type=int, default=2048); a.add_argument("--quality", type=int, default=82)
    a.add_argument("--ly", type=float); a.add_argument("--ra", type=float); a.add_argument("--dec", type=float)
    a.add_argument("--fov"); a.add_argument("--rot", type=float)
    a.add_argument("--kind", default="large", help="large (default) or publicationjpg (smaller)")
    o = a.parse_args()
    site, ident = o.src.split(":", 1)
    if site == "url":
        url, page = ident, ident
    else:
        url, page = CDN[site].format(k=o.kind, i=ident), PAGE[site].format(i=ident)
    data = curl(url)
    if not data and site != "url" and o.kind == "large":
        url = CDN[site].format(k="publicationjpg", i=ident); data = curl(url)
    if not data:
        sys.exit("download failed: " + url)
    im = Image.open(io.BytesIO(data)); W, H = im.size
    m = re.search(r"<x:xmpmeta.*?</x:xmpmeta>", data[:2_000_000].decode("latin1"), re.S)
    x = m.group(0) if m else ""
    meta = {t: xmp_field(x, "avm:" + t) for t in ["Spatial.ReferenceValue", "Spatial.ReferenceDimension", "Spatial.ReferencePixel",
                                                 "Spatial.Scale", "Spatial.Rotation", "Spectral.ColorAssignment", "Spectral.Band",
                                                 "Spectral.CentralWavelength", "Facility", "Instrument"]} if x else {}
    credit = xmp_field(x, "photoshop:Credit") if x else None
    usage = xmp_field(x, "xmpRights:UsageTerms") if x else None
    title = xmp_field(x, "dc:title") if x else None

    if o.ra is not None:      # given by hand
        ra, dec, rot = o.ra, o.dec, o.rot or 0.0
        fw, fh = (float(v) / 60 for v in o.fov.split("x"))
    else:
        if not meta.get("Spatial.ReferenceValue"):
            sys.exit("no AVM position in the file: give --ra --dec --fov --rot from the image page")
        rv = [float(v) for v in meta["Spatial.ReferenceValue"].split()]
        dim = [float(v) for v in meta["Spatial.ReferenceDimension"].split()]
        rp = [float(v) for v in (meta.get("Spatial.ReferencePixel") or "%f %f" % (dim[0] / 2 + .5, dim[1] / 2 + .5)).split()]
        sc = [float(v) for v in meta["Spatial.Scale"].split()]
        rot = float(meta.get("Spatial.Rotation") or 0)
        # centre of the image relative to the reference pixel (FITS convention: y counts up from the bottom), in degrees on the sky
        dx, dy = (dim[0] + 1) / 2 - rp[0], (dim[1] + 1) / 2 - rp[1]
        xi, eta = dx * sc[0], dy * sc[1]                      # image axes, degrees (sc[0] < 0 when east is left)
        cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        de, dn = xi * cr - eta * sr, xi * sr + eta * cr       # FITS CROTA2 / CD matrix: east (increasing RA) and north offsets, small-angle
        dec = rv[1] + dn; ra = rv[0] + de / math.cos(math.radians(rv[1]))
        rot = -rot   # AVM rotation R puts north R degrees left of the image's up, so up lies R degrees west of north; the app wants up east of north
        fw, fh = abs(sc[0]) * dim[0], abs(sc[1]) * dim[1]
        if sc[0] > 0:
            print("WARNING: east is to the right in this image (mirror?): check before use", file=sys.stderr)

    k = min(1.0, o.max / max(W, H))
    im = im.convert("RGB").resize((max(1, round(W * k)), max(1, round(H * k))), Image.LANCZOS) if k < 1 else im.convert("RGB")
    im.save(o.out, "WEBP", quality=o.quality, method=6)
    size = len(open(o.out, "rb").read())
    print(f"title   {title}\ncredit  {credit}\nlicence {usage}\npage    {page}\nfile    {url}  ({W}x{H}, {len(data)/1e6:.1f} MB)")
    print(f"colour  {meta.get('Spectral.ColorAssignment')} | {meta.get('Spectral.Band')} | {meta.get('Spectral.CentralWavelength')}")
    print(f"wrote   {o.out}  {im.size[0]}x{im.size[1]}  {size/1024:.0f} KB")
    print(f"sky     centre RA {ra:.4f}  Dec {dec:.4f}  field {fw*60:.2f} x {fh*60:.2f} arcmin  rot {rot:.1f} (up, degrees east of north)")
    if o.ly:
        w = math.radians(fw) * o.ly
        name = o.out.split("/")[-1].rsplit(".", 1)[0]
        print(f'photo   photo:{{f:"{name}",ra:{ra:.4f},dec:{dec:.4f},ly:{w:.3g},h:{fh/fw:.3f},rot:{rot:.1f}}}')


if __name__ == "__main__":
    main()
