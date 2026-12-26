"""Published distances laid over the source catalogues, kept here so that a rebuild can repeat them.

usage: python3 tools/fix_distances.py          (safe to run again: it changes nothing the second time)

1. data/mw_hii.json. The WISE catalogue gives most clouds a kinematic distance, worked out from the gas's motion, and its
   errors are far too small for many of them. Named clouds with a published stellar or parallax distance get that one;
   the source goes in `pub` {row: [light-years, source]}. Parallax distances already in the catalogue are kept.
2. data/catalog.json and data/stars.json. Companion stars that belong to one system get one distance (Gaia DR3 parallax,
   Gaia Archive), and Van Maanen's Star and Luyten's Star the Gaia one. Stars beyond 300 light-years get `e`, the error of
   their own Hipparcos parallax in per cent (van Leeuwen 2007, VizieR I/311).
3. The Pleiades. Each star's own Hipparcos parallax is too uncertain to say which is nearer (they scatter from 330 to 480 light-years,
   and Hipparcos put the whole cluster 10% too near), so every star that shares the cluster's motion is drawn at the cluster's
   distance, in data/stars.json, data/catalog.json and data/figures.json (run this again after build_figures.py).
4. data/exo_notable.json. `tr` marks planets that cross their star (tran_flag in the NASA Exoplanet Archive, pscomppars,
   23 December 2026), so their size is measured whatever way they were found.
"""
import base64, json, math, os, struct, sys
if len(sys.argv) > 1: sys.exit(__doc__)
D = os.path.join(os.path.dirname(__file__), "..", "data", "")
PC = 3.26156
def load(n): return json.load(open(D + n, encoding="utf-8"))
def save(n, j):
    s = json.dumps(j, ensure_ascii=False, separators=(",", ":"))
    if s != open(D + n, encoding="utf-8").read().rstrip("\n"): open(D + n, "w", encoding="utf-8").write(s); print("changed", n)

# ---- 1. star-forming clouds: kiloparsecs, Foster & Brunt 2015 (AJ 150, 147; VizieR J/AJ/150/147) unless said otherwise
FB = "Foster & Brunt 2015, AJ 150, 147"
LY_FB = {"Sh2-121":22244,"Sh2-124":12329,"Sh2-127":32518,"Sh2-132":11220,"Sh2-135":4566,"Sh2-139":10502,"Sh2-140":3001,"Sh2-141":32355,
 "Sh2-142":11350,"Sh2-143":12524,"Sh2-148":10241,"Sh2-150":3327,"Sh2-152":9459,"Sh2-156":8741,"Sh2-155":2740,"Sh2-159":10013,"Sh2-161":9654,
 "Sh2-162":7860,"Sh2-163":9817,"Sh2-164":10046,"Sh2-166":7697,"Sh2-165":6393,"Sh2-168":6980,"Sh2-169":6817,"Sh2-170":9100,"Sh2-171":2968,
 "Sh2-173":9654,"Sh2-175":8708,"Sh2-186":9002,"Sh2-187":5153,"Sh2-190":6523,"Sh2-192":11383,"Sh2-193":7958,"Sh2-196":18004,"Sh2-203":5838,
 "Sh2-205":2772,"Sh2-206":9850,"Sh2-207":13927,"Sh2-208":14481,"Sh2-209":34507,"Sh2-211":24103,"Sh2-212":15688,"Sh2-217":14253,"Sh2-219":13796}
PUB = {n: (d, "the brightness of the stars inside it", FB) for n, d in LY_FB.items()}
PUB["Sh2-64"] = (436.0 * PC, "the parallax of young stars in the same cloud complex (W40)", "Ortiz-León et al. 2017, ApJ 834, 143")
PUB["NGC 2264"] = (719 * PC, "the parallax of its stars", "Maíz Apellániz 2019, A&A 630, A119")
PUB["W 3"] = (PC / .512e-3, "the parallax of W3(OH), a young star region in it", "Reid et al. 2019, ApJ 885, 131")
h = load("mw_hii.json"); h["pub"] = {}
for i, n in h["names"].items():
    r = h["d"][int(i)]
    if n not in PUB or r[4] == 0: continue
    ly, how, src = PUB[n]; old = 1e3 * math.sqrt(sum(v * v for v in r[:3])); k = ly / old
    if abs(k - 1) > .002: r[:3] = [round(v * k, 4) for v in r[:3]]; r[3] = round(r[3] * k, 1)   # the radius is an angle times the distance
    h["pub"][i] = [round(ly), how, src]
save("mw_hii.json", h); print("clouds with a published distance:", len(set(h["names"][i] for i in h["pub"])))

# ---- 2. stars: parallax in milliarcseconds
GAIA = {"Struve 2398 A":283.84,"Struve 2398 B":283.84,"Gl 65A":373.84,"Gl 65B":373.84,"61    Cyg":286.01,"Groombridge 34":280.69,"Gl 15B":280.69,
        "Van Maanen's Star":231.78,"Luyten's Star":264.13,"Gl 280B":284.56}   # the last is Procyon's own (Hipparcos 2007)
ERR = {"Sargas":13.7,"Canopus":5.3,"Acrux":4.9,"Atria":1.8,"Hadar":6.0,"Almach":12.5,"Acrab":9.7,"Adhara":1.7,"Polaris":1.5,"Albireo":4.4,
 "Dschubba":13.4,"Mirzam":3.3,"Betelgeuse":12.7,"Mirfak":2.6,"Suhail":1.8,"Cih":2.0,"Antares":17.0,"Shaula":13.1,"Markeb":5.3,"Avior":7.8,"Saiph":4.4,
 "Enif":3.6,"Mintaka":12.3,"Alnitak":14.4,"Aspidiske":2.3,"Rigel":9.0,"Naos":3.3,"Deneb":13.9,"Wezen":18.7,"Sadr":15.2,"Alnilam":27.3,"Aludra":24.4,"Arneb":9.5}
c, s = load("catalog.json"), load("stars.json"); b = bytearray(base64.b64decode(s["pos"])); n = len(b) // 16; moved = 0
pts = list(struct.iter_unpack("<4f", bytes(b)))
for x in c["stars"]:
    if x["n"] in ERR and x["d"] > 300: x["e"] = ERR[x["n"]]
    if x["n"] not in GAIA: continue
    d = 1000 / GAIA[x["n"]] * PC; k = d / x["d"]
    if abs(x["d"] - round(d, 2)) < .005: continue
    i = min(range(n), key=lambda i: math.dist(pts[i][:3], x["p"]) + (0 if x["M"] is None else abs(pts[i][3] - x["M"]) * .01))   # a pair's two points lie close together: brightness tells them apart
    assert math.dist(pts[i][:3], x["p"]) < .01, x["n"]
    M = pts[i][3] - 5 * math.log10(k); struct.pack_into("<4f", b, i * 16, *(v * k for v in pts[i][:3]), M)
    x["p"] = [round(v * k, 4) for v in x["p"]]; x["d"] = round(d, 2); moved += 1
    if x["M"] is not None: x["M"] = round(x["M"] - 5 * math.log10(k), 3)
    if x.get("lum"): x["lum"] = float("%.3g" % (x["lum"] * k * k))
s["pos"] = base64.b64encode(bytes(b)).decode(); save("catalog.json", c); save("stars.json", s); print("stars moved:", moved, "| with their own error:", sum("e" in x for x in c["stars"]))

# ---- 3. the Pleiades: 136.2 ± 1.2 pc by radio parallax (Melis et al. 2014, Science 345, 1029); the orbit of Atlas gives 136.2 ± 1.4 pc
# (Torres et al. 2025, ApJ 990, 107); Gaia 135.6 pc. Members: HYG stars within 1.5° of the centre whose motion on the sky is within 7 mas/yr of the cluster's.
M45, M45_HIP = 136.2 * PC, [17225, 17401, 17489, 17497, 17499, 17527, 17531, 17572, 17573, 17579, 17583, 17588, 17608, 17664, 17692, 17694, 17702, 17704, 17729, 17776, 17791, 17847, 17851, 17862, 17900, 17923, 17999, 18050]
hip = list(struct.unpack("<%di" % n, base64.b64decode(load("star_numbers.json")["hip"])))
c, s = load("catalog.json"), load("stars.json"); b = bytearray(base64.b64decode(s["pos"])); moved = 0
for k in M45_HIP:
    i = hip.index(k); *p, M = struct.unpack_from("<4f", b, i * 16); q = M45 / math.hypot(*p)
    if abs(q - 1) < 1e-5: continue
    struct.pack_into("<4f", b, i * 16, *(v * q for v in p), M - 5 * math.log10(q)); moved += 1
for x in c["stars"]:
    if x["n"] != "Alcyone": continue
    q = M45 / x["d"]; x.pop("e", None)
    if abs(q - 1) < 1e-4: continue
    x["p"] = [round(v * q, 4) for v in x["p"]]; x["d"] = round(M45, 2); x["M"] = round(x["M"] - 5 * math.log10(q), 3); x["lum"] = float("%.3g" % (x["lum"] * q * q))
s["pos"] = base64.b64encode(bytes(b)).decode(); save("catalog.json", c); save("stars.json", s)
f = load("figures.json"); K = f["clu"]["Pleiades"]
for i, name in zip(K["m"], K["names"]):
    h = {"Alcyone":17702,"Atlas":17847,"Electra":17499,"Maia":17573,"Merope":17608,"Taygeta":17531,"Pleione":17851,"Celaeno":17489,"Asterope":17579}[name]
    p = struct.unpack_from("<3f", b, hip.index(h) * 16); f["stars"][i][1:5] = [round(v, 2) for v in p] + [round(M45)]
q = M45 / math.hypot(*K["c"])
if abs(q - 1) > 5e-4: K["c"] = [round(v * q, 1) for v in K["c"]]
save("figures.json", f); print("Pleiades at %.1f light-years:" % M45, len(M45_HIP), "stars, moved", moved)

# ---- 4. planets that cross their star
TRANSIT = {"55 Cnc e", "HD 189733 b", "HD 209458 b", "HD 80606 b"}
e = load("exo_notable.json")
for y in e["systems"]:
    for q in y["planets"]:
        if q["how"] == "Transit" or q["n"] in TRANSIT: q["tr"] = 1
save("exo_notable.json", e)
o = load("exo_hosts.json")   # GJ 273 is Luyten's Star; the archive's 5.92 parsecs disagrees with its Gaia parallax
for r in o["rows"]:
    if abs(r[1] - 111.85) < .02 and abs(r[2] - 5.226) < .02: r[3] = round(1000 / GAIA["Luyten's Star"] * PC, 2)
save("exo_hosts.json", o)
