#!/usr/bin/env python3
"""Render the course screenshots from the live app.

Reads course/img/shots-*.json (arrays of shot specs, one file per writer; schema in CLAUDE.md "Course") and writes
course/img/<id>-<width>.webp for each requested width.

  python3 -m http.server 8765        # in the repo root, in another shell
  python3 tools/course_shots.py                     # every shot
  python3 tools/course_shots.py m3-l2-orion-sun     # only these ids
  python3 tools/course_shots.py --lesson m3-l2-constellations
  python3 tools/course_shots.py --owner W2 --missing

Needs Python Playwright (Chromium) and cwebp (or Pillow). The page renders with swiftshader, so
slow textures need a settle time. A shot fails if the page logs an error or a size cap cannot be met.
"""
import asyncio, glob, json, os, shutil, subprocess, sys, tempfile, time
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANS = sorted(glob.glob(os.path.join(ROOT, "course", "img", "shots-*.json")))
OUT = os.path.join(ROOT, "course", "img")
CAPS = {1280: 220_000, 720: 80_000, 780: 160_000}         # bytes per width (dense star fields are noise to an encoder)
HIDE = {"scene": "#tools,#rail,#brand,#foot,#time,#toast,#cap,#card,#retPill,#railPill,#load,#hello,#fail,#skip",
        "card": "#tools,#rail,#brand,#foot,#time,#toast,#cap,#retPill,#railPill,#load,#hello,#fail,#skip",
        "scene+foot": "#tools,#rail,#brand,#time,#toast,#cap,#card,#retPill,#zoomer,#load,#hello,#fail,#skip",
        "ui": "#toast,#load,#hello,#fail,#skip"}

def webp(png, out, width, q0):
    cap = CAPS.get(width, 120_000)
    for q in (q0, q0 - 8, q0 - 16, q0 - 24, q0 - 32, q0 - 40):
        if shutil.which("cwebp"):
            subprocess.run(["cwebp", "-quiet", "-m", "6", "-q", str(q), "-resize", str(width), "0", png, "-o", out], check=True)
        else:
            from PIL import Image
            im = Image.open(png); h = round(im.height * width / im.width)
            im.convert("RGB").resize((width, h), Image.LANCZOS).save(out, "WEBP", quality=q, method=6)
        n = os.path.getsize(out)
        if n <= cap: return n, q
    raise RuntimeError(f"{os.path.basename(out)}: {n} bytes > cap {cap} even at q{q}")

async def shoot(browser, base, s):
    vw, vh = s.get("viewport", [1280, 720]); dpr = s.get("dpr", 1)
    ctx = await browser.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=dpr,
                                    has_touch=vw < 800, is_mobile=vw < 800)
    await ctx.add_init_script("try{localStorage.setItem('cosmos.v1',JSON.stringify({howto:1}))}catch(e){}")
    pg = await ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    await pg.goto(base + s["link"])
    await pg.wait_for_function("window.__cosmos && __cosmos.nav")
    await pg.evaluate("__cosmos.ready")
    await pg.wait_for_function("!__cosmos.nav.fly", timeout=60000)
    if s.get("time") and "t=" not in s["link"]:
        await pg.evaluate("t=>{__cosmos.time=Date.parse(t)}", s["time"])
    for st in s.get("steps", []):
        k, a = st[0], st[1:]
        if k == "wait": await pg.wait_for_timeout(a[0])
        elif k == "click": await pg.click(a[0])
        elif k == "time": await pg.evaluate("t=>{__cosmos.time=Date.parse(t)}", a[0])
        elif k == "eval": await pg.evaluate(a[0])
        else: await pg.evaluate("([k,a])=>__cosmos[k](...a)", [k, a])
        await pg.wait_for_function("!__cosmos.nav.fly", timeout=60000)
    await pg.wait_for_timeout(s.get("settle", 2500))
    hide = HIDE.get(s.get("chrome", "scene"), "")
    if hide: await pg.add_style_tag(content=hide + "{visibility:hidden!important}")
    await pg.wait_for_timeout(300)
    tmp = tempfile.mktemp(suffix=".png"); await pg.screenshot(path=tmp)
    await ctx.close()
    if errs: raise RuntimeError("console errors: " + "; ".join(errs[:3]))
    widths = s.get("widths") or ([780] if vw < 800 else [1280, 720])
    q0 = 75 if vw < 800 else 80; sizes = {}
    for w in widths:
        n, q = webp(tmp, os.path.join(OUT, f"{s['id']}-{w}.webp"), w, q0); sizes[str(w)] = n
    os.remove(tmp)
    return sizes

async def main(argv):
    base = os.environ.get("COSMOS_BASE", "http://localhost:8765/")
    shots = [dict(s, _f=f) for f in MANS for s in json.load(open(f))]
    dup = {s["id"] for s in shots if [t["id"] for t in shots].count(s["id"]) > 1}
    if dup: print("duplicate shot ids:", sorted(dup)); return 1
    vals = {argv[i + 1] for i, a in enumerate(argv[:-1]) if a in ("--lesson", "--owner")}
    ids = [a for a in argv if not a.startswith("--") and a not in vals]
    def opt(name):
        return argv[argv.index(name) + 1] if name in argv else None
    sel = [s for s in shots if (not ids or s["id"] in ids) and (not opt("--lesson") or s.get("lesson") == opt("--lesson"))
           and (not opt("--owner") or s.get("owner") == opt("--owner"))
           and (not "--missing" in argv or not all(os.path.exists(os.path.join(OUT, f"{s['id']}-{w}.webp")) for w in (s.get("widths") or [1280, 720])))]
    bad = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        for s in sel:
            try:
                sizes = await shoot(b, base, s)
                s["taken"] = time.strftime("%Y-%m-%d"); s["bytes"] = sizes
                print("ok  ", s["id"], sizes)
            except Exception as e:
                bad += 1; print("FAIL", s["id"], e)
        await b.close()
    # write back taken/bytes (re-read so parallel writers' new entries are kept)
    byid = {s["id"]: s for s in sel}
    for f in {s["_f"] for s in sel}:
        cur = json.load(open(f))
        for s in cur:
            if s["id"] in byid and "bytes" in byid[s["id"]]: s["taken"] = byid[s["id"]]["taken"]; s["bytes"] = byid[s["id"]]["bytes"]
        json.dump(cur, open(f, "w"), indent=1, ensure_ascii=False)
    tot = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT) if f.endswith(".webp"))
    print(f"{len(sel) - bad}/{len(sel)} shots; course/img total {tot/1e6:.2f} MB (budget 10 MB)")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
