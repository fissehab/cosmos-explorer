#!/usr/bin/env python3
"""Check the explorer itself in a real browser. Run it before pushing.

  python3 -m http.server 8000                                   # in the repo root, in another shell
  python3 tools/app_check.py                                    # every part, about a minute
  python3 tools/app_check.py links failures                     # only these parts
  python3 tools/app_check.py --browser webkit                   # Safari's engine (default: chromium)

COSMOS_BASE sets the address (default http://localhost:8000). Needs Python Playwright.
Parts run side by side, each in its own browser: sky (planet positions against JPL Horizons), levels, search, play,
marks (bookmarks), links (shared links there and back, odd links), back (Back, reload, Continue), listen (the read-aloud player), voice (cards and Play in the recorded voice), sun (the Sun's video and sound), zodiac (level 2's date), storage (damaged and blocked), failures (missing files,
no 3D), phone (sizes and overlaps). Any page error or request to another server is a failure.
"""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor

BASE = os.environ.get("COSMOS_BASE", "http://localhost:8000").rstrip("/") + "/"
GPU = ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"] if sys.platform == "darwin" else ["--enable-unsafe-swiftshader"]
SEEN = "if(!localStorage.getItem('cosmos.v1'))localStorage.setItem('cosmos.v1','{\"howto\":1}')"
# JPL Horizons, distance from the Sun in AU (heliocentric ecliptic vectors), fetched 22 Dec 2026; the third number is the agreement asked for
HORIZONS = {"2000-01-01T12:00": {"mercury": (0.466471, 2e-4), "venus": (0.720213, 2e-4), "earth": (0.983328, 2e-4), "mars": (1.391208, 2e-4), "jupiter": (4.965381, 2e-3), "saturn": (9.183848, 2e-3)},
            "2026-12-23T00:00": {"mercury": (0.466449, 2e-4), "venus": (0.718475, 2e-4), "earth": (0.983656, 2e-4), "mars": (1.640861, 2e-4), "jupiter": (5.333057, 2e-3), "saturn": (9.409479, 2e-3)},
            "2045-08-01T00:00": {"mercury": (0.408155, 2e-4), "venus": (0.722787, 2e-4), "earth": (1.014985, 2e-4), "mars": (1.569177, 2e-4), "jupiter": (5.011096, 2e-3)}}


class Part:
    def __init__(s, browser):
        s.b, s.out, s.errs = browser, [], []

    def ck(s, name, ok, got=""):
        s.out.append((bool(ok), name, "" if ok else str(got)[:240]))

    def ctx(s, w=1280, h=800, phone=False, init=SEEN):
        c = s.b.new_context(viewport={"width": w, "height": h}, has_touch=phone, is_mobile=phone)
        if init:
            c.add_init_script(init)
        return c

    def open(s, c, link="", wait=700, need=True, block=None, status=None):
        g = c.new_page()
        g.on("pageerror", lambda e: s.errs.append(f"{link or 'home'}: {str(e)[:200]}"))
        g.on("request", lambda r: None if r.url.startswith((BASE, "data:", "blob:", "about:")) else s.errs.append("request to another server: " + r.url[:120]))
        if block:
            g.route(block, lambda r: r.abort() if not status else r.fulfill(status=status, body=""))
        g.goto(BASE + link)
        if need:
            g.wait_for_function("window.__cosmos", timeout=20000)
            g.evaluate("__cosmos.ready")
            g.wait_for_timeout(wait)
        return g


title = lambda g: g.evaluate("document.querySelector('#card').hidden?'':(document.querySelector('#card h2')||{}).textContent||''")
still = lambda g: (g.wait_for_timeout(250), g.wait_for_function("!__cosmos.nav.fly", timeout=20000), g.wait_for_timeout(250))


def sky(t):
    g = t.open(t.ctx(), "#l=1&o=sun")
    for day, bodies in HORIZONS.items():
        r = g.evaluate("([d,ids])=>{__cosmos.time=Date.parse(d+':00Z');__cosmos.compute(Date.parse(d+':00Z'));return ids.map(i=>{const p=__cosmos.byId[i].pos;return Math.hypot(...p)})}", [day, list(bodies)])
        for (b, (want, tol)), got in zip(bodies.items(), r):
            t.ck(f"{b} on {day}", abs(got / want - 1) < tol, f"{got:.6f} AU, JPL {want}")


def levels(t):
    g = t.open(t.ctx())
    for l in (6, 5, 4, 3, 2, 1):
        g.evaluate("l=>__cosmos.goLevel(l)", l)
        g.wait_for_timeout(1300)
        t.ck(f"level {l} opens", g.evaluate("__cosmos.level") == l)
        t.ck(f"level {l} has labels", g.evaluate("[...document.querySelectorAll('#labels>*')].some(e=>!e.hidden)"))
        t.ck(f"level {l} loads everything", g.evaluate("(document.querySelector('#fail')||{hidden:true}).hidden"), g.evaluate("(document.querySelector('#fail')||{}).innerText"))
    for i in ("saturn", "moon", "voyager1"):
        g.evaluate("i=>__cosmos.select(i)", i)
        g.wait_for_timeout(500)
        rows = g.evaluate("__cosmos.cardRows()")
        t.ck(f"{i}: card has rows", title(g) and len(rows) > 2, rows)
        t.ck(f"{i}: no broken numbers", not any(x in json.dumps(rows) for x in ("NaN", "undefined", "Infinity")), rows)


def search(t):
    g = t.open(t.ctx())
    g.click("#bSearch")
    for q, want in (("titan", "Titan"), ("orion", "Orion"), ("sirius b", "Sirius B"), ("our galaxy", "Milky Way"), ("big bang", "Edge"), ("m13", "M13"), ("gj 273", "Luyten"), ("andro", "Andromeda")):
        g.fill("#q", q)
        g.wait_for_timeout(300)
        got = g.evaluate("(document.querySelector('#results button')||{}).innerText||''")
        t.ck(f"search {q}", got.startswith(want), got)
    g.fill("#q", "saturn")
    g.wait_for_timeout(300)
    g.keyboard.press("Enter")
    g.wait_for_timeout(1500)
    t.ck("Enter opens Saturn", title(g) == "Saturn", title(g))
    t.ck("focus moves to the card", g.evaluate("!!document.activeElement.closest('#card')"))
    g.keyboard.press("Escape")
    g.wait_for_timeout(200)
    t.ck("Escape closes the card", title(g) == "", title(g))


def welcome(t):
    """The first visit's four buttons, the twelve pictures, and search finding lessons and meditations."""
    c = t.ctx(init=None)
    g = t.open(c, wait=2500)
    t.ck("a first visit offers four ways to start", g.locator("#hello .w").count() == 4)
    g.click("#hello .w >> nth=1")
    g.wait_for_selector("#results .pics >> nth=2")
    P = g.locator("#results .pics:last-of-type button:not(:has(span))")
    n = P.count()
    bad = []
    for i in range(n):
        if i:
            g.click("#bSearch")
            g.click("#qPic")
        b = P.nth(i)
        name = b.inner_text()
        b.click()
        g.wait_for_timeout(900)
        if g.evaluate("(__cosmos.state.sel||'').includes('you are here')"):
            bad.append(name)
    t.ck("every picture opens its own object", n == 12 and not bad, (n, bad))
    g.click("#bSearch")
    for w, want in (("bethlehem", "nc-15"), ("christmas", "nc-15"), ("worship", "sf-l"), ("psalm", "glory/")):
        g.fill("#q", w)
        g.wait_for_timeout(150)
        got = g.evaluate("(document.querySelector('#results a.pg')||{}).href||''")
        t.ck(f"search finds a page for {w}", want in got, got)
    g.close()
    import re
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    ls = dict(re.findall(r'^ \["([^"]+)","([^"]+)",', open(os.path.join(here, "course/course.js"), encoding="utf-8").read(), re.M))
    pg = json.loads(re.search(r"^const PAGES=(.*);$", open(os.path.join(here, "index.html"), encoding="utf-8").read(), re.M)[1])
    own = {p[0].split("/")[-1][:-5]: p[1] for p in pg if p[0].endswith(".html") and p[0] != "glory/scripture.html"}
    t.ck("search has every lesson and meditation under its current title", own == ls, set(own.items()) ^ set(ls.items()))


def play(t):
    g = t.open(t.ctx(), "#l=1&o=mars")
    still(g)
    before = g.evaluate("__cosmos.hash().replace(/&t=[^&]*/,'')")
    g.evaluate("__cosmos.play('tour')")
    g.wait_for_timeout(1500)
    t.ck("the tour starts", g.evaluate("__cosmos.playState.on"))
    g.evaluate("__cosmos.next()")
    g.wait_for_timeout(800)
    g.keyboard.press("Escape")
    g.wait_for_timeout(600)
    still(g)
    t.ck("Escape ends it", not g.evaluate("__cosmos.playState.on"))
    t.ck("and puts the view back", g.evaluate("__cosmos.state.sel") in ("mars", "Mars") and g.evaluate("__cosmos.level") == 1, before)
    lines = g.evaluate("__cosmos.copy()")
    t.ck("captions: no exclamation marks, no 'wrong'", not [x for x in lines if "!" in x or "wrong" in x.lower()], [x for x in lines if "!" in x or "wrong" in x.lower()])
    t.ck("captions: no broken numbers", not [x for x in lines if "NaN" in x or "undefined" in x])
    ear = g.evaluate("__cosmos.ear('At 12:00 UTC it was 9.253 AU away. Psalm 19:1–6 (Greek 18:2–7)').chunks.join(' ')")
    t.ck("read aloud says units and verses", "12:00 U T C" in ear and "9.253 astronomical units" in ear and "Psalm 19, verses 1 to 6" in ear, ear)


def bethlehem(t):
    """The Light of Bethlehem on a phone: six stops, kilometers only, recorded voice, everything put away at the end."""
    g = t.open(t.ctx(390, 844, phone=True), "?play=bethlehem", wait=2500)
    seen, lost = [], []
    for i in range(6):
        g.wait_for_function("!document.querySelector('#capNext').hasAttribute('aria-disabled')", timeout=20000)
        g.wait_for_timeout(500)
        seen.append((g.evaluate("__cosmos.level"), g.inner_text("#capT")))
        lost += g.evaluate("(async()=>{await fetch('audio/keys.json');const k=JSON.stringify(await(await fetch('audio/keys.json')).json());return CosmosVoice.parts(document.querySelector('#capT').innerText).filter(p=>!k.includes(p.key)).map(p=>p.text)})()")
        if i < 5:
            g.click("#capNext")
    t.ck("six stops, Earth to Andromeda and back", [x[0] for x in seen] == [1, 2, 3, 4, 1, 1], [x[0] for x in seen])
    t.ck("kilometers, never light-years", not [x for x in seen if "light-year" in x[1].lower()], seen)
    t.ck("ends with John 1:14", "The Word became flesh, and lived among us" in seen[-1][1], seen[-1])
    t.ck("every sentence is recorded", not lost, lost)
    g.click("#capNext")
    g.wait_for_timeout(500)
    t.ck("labels come back afterwards", not g.evaluate("document.body.classList.contains('bare')||__cosmos.playState.on"))


def photos(t):
    """Photographs and films: files and credits, the row on the card, the viewer, Back, Pictures, Search, a film, and a link to one picture."""
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    J = json.load(open(os.path.join(root, "data/photos.json"), encoding="utf-8"))
    miss = [p["id"] for p in J for f in ([p["id"] + ".webp", "t/" + p["id"] + ".webp"] + ([p["id"] + "-s.mp4", p["id"] + "-l.mp4"] if p.get("film") else []) + ([p["id"] + "-near.webp"] if p.get("near") else [])) if not os.path.exists(os.path.join(root, "tex/photo", f))]
    t.ck("every photograph has its files, words and credit", not miss and all(p["credit"] and p["lic"] and p["page"] and p["alt"] and p["line"] for p in J), miss)
    t.ck("captions never use light-years", not [p["id"] for p in J if "light-year" in (p["line"] + p.get("note", "")).lower()])
    g = t.open(t.ctx(390, 844, phone=True), "?l=1&o=saturn", wait=2500)
    row = {}
    for k in sorted({k for p in J for k in p["on"]}):
        l, o = k.split(":", 1)
        row[k] = g.evaluate("async([l,o])=>{if(__cosmos.level!==l)__cosmos.goLevel(l,'jump');__cosmos.applyView(new URLSearchParams({l,o}),true);await new Promise(r=>setTimeout(r,60));return document.querySelectorAll('#card [data-ph]').length}", [int(l), o])
    want = {k: sum(k in p["on"] for p in J) for k in row}
    t.ck("every object named shows its photographs", row == want, {k: (row[k], want[k]) for k in row if row[k] != want[k]})
    g.evaluate("__cosmos.applyView(new URLSearchParams({l:1,o:'saturn'}),true)")
    g.wait_for_timeout(300)
    g.click('[data-ph="earth-smiled"]')
    g.click("#phZ")
    g.wait_for_timeout(500)
    t.ck("Find the Earth rings it", g.evaluate("!document.querySelector('#phR').hidden&&document.querySelector('#phI').naturalWidth>0&&document.querySelector('#phI').src.includes('near')"))
    g.go_back()
    g.wait_for_timeout(500)
    t.ck("Back closes the picture and keeps Saturn", g.evaluate("[document.querySelector('#phDlg').open,__cosmos.state.sel].join()") == "false,saturn")
    g.click("#bSearch")
    g.click("#qPic")
    b = g.locator("#results .pics button:has(span)")
    t.ck("Pictures lists every photograph and film", b.count() == len(J), b.count())
    b.first.click()
    bad = []
    for i in range(len(J)):
        g.wait_for_function("(()=>{const i=document.querySelector('#phI'),v=document.querySelector('#phV');return i.hidden?!!v.poster:i.complete&&i.naturalWidth>0})()", timeout=8000)
        if not g.evaluate("(()=>{const b=document.querySelector('#phB').getBoundingClientRect(),s=document.querySelector('#phS').getBoundingClientRect();return b.bottom<=innerHeight+1&&s.height>250&&document.querySelector('#phDlg').scrollWidth<=innerWidth})()"):
            bad.append(g.inner_text("#phN"))
        if i < len(J) - 1:
            g.click("#phX2")
    t.ck("all of them open and fit a phone", not bad, bad)
    g.click("#phX")
    g.fill("#q", "orion in the real")
    g.click("#results button:has-text('Orion in the real sky')")
    see = "getComputedStyle(document.querySelector('#phG2')).display+document.querySelectorAll('#phG2 path').length+document.querySelector('#phZ').textContent"
    a = g.evaluate(see)
    g.click("#phZ")
    t.ck("Orion's lines are shown and hidden", a.startswith("none") and a.endswith("Show the lines") and g.evaluate(see) == "block21Hide the lines", (a, g.evaluate(see)))
    g.click("#phX")
    g.wait_for_timeout(300)
    g.fill("#q", "nile")
    g.click("#results button:has-text('The Nile by night')")
    t.ck("a film waits for a tap", g.evaluate("document.querySelector('#phV').paused"))
    g.click("#phPlay")
    g.wait_for_function("document.querySelector('#phV').currentTime>.3", timeout=8000)
    t.ck("a film plays without sound", g.evaluate("document.querySelector('#phV').muted"))
    g.click("#phX")
    g.wait_for_timeout(300)
    h = t.open(t.ctx(844, 390, phone=True), "#l=1&o=voyager1&pic=pale-blue-dot&ret=nc-06-scale-voyager.f1", wait=2500)
    t.ck("a meditation's link opens its picture", h.evaluate("document.querySelector('#phDlg').open") and h.inner_text("#phN") == "Pale Blue Dot")
    t.ck("the viewer fits a phone on its side", h.evaluate("document.querySelector('#phS').getBoundingClientRect().height>300&&document.querySelector('#phB').getBoundingClientRect().right<=innerWidth+1"))


def stars(t):
    """Every star is found from any level, opens, and survives a reload and a link; the Back button."""
    for ph in (False, True):
        c = t.ctx(390, 844, phone=True) if ph else t.ctx()
        g = t.open(c, "?l=1&o=saturn", wait=2500)
        w = "phone: " if ph else "computer: "
        t.ck(w + "no Back button with nothing behind", not g.is_visible("#bBack"))
        g.click("#bSearch")
        t.ck(w + "the list offers the five other levels", g.locator("#nav .lv").count() == 5)
        got = {}
        for q, name in (("gliese 581", "Gliese 581"), ("alpha canis majoris", "Sirius"), ("hip 11767", "Polaris"), ("HD 224700", "HIP 1"), ("rr lyrae", "RR Lyrae"), ("toi-700", "TOI-700"), ("vega", "Vega"), ("whirlpool", "Whirlpool")):
            g.fill("#q", q)
            try:
                g.wait_for_function("n=>{const b=document.querySelector('#results button');return b&&b.firstChild.textContent.startsWith(n)}", arg=name, timeout=6000)
            except Exception:
                got[q] = g.inner_text("#results")[:60]
        t.ck(w + "stars are found from the solar system", not got, got)
        g.fill("#q", "HD 209458")
        g.wait_for_timeout(300)
        t.ck(w + "no star is listed twice", g.locator("#results button").count() == 1, g.inner_text("#results")[:80])
        g.fill("#q", "gliese 581")
        g.wait_for_timeout(300)
        g.locator("#results button").first.click()
        still(g)
        t.ck(w + "a star opens with its card", title(g) == "Gliese 581" and "light-years" in g.inner_text("#card"), title(g))
        t.ck(w + "Back says where it goes", g.is_visible("#bBack") and g.get_attribute("#bBack", "aria-label") == "Back to Saturn", g.get_attribute("#bBack", "aria-label"))
        u = g.evaluate("__cosmos.share.link()")
        g.reload()
        g.wait_for_function("window.__cosmos")
        g.wait_for_function("__cosmos.state.sel==='Gliese 581'", timeout=8000)
        g.click("#bBack")
        still(g)
        t.ck(w + "Back returns to Saturn after a reload", title(g) == "Saturn" and not g.is_visible("#bBack"), title(g))
        g.close()
        h = t.open(c, u[u.index("?"):], wait=2500)
        h.wait_for_timeout(1200)
        t.ck(w + "a shared star opens", h.evaluate("__cosmos.state.sel") == "Gliese 581", u)
        h.evaluate("__cosmos.play('tour')")
        h.wait_for_timeout(800)
        t.ck(w + "no Back button during a journey", not h.is_visible("#bBack"))
        h.close()


def marks(t):
    g = t.open(t.ctx(), "#l=1&o=saturn")
    still(g)
    g.evaluate("__cosmos.marks.save()")
    g.wait_for_timeout(500)
    m = g.evaluate("__cosmos.marks.list()")
    t.ck("saved under its own name", len(m) == 1 and m[0]["name"].startswith("Saturn"), m)
    t.ck("with a picture", m and m[0]["thumb"] > 1000, m)
    g.evaluate("__cosmos.goLevel(3)")
    g.wait_for_timeout(1300)
    left = g.evaluate("id=>__cosmos.marks.open(id)", m[0]["id"])
    still(g)
    t.ck("opens again", title(g) == "Saturn" and not left, (title(g), left))
    g.evaluate("([i,n])=>__cosmos.marks.rename(i,n)", [m[0]["id"], "<b>Rings</b>"])
    t.ck("a name is only text", g.evaluate("(__cosmos.marks.panel(),!document.querySelector('#bmDlg b')||!/^Rings$/.test(document.querySelector('#bmDlg b').textContent))"))
    g.evaluate("id=>__cosmos.marks.remove(id)", m[0]["id"])
    t.ck("deleted", g.evaluate("__cosmos.marks.list().length") == 0)
    g.evaluate("__cosmos.marks.undo()")
    t.ck("undo brings it back", g.evaluate("__cosmos.marks.list().length") == 1)


def links(t):
    from urllib.parse import parse_qs
    c = t.ctx()
    num = lambda q: {k: v[0] for k, v in parse_qs(q).items()}
    for v in ("l=1&o=saturn&t=2026-12-22T12:00&run=0&el=30&az=40&d=0.01", "l=2&o=Betelgeuse&v=con&lab=2", "l=3&o=Orion+Nebula", "l=5&o=Virgo+Cluster", "l=6&h0=73.5&v=cmb"):
        g = t.open(c, "?" + v, 900)
        still(g)
        url, a = g.evaluate("__cosmos.share.link()"), num(g.evaluate("__cosmos.share.q()"))
        t.ck(f"{v}: arrival line", g.evaluate("!document.querySelector('#shPill').hidden"))
        g.close()
        h = t.open(c, url[len(BASE):], 900)
        still(h)
        z = num(h.evaluate("__cosmos.share.q()"))
        near = lambda k: k in ("d", "el", "az") and abs(float(a.get(k, 0)) - float(z.get(k, 0))) <= max(.2, .01 * abs(float(a.get(k, 0))))
        t.ck(f"{v}: same view there and back", all(a.get(k) == z.get(k) or near(k) for k in set(a) | set(z)), (a, z))
        h.close()
    for w, h in ((1280, 800), (390, 844)):                        # the zodiac lessons ask readers to find this label
        z = t.open(t.ctx(w, h, w < 500), "#l=2&o=Zodiac&v=zod", 3500)
        r = z.evaluate("(()=>{const e=[...document.querySelectorAll('#labels>*')].find(e=>/^Sun today/.test(e.textContent)&&!e.hidden);if(!e)return null;const r=e.getBoundingClientRect();return[r.left,r.right,r.top]})()")
        t.ck(f"zodiac link shows today's Sun at {w}", r and r[0] >= 0 and r[1] <= w and r[2] > 0, r)
    for n in ("Betelgeuse", "Vega", "Sirius"):                    # a link must wait for the star's size, or it opens on a dot (2026-12-28)
        g = t.open(c, "#l=2&o=" + n, 2500)
        still(g)
        r = g.evaluate("[__cosmos.state.sel,__cosmos.state.dist/__cosmos.deep[2].objs.find(o=>o.name===__cosmos.state.sel).view]")
        t.ck(f"a link to {n} opens close to the star", r[0] == n and .2 < r[1] < 3, r)
        g.close()
    g = t.open(c, "#l=1&o=Mercury", 900)
    t.ck("a planet's name with a capital works in a link", g.evaluate("__cosmos.state.sel") == "mercury")
    g.close()
    g = t.open(c, "#l=4&o=LMC", 1500)
    t.ck("the two Clouds have their star maps on level 4", g.evaluate("['lmc','smc'].every(k=>{const o=__cosmos.deep[4].objs.find(x=>x.k===k);return o.disc&&!o.photo&&o.tag[0]==='data'})"))
    g.close()
    for v in ("#play=constructor", "#play=__proto__", "#play=find:9", "#l=9&o=x", "#l=1&o=__proto__", "#l=1&o=earth&t=-200000-01-01T00:00", "?l=2&o=%3Cimg%20src=x%20onerror=window.__pwn=1%3E", "?l=3&d=1e999&el=NaN", "#l=1&ret=//evil.example", "?fbclid=abc"):
        g = t.open(c, v, 300)
        t.ck("odd link " + v, g.evaluate("!window.__pwn&&!document.querySelector('img[src=x]')&&!!document.querySelector('.rung.cur')&&__cosmos.hash()!=null&&![...document.querySelectorAll('a')].some(a=>/evil/.test(a.href))"))
        g.close()


def back(t):
    """Back, reload and Continue: the visitor's place is never lost."""
    c = t.ctx()
    g = t.open(c, "#l=1&o=saturn")
    still(g)
    g.evaluate("__cosmos.select('jupiter')")
    still(g)
    g.evaluate("__cosmos.time=Date.UTC(2030,5,1)")
    g.evaluate("__cosmos.select('mars')")
    still(g)
    g.go_back()
    still(g)
    t.ck("Back returns to Jupiter, in 2030", title(g) == "Jupiter" and g.evaluate("new Date(__cosmos.state.simMs).getUTCFullYear()") == 2030, title(g))
    g.go_back()
    still(g)
    t.ck("Back again returns to Saturn, now", title(g) == "Saturn" and abs(g.evaluate("__cosmos.state.simMs-Date.now()")) < 3e5, (title(g), g.evaluate("new Date(__cosmos.state.simMs).toISOString()")))
    g.evaluate("__cosmos.play('tour')")
    g.wait_for_timeout(1200)
    g.evaluate("__cosmos.next()")
    g.wait_for_timeout(1200)
    g.go_back()
    g.wait_for_timeout(600)
    still(g)
    t.ck("Back in a tour closes it, on Saturn", title(g) == "Saturn" and not g.evaluate("__cosmos.playState.on"), title(g))
    g.evaluate("__cosmos.time=Date.UTC(2030,5,1)")
    g.evaluate("(__cosmos.zoom(1.5),__cosmos.zoom(1.5))")
    g.wait_for_timeout(400)
    d = g.evaluate("__cosmos.state.dist")
    g.reload()
    g.wait_for_function("window.__cosmos")
    g.wait_for_timeout(800)
    still(g)
    t.ck("reload keeps date and zoom", title(g) == "Saturn" and g.evaluate("new Date(__cosmos.state.simMs).getUTCFullYear()") == 2030 and abs(g.evaluate("__cosmos.state.dist") / d - 1) < .02, (title(g), d, g.evaluate("[__cosmos.state.dist,new Date(__cosmos.state.simMs).toISOString()]")))
    g.close()
    g = c.new_page()
    g.goto(BASE + "course/")
    g.goto(BASE)
    g.wait_for_function("window.__cosmos")
    g.wait_for_timeout(500)
    g.click("#hello .go")
    still(g)
    t.ck("Continue opens Saturn", title(g) == "Saturn", title(g))
    g.go_back()
    g.wait_for_timeout(900)
    t.ck("Back after Continue stays in the app", g.url == BASE and g.evaluate("__cosmos.level") == 6, g.url)
    g.close()
    g = t.open(c, "#l=1&o=moon&ret=m1-l5-moon")
    g.evaluate("__cosmos.select('mars')")
    still(g)
    n = g.evaluate("history.length")
    g.reload()
    g.wait_for_function("window.__cosmos")
    g.wait_for_timeout(800)
    still(g)
    t.ck("reload in a lesson's tab keeps Mars and the way back", title(g) == "Mars" and g.locator("#retPill").count() == 1 and g.evaluate("history.length") == n, title(g))
    g.close()
    g = c.new_page()                                           # a link still waiting for its file gives way to a drag
    held = []
    g.route("**/data/stars.json", lambda r: held.append(r))
    g.goto(BASE + "?l=2&o=Sirius")
    g.wait_for_function("window.__cosmos")
    g.wait_for_timeout(500)
    g.mouse.move(330, 600)
    g.mouse.down()
    g.mouse.move(430, 600, steps=6)
    g.mouse.up()
    g.wait_for_timeout(200)
    for x in held:
        x.continue_()
    g.evaluate("__cosmos.ready")
    g.wait_for_timeout(700)
    t.ck("a drag cancels a waiting link", g.evaluate("__cosmos.level") == 6, title(g))


def listen(t):
    """The course's read-aloud player: the recorded voice, the slider, and the place kept across a refresh."""
    fake = "window.__s=[];speechSynthesis.speak=u=>{__s.push(u.text)};speechSynthesis.cancel=()=>{};"
    for page, w in (("course/m1-l1-six-zooms.html", 1280), ("glory/nc-01-heavens.html", 390)):
        g = t.open(t.ctx(w, 800, init=fake), page, need=False)
        g.wait_for_function("window.CosmosVoice")
        st = lambda: g.evaluate("COURSE.reader.state()")
        g.click(".listen")
        g.wait_for_timeout(700)
        t.ck(f"{page}: the first passage plays its recording (tools/voice_record.py)", st()["voice"] == "recorded", st())
        r = g.locator("#reader input").bounding_box()
        g.mouse.click(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2)
        g.wait_for_timeout(200)
        k = st()["i"]
        t.ck(f"{page}: the slider moves to the middle", abs(k / st()["n"] - .5) < .06, st())
        g.reload()
        g.wait_for_function("window.CosmosVoice")
        g.wait_for_timeout(600)
        t.ck(f"{page}: a refresh brings the player back at the same place", g.is_visible("#reader") and st()["paused"] and st()["i"] == k, st())
        g.click("[data-a=play]")
        g.wait_for_timeout(200)
        t.ck(f"{page}: Play goes on from there", st()["i"] == k and (st()["voice"] == "recorded" or g.evaluate("__s.length") > 0), st())

    # any device: the iPhone's rule (sound may start only inside the press; stricter here than on a real one), a browser with no voice of its own (Facebook's on Android), and a slow or missing list
    tap = "(()=>{const A=Audio,P=HTMLMediaElement.prototype.play;let tap=false;window.__au=[];window.Audio=function(...a){const x=new A(...a);__au.push(x);return x;};addEventListener('click',()=>{tap=true;setTimeout(()=>tap=false,0)},true);HTMLMediaElement.prototype.play=function(){if(tap)this.__ok=1;return this.__ok?P.call(this):Promise.reject(new DOMException('blocked','NotAllowedError'));};})();"
    mute = "Object.defineProperty(window,'speechSynthesis',{value:undefined});window.SpeechSynthesisUtterance=undefined;"
    for name, init, lst in (("the iPhone's rule", fake + tap, None), ("the iPhone's rule on a slow connection", fake + tap, "slow"), ("no voice in the browser (Facebook on Android)", mute + tap, None), ("the list of recordings missing", fake + tap, "gone")):
        g = t.open(t.ctx(390, 844, phone=True, init=init), "glory/nc-02-earth-home.html", need=False) if not lst else None
        if lst:
            c = t.ctx(390, 844, phone=True, init=init)
            c.route("**/audio/keys.json", (lambda r: r.abort()) if lst == "gone" else (lambda r: (time.sleep(2), r.continue_())))
            g = c.new_page()
            g.goto(BASE + "glory/nc-02-earth-home.html")
        ok = False
        try:
            g.click(".listen", timeout=4000)
            g.wait_for_function("__au[0].currentTime>.2&&!__au[0].paused&&__au[0].src.includes('/audio/')", timeout=8000)
            ok = True
        except Exception:
            pass
        t.ck("Listen plays the recording: " + name, ok)
        g.close()


def voice(t):
    """The explorer's own voice: a card's speaker and Play's captions come from the recordings, also under the iPhone's rule and in a browser with no voice."""
    tap = "(()=>{const A=Audio,P=HTMLMediaElement.prototype.play;let tap=false;window.__au=[];window.__s=[];window.Audio=function(...a){const x=new A(...a);__au.push(x);return x;};addEventListener('click',()=>{tap=true;setTimeout(()=>tap=false,0)},true);HTMLMediaElement.prototype.play=function(){if(tap)this.__ok=1;return this.__ok?P.call(this):Promise.reject(new DOMException('blocked','NotAllowedError'));};})();"
    fake = "speechSynthesis.speak=u=>{__s.push(u.text)};speechSynthesis.cancel=()=>{};"
    mute = "Object.defineProperty(window,'speechSynthesis',{value:undefined});window.SpeechSynthesisUtterance=undefined;"
    on = "(()=>{const s=__cosmos.saying();return s.playing&&/^[a-z0-9]+\\.mp3$/.test(s.src||'')&&!__s.length?s.src:''})()"
    skip = "__au.find(x=>!x.paused).playbackRate=8"   # played fast: the local server cannot seek

    def heard(g, not_=""):
        try:
            g.wait_for_function(f"{on}&&{on}!=={not_!r}", timeout=9000)
            return g.evaluate(on)
        except Exception:
            return ""

    for name, init, slow in (("the iPhone's rule", tap + fake, False), ("the iPhone's rule on a slow connection", tap + fake, True), ("no voice in the browser (Facebook on Android)", tap + mute, False)):
        c = t.ctx(390, 844, phone=True, init=init)
        if slow:
            c.route("**/audio/keys.json", lambda r: (time.sleep(2), r.continue_()))
        g = t.open(c, "#l=2&o=Orion", 500)
        g.click("#cardSay")
        a = heard(g)
        t.ck("a card's speaker plays the recording: " + name, a and g.get_attribute("#cardSay", "aria-pressed") == "true", g.evaluate("[__cosmos.saying(),__s.length]"))
        if a:
            g.evaluate(skip)
        t.ck("it goes on to the next passage by itself: " + name, a and heard(g, a), g.evaluate("__cosmos.saying()"))
        g.click("#cardSay")
        t.ck("a second press stops it: " + name, not g.evaluate("__cosmos.saying().playing") and g.get_attribute("#cardSay", "aria-pressed") == "false")
        g.evaluate("__cosmos.play('tour')")
        g.wait_for_timeout(800)
        g.click("#capSay")
        a = heard(g)
        t.ck("Play's captions are heard in the recorded voice: " + name, bool(a), g.evaluate("[__cosmos.saying(),__s.length]"))
        g.evaluate("__cosmos.tour(2)")   # no press: a caption that comes by itself
        t.ck("a caption that comes without a press is heard too: " + name, bool(heard(g, a or "x")), g.evaluate("[__cosmos.saying(),__s.length]"))
        g.close()
    c = t.ctx(init=tap + fake)   # a browser that still holds an old list of recordings
    c.route("**/audio/keys.json", lambda r: r.fulfill(json=["old"]))
    g = t.open(c, "#l=2&o=Orion", 500)
    g.click("#cardSay")
    t.ck("a card plays its recording with an old list of recordings", bool(heard(g)), g.evaluate("[__cosmos.saying(),__s.length]"))
    g.close()
    g = t.open(t.ctx(), "", 500)
    miss = "async d=>{if(d)__cosmos.time=d;const s=await CosmosVoice.recorded(),A=await __cosmos.cards();return[A.length,A.filter(c=>!c[2].every(x=>s.has(CosmosVoice.key(x)))).map(c=>c[1]).slice(0,8)]}"
    for when, d in (("today", 0), ("on another date", 1900000000000)):
        n, m = g.evaluate(miss, d)
        t.ck(f"every card is recorded in full, {when}", n > 800 and not m, (n, m))


def sun(t):
    """The Sun close up: SDO's video on Earth's side when the Sun is picked, the card's sound button, both stopped away from level 1."""
    c = t.ctx()
    g = t.open(c, "#l=1&o=earth", 500)
    g.evaluate("__cosmos.select('sun')")
    g.wait_for_timeout(3500)
    s = g.evaluate("__cosmos.sun")
    t.ck("picking the Sun shows SDO's video, playing", s["k"] > .9 and bool(s["video"]) and s["video"]["playing"], s)
    g.click("#bSunSnd")
    g.wait_for_timeout(300)
    t.ck("the Sun card's button switches its sound off", g.evaluate("__cosmos.sun.want") == 0 and g.get_attribute("#bSunSnd", "aria-pressed") == "false")
    g.evaluate("__cosmos.goLevel(2)")
    g.wait_for_timeout(1500)
    s = g.evaluate("__cosmos.sun")
    t.ck("video and sound stop at level 2", not s["video"]["playing"] and not (s["sound"] and s["sound"]["playing"]), s)
    c.close()


def zodiac(t):
    """Level 2's zodiac date: the date pill with the band on, the Sun's constellation and the traditional sign for a date, the label, the link."""
    c = t.ctx()
    g = t.open(c, "#l=2&o=Zodiac&v=zod", 500)
    vis = lambda: g.evaluate("(()=>{const e=document.querySelector('#time');return !e.hidden&&e.classList.contains('dateOnly')&&getComputedStyle(document.querySelector('#tPlay')).display==='none'})()")
    t.ck("the zodiac band shows a date pill without the speed controls", vis())
    lab = lambda: g.evaluate("[...document.querySelectorAll('#labels *')].map(e=>e.textContent).find(x=>/^Sun (today|on)/.test(x))||''")
    t.ck("on today's date the label says Sun today", lab().startswith("Sun today: in front of "), lab())
    g.evaluate("v=>{const i=document.querySelector('#dateIn');i.value=v;i.dispatchEvent(new Event('change'))}", "2025-12-01")
    g.wait_for_timeout(400)
    r = g.evaluate("__cosmos.cardRows()")
    t.ck("1 Dec 2025: in front of Ophiuchus, traditional sign Sagittarius", r[0] == ["Sun on 1 Dec 2025: in front of", "Ophiuchus"] and r[1][1] == "Sagittarius", r[:2])
    t.ck("the label names the date", lab() == "Sun on 1 Dec 2025: in front of Ophiuchus", lab())
    q = g.evaluate("__cosmos.marks.view()")
    t.ck("the link carries the zodiac's date", "t=2025-12-01" in q, q)
    g.evaluate("__cosmos.goLevel(1)")
    g.wait_for_timeout(800)
    t.ck("the date carries to the solar system", g.inner_text("#date").startswith("1 Dec 2025"), g.inner_text("#date"))
    g.evaluate("__cosmos.goLevel(2)")
    g.evaluate("__cosmos.setFig(false,false)")
    g.wait_for_timeout(300)
    t.ck("the date pill hides when the band is off", g.evaluate("document.querySelector('#time').hidden"))
    c.close()


def storage(t):
    for k, v in (("cosmos.v1", "[1]"), ("cosmos.v1", "{bad"), ("cosmos.v1", '{"found":5,"age":"x"}'), ("cosmos.last.v1", "7"), ("cosmos.bookmarks.v1", "{bad"), ("cosmos.bookmarks.v1", '{"v":99,"list":[]}'), ("cosmos.bookmarks.v1", "5")):
        c = t.ctx(init=f"localStorage.setItem({json.dumps(k)},{json.dumps(v)})")
        g = t.open(c, "#l=1&o=mars", 500)
        g.evaluate("(document.querySelector('#bPlay').click(),__cosmos.marks.panel())")
        t.ck(f"starts with {k} = {v}", title(g) == "Mars", title(g))
        c.close()
    c = t.ctx(init="Object.defineProperty(window,'localStorage',{get(){throw new DOMException('denied','SecurityError')}})")
    g = t.open(c, "#l=1&o=mars", 500)
    g.evaluate("__cosmos.marks.save('a')")
    g.wait_for_timeout(300)
    t.ck("blocked storage: bookmarks last for the visit", g.evaluate("__cosmos.marks.list().length") == 1)


def failures(t):
    c = t.ctx()
    said = "(()=>{const f=document.querySelector('#fail');return f&&!f.hidden?f.innerText:''})()"
    for block, link in (("**/data/stars.json", "#l=2"), ("**/data/catalog.json", "#l=2"), ("**/data/quasars.json", "#l=6"), ("**/data/myths.json", "#l=1&o=saturn&more=1"), ("**/models/comet_67p.glb", "#l=1&o=comet67p"), ("**/vendor/draco/**", "#l=1&o=voyager1"), ("**/data/constellations.json", "#l=2&o=Orion&v=con,art")):
        for st in (None, 404):
            g = t.open(c, link, 0, need=False, block=block, status=st)
            try:
                g.wait_for_function(said, timeout=9000)
                ok = True
            except Exception:
                ok = False
            t.ck(f"says so when {block[3:]} is {'missing' if st else 'unreachable'}", ok)
            g.close()
    g = t.open(c, "#l=1&o=mars", block="**/voice.js")
    g.click("#cardSay")
    g.wait_for_timeout(200)
    t.ck("says so when the reading voice is missing", "voice" in (g.evaluate(said) or "") and g.get_attribute("#cardSay", "aria-pressed") == "false")
    g = t.open(c, "?l=2&o=Orion", block="**/data/figures.json")
    pill = g.inner_text("#shPill")
    t.ck("a missing list is not taken for another object", "Nebula" not in pill, pill)
    g = t.open(c, "", 0, need=False, block="**/three.min.js")
    g.wait_for_timeout(600)
    t.ck("no 3D library: links to the pages that work", g.locator("#card a").count() >= 2 and "3D view" in title(g), title(g))
    nogl = t.ctx(init="HTMLCanvasElement.prototype.getContext=()=>null")
    g = nogl.new_page()                                        # the app stops itself here on purpose, so its error is expected
    g.goto(BASE)
    g.wait_for_timeout(800)
    t.ck("no WebGL: links to the pages that work", g.locator("#card a").count() >= 2, title(g))


def phone(t):
    for w, h in ((320, 640), (360, 780), (390, 844), (844, 390)):
        c = t.ctx(w, h, True)
        g = t.open(c, "#l=1&o=saturn", 600)
        still(g)
        bad = g.evaluate("""([W,H])=>{const q=['#railPill','#tools','#time','#zoomer','#card','#ruler'].map(s=>document.querySelector(s)).filter(e=>e&&!e.hidden&&e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden').map(e=>[e.id,e.getBoundingClientRect()]).filter(x=>x[1].width&&x[1].height),o=[];
          q.forEach(([a,r],i)=>{if(r.left<-1||r.right>W+1||r.top<-1||r.bottom>H+1)o.push(a+' leaves the screen');q.slice(i+1).forEach(([b,s])=>{if(Math.min(r.right,s.right)-Math.max(r.left,s.left)>2&&Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top)>2)o.push(a+' over '+b);});});return o;}""", [w, h])
        t.ck(f"{w}×{h}: nothing overlaps or leaves the screen", not bad, bad)
        c.close()


PARTS = {f.__name__: f for f in (sky, levels, search, welcome, play, bethlehem, photos, stars, marks, links, back, listen, voice, sun, zodiac, storage, failures, phone)}


def run(job):
    name, engine = job
    from playwright.sync_api import sync_playwright
    t0 = time.time()
    with sync_playwright() as p:
        b = p.chromium.launch(args=GPU) if engine == "chromium" else getattr(p, engine).launch()
        t = Part(b)
        try:
            PARTS[name](t)
        except Exception as e:
            t.ck("ran to the end", False, repr(e))
        b.close()
    for e in t.errs:
        t.ck("no page errors", False, e)
    return name, t.out, time.time() - t0


def main(argv):
    engine = "chromium"
    if "--browser" in argv:
        i = argv.index("--browser")
        engine = argv[i + 1]
        del argv[i:i + 2]
    names = argv or list(PARTS)
    unknown = [n for n in names if n not in PARTS]
    if unknown:
        print("no such part:", ", ".join(unknown), "· parts:", ", ".join(PARTS))
        return 2
    from playwright.sync_api import sync_playwright            # first: does it start at all? If not, say why and stop
    with sync_playwright() as p:
        b = p.chromium.launch(args=GPU) if engine == "chromium" else getattr(p, engine).launch()
        g, errs = b.new_page(), []
        g.on("pageerror", lambda e: errs.append(str(e)[:300]))
        try:
            g.goto(BASE)
            g.wait_for_function("window.__cosmos", timeout=6000)
        except Exception as e:
            print("The app does not start at", BASE, "|", errs or repr(e)[:200])
            return 1
        b.close()
    bad = n = 0
    with ProcessPoolExecutor(4) as ex:                         # four browsers at once: more would slow each other down
        for name, out, secs in ex.map(run, [(x, engine) for x in sorted(names, key=lambda x: x not in ("links", "failures", "back"))]):
            wrong = [o for o in out if not o[0]]
            n += len(out)
            bad += len(wrong)
            print(f"{name}: {len(out) - len(wrong)} of {len(out)} pass ({secs:.0f} s)")
            for _, what, got in wrong:
                print("  FAIL", what, "|", got)
    print(f"{n} checks, {bad} failed ({engine})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
