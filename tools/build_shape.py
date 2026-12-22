"""Convert a PDS small-body plate model (VRML .wrl or Wavefront .obj, body-fixed, km, +Z north pole, +X prime meridian)
into a GLB for index.html: kilometres, +Y the spin pole and +X the prime meridian (the frame attachModel expects),
smooth vertex normals, one plain grey material (no texture: nothing is painted on that was not measured).

  python3 tools/build_shape.py lutetia_025k_cart.wrl models/lutetia.glb
  python3 tools/build_shape.py tempel1.obj models/tempel1.glb --grey 0.42

Sources: PDS Small Bodies Node shape models (public domain; cite the data set). Each model's label says how much of
the body was imaged and what was filled in: put that in the object's tag and "how" text.
Needs numpy.
"""
import argparse, json, re, struct
import numpy as np


def read_wrl(t):
    pts = re.search(r"point\s*\[(.*?)\]", t, re.S).group(1)
    v = np.array([float(x) for x in re.sub(r"#.*", "", pts).replace(",", " ").split()]).reshape(-1, 3)
    idx = re.search(r"coordIndex\s*\[(.*?)\]", t, re.S).group(1)
    f = [int(x) for x in re.sub(r"#.*", "", idx).replace(",", " ").split()]
    faces, cur = [], []
    for i in f:
        if i < 0:
            faces += [[cur[0], cur[k], cur[k + 1]] for k in range(1, len(cur) - 1)]; cur = []
        else:
            cur.append(i)
    return v, np.array(faces)


def read_obj(t):
    v, f = [], []
    for line in t.splitlines():
        p = line.split()
        if not p: continue
        if p[0] == "v": v.append([float(x) for x in p[1:4]])
        elif p[0] == "f":
            q = [int(x.split("/")[0]) for x in p[1:]]
            q = [i - 1 if i > 0 else len(v) + i for i in q]
            f += [[q[0], q[k], q[k + 1]] for k in range(1, len(q) - 1)]
    return np.array(v), np.array(f)


def glb(pos, nrm, idx, grey):
    it = np.uint16 if len(pos) < 65536 else np.uint32
    bi, bp, bn = idx.astype(it).tobytes(), pos.astype(np.float32).tobytes(), nrm.astype(np.float32).tobytes()
    pad = lambda b: b + b"\0" * (-len(b) % 4)
    bi = pad(bi); buf = bi + bp + bn
    g = {"asset": {"version": "2.0", "generator": "Cosmos explorer tools/build_shape.py"},
         "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 1, "NORMAL": 2}, "indices": 0, "material": 0}]}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [grey, grey, grey, 1], "metallicFactor": 0, "roughnessFactor": 1}}],
         "buffers": [{"byteLength": len(buf)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(bi), "target": 34963},
                         {"buffer": 0, "byteOffset": len(bi), "byteLength": len(bp), "target": 34962},
                         {"buffer": 0, "byteOffset": len(bi) + len(bp), "byteLength": len(bn), "target": 34962}],
         "accessors": [{"bufferView": 0, "componentType": 5123 if it == np.uint16 else 5125, "count": int(idx.size), "type": "SCALAR"},
                       {"bufferView": 1, "componentType": 5126, "count": len(pos), "type": "VEC3",
                        "min": pos.min(0).tolist(), "max": pos.max(0).tolist()},
                       {"bufferView": 2, "componentType": 5126, "count": len(nrm), "type": "VEC3"}]}
    js = json.dumps(g, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    body = struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(buf), 0x004E4942) + buf
    return struct.pack("<III", 0x46546C67, 2, 12 + len(body)) + body


def main():
    a = argparse.ArgumentParser()
    a.add_argument("src"); a.add_argument("out"); a.add_argument("--grey", type=float, default=0.5)
    o = a.parse_args()
    t = open(o.src, errors="replace").read()
    v, f = read_wrl(t) if o.src.lower().endswith(".wrl") else read_obj(t)
    p = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)          # body (x, y, z) -> three.js (x, z, -y): +Y is the north pole
    n = np.zeros_like(p)
    fn = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    if np.einsum("ij,ij->i", fn, p[f].mean(1)).sum() < 0:   # wind faces outward
        f = f[:, ::-1]; fn = -fn
    for k in range(3): np.add.at(n, f[:, k], fn)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-30
    open(o.out, "wb").write(glb(p, n, f, o.grey))
    ext = p.max(0) - p.min(0)
    print(f"{o.out}: {len(p)} vertices, {len(f)} triangles, {len(open(o.out,'rb').read())/1e6:.2f} MB; "
          f"extent x {ext[0]:.1f}, y(pole) {ext[1]:.1f}, z {ext[2]:.1f} km; mean radius {np.linalg.norm(p,axis=1).mean():.2f} km")


if __name__ == "__main__":
    main()
