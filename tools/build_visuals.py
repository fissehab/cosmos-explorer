"""Build data/visuals.json (the app's photographs, galaxy discs, star sizes and shapes, dwarf-galaxy shapes, credits) from tools/visuals/*.json.

The source files keep every number's source and every file's credit; this script trims them to what index.html reads and writes the
credit list shown in the Sources dialog. It also prints the CREDITS.md section (python3 tools/build_visuals.py --credits).

  python3 tools/build_visuals.py            # writes data/visuals.json
  python3 tools/build_visuals.py --credits  # prints the CREDITS.md list
Source formats: see tools/visuals/README.md.
"""
import glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LV = {"LMC": 3, "SMC": 3}


def colours_into(how, col):
    if col and col.strip() and col.strip()[:30] not in (how or ""):
        return (how or "").rstrip() + " " + col.strip()
    return how or ""


def credit(what, s, note=None):
    return {k: v for k, v in {"what": what, "title": s.get("title") or s.get("name"), "credit": s.get("credit", ""), "licence": s.get("licence", ""),
                              "page": s.get("page") or s.get("url", ""), "note": note or s.get("edit"), "copied": s.get("copied", "2026-12-22")}.items() if v}


def r(x, n=5):
    return None if x is None else float(f"{x:.{n}g}")


def main():
    out = {"stars": {}, "xstars": [], "photos": [], "discs": [], "dwarfs": {}, "orbits": [], "lineup": [], "credits": []}
    srcs = sorted(p for p in glob.glob(os.path.join(HERE, "visuals", "*.json")) if not p.endswith("_spec.json"))
    files = {os.path.basename(p)[:-5]: json.load(open(p)) for p in srcs}
    for name, F in files.items():
        for s in F.get("photos", []) + F.get("objects", []):
            if s.get("skip"):
                continue
            if s.get("star"):            # a photograph of a star's surface, shown on its disc
                continue
            lv = s.get("level", 3)
            lv = LV.get(lv, lv)
            p = {"lv": int(lv), "name": s["name"], "aka": s.get("aliases", []), "f": s["file"], "ra": r(s["ra"], 7), "dec": r(s["dec"], 7),
                 "obj_ra": r(s.get("obj_ra"), 7), "obj_dec": r(s.get("obj_dec"), 7), "dist_ly": r(s["dist_ly"]), "ly": r(s["ly"]), "h": r(s.get("h", 1), 4),
                 "rot": r(s.get("rot", 0), 4), "kind": s.get("kind", ""), "fac": s.get("facility", ""), "fc": bool(s.get("false_colour")),
                 "rows": s.get("rows", []), "how": colours_into(s.get("how"), s.get("colours")), "unk": s.get("unk", "")}
            if s.get("group"):
                p["group"] = s["group"]
            out["photos"].append({k: v for k, v in p.items() if v is not None})
            out["credits"].append(credit(s["name"] + " photograph", s))
        for g in F.get("galaxies", []):
            if g.get("skip"):
                continue
            d = {"lv": int(g.get("level", 4 if g["dist_mly"] < 12 else 5)), "name": g["name"], "aka": g.get("aliases", []), "mode": g.get("mode", "disc"), "f": g["file"],
                 "ra": r(g["obj_ra"], 7), "dec": r(g["obj_dec"], 7), "mly": r(g["dist_mly"]), "type": g.get("type", "Galaxy"), "fac": g.get("facility", ""),
                 "fc": bool(g.get("false_colour")), "rows": g.get("rows", []), "how": colours_into(g.get("how"), g.get("colours")), "unk": g.get("unk", "")}
            if d["mode"] == "disc":
                d.update(pa=r(g["pa"]), inc=r(g["inc"]), plane=r(g["plane_mly"]))
            else:
                d.update(ra_img=r(g["ra"], 7), dec_img=r(g["dec"], 7), w_mly=r(g["w_mly"]), h=r(g.get("h", 1), 4), rot=r(g.get("rot", 0), 4))
            if g.get("diam_text") and not any(x[0] == "Width" for x in d["rows"]):
                d["rows"] = [["Width", g["diam_text"]]] + d["rows"]
            out["discs"].append(d)
            out["credits"].append(credit(g["name"] + " photograph", g))
        st = F.get("stars", {})
        for n, s in (st.get("stars") or {}).items():
            out["stars"][n] = {"R": [r(s["R"], 3)] * 2, "T": [round(s["T"])] * 2, "m": s.get("R_method", "SED"), "src": s.get("src", "")}
        for n, s in (st.get("hosts") or {}).items():
            out["stars"].setdefault(n, {"R": [r(s["R"], 3)] * 2, "T": [round(s["T"])] * 2, "m": s.get("R_method", "SED"), "src": s.get("src", "")})
        for n, s in (st.get("rotators") or {}).items():
            b = {"R": [r(x, 4) for x in s["R"]], "T": [round(x) for x in s["T"]], "inc": s["inc"], "pa": s["pa"], "m": "interferometry", "src": s["src"]}
            if s.get("how"):
                b["how"] = s["how"]
            out["stars"][n] = b
        out["xstars"] += st.get("extra_stars", [])
        out["orbits"] += st.get("orbits", [])
        out["lineup"] += st.get("lineup", [])
        out["dwarfs"].update(F.get("dwarfs", {}))
    # star-surface photographs go onto the star's own entry
    for F in files.values():
        for s in F.get("photos", []):
            if not s.get("star") or s.get("skip"):
                continue
            n = s["star_name"] if s.get("star_name") else s["name"]
            if n not in out["stars"]:
                print("no size for star", n, file=sys.stderr)
                continue
            out["stars"][n]["surf"] = {"f": s["file"], "frac": s["disc_frac"], "rot": r(s.get("rot", 0), 4), "h": r(s.get("h", 1), 4), "fac": s.get("facility", ""),
                                       "fc": bool(s.get("false_colour")), "lab": "Photograph of the surface" if s.get("surface", True) else "Photograph of the star and its surroundings",
                                       "how": colours_into(s.get("how"), s.get("colours"))}
            out["credits"].append(credit(n + " photograph", s))
    for F in files.values():
        for c in F.get("credits", []):
            out["credits"].append(c)
    if "--credits" in sys.argv:
        for c in out["credits"]:
            print(f"- {c['what']}: \"{c['title']}\", {c['credit']}, {c['licence']}, {c.get('page','')}{', ' + c['note'] if c.get('note') else ''}, copied {c['copied']}.")
        return
    js = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(ROOT, "data", "visuals.json"), "w").write(js)
    print(f"data/visuals.json: {len(js)/1024:.0f} KB; {len(out['photos'])} photos, {len(out['discs'])} galaxies, {len(out['stars'])} stars, "
          f"{len(out['dwarfs'])} dwarf shapes, {len(out['orbits'])} orbits, {len(out['credits'])} credits")


if __name__ == "__main__":
    main()
