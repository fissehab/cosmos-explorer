#!/usr/bin/env python3
"""Check course lessons: template, honesty and reading-level lint, images, and (with --links) every link into the 3D app.

  python3 tools/course_check.py                         # every lesson in course/
  python3 tools/course_check.py course/m3-l2-constellations.html
  python3 tools/course_check.py --links [files]         # also open each ../#… link (needs: python3 -m http.server 8765)

Exit code 1 on any ERROR. WARN lines are for the writer to judge. A full run (no file names) also counts the check questions of all
lessons together: which letter is right, and how often the right answer is the longest one. The right letter is read from the answer,
which must start with it: <strong>(b).</strong>
"""
import asyncio, glob, html, json, os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, "course")
QUIZ = []   # every check question of the run, for balance()
MAXW = {"Beginner": 15, "Intermediate": 20, "Advanced": 25, "Capstone": 20}

# words that belong to the author or the code, never on the page (file names only in Sources, linked to GitHub)
BAN = ["(Targets", "here's what we see", "here’s what we see", ".py", "index.html", "__cosmos"]

def visible(src):
    """The words a reader sees outside Sources: no tags, comments, scripts or attributes."""
    s = re.sub(r"(?s)<!--.*?-->|<script.*?</script>|<style.*?</style>", " ", src)
    s = re.sub(r'(?s)<section class="sources".*?</section>', " ", s)
    return html.unescape(re.sub(r"<[^>]+>", " ", s))

def words_of(t): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", t))).strip()

def quiz(src, E):
    """The check questions with options: [(number of options, right letter, is the right one longer than every other)]."""
    out = []
    for box in re.findall(r'(?s)<(section|aside) class="co check"(.*?)</\1>', src):
        for q, a in re.findall(r"(?s)<details>\s*(?:<!--.*?-->)?\s*<summary>(.*?)</summary>(.*?)</details>", box[1]):
            opts = dict(re.findall(r'(?s)<span class="c-opt">\(([a-d])\) (.*?)</span>(?=\s*(?:<span class="c-opt">|$))', q))
            name = words_of(q)[:50]
            if re.search(r"\([a-d]\)", re.sub(r'(?s)<span class="c-opt">.*', "", q)) or len(opts) != q.count('class="c-opt"'):
                E('check options must each be <span class="c-opt">(a) …</span>: ' + name); continue
            if not opts: continue   # an open question
            if "".join(opts) != "abcd"[:len(opts)] or len(opts) < 2: E("check options must run (a), (b), (c) in order: " + name); continue
            m = re.match(r"\s*(?:<!--.*?-->)?\s*<p><strong>\(([a-d])\)", a)
            if not m or m.group(1) not in opts: E("the answer must start with the right letter, <strong>(b).</strong>: " + name); continue
            if set(re.findall(r"\(([a-d])\)", words_of(a))) - set(opts): E("the answer names an option that is not there: " + name)
            r = m.group(1); n = {k: len(words_of(v)) for k, v in opts.items()}
            if re.search(r"Not (?:quite )?\(" + r + r"\)", words_of(a)): E("the answer calls its own right letter 'Not quite': " + name)
            out.append((len(opts), r, all(n[r] > n[k] for k in n if k != r)))
    return out

def balance(qs):
    """Over all lessons: no letter right more than half the time, the right answer longest in at most 45% (questions with 3 or 4 options)."""
    q3 = [q for q in qs if q[0] > 2]; errs = []
    if not q3: return errs
    c = {k: sum(q[1] == k for q in q3) for k in "abcd"}; lg = sum(q[2] for q in q3); n = len(q3)
    print(f"\nCheck questions: {len(qs)}, of which {n} with 3 or 4 options. Right letter: " + ", ".join(f"{k} {v}" for k, v in c.items() if v) + f". Right answer is the longest: {lg} ({100 * lg / n:.0f}%).")
    for k, v in c.items():
        if v > .5 * n: errs.append(f"({k}) is right in {100 * v / n:.0f}% of the questions (at most 50%)")
    if lg > .45 * n: errs.append(f"the right answer is the longest in {100 * lg / n:.0f}% of the questions (at most 45%)")
    return errs

def common(src, E):
    """Checks that also hold for the course home and the glossary."""
    v = visible(src)
    for b in BAN:
        if b.lower() in v.lower(): E(f"'{b}' in the text outside Sources")
    if "<table" in src:
        if len(re.findall(r'<div class="tbl" tabindex="0" role="region" aria-label="[^"]+">\s*<table', src)) != src.count("<table"):
            E('every table needs <div class="tbl" tabindex="0" role="region" aria-label="…"> around it, so the keyboard can scroll it')
    for t in re.findall(r'<div class="eq"[^>]*>', src):
        if 'tabindex="0"' not in t or 'role="math"' not in t or not re.search(r'aria-label="[^"]+"', t): E("equation needs tabindex=0, role=math and aria-label: " + t[:80])

def home(path):
    src = open(path, encoding="utf-8").read(); errs = []
    common(src, errs.append)
    v = visible(src)
    if re.search(r"\bwrong\b", v, re.I): errs.append("the word 'wrong'")
    if "!" in v: errs.append("'!' in the text")
    return errs

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.stack = []; s.tags = []; s.text = []; s.skip = 0; s.svg = 0; s.cur = None
    def handle_starttag(s, t, a):
        a = dict(a); cls = a.get("class", "") or ""
        s.tags.append((t, a)); s.stack.append((t, cls))
        if t == "svg": s.svg += 1
        if t in ("table", "figcaption", "script", "style", "nav", "header", "footer") or "maths" in cls.split() or "where" in cls.split() or "eq" in cls.split() or "worked" in cls.split() or "sources" in cls.split() or "kicker" in cls.split() or "co-k" in cls.split() or t == "summary":
            s.skip += 1; s.stack[-1] = (t, cls + " __skip")
        if t in ("p", "li", "dd") and not s.skip and not s.svg: s.cur = []
    def handle_endtag(s, t):
        while s.stack:
            tt, cls = s.stack.pop()
            if "__skip" in cls: s.skip -= 1
            if tt == "svg": s.svg -= 1
            if tt in ("p", "li", "dd") and s.cur is not None and tt == t:
                s.text.append(" ".join(s.cur)); s.cur = None
            if tt == t: break
    def handle_data(s, d):
        if s.cur is not None and not s.skip and not s.svg: s.cur.append(d)

def lint(path):
    src = open(path, encoding="utf-8").read(); errs, warns = [], []
    slug = os.path.basename(path)[:-5]
    E = errs.append; W = warns.append
    # quotations are the source's words, not ours: verified against the stored source, and left out of the style lint
    import glory_check as gc
    gp = gc.P(); gp.feed(src)
    qe, _ = gc.check_quotes(gp); errs += qe
    if re.search(r'<(blockquote|q)\b(?![^>]*data-src)', src): E("quotation without data-src (store it first: tools/glory_fetch.py)")
    plain = re.sub(r"(?s)<(blockquote|q)\b.*?</\1>|<[^>]+>", " ", src.split('class="sources"')[0])
    runs = re.findall(r"“([^”]+)”", plain) + [x for i, x in enumerate(plain.split('"')) if i % 2 and len(x) < 300]
    for x in runs:
        if len(x.split()) >= 6 and slug.startswith("sf-"): W('quoted words outside <q data-src> (verify, or mark as a quotation): "' + x.strip()[:60] + '"')
    common(src, E); QUIZ.extend(quiz(src, E))
    p = P(); p.feed(re.sub(r"(?s)(<(blockquote|q)\b[^>]*>).*?(</\2>)", r"\1\3", src))
    m = re.search(r'<body data-lesson="([^"]+)"', src)
    if not m or m.group(1) != slug: E("body data-lesson must equal the file slug")
    if src.count("<h1") != 1: E("exactly one h1")
    for need, what in [('class="kicker"', "kicker"), ('class="goals"', "goals section"), ('class="co predict"', "Predict callout"),
                       ('class="co try"', "Try it callout"), ('class="btn-3d"', "Open in 3D button"), ('class="co check"', "Check section"),
                       ('class="know"', "How we know / What we don't know"), ('class="sources"', "Sources"), ('class="done-btn"', "Mark as read"),
                       ('class="pn"', "prev/next nav"), ('<nav id="toc"', "#toc"), ('href="course.css"', "course.css"), ('src="course.js"', "course.js")]:
        if need not in src and not (slug.startswith("glossary") and what not in ("#toc", "course.css", "course.js")): E("missing " + what)
    # Stars, omens and fate (sf-*): voices labelled; the faith lessons say so at the top
    if slug.startswith("sf-"):
        if not re.search(r'class="tag (history|reason|story|scripture|church)"', src): E("no voice tag (History, Reasoning, Story, Scripture, Church teaching)")
        faith = 'class="tag scripture"' in src or 'class="tag church"' in src
        if faith and 'class="faith-note"' not in src: E("Scripture or Church teaching without the faith-perspective note at the top")
        if re.search(r'class="tag church"', src) and not re.search(r'class="tag (scripture|church)"', src[:src.find('class="know"')]): pass
    if "What we don't know" not in src and "What we don’t know" not in src and not slug.startswith("glossary"): E("missing 'What we don't know' heading")
    km = re.search(r'class="kicker">([A-Za-z]+)', src); track = km.group(1) if km else "Beginner"
    mx = MAXW.get(track, 20)
    body = re.sub(r"<[^>]+>", " ", " ".join(p.text)); body = html.unescape(body)
    if "!" in body.replace("!=", ""): E("'!' in lesson text")
    if re.search(r"\bwrong\b", body, re.I): E("the word 'wrong' (use 'Not quite (a): …')")
    long = []
    for para in p.text:
        t = html.unescape(re.sub(r"\s+", " ", para)).strip()
        for sent in re.split(r"(?<=[.?])\s+(?=[A-Z0-9“\"(])", t):
            n = len([w for w in sent.split() if re.search(r"[A-Za-z0-9]", w)])
            if n > mx: long.append((n, sent[:70]))
    if long: W(f"{len(long)} sentence(s) over {mx} words ({track}): " + " | ".join(f"{n}: {s}…" for n, s in long[:4]))
    words = len(body.split())
    rng = {"Beginner": (450, 950), "Intermediate": (800, 1500), "Advanced": (1000, 1900)}.get(track)
    if rng and not (rng[0] <= words <= rng[1]): W(f"{words} words of body text (target {rng[0]}–{rng[1]} for {track})")
    for t, a in p.tags:
        if t == "img":
            if not a.get("alt"): E("img without alt: " + a.get("src", ""))
            elif a["alt"].lower().startswith("screenshot"): E("alt starts with 'Screenshot'")
            for u in [a.get("src", "")] + re.findall(r"([^\s,]+\.webp)", a.get("srcset", "") or ""):
                if u and not os.path.exists(os.path.join(C, u)): E("missing image file " + u)
            if not a.get("width") or not a.get("height"): E("img without width/height: " + a.get("src", ""))
        if t == "svg" and "dg" in (a.get("class") or ""):
            if a.get("role") != "img" or not a.get("aria-labelledby"): E("svg.dg needs role=img and aria-labelledby")
        if t == "text":
            fs = a.get("font-size")
            if fs and float(re.sub(r"[^\d.]", "", fs) or 99) < 15: E("svg text below 15 units")
        if t == "a" and (a.get("href") or "").startswith("../#"):
            h = a["href"]
            if "btn-3d" in (a.get("class") or "") and "ret=" not in h: E("Try-it link without ret=: " + h)
    for s in re.findall(r"<svg class=\"dg\"[\s\S]*?</svg>", src):
        if "<title" not in s or "<desc" not in s: E("svg.dg without title/desc")
        if re.search(r'\sfill="#|\sstroke="#|style="[^"]*(fill|stroke)\s*:', s): W("svg uses inline colours; use the dg-* classes so print can recolour")
    ids = re.findall(r'\sid="([^"]+)"', src)
    d = {i for i in ids if ids.count(i) > 1}
    if d: E("duplicate ids: " + ", ".join(sorted(d)))
    if re.search(r'href="(?!\.\./|https?://|[a-z0-9-]+\.(html|css)\b|#|\./|mailto:)', src): W("unusual href (check relative paths)")
    return errs, warns, re.findall(r'href="(\.\./#[^"]+)"', src), track, words

async def links(urls):
    from playwright.async_api import async_playwright
    base = os.environ.get("COSMOS_BASE", "http://localhost:8765/")
    bad = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        for u in sorted(urls):
            h = html.unescape(u)[3:]
            ctx = await b.new_context(viewport={"width": 1000, "height": 700})
            await ctx.add_init_script("try{localStorage.setItem('cosmos.v1',JSON.stringify({howto:1}))}catch(e){}")
            pg = await ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            try:
                await pg.goto(base + h); await pg.wait_for_function("window.__cosmos && __cosmos.nav"); await pg.evaluate("__cosmos.ready")
                await pg.wait_for_timeout(700)
                q = dict(x.split("=", 1) for x in h[1:].split("&") if "=" in x)
                from urllib.parse import unquote
                st = await pg.evaluate("({lvl:__cosmos.level,sel:__cosmos.state.sel,play:__cosmos.playState.on})")
                msg = []
                if "l" in q and "play" not in q and st["lvl"] != int(q["l"]): msg.append(f"level {st['lvl']} not {q['l']}")
                if "o" in q and "play" not in q:
                    want = unquote(q["o"]).lower()
                    got = (st["sel"] or "").lower()
                    if not (got == want or got.startswith(want)): msg.append(f"selected '{st['sel']}' not '{unquote(q['o'])}'")
                if "z" in q:
                    ok = await pg.evaluate("z=>{const L=__cosmos.deep[__cosmos.level];const n=z.toLowerCase();return L.objs.some(o=>o.zone&&(o.name.toLowerCase()===n||o.name.toLowerCase().startsWith(n)))}", unquote(q["z"]))
                    if not ok: msg.append("zone not found")
                if "play" in q and q["play"] != "bday" and not st["play"]: msg.append("activity did not start")
                if errs: msg.append("console: " + errs[0][:100])
                if msg: bad += 1; print("LINK FAIL", h, "→", "; ".join(msg))
                else: print("link ok  ", h)
            except Exception as e:
                bad += 1; print("LINK FAIL", h, e)
            await ctx.close()
        await b.close()
    return bad

def main(argv):
    files = [a for a in argv if a.endswith(".html")] or sorted(f for f in glob.glob(os.path.join(C, "*.html")) if not f.endswith("index.html") and not os.path.basename(f).startswith("_"))
    tot_e = 0; urls = set()
    for f in files:
        e, w, u, track, words = lint(f); urls |= set(u); tot_e += len(e)
        print(f"== {os.path.basename(f)} ({track}, {words} words): {len(e)} error(s), {len(w)} warning(s)")
        for x in e: print("   ERROR", x)
        for x in w: print("   WARN ", x)
    if not [a for a in argv if a.endswith(".html")]:
        e = home(os.path.join(C, "index.html")); tot_e += len(e)
        print(f"== index.html (course home): {len(e)} error(s)")
        for x in e: print("   ERROR", x)
        e = balance(QUIZ); tot_e += len(e)
        for x in e: print("   ERROR", x)
    bad = asyncio.run(links(urls)) if "--links" in argv else 0
    print(f"\n{len(files)} file(s), {tot_e} error(s)" + (f", {bad} bad link(s) of {len(urls)}" if "--links" in argv else ""))
    return 1 if tot_e or bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
