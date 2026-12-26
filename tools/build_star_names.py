"""Build data/star_names.json and data/star_numbers.json, so that search finds every star the app draws.

usage: python3 tools/build_star_names.py hygdata_v41.csv

Reads the HYG v4.1 table that tools/build_catalog.py reads (same rows, same order: the index is the star's place in
data/stars.json) and data/exo_hosts.json (NASA Exoplanet Archive).
star_names.json:   s = [index, name, "other|names", constellation, spectral type, known planets], for stars with a name, a
                   Greek letter, a Flamsteed, variable-star, Gliese or HR number; h = [name, ra, dec, distance ly, planets],
                   planet hosts too faint for HYG. The app loads it at the first search of two letters.
star_numbers.json: Hipparcos and HD numbers of every star (base64 int32, 0 = none), loaded for "HIP 1234" and "HD 1234".
"""
import base64, collections, csv, json, math, os, re, struct, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GREEK = dict(x.split() for x in "Alp Alpha|Bet Beta|Gam Gamma|Del Delta|Eps Epsilon|Zet Zeta|Eta Eta|The Theta|Iot Iota|Kap Kappa|Lam Lambda|Mu Mu|Nu Nu|Xi Xi|Omi Omicron|Pi Pi|Rho Rho|Sig Sigma|Tau Tau|Ups Upsilon|Phi Phi|Chi Chi|Psi Psi|Ome Omega".split("|"))
GEN = dict(x.split(" ", 1) for x in "And Andromedae|Ant Antliae|Aps Apodis|Aqr Aquarii|Aql Aquilae|Ara Arae|Ari Arietis|Aur Aurigae|Boo Bootis|Cae Caeli|Cam Camelopardalis|Cnc Cancri|CVn Canum Venaticorum|CMa Canis Majoris|CMi Canis Minoris|Cap Capricorni|Car Carinae|Cas Cassiopeiae|Cen Centauri|Cep Cephei|Cet Ceti|Cha Chamaeleontis|Cir Circini|Col Columbae|Com Comae Berenices|CrA Coronae Australis|CrB Coronae Borealis|Crv Corvi|Crt Crateris|Cru Crucis|Cyg Cygni|Del Delphini|Dor Doradus|Dra Draconis|Equ Equulei|Eri Eridani|For Fornacis|Gem Geminorum|Gru Gruis|Her Herculis|Hor Horologii|Hya Hydrae|Hyi Hydri|Ind Indi|Lac Lacertae|Leo Leonis|LMi Leonis Minoris|Lep Leporis|Lib Librae|Lup Lupi|Lyn Lyncis|Lyr Lyrae|Men Mensae|Mic Microscopii|Mon Monocerotis|Mus Muscae|Nor Normae|Oct Octantis|Oph Ophiuchi|Ori Orionis|Pav Pavonis|Peg Pegasi|Per Persei|Phe Phoenicis|Pic Pictoris|Psc Piscium|PsA Piscis Austrini|Pup Puppis|Pyx Pyxidis|Ret Reticuli|Sge Sagittae|Sgr Sagittarii|Sco Scorpii|Scl Sculptoris|Sct Scuti|Ser Serpentis|Sex Sextantis|Tau Tauri|Tel Telescopii|Tri Trianguli|TrA Trianguli Australis|Tuc Tucanae|UMa Ursae Majoris|UMi Ursae Minoris|Vel Velorum|Vir Virginis|Vol Volantis|Vul Vulpeculae".split("|"))
assert len(GEN) == 88 and len(GREEK) == 24

S, hip, hd, cell = [], [], [], collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    d = float(r["dist"])
    if not 0 < d < 1000:
        continue
    i, con, n = len(hip), r["con"], []
    hip.append(int(r["hip"] or 0)); hd.append(int(re.sub(r"\D.*", "", r["hd"]) or 0))
    g = GEN.get(con)
    if r["proper"]: n.append(r["proper"])
    if r["bayer"] and g:
        b, _, k = r["bayer"].partition("-"); k = " " + k if k else ""
        n += [GREEK[b] + k + " " + g, GREEK[b] + k + " " + con]
    if r["flam"] and g: n += [r["flam"] + " " + g, r["flam"] + " " + con]
    if re.fullmatch(r"[A-Z]{1,2}|V\d+", r["var"]) and g: n += [r["var"] + " " + g, r["var"] + " " + con]
    if r["gl"]:
        k = r["gl"].split(" ", 1)[1].strip(); n += ["Gliese " + k, "GJ " + k]
    if r["hr"]: n.append("HR " + r["hr"])
    s = dict(i=i, n=n, con=con, sp=r["spect"][:12], hip=hip[-1], hd=hd[-1], comp=r["comp"], d=d * 3.26156, npl=0, ra=float(r["ra"]) * 15, dec=float(r["dec"]))
    S.append(s); cell[int(s["ra"]), int(s["dec"])].append(s)

E, H = json.load(open(os.path.join(ROOT, "data/exo_hosts.json")))["rows"], []
for name, ra, dec, d, npl in E:   # the same star when within 1.2 arcminutes (nearby stars move) and at nearly the same distance
    best = None
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for s in cell[(int(ra) + a) % 360, int(dec) + b]:
                q = math.hypot((s["ra"] - ra) * math.cos(math.radians(dec)), s["dec"] - dec)
                if q < .02 and abs(s["d"] / d - 1) < .25 and (not best or (q, s["i"]) < best[0]): best = ((q, s["i"]), s)
    if best: best[1]["npl"] = npl; best[1]["n"].append(name)
    else: H.append([name, ra, dec, d, npl])

used, rows = set(h[0].lower() for h in H), []
for s in S:
    if not s["n"]: continue
    n = list(dict.fromkeys(s["n"]))
    if n[-1].startswith(("GJ ", "Gl ")) and s["npl"] and re.match(r"[A-Z]{1,2} |V\d+ ", n[0]): n.sort(key=lambda k: not k.startswith("Gliese "))   # Gliese 581, not HO Librae
    name = n[0]
    for x in [name] + n[1:] + [name + " (" + (f"HIP {s['hip']}" if s["hip"] else f"HD {s['hd']}" if s["hd"] else "companion") + ")", f"{name} (star {s['i']})"]:
        if x.lower() not in used: break   # two stars of a pair share a Greek letter: the second goes by its next name
    used.add(x.lower())
    rows.append([s["i"], x, "|".join(k for k in n if k != x), s["con"], s["sp"], s["npl"]])
b64 = lambda a: base64.b64encode(struct.pack("<%di" % len(a), *a)).decode()
about = "Star names from HYG v4.1 (CC BY-SA 4.0); planet hosts from the NASA Exoplanet Archive, 2026-12-21. Built by tools/build_star_names.py."
json.dump({"_about": about, "s": rows, "h": H}, open(os.path.join(ROOT, "data/star_names.json"), "w"), ensure_ascii=False, separators=(",", ":"))
json.dump({"_about": about, "hip": b64(hip), "hd": b64(hd)}, open(os.path.join(ROOT, "data/star_numbers.json"), "w"), separators=(",", ":"))
n = len(json.load(open(os.path.join(ROOT, "data/stars.json")))["col"]) * 3 // 4 // 3
assert len(hip) == n, (len(hip), n)
print(len(hip), "stars;", len(rows), "with names;", len(E) - len(H), "hosts matched,", len(H), "added; neither HIP nor HD nor a name:", sum(not(a or b) for a, b in zip(hip, hd)) - sum(not (s["hip"] or s["hd"]) and bool(s["n"]) for s in S))
