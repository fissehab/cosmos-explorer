"""Turn a sky photograph of a disc galaxy into a face-on texture for galaxyPlane() in index.html.

The texture's +x points along the major axis at position angle PA (north through east), its +y along the disc
direction 90° further on, stretched by 1/cos(inclination) so that, laid on the plane from discBasis(ra, dec, PA, inc),
it projects back onto the sky exactly as photographed. Nothing is redrawn: pixels are only rotated and stretched,
so the far side's foreshortened detail stays as blurred as the photo has it.

  python3 tools/deproject_galaxy.py in.jpg tex/ngc300.webp --fov 30.2x30.2 --rot 0 --pa 114.3 --inc 39.8 --side 28 --max 2048

--fov   the photo's field, arcmin (W x H); --rot  the photo's up direction, degrees east of north (fetch_image.py prints it)
--off   optional galaxy-centre offset from the photo centre, arcmin east,north
--side  width of the output square along the major axis, arcmin (about 1.3 x D25 is a good start)
Prints the plane size for galaxyPlane() given --mly (distance, millions of light-years).
"""
import argparse, math
from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def main():
    a = argparse.ArgumentParser()
    a.add_argument("src"); a.add_argument("out")
    a.add_argument("--fov", required=True); a.add_argument("--rot", type=float, default=0)
    a.add_argument("--pa", type=float, required=True); a.add_argument("--inc", type=float, required=True)
    a.add_argument("--side", type=float, required=True); a.add_argument("--off", default="0,0")
    a.add_argument("--max", type=int, default=2048); a.add_argument("--mly", type=float); a.add_argument("--quality", type=int, default=82)
    o = a.parse_args()
    im = Image.open(o.src).convert("RGB"); W, H = im.size
    fw, fh = (float(v) for v in o.fov.split("x"))
    sx, sy = fw / W, fh / H                                  # arcmin per pixel
    oe, on = (float(v) for v in o.off.split(","))
    N = o.max; k = o.side / N                                # output arcmin per pixel along the major axis
    ci = math.cos(math.radians(o.inc))
    pa, rot = math.radians(o.pa), math.radians(o.rot)
    # output pixel (u, v) -> disc coords (x along PA, y along PA+90 in the disc) -> sky offsets (east, north) -> photo pixel
    # sky: direction phi east of north = (east sin phi, north cos phi); the y axis is foreshortened by cos(inc)
    ax_e, ax_n = math.sin(pa), math.cos(pa)
    ay_e, ay_n = math.cos(pa) * ci, -math.sin(pa) * ci
    # photo: up is rot degrees east of north and east is left (sky as seen): pixel right = west-ish, up = (rot)
    def sky_to_px(e, n):
        up = n * math.cos(rot) + e * math.sin(rot)            # component along the photo's up direction
        left = e * math.cos(rot) - n * math.sin(rot)          # component along the photo's left direction (east when rot=0)
        return W / 2 - left / sx, H / 2 - up / sy
    # affine map output -> input, for PIL's Image.transform (AFFINE takes the inverse map: output (x,y) -> input)
    def f(u, v):
        x, y = (u - N / 2) * k, (N / 2 - v) * k
        e, n = x * ax_e + y * ay_e + oe, x * ax_n + y * ay_n + on
        return sky_to_px(e, n)
    x0, y0 = f(0, 0); x1, y1 = f(1, 0); x2, y2 = f(0, 1)
    coef = (x1 - x0, x2 - x0, x0, y1 - y0, y2 - y0, y0)
    out = im.transform((N, N), Image.AFFINE, coef, resample=Image.BICUBIC, fillcolor=(0, 0, 0))
    out.save(o.out, "WEBP", quality=o.quality, method=6)
    print(f"wrote {o.out} {N}x{N}, {len(open(o.out,'rb').read())/1024:.0f} KB; square side {o.side}' along the major axis")
    if o.mly:
        print(f"galaxyPlane size = {math.radians(o.side/60)*o.mly:.5g} (Mly)")


if __name__ == "__main__":
    main()
