#!/usr/bin/env python3
"""Fetch and store the exact source text of the Fathers, liturgy, 1 Enoch and Jubilees quoted in glory/ and course/.
Bible verses are not fetched here: tools/glory_verses.py takes them from the World English Bible Updated.

Nothing is quoted from memory: a page may only quote what this tool fetched, and tools/glory_check.py
compares every quotation on every page with the stored text, character for character (whitespace and
quote marks normalised; "…" separates omitted parts, each part must appear in the stored text, in order).

  python3 tools/glory_fetch.py text basil-hex-1-6 URL "START PHRASE" "END PHRASE" \\
        --meta "Basil the Great|Hexaemeron|Homily I.6|tr. Blomfield Jackson|NPNF series 2, vol. 8 (1895)" [--kind father|scripture|liturgy]
  python3 tools/glory_fetch.py show basil-hex-1-6             # print a stored quotation

"text" stores everything from START to END inclusive (whitespace normalised) from any public page:
the NPNF/ANF Fathers (New Advent, CCEL), R. H. Charles's 1 Enoch and Jubilees (sacred-texts.com),
Hapgood's Service Book (1906), and so on. Give the original translation's details in --meta.
"""
import html, json, os, re, sys, time, urllib.request, urllib.parse
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "glory")
QF = os.path.join(G, "quotes.json")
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
    q = load(QF)
    if k in q: print(k, q[k]["url"]); print(q[k]["text"])
    else: print("not stored:", k)

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit()
    if a[0] == "text":
        meta = a[a.index("--meta") + 1] if "--meta" in a else ""
        kind = a[a.index("--kind") + 1] if "--kind" in a else "father"
        text(a[1], a[2], a[3], a[4], meta, kind)
    elif a[0] == "show": show(a[1])
    else: print(__doc__)
