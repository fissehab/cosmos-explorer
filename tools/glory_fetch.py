#!/usr/bin/env python3
"""Fetch and store the exact source text of every quotation used in glory/ (Natural Contemplation).

Nothing is quoted from memory: a page may only quote what this tool fetched, and tools/glory_check.py
compares every quotation on every page with the stored text, character for character (whitespace and
quote marks normalised; "…" separates omitted parts, each part must appear in the stored text, in order).

  python3 tools/glory_fetch.py rsv "Psalm 19:1-6"            # RSV from BibleGateway -> glory/verses.json
  python3 tools/glory_fetch.py rsv "Sirach 43:1-10"
  python3 tools/glory_fetch.py text basil-hex-1-6 URL "START PHRASE" "END PHRASE" \\
        --meta "Basil the Great|Hexaemeron|Homily I.6|tr. Blomfield Jackson|NPNF series 2, vol. 8 (1895)" [--kind father|scripture|liturgy]
  python3 tools/glory_fetch.py show basil-hex-1-6             # print a stored quotation or verse range
  python3 tools/glory_fetch.py count                          # RSV verses quoted on the pages (limit 500)

"text" stores everything from START to END inclusive (whitespace normalised) from any public page:
the NPNF/ANF Fathers (New Advent, CCEL), R. H. Charles's 1 Enoch and Jubilees (sacred-texts.com),
Hapgood's Service Book (1906), and so on. Give the original translation's details in --meta.
"""
import html, json, os, re, sys, time, urllib.request, urllib.parse
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "glory")
VF, QF = os.path.join(G, "verses.json"), os.path.join(G, "quotes.json")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

def load(f):
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}

def save(f, d, key=None):
    """Merge one entry into the store under a lock, so writers working in parallel never overwrite each other."""
    import fcntl
    os.makedirs(G, exist_ok=True)
    with open(f + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        cur = load(f)
        if key is None: cur = d
        else: cur[key] = d[key]
        tmp = f + ".tmp"
        json.dump(cur, open(tmp, "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)
        os.replace(tmp, f)

def get(url):
    # curl uses the system's certificate store (urllib's can miss a network's TLS proxy); certificates are still verified
    import subprocess
    r = subprocess.run(["curl", "-sSL", "--fail", "--max-time", "40", "-A", UA, "-H", "Accept-Language: en", url], capture_output=True)
    if r.returncode: raise SystemExit("fetch failed: " + r.stderr.decode(errors="replace").strip())
    raw = r.stdout
    for enc in ("utf-8", "cp1252", "latin-1"):
        try: return raw.decode(enc)
        except UnicodeDecodeError: pass

def norm(t):
    t = html.unescape(t).replace("\u00a0", " ")
    t = re.sub(r"[\u2018\u2019\u02bc]", "'", t); t = re.sub(r"[\u201c\u201d]", '"', t)
    t = re.sub(r"\s+", " ", t).strip()
    return re.sub(r" ([,;:.?!])", r"\1", t)

REF = re.compile(r"^(.+?) (\d+):(\d+)(?:-(\d+))?$")

class BG(HTMLParser):
    """Collects verse text from a BibleGateway passage: spans with class 'text Book-ch-v', skipping headings,
    verse/chapter numbers, footnote and cross-reference markers."""
    def __init__(s):
        super().__init__(); s.stack = []; s.v = {}; s.cur = []; s.fn = {}; s.infn = None; s.fnbuf = []
    def handle_starttag(s, t, a):
        a = dict(a); cls = a.get("class") or ""
        m = re.match(r"text \S+-(\d+)-(\d+)", cls)
        skip = t in ("h1", "h2", "h3", "h4") or (t == "sup" and re.search(r"versenum|footnote|crossreference", cls)) or "chapternum" in cls or "indent-1-breaks" in cls
        s.stack.append((t, m.group(2) if m else None, skip))
        if t == "li" and (a.get("id") or "").startswith("fen-"): s.infn = a["id"]; s.fnbuf = []
    def handle_endtag(s, t):
        while s.stack:
            tt, _, _ = s.stack.pop()
            if tt == t: break
        if t == "li" and s.infn: s.fn[s.infn] = norm(" ".join(s.fnbuf)); s.infn = None
    def handle_data(s, d):
        if s.infn: s.fnbuf.append(d)
        if any(x[2] for x in s.stack): return
        vs = [x[1] for x in s.stack if x[1]]
        if vs: s.v.setdefault(int(vs[-1]), []).append(d)

def rsv(ref):
    m = REF.match(ref.strip())
    if not m: raise SystemExit("reference must look like 'Psalm 19:1-6' (one chapter)")
    book, ch, a, b = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4) or m.group(3))
    url = "https://www.biblegateway.com/passage/?search=" + urllib.parse.quote(f"{book} {ch}:{a}-{b}" if b != a else f"{book} {ch}:{a}") + "&version=RSV"
    page = get(url)
    body = page[page.find('class="passage-text"'):]
    body = body[:body.find('class="passage-other-trans"')] if 'class="passage-other-trans"' in body else body
    p = BG(); p.feed(body)
    verses = {str(k): norm(" ".join(v)) for k, v in sorted(p.v.items()) if a <= k <= b}
    if len(verses) != b - a + 1: raise SystemExit(f"got verses {sorted(map(int, verses))}, wanted {a}-{b}: check the book name BibleGateway uses (e.g. 'Sirach', 'Wisdom', 'Baruch', 'Song of the Three Young Men', 'Prayer of Manasseh')")
    notes = [x for x in p.fn.values() if x]
    if "Revised Standard Version" not in page: raise SystemExit("page does not say Revised Standard Version")
    d = load(VF); key = f"{book} {ch}:{a}" + (f"-{b}" if b != a else "")
    d[key] = {"translation": "RSV", "verses": verses, "footnotes": notes, "url": url, "fetched": time.strftime("%Y-%m-%d")}
    save(VF, d, key)
    print(key, "(RSV)"); [print(f" {k} {t}") for k, t in verses.items()]; [print("  note:", n) for n in notes]

def text(qid, url, start, end, meta, kind):
    page = get(url)
    plain = url.split("?")[0].endswith(".txt")                             # archive.org /download/…_djvu.txt: plain text, "<" is literal
    if plain: page = page.replace("<", "\u2039").replace(">", "\u203a")   # protect it from the tag stripping below
    page = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", page)
    page = re.sub(r"<sup[^>]*>.*?</sup>", " ", page, flags=re.S)          # footnote markers
    # CCEL prints each footnote inline in <span class="mnote">…<span class="Footnote">…</span></span>: drop it (spans nest once)
    page = re.sub(r'(?s)<span class="mnote"[^>]*>(?:[^<]|<(?!/?span)|<span[^>]*>.*?</span>)*?</span>', " ", page)
    t = norm(re.sub(r"<[^>]+>", " ", page))
    if plain: t = t.replace("\u2039", "<").replace("\u203a", ">")
    i = t.find(norm(start))
    if i < 0: raise SystemExit("start phrase not found on the page")
    j = t.find(norm(end), i)
    if j < 0: raise SystemExit("end phrase not found after the start")
    q = t[i:j + len(norm(end))]
    if len(q) > 6000: raise SystemExit(f"passage is {len(q)} characters: choose a nearer end phrase")
    f = (meta or "").split("|") + [""] * 5
    d = load(QF)
    d[qid] = {"text": q, "author": f[0], "work": f[1], "section": f[2], "translator": f[3], "edition": f[4], "kind": kind, "url": url, "fetched": time.strftime("%Y-%m-%d")}
    save(QF, d, qid); print(qid, "|", " | ".join(x for x in f[:5] if x)); print(q)

def show(k):
    v, q = load(VF), load(QF)
    if k in v: print(k, "(RSV)", v[k]["url"]); [print(f" {n} {t}") for n, t in v[k]["verses"].items()]; [print("  note:", n) for n in v[k]["footnotes"]]
    elif k in q: print(k, q[k]["url"]); print(q[k]["text"])
    else: print("not stored:", k)

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit()
    if a[0] == "rsv": rsv(a[1])
    elif a[0] == "text":
        meta = a[a.index("--meta") + 1] if "--meta" in a else ""
        kind = a[a.index("--kind") + 1] if "--kind" in a else "father"
        text(a[1], a[2], a[3], a[4], meta, kind)
    elif a[0] == "show": show(a[1])
    elif a[0] == "count":
        import subprocess; subprocess.run([sys.executable, os.path.join(ROOT, "tools", "glory_check.py"), "--count"])
    else: print(__doc__)
