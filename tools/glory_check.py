#!/usr/bin/env python3
"""Check the Natural Contemplation pages (glory/): structure, every quotation against its stored source, every
Scripture reference, the RSV quotation limit, the style and theology rules, and (with --links) every link into the app.

  python3 tools/glory_check.py                 # every meditation in glory/
  python3 tools/glory_check.py glory/nc-01-heavens.html --links
  python3 tools/glory_check.py --count         # RSV verses quoted across the section (permission limit: 500)

Quotations: every <blockquote> and every <q> must carry data-src="rsv:Book C:V-V" or data-src="q:<id>" (an entry in
glory/quotes.json). Their text (verse numbers <sup class="v">, footnote marks <sup class="fn">, <footer> and
.fnote removed) must equal the stored source; "…" marks an omission, and then each part must appear in the source, in order.
References: every RSV quotation has its book, chapter and verse in the page's visible text (not only in data-src or under Sources), and every
visible reference the Greek numbers otherwise shows that number: "Psalm 19:4–6 (Greek 18:5–7)", inside brackets "(Psalm 74:17, Greek 73:17)".
Questions: each option is a <span class="c-opt">; over all pages no letter is right more than 50% of the time, and the right option is the
longest in at most 45%.
Store sources with tools/glory_fetch.py. Exit code 1 on any ERROR.
"""
import glob, html, json, os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "glory")
sys.path.insert(0, os.path.join(ROOT, "tools"))
VERSES = json.load(open(os.path.join(G, "verses.json"), encoding="utf-8")) if os.path.exists(os.path.join(G, "verses.json")) else {}
PD = json.load(open(os.path.join(G, "pd.json"), encoding="utf-8")) if os.path.exists(os.path.join(G, "pd.json")) else {}
QUOTES = json.load(open(os.path.join(G, "quotes.json"), encoding="utf-8")) if os.path.exists(os.path.join(G, "quotes.json")) else {}
MAXW = 20
REF = re.compile(r"^(.+?) (\d+):(\d+)(?:-(\d+))?$")
BOOKS = set("""Genesis Exodus Leviticus Numbers Deuteronomy Joshua Judges Ruth Samuel Kings Chronicles Ezra Nehemiah Esther Job Psalm Psalms
Proverbs Ecclesiastes Song Isaiah Jeremiah Lamentations Ezekiel Daniel Hosea Joel Amos Obadiah Jonah Micah Nahum Habakkuk Zephaniah Haggai
Zechariah Malachi Matthew Mark Luke John Acts Romans Corinthians Galatians Ephesians Philippians Colossians Thessalonians Timothy Titus
Philemon Hebrews James Peter Jude Revelation Tobit Judith Wisdom Sirach Baruch Maccabees Esdras Manasseh Enoch Jubilees""".split())

def norm(t):
    t = html.unescape(t).replace("\u00a0", " ")
    t = re.sub(r"[\u2018\u2019\u02bc]", "'", t); t = re.sub(r"[\u201c\u201d]", '"', t)
    t = re.sub(r"\s+", " ", t).strip()
    return re.sub(r" ([,;:.?!])", r"\1", t)

def strip_q(t):
    return t.strip().strip('"').strip()

def parse_ref(r):
    m = REF.match(r.strip())
    if not m: return None
    return m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4) or m.group(3))

def rsv_text(ref):
    """Joined RSV text for ref, from any stored range of the same chapter that contains it."""
    p = parse_ref(ref)
    if not p: return None
    b, c, a, z = p
    for k, v in VERSES.items():
        q = parse_ref(k)
        if q and q[0] == b and q[1] == c and q[2] <= a and z <= q[3]:
            return " ".join(v["verses"][str(n)] for n in range(a, z + 1))
    return None

def matches(page, src, excerpt=False):
    # double quotation marks are ignored on both sides: a verse may open or close inside quoted speech
    page, src = strip_q(norm(page)).replace('"', ""), norm(src).replace('"', "")
    if excerpt and "…" not in page: return page.casefold().strip(" .,;:") in src.casefold()
    parts = [strip_q(x).strip(" ,;:") for x in re.split(r"\s*(?:…|\.\.\.)\s*", page)]
    parts = [x for x in parts if x]
    if len(parts) <= 1 and "…" not in page and "..." not in page:
        return page == src or page.rstrip(".,;:") == src.rstrip(".,;:")
    pos = 0
    for x in parts:
        i = src.find(x, pos)
        if i < 0: return False
        pos = i + len(x)
    return True

class P(HTMLParser):
    """Collects quotation elements (with their text minus verse numbers/footnote marks/footers), prose text, links."""
    SKIPQ = ("v", "fn")
    def __init__(s):
        super().__init__(); s.stack = []; s.quotes = []; s.prose = []; s.links = []; s.cur = None; s.ids = []
        s.cls_seen = set(); s.h1 = 0
    def handle_starttag(s, t, a):
        a = dict(a); cls = (a.get("class") or "").split()
        for c in cls: s.cls_seen.add(c)
        if a.get("id"): s.ids.append(a["id"])
        if t == "h1": s.h1 += 1
        skip = (t == "sup" and set(cls) & set(s.SKIPQ)) or t == "footer" or "fnote" in cls
        s.stack.append((t, cls, skip))
        if t in ("blockquote", "q") and s.cur is None:
            s.cur = {"tag": t, "src": a.get("data-src"), "text": [], "depth": len(s.stack)}
        if t == "a": s.links.append((a.get("href") or "", cls, []))
    def handle_endtag(s, t):
        if t in ("p", "li", "h1", "h2", "h3", "summary", "dd", "dt", "figcaption", "td", "th"): s.prose.append("\u00b6")
        while s.stack:
            tt, cls, sk = s.stack.pop()
            if s.cur and len(s.stack) < s.cur["depth"]:
                s.cur["text"] = "".join(s.cur["text"]); s.quotes.append(s.cur); s.cur = None
            if tt == t: break
    def handle_data(s, d):
        if s.links and any(x[0] == "a" for x in s.stack): s.links[-1][2].append(d)
        if any(x[2] for x in s.stack): return
        if s.cur is not None: s.cur["text"].append(d); return
        inside = [x[1] for x in s.stack]
        flat = {c for cl in inside for c in cl}
        tags = {x[0] for x in s.stack}
        if tags & {"script", "style", "nav", "header", "footer", "title", "svg"} or flat & {"sources", "nc-more", "kicker", "tag", "srefs"}: return
        s.prose.append(d)

def rsv_verses(ref):
    p = parse_ref(ref)
    return {(p[0], p[1], v) for v in range(p[2], p[3] + 1)} if p else set()

def check_quotes(p):
    """Compare every <blockquote>/<q> of a parsed page (class P) with its stored source. Also used by course_check."""
    E, rsv_used = [], set()
    for q in p.quotes:
        s, t = q["src"], q["text"]
        if not s: E.append(f"<{q['tag']}> without data-src: “{norm(t)[:60]}…”"); continue
        if s.startswith("rsv:"):
            ref = s[4:]; txt = rsv_text(ref)
            if txt is None: E.append(f"RSV {ref} not stored (python3 tools/glory_fetch.py rsv \"{ref}\")"); continue
            if not matches(t, txt, q["tag"] == "q"): E.append(f"RSV {ref} differs from the source:\n        page:   {strip_q(norm(t))[:160]}\n        source: {norm(txt)[:160]}")
            rsv_used |= rsv_verses(ref)
        elif s.startswith(("lxx:", "asv:")):
            t0, ref = s.split(":", 1); e = PD.get(ref)
            if not e or e["translation"] != t0: E.append(f"{t0} {ref} not stored (python3 tools/glory_verses.py)"); continue
            txt = " ".join(v for _, v in sorted(e["verses"].items(), key=lambda kv: int(kv[0])))
            if not matches(t, txt): E.append(f"{t0} {ref} differs from the stored text")
        elif s.startswith("q:"):
            k = s[2:]
            if k not in QUOTES: E.append(f"quotation {k} not stored (tools/glory_fetch.py text …)"); continue
            if not matches(t, QUOTES[k]["text"], q["tag"] == "q"): E.append(f"quotation {k} differs from the source:\n        page:   {strip_q(norm(t))[:160]}")
        else: E.append("unknown data-src " + s)
    return E, rsv_used

MAX_LETTER, MAX_LONGEST = .50, .45

def visible_text(src):
    """The page's words as a reader sees them, without Sources and "More from Scripture"."""
    m = src[src.find("<main"):]
    m = re.sub(r'(?s)<!-- scripture:begin.*?<!-- scripture:end -->|<section class="sources".*?</section>', "", m)
    return m, norm(re.sub(r"\s+([,;:.?!)])", r"\1", html.unescape(re.sub(r"<[^>]+>", " ", m))))

def check_refs(src):
    """Every RSV quotation has a visible reference; every reference shows its Greek number where that differs."""
    import glory_verses as gv
    E = []; m, t = visible_text(src)
    t = t.replace("Wisdom of Solomon", "Wisdom").replace("Song of the Three Young Men 1:", "Song 1:")
    seen = {v for _, vs in gv.refs_in(t) for v in vs}
    if "Song 1:" in t: seen |= {("Song of the Three Young Men", 1, int(v)) for v in re.findall(r"Song 1:(\d+)", t)}
    for ref in dict.fromkeys(re.findall(r'<(?:q|blockquote)[^>]*data-src="rsv:([^"]+)"', m)):
        if not rsv_verses(ref) & seen: E.append(f"RSV {ref} is quoted without a visible reference: add ({ref.replace('-', '–')}) after it")
    if os.path.exists(os.path.join(gv.CACHE, gv.SRC["lxx"][0] + "_usfm.zip")):   # needs Brenton's text (tools/glory_verses.py downloads it)
        for mm in gv.REF.finditer(t):
            g = gv.greek_ref(mm.group(0).replace("–", "-"))
            if g and not re.match(r"(?:, | \()" + re.escape(g), t[mm.end():]): E.append(f"{mm.group(0)}: show the Greek number ({g})")
    return E

def check_quiz(src):
    """The questions' markup. Returns (errors, [(right letter, right option is the single longest)…])."""
    E, Q = [], []
    for n, (summ, ans) in enumerate(re.findall(r"(?s)<details><summary>(.*?)</summary>(.*?)</details>", src[src.find('class="co check"'):]), 1):
        opts = [norm(re.sub(r"<[^>]+>", "", o)) for o in re.findall(r'(?s)<span class="c-opt">(.*?)</span>', summ)]
        if len(opts) < 3 or [o[:4] for o in opts] != [f"({c}) " for c in "abcdef"[:len(opts)]] or re.search(r"\([a-f]\)", re.sub(r'(?s)<span class="c-opt">.*?</span>', "", summ)):
            E.append(f'question {n}: each option must be its own <span class="c-opt">(a) …</span>, in order'); continue
        m = re.search(r"<p><strong>\(([a-f])\)\.</strong>", ans)
        if not m or m.group(1) not in "abcdef"[:len(opts)]: E.append(f"question {n}: the answer must open with <strong>(letter).</strong>"); continue
        right = m.group(1); size = [len(o) for o in opts]; k = "abcdef".index(right)
        for no in re.findall(r"Not quite ((?:\([a-f]\)(?:,| or| and)? ?)+)", ans):
            for c in re.findall(r"\(([a-f])\)", no):
                if c == right or c not in "abcdef"[:len(opts)]: E.append(f"question {n}: “Not quite ({c})”, but ({right}) is the right answer")
        Q.append((right, size[k] == max(size) and size.count(size[k]) == 1))
    return E, Q

QUIZ = []

def lint(path):
    src = open(path, encoding="utf-8").read(); slug = os.path.basename(path)[:-5]
    E, W = [], []
    p = P(); p.feed(src)
    if 'data-series="nc"' not in src: E.append('body needs data-series="nc"')
    m = re.search(r'data-lesson="([^"]+)"', src)
    if not m or m.group(1) != slug: E.append("body data-lesson must equal the file slug")
    if p.h1 != 1: E.append("exactly one h1")
    for c, what in [("nc-look", "Look"), ("nc-see", "What we see"), ("nc-word", "The Word"), ("nc-reflect", "Reflection"),
                    ("nc-ponder", "Ponder"), ("check", "Check your understanding"), ("nc-prayer", "Prayer"), ("sources", "Sources"),
                    ("done-btn", "Mark as read"), ("pn", "prev/next"), ("btn-3d", "Look button"), ("c-quiet", "quiet toggle")]:
        if c not in p.cls_seen: E.append("missing " + what)
    order = [src.find(f'class="nc-sec {c}') for c in ("nc-look", "nc-see", "nc-word", "nc-reflect", "nc-ponder")]
    if -1 not in order and order != sorted(order): E.append("sections out of order (Look, What we see, The Word, Reflection, Ponder)")
    for need in ("How we know", "What we don't know", "Revised Standard Version of the Bible, copyright © 1946, 1952, and 1971",
                 'class="tag scripture"', 'class="tag reflect"'):
        if need not in src.replace("’", "'"): E.append("missing: " + need)
    nchk = src.count("<details", src.find('class="co check"')) if 'class="co check"' in src else 0
    if not 2 <= nchk <= 4: E.append(f"{nchk} check questions (want 2-4)")
    # quotations
    qe, rsv_used = check_quotes(p); E += qe
    E += check_refs(src)
    ze, zq = check_quiz(src); E += ze; QUIZ.extend(zq)
    # references
    for href, cls, txt in p.links:
        if "sref" in cls:
            label = norm("".join(txt))
            import glory_verses as gv
            if not gv.refs_in(label) and not re.match(r"^(.+?) (\d+)$", label): E.append("bad Scripture reference: " + label)
            if "biblegateway.com" in href and "version=RSV" not in href: E.append("reference link not to the RSV: " + label)
            if href.startswith("#"):
                if href[1:] not in p.ids: E.append("reference link to a missing passage: " + href)
            elif not re.match(r"https://(www\.biblegateway\.com/passage/\?search=|www\.pseudepigrapha\.com/|archive\.org/)", href): E.append("reference link host: " + href[:70])
        if href.startswith("../#") and "btn-3d" in cls and "ret=" not in href: E.append("Look link without ret=: " + href)
    # self-contained: every passage the page mentions shows its words on the page (the user's rule)
    import glory_verses as gv
    shown = gv.shown_on_page(src, PD)
    for e in PD.values():
        if f'data-src="{e["translation"]}:{e["ref"]}"' in src:
            for _, vs in gv.refs_in(e["ref"]): shown |= set(vs)
    for lab, vs in gv.page_text_refs(re.sub(r"(?s)<!-- scripture:begin.*?<!-- scripture:end -->", "", src)):
        miss = [v for v in vs if v not in shown]
        if miss: E.append(f"{lab}: its words are not on the page (python3 tools/glory_verses.py {os.path.basename(path)})")
    # prose rules
    blocks = [norm(b) for b in "".join(p.prose).split("\u00b6")]
    prose = " ".join(b for b in blocks if b)
    if "!" in prose: E.append("'!' in the text outside quotations")
    if re.search(r"\bwrong\b", prose, re.I): E.append("the word 'wrong'")
    for bad in [r"\bprove[sd]? (that )?God\b", r"\bproof of God\b", r"Bible (predicted|foretold)", r"science proves", r"gospel in the stars", r"hidden gospel"]:
        for mm in re.finditer(bad, prose, re.I):
            ctx = prose[max(0, mm.start() - 50):mm.end() + 30]
            if not re.search(r"\b(not|never|no|nor|cannot|does not|do not)\b", ctx, re.I): E.append("theology rule: '" + mm.group(0) + "' in: …" + ctx + "…")
    for b in blocks:
        for mm in re.finditer(r'"([^"]+)"', b):
            if len(mm.group(1).split()) >= 4: E.append('quoted words outside <q data-src> (verify them): "' + mm.group(1)[:70] + '"')
    long = [(len(x.split()), x[:60]) for b in blocks if "(a)" not in b for x in re.split(r"(?<=[.?:;])\s+(?=[A-Z(])", b) if len(x.split()) > MAXW]
    if long: W.append(f"{len(long)} sentence(s) over {MAXW} words: " + " | ".join(f"{n}: {x}…" for n, x in long[:3]))
    d = {i for i in p.ids if p.ids.count(i) > 1}
    if d: E.append("duplicate ids: " + ", ".join(sorted(d)))
    for mm in re.finditer(r'<img[^>]*>', src):
        tag = mm.group(0)
        if 'alt="' not in tag: E.append("img without alt")
        for u in re.findall(r'(?:src|srcset)="([^"\s,]+)', tag):
            if not os.path.exists(os.path.normpath(os.path.join(G, u))): E.append("missing image " + u)
    return E, W, re.findall(r'href="(\.\./#[^"]+)"', src), rsv_used

def main(argv):
    files = [a for a in argv if a.endswith(".html")] or sorted(glob.glob(os.path.join(G, "nc-*.html")))
    tot, urls, rsv = 0, set(), set()
    for f in files:
        e, w, u, r = lint(f); tot += len(e); urls |= set(u); rsv |= r
        if "--count" in argv: continue
        print(f"== {os.path.basename(f)}: {len(e)} error(s), {len(w)} warning(s)")
        for x in e: print("   ERROR", x)
        for x in w: print("   WARN ", x)
    for cf in glob.glob(os.path.join(ROOT, "course", "*.html")):   # the course quotes the RSV too: one limit for the site
        for ref in re.findall(r'data-src="rsv:([^"]+)"', open(cf, encoding="utf-8").read()): rsv |= rsv_verses(ref)
    if "--count" in argv or not [a for a in argv if a.endswith(".html")]:
        print(f"RSV verses quoted across the site (Natural Contemplation and the course): {len(rsv)} (limit without written permission: 500)")
        if len(rsv) > 500: print("   ERROR over the RSV limit"); tot += 1
    if QUIZ and "--count" not in argv and len(files) > 3:
        n = len(QUIZ); by = {c: sum(q[0] == c for q in QUIZ) for c in sorted({q[0] for q in QUIZ} | set("abc"))}; lg = sum(q[1] for q in QUIZ)
        print(f"Questions: {n}. Right answer: " + ", ".join(f"({c}) {k}" for c, k in by.items()) + f"; the longest option in {lg} ({lg / n:.0%})")
        if max(by.values()) > MAX_LETTER * n: print(f"   ERROR one letter is right in more than {MAX_LETTER:.0%} of the questions"); tot += 1
        if lg > MAX_LONGEST * n: print(f"   ERROR the right option is the longest in more than {MAX_LONGEST:.0%} of the questions"); tot += 1
    bad = 0
    if "--links" in argv:
        import asyncio, course_check
        bad = asyncio.run(course_check.links(urls))
    print(f"\n{len(files)} file(s), {tot} error(s)" + (f", {bad} bad link(s) of {len(urls)}" if "--links" in argv else ""))
    return 1 if tot or bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
