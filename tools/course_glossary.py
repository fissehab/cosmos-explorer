#!/usr/bin/env python3
"""Build course/glossary.html from the writers' term files.

  python3 tools/course_glossary.py

Reads course/terms/*.json (arrays of {"id","term","def","lesson"}, and in newer entries "src": {"title","url","read"}, the
page the definition was checked against and the day it was read, shown under the entry), merges entries that share an id
(the first definition wins, in file order; the lessons that explain the term are listed), sorts A-Z by term,
and writes course/glossary.html in the lesson page shell (top bar, contents, A-Z jump list, one <dl> per
letter with an id on every <dt>, so that glossary.html#light-year works). Lesson titles come from the
LESSONS array in course/course.js. Re-run it whenever a terms file changes.
"""
import glob, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, "course")
FONTS = "../fonts/fonts.css"   # served from this site; see fonts/README.md


def lesson_titles():
    src = open(os.path.join(C, "course.js"), encoding="utf-8").read()
    return {m.group(1): m.group(2) for m in re.finditer(r'\["([a-z0-9-]+)","((?:[^"\\]|\\.)*)","[BSIAC]"', src)}


def key(term):
    t = unicodedata.normalize("NFKD", term).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", "", t).strip()


def main():
    titles = lesson_titles()
    order = list(titles)
    terms, problems = {}, []
    for f in sorted(glob.glob(os.path.join(C, "terms", "*.json"))):
        try:
            arr = json.load(open(f, encoding="utf-8"))
        except Exception as e:
            problems.append(f"{os.path.basename(f)}: not valid JSON ({e})"); continue
        for t in arr:
            if not all(t.get(k) for k in ("id", "term", "def")):
                problems.append(f"{os.path.basename(f)}: entry missing id/term/def: {t}"); continue
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", t["id"]):
                problems.append(f"{os.path.basename(f)}: id '{t['id']}' is not lowercase-hyphen")
            e = terms.setdefault(t["id"], {"id": t["id"], "term": t["term"], "def": t["def"], "lessons": [], "src": t.get("src"), "from": os.path.basename(f)})
            les = t.get("lesson")
            if les and les not in e["lessons"]: e["lessons"].append(les)
            if les and les not in titles: problems.append(f"{os.path.basename(f)}: '{t['id']}' names unknown lesson '{les}'")
    items = sorted(terms.values(), key=lambda e: (key(e["term"]), e["id"]))
    groups = {}
    for e in items:
        k = key(e["term"])[:1].upper() or "#"
        groups.setdefault(k if k.isalpha() else "#", []).append(e)
    esc = lambda s: html.escape(s, quote=True)
    letters = [chr(c) for c in range(65, 91)]
    jump = []
    for L in (["#"] if "#" in groups else []) + letters:
        if L in groups: jump.append(f'<a href="#letter-{"num" if L == "#" else L.lower()}">{L}</a>')
    body = []
    for L in (["#"] if "#" in groups else []) + letters:
        if L not in groups: continue
        lid = "num" if L == "#" else L.lower()
        body.append(f' <section aria-labelledby="letter-{lid}"><h2 id="letter-{lid}">{L}</h2>\n  <dl>')
        for e in groups[L]:
            les = sorted(e["lessons"], key=lambda s: order.index(s) if s in order else 999)
            used = ", ".join(f'<a href="{s}.html">{esc(titles.get(s, s))}</a>' for s in les)
            body.append(f'   <dt id="{esc(e["id"])}"><dfn><strong>{esc(e["term"])}</strong></dfn></dt>\n   <dd><p>{esc(e["def"])}</p>'
                        + (f'<p class="small">Explained in: {used}</p>' if used else "")
                        + (f'<p class="small">Checked against: <a href="{esc(e["src"]["url"])}">{esc(e["src"]["title"])}</a>, {esc(e["src"]["read"])}</p>' if e["src"] else "") + "</dd>")
        body.append("  </dl>\n </section>")
    n = len(items)
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Glossary · How We Know the Cosmos</title><meta name="description" content="Every term the course defines, A to Z, with the lesson that explains it.">
<link href="{FONTS}" rel="stylesheet">
<link rel="stylesheet" href="course.css"><script src="course.js" defer></script></head>
<body data-lesson="glossary">
<a class="skip" href="#main">Skip to glossary</a>
<header class="c-top"><a class="c-home" href="./">How We Know the Cosmos</a><button class="c-toc-btn" type="button" aria-controls="toc" aria-expanded="false">Contents</button><a class="c-app" href="../"><span aria-hidden="true">✦</span><span class="lbl">Open the 3D explorer</span></a></header>
<nav id="toc" aria-label="Contents"></nav>
<main id="main" class="lesson">
 <p class="kicker">Reference · {n} terms</p>
 <h1>Glossary</h1>
 <p>Each term links back to the lesson that explains it. Terms are in A to Z order.</p>
 <nav aria-label="Jump to letter"><p>{" · ".join(jump)}</p></nav>
{chr(10).join(body) if body else ' <p>No terms yet.</p>'}
</main>
<footer class="c-foot">Part of <a href="../">Cosmos explorer</a>. Pictures are taken from the explorer; credits on the <a href="./#cred">course home</a>.</footer>
</body></html>
"""
    open(os.path.join(C, "glossary.html"), "w", encoding="utf-8").write(page)
    print(f"glossary.html: {n} terms from {len(glob.glob(os.path.join(C, 'terms', '*.json')))} file(s)")
    for p in problems: print("WARN", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
