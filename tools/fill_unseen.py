"""Uranus's five large moons: the half Voyager 2 never saw was black in the maps, so with the Sun on that half (as in the 2020s) the moon looked like a black ball.
Fills the one large black area of each map with that moon's own middle grey, softened over a few pixels where it meets the photographs. Nothing is drawn there. Safe to run twice.
  python3 tools/fill_unseen.py        # tex/moon_{miranda,ariel,umbriel,titania,oberon}.jpg in place (needs Pillow, numpy, scipy)
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tex")
for m in ("miranda", "ariel", "umbriel", "titania", "oberon"):
    f = os.path.join(T, f"moon_{m}.jpg")
    a = np.asarray(Image.open(f).convert("L")).astype(float)
    lab, n = nd.label(a < 10)
    big = n and np.argmax(np.bincount(lab.ravel())[1:]) + 1
    if not big or (lab == big).mean() < .2:
        print(m, "already filled")
        continue
    hole = nd.binary_dilation(lab == big, iterations=2)
    g = np.median(a[~hole])
    away = nd.distance_transform_edt(~np.hstack([hole] * 3))[:, a.shape[1]:2 * a.shape[1]]   # the map wraps around in longitude
    k = np.clip(away / 8, 0, 1)
    Image.fromarray(np.uint8(np.round(a * k + g * (1 - k)))).save(f, quality=92)
    print(m, "grey", int(g), f"unseen {hole.mean():.0%} of the map")
