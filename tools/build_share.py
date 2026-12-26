#!/usr/bin/env python3
"""Build the share pages: share/<slug>/index.html, one per notable object and per level opening.

Each page carries its own Open Graph and Twitter card tags (title, description, a 1200x630 picture rendered
from the app itself) and sends the visitor straight into the app at that object, carrying whatever view
the link adds after "?" (camera, date, settings). There is deliberately no og:url and no rel=canonical:
Facebook links a post to og:url, which would drop the view.

  python3 -m http.server 8771        # in the repo root, in another shell
  python3 tools/build_share.py --base http://localhost:8771/            # pages, and pictures that are missing
  python3 tools/build_share.py --base http://localhost:8771/ --force    # render every picture again
  python3 tools/build_share.py --base http://localhost:8771/ saturn orion   # only these slugs
  python3 tools/build_share.py --pages-only                             # rewrite pages from share/manifest.json

Also writes share/og-cosmos.jpg (the site-wide card used by index.html), share/manifest.json, and the
slug map between /*share:begin*/ and /*share:end*/ in index.html. At the end it lists the pages whose
tags changed. Nothing needs doing for them: a shared link nearly always carries its own camera, so Facebook
treats it as a new address and reads the new card. Only a link shared before, letter for letter, keeps its
old card until Facebook looks again (about a month); the Debugger link printed for each page updates it now.

Needs Python Playwright (Chromium) and Pillow. Pictures use only imagery already credited in CREDITS.md.
"""
import argparse, unicodedata, asyncio, hashlib, html, io, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "share")
SITE = "https://fissehab.github.io/cosmos-explorer/"
W, H = 1200, 630
HIDE = ("#tools,#rail,#brand,#foot,#time,#toast,#cap,#card,#retPill,#railPill,#load,#shPill,#zoomer,#pad,#hello,#fail,#skip,"
        ".pop,dialog,#capWrap{visibility:hidden!important}")

LEVELS = {  # level openings: slug, title, description, extra view parameters
    1: ("solar-system", "The solar system", "The Sun, planets, moons and spacecraft at true scale, where they are today.", {"o": "sun", "d": "40", "el": "28"}),
    2: ("nearby-stars", "Nearby stars", "109,000 real stars around the Sun, placed at their measured distances, with the constellations as seen from here.", {}),
    3: ("milky-way", "The Milky Way", "Our galaxy: its spiral arms, nebulae, star clusters and the black hole at its centre.", {}),
    4: ("local-group", "The Local Group", "The Milky Way, Andromeda, Triangulum and more than 200 smaller galaxies around them.", {}),
    5: ("local-universe", "The local universe", "Galaxy clusters and superclusters out to about a billion light-years, from real galaxy surveys.", {}),
    6: ("observable-universe", "The observable universe", "Everything we can see, out to the cosmic microwave background, the oldest light there is.", {}),
}
L1_KIND = {"star": "Our star", "planet": "Planet", "dwarf": "Dwarf planet", "small": "Small body", "craft": "Spacecraft", "moon": "Moon"}
# level 2 stars outside the brightest: the ones people know by name
# (the brightest, magnitude 1.6 or brighter, are always in)
FAMOUS = {"Proxima Centauri", "Barnard's Star", "Wolf 359", "Epsilon Eridani", "Tau Ceti", "61 Cyg", "Polaris", "Algol", "Mira",
          "Albireo", "Mizar", "Thuban", "Alcyone", "Alnilam", "Shaula", "Dubhe", "TRAPPIST-1", "51 Pegasi"}
# planet systems: the ones in the news and the textbooks
SYSTEMS = {"Teegarden's Star", "55 Cnc", "bet Pic", "TOI-700", "K2-18", "HR 8799", "HD 209458", "Kepler-16", "PDS 70", "Kepler-186",
           "Kepler-22", "WASP-39", "Kepler-452", "PSR B1257+12", "Kepler-90"}
MOONS_SMALL = {"phobos", "deimos", "dimorphos"}   # moons under 150 km that still get a page

COLLECT = r"""()=>{const c=__cosmos,out=[];const s=t=>String(t||"").replace(/\s+/g," ").trim();
  for(const b of c.B){if(b===c.byId.beam)continue;const p=b.parent&&c.byId[b.parent];out.push({l:1,o:b.id,name:b.name,kind:b.kind,parent:p?p.name:"",how:s(b.how),r:b.r||0});}
  for(let l=2;l<=6;l++){const L=c.deep[l];for(const o of L.objs){if(o.zone||o===L.home)continue;
    out.push({l,o:o.name,name:o.name,kind:s(o.kind),cls:o.cls||"",m:o.m??null,how:s(o.how6||o.how),con:!!o.fromSun&&!o.m});}}
  return out;}"""


# addresses that were shared before a page got a better name: they keep working, as copies of the page they became
# journeys with an address of their own, for posts about them: slug -> (Play's key, title, description); the picture is the first stop
JOURNEYS = {"light-of-bethlehem": ("bethlehem", "The Light of Bethlehem", "Follow the light that left Earth on the night Jesus was born: past the stars, across our galaxy, and back to Bethlehem. Six short stops, to read or to hear.")}
ALIAS = {"teins": "steins", "hercules-cluster-m13": "m13-the-hercules-cluster"}


def slugify(name):
    name = "".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c))   # Šteins: steins, not teins
    t = name.lower().replace("’", "").replace("'", "").replace("*", "-star").replace("–", "-").replace("−", "-")
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t[:60].strip("-") or "view"


def first_sentence(t):
    m = re.match(r"(.+?[.!?])(\s|$)", t or "")
    return (m.group(1) if m else (t or "")).strip()


def describe(e):
    if e["l"] == 1:
        k = L1_KIND.get(e["kind"], "")
        lead = ("Moon of " + e["parent"]) if e["kind"] == "moon" and e["parent"] else k
        tail = "where it is today, at true scale"
    else:
        lead = e["kind"] if e["kind"] and not e["kind"].startswith("Star in") else ("Star" if e["kind"] else "")
        tail = ["", "", "among the stars near the Sun, in 3D", "in the Milky Way, in 3D", "in the Local Group, in 3D",
                "in the local universe, in 3D", "in the observable universe, in 3D"][e["l"]]
    d = (lead + ", " + tail + ". " if lead else "") + first_sentence(e["how"])
    return (d[:197].rsplit(" ", 1)[0] + "…") if len(d) > 200 else d


def pick(objs):
    keep = []
    for e in objs:
        if e["l"] == 2 and e["kind"].startswith("Star in") and not (e["m"] is not None and e["m"] <= 1.6 or e["name"] in FAMOUS):
            continue
        if e["l"] == 2 and "known planet" in e["kind"] and e["name"] not in SYSTEMS:
            continue
        if e["l"] == 1 and e["kind"] == "moon" and e["r"] < 150 and e["o"] not in MOONS_SMALL:
            continue
        if e["l"] == 4 and e["kind"].startswith("Dwarf"):
            continue
        keep.append(e)
    return keep


def entries(objs):
    out, used = [], {}
    for l, (slug, title, desc, extra) in LEVELS.items():
        q = {"l": str(l), **extra}
        out.append({"slug": slug, "key": f"{l}:" if l > 1 else None, "q": q, "name": title, "desc": desc})
        used[slug] = l
    for slug, (key, title, desc) in JOURNEYS.items():
        out.append({"slug": slug, "key": None, "q": {"play": key}, "name": title, "desc": desc})
        used[slug] = 0
    for e in pick(objs):
        nm = e["name"].replace(" (you are here)", "")
        slug = slugify(nm)
        if slug in used:
            slug = f"{slug}-l{e['l']}"
        if slug in used:
            continue
        used[slug] = e["l"]
        out.append({"slug": slug, "key": f"{e['l']}:{e['o']}", "q": {"l": str(e["l"]), "o": e["o"]}, "name": nm, "desc": describe(e)})
    return out


def qtext(q):
    from urllib.parse import quote
    return "&".join(k + "=" + quote(v, safe=":,").replace("%20", "+") for k, v in q.items())


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cosmos explorer">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{img}">
<script>/* into the app at this object, with the view the link carries (camera, date, settings); the app checks every value */
(function(){{var p={fixed},q=new URLSearchParams(location.search),r=new URLSearchParams(),o=[],k;for(k in p)if(k==="l"||k==="o"||!q.has(k))r.set(k,p[k]);
q.forEach(function(v,k){{if(k!=="l"&&k!=="o")r.append(k,v);}});r.forEach(function(v,k){{o.push(k+"="+encodeURIComponent(v).replace(/%3A/gi,":").replace(/%2C/gi,",").replace(/%20/g,"+"));}});location.replace("../../?"+o.join("&"));}})();</script>
<style>body{{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#05060b;color:#e8e9f0;font:17px/1.5 system-ui,sans-serif;text-align:center}}a{{color:#f5c76a}}</style>
</head><body><p><a href="../../?{plain}">Open {name} in Cosmos explorer</a></p></body></html>
"""


def page(e, img):
    a = lambda t: html.escape(t, quote=True)
    title = e["name"] + ", seen in Cosmos explorer"
    return PAGE.format(title=a(title), desc=a(e["desc"]), img=a(img), alt=a(e["name"] + " as shown in Cosmos explorer"), name=a(e["name"]),
                       fixed=json.dumps(e["q"], ensure_ascii=True).replace("</", "<\\/"), plain=a(qtext(e["q"])))


async def render(base, todo, jobs):
    from playwright.async_api import async_playwright
    from PIL import Image, ImageFilter
    done = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"])
        sem = asyncio.Semaphore(jobs)

        async def one(e):
            async with sem:
                ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=1)
                pg = await ctx.new_page()
                errs = []
                pg.on("pageerror", lambda x: errs.append(str(x)))
                q = dict(e["q"], card="0")
                await pg.goto(base + "#" + qtext(q))
                await pg.wait_for_function("window.__cosmos")
                await pg.evaluate("__cosmos.ready")
                await pg.add_style_tag(content=HIDE)
                await pg.wait_for_timeout(6500 if e["q"].get("l") != "1" else 5000)
                png = await pg.screenshot(type="png")
                await ctx.close()
                im = Image.open(io.BytesIO(png)).convert("RGB").filter(ImageFilter.GaussianBlur(0.8))
                buf = io.BytesIO()
                im.save(buf, "JPEG", quality=62, optimize=True, progressive=True)
                done[e["slug"]] = buf.getvalue()
                print(f"  {e['slug']}: {len(done[e['slug']]) // 1024} KB" + (f"  errors: {errs[:2]}" if errs else ""), flush=True)

        await asyncio.gather(*(one(e) for e in todo))
        await b.close()
    return done


async def collect(base):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"])
        pg = await b.new_page()
        await pg.goto(base)
        await pg.wait_for_function("window.__cosmos")
        await pg.evaluate("__cosmos.ready")
        objs = await pg.evaluate(COLLECT)
        await b.close()
    return objs


def write_map(es):
    m = {e["key"]: e["slug"] for e in es if e["key"]}
    p = os.path.join(ROOT, "index.html")
    s = open(p, encoding="utf-8").read()
    new = re.sub(r"/\*share:begin\*/.*?/\*share:end\*/", lambda _: "/*share:begin*/" + json.dumps(m, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "/*share:end*/", s, count=1, flags=re.S)
    if new != s:
        open(p, "w", encoding="utf-8").write(new)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--base", default="http://localhost:8771/")
    ap.add_argument("--site", default=SITE)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--pages-only", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    man_p = os.path.join(OUT, "manifest.json")
    man = json.load(open(man_p)) if os.path.exists(man_p) else {"pages": {}}
    if a.pages_only:
        es = [dict(v, slug=k) for k, v in man["pages"].items()]
    else:
        es = entries(asyncio.run(collect(a.base)))
    os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
    old = man["pages"]
    todo = [e for e in es if (not a.slugs or e["slug"] in a.slugs) and not a.pages_only and
            (a.force or a.slugs or e["slug"] not in old or not os.path.exists(os.path.join(OUT, "img", old[e["slug"]]["img"])))]
    pics = asyncio.run(render(a.base, todo, a.jobs)) if todo else {}
    changed, pages = [], {}
    for e in es:
        if e["slug"] in pics:
            data = pics[e["slug"]]
            name = f"{e['slug']}-{hashlib.sha1(data).hexdigest()[:8]}.jpg"
            open(os.path.join(OUT, "img", name), "wb").write(data)
        elif e["slug"] in old:
            name = old[e["slug"]]["img"]
        else:
            print("no picture for", e["slug"], file=sys.stderr)
            continue
        e = dict(e, img=name)
        text = page(e, a.site + "share/img/" + name)
        tags = hashlib.sha1(re.sub(r"<script>.*?</script>", "", text, flags=re.S).encode()).hexdigest()[:12]
        d = os.path.join(OUT, e["slug"])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(text)
        if old.get(e["slug"], {}).get("tags") != tags:
            changed.append(e["slug"])
        pages[e["slug"]] = {k: e[k] for k in ("key", "q", "name", "desc", "img")} | {"tags": tags}
    # the site-wide card (index.html): the observable-universe opening, the view everyone lands on
    if "observable-universe" in pages:
        shutil.copyfile(os.path.join(OUT, "img", pages["observable-universe"]["img"]), os.path.join(OUT, "og-cosmos.jpg"))
    for was, now in ALIAS.items():
        if now in pages:
            os.makedirs(os.path.join(OUT, was), exist_ok=True)
            shutil.copyfile(os.path.join(OUT, now, "index.html"), os.path.join(OUT, was, "index.html"))
    gone = [s for s in old if s not in pages and s not in ALIAS]
    if gone:
        raise SystemExit("These shared addresses would stop working. Add each to ALIAS with the page it became: " + ", ".join(gone))
    # stale pictures and pages go
    keep = {v["img"] for v in pages.values()}
    for f in os.listdir(os.path.join(OUT, "img")):
        if f not in keep:
            os.remove(os.path.join(OUT, "img", f))
    for f in os.listdir(OUT):
        if os.path.isdir(os.path.join(OUT, f)) and f != "img" and f not in pages and f not in ALIAS:
            shutil.rmtree(os.path.join(OUT, f))
    json.dump({"site": a.site, "pages": pages}, open(man_p, "w"), indent=1, ensure_ascii=False)
    write_map([dict(v, slug=k) for k, v in pages.items()])
    size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs)
    print(f"{len(pages)} pages, {size / 1e6:.1f} MB in share/")
    if changed:
        from urllib.parse import quote
        print(f"{len(changed)} preview cards changed. Nothing needs doing: new shares show the new card.")
        print("Optional, only for a link already posted: open its line below and press Scrape Again.")
        for s in changed:
            print("  https://developers.facebook.com/tools/debug/?q=" + quote(a.site + "share/" + s + "/", safe=""))


if __name__ == "__main__":
    main()
