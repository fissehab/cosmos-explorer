#!/usr/bin/env python3
"""Make every Natural Contemplation page self-contained: each Scripture passage a page refers to (in its text, its check questions or
its former "Further" list) is shown on the page in full, so no reader has to open a Bible.

  python3 tools/glory_verses.py [glory/nc-…html …]   # rebuild the "More from Scripture" block of each page (default: all)
  python3 tools/glory_verses.py --report             # list each page's references and where their text comes from; change nothing

Translations (the user's choice, 2026-12-22): passages quoted in the meditation itself stay in the RSV (500-verse limit, counted by
glory_check). Every other passage comes from public-domain texts: the Old Testament from Sir Lancelot Brenton's translation of the
Septuagint (1851), the Greek Old Testament of the Orthodox Church (Wisdom, Sirach and Baruch: eBible's Brenton file has the King James
Apocrypha that Bagster printed with it, so they are labelled so); the New Testament, and the few Old Testament verses the Septuagint lacks, from the American Standard Version (1901).
1 Enoch and Jubilees: R. H. Charles (1917), stored in glory/quotes.json with glory_fetch.py (this tool lists any it still needs).
Sources: eBible.org's USFM files (eng-Brenton, eng-asv), downloaded once into tools/.pd/ (git-ignored).

The Septuagint numbers many passages differently (Psalm 19:1 is its Psalm 18:2; Jeremiah 31 is its chapter 38). Each passage is
matched to Brenton's verses by comparing words with the RSV text of the same passage (fetched into glory/verses.json, never shown):
the best chapter and verse offset over the passage and its neighbours wins, only in the places the Greek numbering allows (`places`), and
weak matches are reported for a person to check. A passage whose Greek number differs is headed "Psalm 19:4–6 (Greek 18:5–7)".
Shown texts are stored in glory/pd.json; glory_check.py verifies them (data-src="lxx:Book C:V-V" or "asv:Book C:V-V").
"""
import functools, html, json, os, re, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "glory"); CACHE = os.path.join(ROOT, "tools", ".pd")
sys.path.insert(0, os.path.join(ROOT, "tools"))
PDF = os.path.join(G, "pd.json")
SRC = {"lxx": ("eng-Brenton", "Septuagint, tr. L. C. L. Brenton (1851)"), "asv": ("eng-asv", "American Standard Version (1901)")}
CODES = {"Genesis": "GEN", "Exodus": "EXO", "Leviticus": "LEV", "Numbers": "NUM", "Deuteronomy": "DEU", "Joshua": "JOS", "Judges": "JDG",
         "Ruth": "RUT", "1 Samuel": "1SA", "2 Samuel": "2SA", "1 Kings": "1KI", "2 Kings": "2KI", "1 Chronicles": "1CH", "2 Chronicles": "2CH",
         "Ezra": "EZR", "Nehemiah": "NEH", "Esther": "EST", "Job": "JOB", "Psalm": "PSA", "Proverbs": "PRO", "Ecclesiastes": "ECC",
         "Song of Solomon": "SNG", "Isaiah": "ISA", "Jeremiah": "JER", "Lamentations": "LAM", "Ezekiel": "EZK", "Daniel": "DAN", "Hosea": "HOS",
         "Joel": "JOL", "Amos": "AMO", "Obadiah": "OBA", "Jonah": "JON", "Micah": "MIC", "Nahum": "NAM", "Habakkuk": "HAB", "Zephaniah": "ZEP",
         "Haggai": "HAG", "Zechariah": "ZEC", "Malachi": "MAL", "Tobit": "TOB", "Judith": "JDT", "Wisdom": "WIS", "Sirach": "SIR", "Baruch": "BAR",
         "1 Maccabees": "1MA", "2 Maccabees": "2MA", "Prayer of Manasseh": "MAN", "Song of the Three Young Men": "DAG",
         "Matthew": "MAT", "Mark": "MRK", "Luke": "LUK", "John": "JHN", "Acts": "ACT", "Romans": "ROM", "1 Corinthians": "1CO",
         "2 Corinthians": "2CO", "Galatians": "GAL", "Ephesians": "EPH", "Philippians": "PHP", "Colossians": "COL", "1 Thessalonians": "1TH",
         "2 Thessalonians": "2TH", "1 Timothy": "1TI", "2 Timothy": "2TI", "Titus": "TIT", "Philemon": "PHM", "Hebrews": "HEB", "James": "JAS",
         "1 Peter": "1PE", "2 Peter": "2PE", "1 John": "1JN", "2 John": "2JN", "3 John": "3JN", "Jude": "JUD", "Revelation": "REV"}
NT = set(list(CODES)[list(CODES).index("Matthew"):])
LXX_CODE = {"Daniel": "DAG", "Esther": "ESG", "Nehemiah": "EZR"}   # Brenton: Greek Daniel and Esther; Nehemiah is inside 2 Esdras (chapters 11-23)
# In these books eBible's Brenton file carries the King James Apocrypha, not Brenton's own translation. Compared word by word with eBible's
# KJV (2026-12-23), and seen in two scans of Bagster's edition of Brenton with the Apocrypha (archive.org).
KJV_APOCRYPHA = ("Tobit", "Judith", "Wisdom", "Sirach", "Baruch", "1 Maccabees", "2 Maccabees", "Prayer of Manasseh", "Song of the Three Young Men")
KJV_NAME = "King James Apocrypha, as printed with Brenton's Septuagint"
ENOCH = ("1 Enoch", "Jubilees")
BOOK_RE = "|".join(sorted([re.escape(b) for b in CODES if b not in ("Psalm",)] + ["Psalms?", "1 Enoch", "Enoch", "Jubilees"], key=len, reverse=True))
# "Psalm 19 (18):1–6", "Romans 1:20", "Jubilees 2:9; 6:32–38", "Isaiah 40:12, 22, 26", "Sirach 43:1-5"
REF = re.compile(r"\b(" + BOOK_RE + r") (\d+)(?: \((\d+)\))?:(\d+(?:[–-]\d+)?(?:, ?\d+(?:[–-]\d+)?)*)((?:; ?\d+:\d+(?:[–-]\d+)?(?:, ?\d+(?:[–-]\d+)?)*)*)")

def canon(b):
    b = b.replace("Psalms", "Psalm")
    return "1 Enoch" if b == "Enoch" else b

def expand(book, ch, spec):
    """'1–6, 9' → [(book, ch, 1)…(book, ch, 6), (book, ch, 9)]"""
    out = []
    for part in re.split(r", ?", spec):
        a, _, z = part.replace("–", "-").partition("-")
        out += [(book, ch, v) for v in range(int(a), int(z or a) + 1)]
    return out

def refs_in(text):
    """Every verse a text refers to, as (label, [(book, ch, v)…]) in order of appearance."""
    out = []
    for m in REF.finditer(text):
        b = canon(m.group(1)); ch = int(m.group(2)); vs = expand(b, ch, m.group(4))
        for more in re.findall(r"(\d+):(\d+(?:[–-]\d+)?(?:, ?\d+(?:[–-]\d+)?)*)", m.group(5) or ""):
            vs += expand(b, int(more[0]), more[1])
        out.append((m.group(0), vs))
    return out

def label(vs):
    """[(Psalm,147,4),(Psalm,147,5)] → 'Psalm 147:4–5' (one chapter per label)."""
    b, c = vs[0][0], vs[0][1]; ns = [v for _, _, v in vs]
    runs, s = [], ns[0]
    for i in range(1, len(ns) + 1):
        if i == len(ns) or ns[i] != ns[i - 1] + 1:
            runs.append(f"{s}–{ns[i-1]}" if ns[i - 1] != s else f"{s}"); s = ns[i] if i < len(ns) else 0
    return f"{b} {c}:{', '.join(runs)}"

def key(vs):
    return label(vs).replace("–", "-")

# ---------- the public-domain Bibles (USFM from eBible.org) ----------
_bibles = {}
def bible(t):
    if t in _bibles: return _bibles[t]
    name = SRC[t][0]; os.makedirs(CACHE, exist_ok=True); z = os.path.join(CACHE, name + "_usfm.zip")
    if not os.path.exists(z):
        subprocess.run(["curl", "-sSfL", "-o", z, f"https://ebible.org/Scriptures/{name}_usfm.zip"], check=True)
    books = {}
    with zipfile.ZipFile(z) as zf:
        for n in zf.namelist():
            m = re.match(r"\d+-([0-9A-Z]{3})", os.path.basename(n))
            if not m or not n.endswith(".usfm"): continue
            books[m.group(1)] = parse_usfm(zf.read(n).decode("utf-8-sig"))
    _bibles[t] = books; return books

def clean_usfm(t):
    t = re.sub(r"\\f .*?\\f\*", " ", t, flags=re.S); t = re.sub(r"\\x .*?\\x\*", " ", t, flags=re.S)   # footnotes, cross-references
    t = re.sub(r"\\\+?w ([^|\\]*)(?:\|[^\\]*)?\\\+?w\*", r"\1", t)                              # \w word|strong="…"\w*
    t = re.sub(r"\\\+?(add|nd|wj|qs|tl|sc|bd|it|em)\*?", "", t)                                 # character styles: keep the words
    t = re.sub(r"\\[a-z]+\d*\*?", " ", t)                                                       # paragraph and other markers
    t = re.sub(r"\s+", " ", t).strip()
    return re.sub(r" ([,;:.?!])", r"\1", t)

def parse_usfm(s):
    ch, out, cur = 0, {}, None
    for tok in re.split(r"(\\c \d+|\\v \d+[a-z]?(?:-\d+)?)", s):
        m = re.match(r"\\c (\d+)", tok)
        if m: ch = int(m.group(1)); out.setdefault(ch, {}); cur = None; continue
        m = re.match(r"\\v (\d+)", tok)
        if m: cur = int(m.group(1)); out.setdefault(ch, {})[cur] = ""; continue
        if cur is not None and ch: out[ch][cur] += tok
    return {c: {v: clean_usfm(t) for v, t in vs.items()} for c, vs in out.items()}

# ---------- matching the Septuagint's numbering ----------
STOP = set("""a an and are as at be but by for from he her him his i in is it its me my not of on or our shall she so that the thee their them
then there they thou thy to unto upon us was we were what when which who will with ye you your hath have has had saith says said lord god o all
""".split())
@functools.lru_cache(None)
def words(t):
    ws = re.findall(r"[a-z]+", t.lower())
    return {re.sub(r"(eth|est|ed|ing|es|s)$", "", w) for w in ws if w not in STOP and len(w) > 2}

def sim(a, b):
    A, B = words(a), words(b)
    return len(A & B) / ((len(A) * len(B)) ** .5) if A and B else 0

RSV_CACHE = os.path.join(CACHE, "rsv_match.json")   # RSV text used only for matching: never published

def rsv_verse(b, c, v):
    import glory_check as gc
    cache = json.load(open(RSV_CACHE, encoding="utf-8")) if os.path.exists(RSV_CACHE) else {}
    for k, e in list(gc.VERSES.items()) + list(cache.items()):
        q = gc.parse_ref(k)
        if q and q[0] == b and q[1] == c and q[2] <= v <= q[3]: return e["verses"].get(str(v))
    return None

def rsv_text(vs):
    """RSV text of a contiguous passage, one string per verse (fetched for matching only; it is not shown)."""
    import glory_check as gc
    if any(rsv_verse(*v) is None for v in vs):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "glory_fetch.py"), "rsv", key(vs)], capture_output=True, text=True)
        if r.returncode: return None
        gc.VERSES.clear(); gc.VERSES.update(json.load(open(os.path.join(G, "verses.json"), encoding="utf-8")))
    t = [rsv_verse(*v) for v in vs]
    return t if all(t) else None

def psalm_places(p):
    """Where the Greek Psalter puts RSV Psalm p: [(chapter, allowed verse shifts)…]. The Greek joins 9-10 and 114-115 and divides 116 and
    147; psalms 11-113 and 117-146 are one lower; a title counted as its own verse (or two) moves the verse numbers up by 0 to 2."""
    title = range(0, 3)
    if p <= 8 or p >= 148: return [(p, title)]
    if p == 9: return [(9, title)]
    if p == 10: return [(9, range(20, 23))]                       # Psalm 9 has 20 verses in the RSV
    if p == 114: return [(113, title)]
    if p == 115: return [(113, range(8, 9))]                      # after the 8 verses of Psalm 114
    if p == 116: return [(114, range(0, 1)), (115, range(-9, -8))]
    if p == 147: return [(146, range(0, 1)), (147, range(-11, -10))]
    return [(p - 1, title)]

def places(vs):
    """Chapters and verse shifts of Brenton's Septuagint in which an RSV passage may be looked for. Near-duplicate verses elsewhere in a
    book (Psalm 8:4 and 144:3, Job 5:9 and 9:10) must never win, so psalms go only where the Greek Psalter puts them, and elsewhere a single
    verse stays in its own chapter unless the two divide the book differently (Joel, Malachi, Jeremiah)."""
    b, c, a = vs[0]
    chs = bible("lxx")[LXX_CODE.get(b, CODES[b])]
    if b == "Song of the Three Young Men": return [(3, range(-a, 100))]
    if b in KJV_APOCRYPHA: return [(c, range(0, 1))]              # printed with the numbers the RSV uses
    if b == "Psalm": return psalm_places(c)
    if b == "Nehemiah": return [(c + 10, range(-2, 3))]           # eBible's Brenton prints Ezra and Nehemiah as one book: 2 Esdras 11-23
    if b == "Joel" and c == 2 and a >= 28: return [(3, range(-27, -26))]
    if b == "Joel" and c == 3: return [(4, range(0, 1))]
    if b == "Jeremiah" and c == 31 and a in (35, 36) and vs[-1][2] <= 36: return [(38, range(1, 2))]   # the Greek order is 31:37, 35, 36
    if b == "Malachi" and c == 4: return [(3, range(18, 19))]
    if b == "Jeremiah" or len(vs) > 1: return [(x, range(-12, 13)) for x in sorted(chs)]   # Jeremiah 25-51 stands in another order in the Greek
    return [(c, range(-12, 13))] if c in chs else []

# Read by a person in Brenton's text: the Greek words differ too much from the RSV for the word count, but the verse is the same one.
NOT_IN_GREEK = {("Jeremiah", 33, v) for v in range(14, 27)}   # Brenton's chapter 40, which is this one, ends at verse 13
CONFIRMED = {"Job 38:7", "Malachi 3:6", "Joel 2:31", "Nehemiah 9:6", "Micah 5:2"}

def match_lxx(vs, own=None):
    """Best Brenton (chapter, first verse, last verse) for an RSV passage, with per-verse scores. own: the passage's words in the RSV's
    numbering, one string a verse (default: the RSV itself, fetched if need be)."""
    b = vs[0][0]; book = bible("lxx").get(LXX_CODE.get(b, CODES[b]))
    if not book: return None
    rsv = own or rsv_text(vs)
    if not rsv:   # e.g. the RSV omits Sirach 17:5 and 17:9: take the Septuagint's own numbering, flagged for checking
        c, a = vs[0][1], vs[0][2]; z = vs[-1][2]
        if c in book and any(v in book[c] for v in range(a, z + 1)): return (0, c, a, z, [0.0] * len(vs), "same-numbering")
        return None
    # The place is decided by the passage with its neighbours (six verses each side, from the ASV, which is numbered like the RSV),
    # so a similar verse elsewhere cannot win; the books the ASV lacks are placed by the RSV words of the passage alone.
    n = len(vs); c0 = vs[0][1]; first = vs[0][2]
    asv = bible("asv").get(CODES[b], {}).get(c0)
    near = {v: t for v, t in asv.items() if first - 6 <= v <= first + n + 5} if asv else {first + i: t for i, t in enumerate(rsv)}
    best = None
    for c, shifts in places(vs):
        for d in shifts:
            if first + d not in book.get(c, {}): continue
            tot = (sum(sim(t, book[c].get(v + d, "")) for v, t in near.items())
                   + 2 * sum(sim(t, book[c].get(first + i + d, "")) for i, t in enumerate(rsv))   # the passage itself counts most
                   + (0.05 if c == c0 else 0) + (0.05 if d == 0 else 0))
            if best is None or tot > best[0]: best = (tot, c, first + d, first + d + n - 1)
    if not best: return None
    tot, c, a, z = best
    return tot, c, a, z, [sim(rsv[i], book[c].get(a + i, "")) for i in range(n)]

GREEK_BOOK = {"1 Samuel": "1 Kingdoms", "2 Samuel": "2 Kingdoms", "1 Kings": "3 Kingdoms", "2 Kings": "4 Kingdoms",   # Brenton's titles: Kings I-IV
              "Nehemiah": "2 Esdras", "Song of the Three Young Men": "Daniel"}

def greek_num(vs, place):
    """'18:5–7' (or '3 Kingdoms 8:27') when the Greek numbers a passage otherwise than the RSV, else ''. place: (chapter, first, last)."""
    b, c, a = vs[0]; z = vs[-1][2]; g = GREEK_BOOK.get(b)
    if not place or (not g and tuple(place) == (c, a, z)): return ""
    gc_, ga, gz = place
    return (g + " " if g else "") + f"{gc_}:{ga}" + (f"–{gz}" if gz != ga else "")

@functools.lru_cache(None)
def greek_ref(ref):
    """What stands in brackets after an RSV reference: 'Greek 18:5–7', 'Greek 3 Kingdoms 8:27', 'not in the Greek' or '' (the same number,
    or a New Testament, Enoch or Jubilees passage). Computed from Brenton's text, one run of verses at a time."""
    out = []
    for _, vs in refs_in(ref):
        if vs[0][0] in NT or vs[0][0] in ENOCH: return ""
        if vs[0][0] in KJV_APOCRYPHA and not vs[0][0].startswith("Song"): continue   # the same numbers
        runs = []
        for v in vs:
            if runs and v[1] == runs[-1][-1][1] and v[2] == runs[-1][-1][2] + 1: runs[-1].append(v)
            else: runs.append([v])
        for r in runs:
            asv = [bible("asv").get(CODES[r[0][0]], {}).get(c, {}).get(v) for _, c, v in r]   # so that this needs no RSV download
            m = match_lxx(r, asv if all(asv) else None)
            out.append(greek_num(r, m[1:4]) if m and trusted(r, m) else None)
    if not any(x is None or x for x in out): return ""
    if None in out: return "not in the Greek" if set(vs) <= NOT_IN_GREEK else ""
    return "Greek " + ", ".join(x for x in out if x)

def with_greek(ref):
    """'Psalm 19:4–6 (Greek 18:5–7)'"""
    g = greek_ref(ref.replace("–", "-")); return ref.replace("-", "–") + (f" ({g})" if g else "")

def trusted(vs, m):
    """Is a match strong enough to print?"""
    b = vs[0][0]; avg = sum(m[4]) / len(m[4])
    same = m[1] == vs[0][1] and m[2] == vs[0][2]                          # the Septuagint numbers it the same way
    if key(vs) in CONFIRMED or b == "Psalm" or b in KJV_APOCRYPHA: return True   # psalms: the place is fixed by the Greek Psalter's own order
    if not same and b not in ("Psalm", "Joel", "Malachi", "Nehemiah", "Song of the Three Young Men") and avg < 0.45: return False   # e.g. Jeremiah 33:14-26 is not in the Greek
    return avg >= 0.25 or (same and avg >= 0.1)                           # weak single verses are reported below for a person to check

# ---------- texts for a page ----------
def pd_entry(vs, store, report):
    """Text to show for an RSV-numbered passage that is not quoted in the RSV on the page: (data-src, display label, note, text)."""
    b = vs[0][0]; k = key(vs)
    if k in store: e = store[k]; return e
    if b in NT:
        t = "asv"; c, a, z = vs[0][1], vs[0][2], vs[-1][2]; sc = None
    else:
        m = match_lxx(vs)
        if m and trusted(vs, m):
            t = "lxx"; _, c, a, z, sc = m[:5]
        else:
            t = "asv"; c, a, z = vs[0][1], vs[0][2], vs[-1][2]; sc = m[4] if m else None
            report.append(f"   {k}: no clear Septuagint match (scores {[round(x, 2) for x in sc] if sc else '-'}): ASV used")
    code = (LXX_CODE.get(b, CODES[b]) if t == "lxx" else CODES[b])
    if t == "asv" and b == "Song of the Three Young Men": return None
    if code not in bible(t) or c not in bible(t)[code]:
        report.append(f"   {k}: no text found ({t} {code} {c}; RSV fetch or Septuagint match failed)"); return None
    chap = bible(t)[code][c]
    nums = [x[2] for x in vs] if (t == "asv") else [v for v in range(a, z + 1) if v in chap]   # the Greek may lack a verse (Sirach 17:5, 9)
    if t == "lxx" and len(nums) < z - a + 1: report.append(f"   {k}: the Septuagint has no verse {sorted(set(range(a, z + 1)) - set(nums))}; shown without it")
    verses = {str(v): chap.get(v, "") for v in nums}
    if not all(verses.values()): report.append(f"   {k}: missing verse in {t}"); return None
    src_ref = f"{ {'Song of the Three Young Men': 'Daniel', 'Nehemiah': '2 Esdras'}.get(b, b)} {c}:{a}" + (f"-{z}" if z != a else "") if t == "lxx" else k
    if t == "asv": src_ref = k
    e = {"translation": t, "ref": k, "src": src_ref, "verses": verses, "scores": [round(x, 2) for x in sc] if sc else None,
         "source": f"https://ebible.org/{SRC[t][0]}/"}
    if t == "lxx" and greek_num(vs, (c, a, z)): e["greek"] = greek_num(vs, (c, a, z))
    if t == "lxx" and b in KJV_APOCRYPHA: e["wording"] = KJV_NAME
    store[k] = e
    if t == "lxx" and sc and (min(sc) < 0.2 or sum(sc) / len(sc) < 0.35): report.append(f"   {k} → Septuagint {src_ref}: check (scores {e['scores']})")
    return e

def esc(t): return html.escape(t, quote=False)

def charles_for(miss):
    """A stored Charles passage (1 Enoch, Jubilees) that covers the missing verses, the shortest first."""
    q = json.load(open(os.path.join(G, "quotes.json"), encoding="utf-8")); best = None
    for k, x in q.items():
        if x.get("kind") != "scripture": continue
        r = refs_in(f'{x["author"]} {x["section"]}')
        if not r: continue
        vs = r[0][1]
        if set(miss) <= set(vs) and (best is None or len(vs) < len(best[1])): best = (k, vs)
    return best

def vid(k): return "v-" + re.sub(r"[^a-z0-9]+", "-", k.lower()).strip("-")

SKIP_TAGS = {"blockquote", "footer", "a", "script", "style", "title", "h1", "nav", "header"}
SKIP_CLS = ("sources", "nc-ref", "nc-more", "nc-scripture", "kicker", "c-foot")

def page_text_refs(src):
    """References in the page's own words (not in quotations, footers, sources or headers), in order."""
    out = []; stack = []
    main = src[src.find("<main"):]
    for tok in re.split(r"(<[^>]+>)", main):
        if tok.startswith("<"):
            m = re.match(r"<(/?)([a-z0-9]+)([^>]*)>", tok)
            if not m: continue
            close, tag, attrs = m.groups()
            if tag in ("br", "img", "wbr", "meta", "link", "input", "hr"): continue
            if close:
                while stack:
                    if stack.pop()[0] == tag: break
            elif not attrs.rstrip().endswith("/"):
                c = re.search(r'class="([^"]*)"', attrs); stack.append((tag, c.group(1) if c else ""))
            continue
        if any(t in SKIP_TAGS or any(k in cl.split() for k in SKIP_CLS) for t, cl in stack if t != "a" or "sref" not in cl): continue
        out += refs_in(html.unescape(tok))
    return out

def shown_on_page(src, store):
    """Verses whose text the page already shows: RSV quotations, Charles quotations of 1 Enoch/Jubilees, and this tool's own block."""
    import glory_check as gc
    shown = set()
    for r in re.findall(r'data-src="rsv:([^"]+)"', src): shown |= gc.rsv_verses(r)
    q = json.load(open(os.path.join(G, "quotes.json"), encoding="utf-8"))
    for k in re.findall(r'data-src="q:([^"]+)"', src):
        x = q.get(k)
        if x and x.get("kind") == "scripture":
            for _, vs in refs_in(f'{x["author"]} {x["section"]}'): shown |= set(vs)
    return shown

def build(path, store, report, write=True):
    src = open(path, encoding="utf-8").read()
    # a page keeps the references of its block (they began as its "Further" list); delete an entry from the block to drop one
    old = re.search(r"(?s)<!-- scripture:begin.*?<!-- scripture:end -->", src)
    kept = [html.unescape(re.sub(r"<[^>]+>", "", x)) for x in re.findall(r'<p class="vref">(.*?)<span', old.group(0))] if old else []
    body = re.sub(r"(?s)<!-- scripture:begin.*?<!-- scripture:end -->\s*", "", src, count=1) if old else src  # with the whitespace after it, so a rebuild changes nothing
    # the old "Further:" list and any BibleGateway links count as references too
    further = [html.unescape(re.sub(r"<[^>]+>", "", x)) for x in re.findall(r'<a class="sref"[^>]*>(.*?)</a>', body, flags=re.S)]
    refs = page_text_refs(body) + [r for f in further + kept for r in refs_in(f)]
    shown = shown_on_page(body, store)
    need, seen, charles = [], set(), []
    for lab, vs in refs:
        if vs[0][0] in ENOCH:
            miss = [v for v in vs if v not in shown and v not in seen]
            for c in sorted({v[1] for v in miss}):
                part = [v for v in miss if v[1] == c and v not in seen]
                if not part: continue
                hit = charles_for(part)
                if hit: charles.append(hit); seen |= set(hit[1])
                else: report.append(f"   {os.path.basename(path)}: {lab} needs Charles's text for chapter {c} (glory_fetch.py text … --kind scripture)")
            continue
        miss = [v for v in vs if v not in shown and v not in seen]
        # contiguous runs within one chapter
        run = []
        for v in miss:
            if run and (v[1] != run[-1][1] or v[2] != run[-1][2] + 1): need.append(run); run = []
            run.append(v)
        if run: need.append(run)
        seen |= set(miss)
    entries = [e for e in (pd_entry(vs, store, report) for vs in need) if e]
    q = json.load(open(os.path.join(G, "quotes.json"), encoding="utf-8"))
    for qid, vs in charles:
        x = q[qid]; entries.append({"translation": "q", "qid": qid, "ref": f'{x["author"]} {x["section"]}', "text": x["text"],
                                    "note": "R. H. Charles, " + ("1917" if x["author"] == "1 Enoch" else "1913")})
    if not write: return entries, refs
    items = []
    for e in entries:
        t = e["translation"]; lab = e["ref"].replace("-", "–")
        if t == "q":
            items.append(f'  <div class="vv" id="{vid(e["ref"])}"><p class="vref">{esc(lab)} <span class="tr">{esc(e["note"])}</span></p><blockquote class="word pd" data-src="q:{e["qid"]}"><p>{esc(e["text"])}</p></blockquote></div>')
            continue
        b, vs = re.match(r"(.+?) \d", e["ref"]).group(1), refs_in(e["ref"])[0][1]
        g = greek_ref(e["ref"]); gk = f' <span class="gk">({esc(g)})</span>' if g else ""
        note = "ASV" if t == "asv" else "King James Apocrypha" if b in KJV_APOCRYPHA else "Septuagint, Brenton"
        note = f'{gk} <span class="tr">{note}</span>'
        after = "".join(NOTES[v] for v in vs if v in NOTES)
        vv = " ".join(f'<sup class="v">{n}</sup>{esc(x)}' for n, x in sorted(e["verses"].items(), key=lambda kv: int(kv[0])))
        items.append(f'  <div class="vv" id="{vid(e["ref"])}"><p class="vref">{esc(lab)}{note}</p><blockquote class="word pd" data-src="{t}:{esc(e["ref"])}"><p>{vv}</p></blockquote>{after}</div>')
    block = ""
    if items:
        block = ('<!-- scripture:begin (built by tools/glory_verses.py: to drop a passage delete its entry and rebuild; never edit a text) -->\n'
                 ' <section class="nc-sec nc-scripture" id="more-scripture" aria-labelledby="more-h"><h2 id="more-h">More from Scripture <span class="tag scripture">Scripture</span></h2>\n'
                 f'  {intro(entries)}\n'
                 + "\n".join(items) + "\n </section>\n<!-- scripture:end -->")
    # the old Further list becomes a pointer to the block, which sits just before the prayer
    body = re.sub(r'(?s)\s*<p class="nc-more">.*?</p>', "", body)
    i = body.find('class="nc-sec nc-word"'); j = body.find("</section>", i)
    if i < 0 or j < 0: raise SystemExit(path + ": no The Word section")
    if items:
        n = len(items)
        body = body[:j] + f'<p class="nc-more"><a href="#more-scripture">{n} more passage{"s" if n > 1 else ""} from Scripture, in full</a>, before the prayer.</p>\n ' + body[j:]
    k = body.find('<section class="nc-sec nc-prayer"')
    if k < 0: raise SystemExit(path + ": no Prayer section")
    body = body[:k] + (block + "\n\n " if block else "") + body[k:]
    # link the references in the page's own words to their text
    body = link_refs(body, {e["ref"]: vid(e["ref"]) for e in entries}, entries)
    if body != src: open(path, "w", encoding="utf-8").write(body)
    return entries, refs

# A few verses need a word of explanation under them (the owner's ruling, review of December 2026)
NOTES = {("Proverbs", 8, 22): '<p>St Athanasius read "made me" of the humanity the Son took for us, <q data-src="q:athanasius-ca-2-45">not as signifying the Essence of His Godhead</q> (<cite>Against the Arians</cite> II.45) [7].</p>'}

def intro(entries):
    """What the passages of a page are and how they are numbered: only what is true of this page."""
    bk = [re.match(r"(.+?) \d", e["ref"]).group(1) for e in entries]
    kj = [b for b in ("Wisdom", "Sirach", "Baruch") if any(x == b and e["translation"] == "lxx" for x, e in zip(bk, entries))]
    tr = [e["translation"] for e in entries]
    out = ["Every passage this meditation mentions, in full."]
    if any(t == "lxx" and b not in KJV_APOCRYPHA for t, b in zip(tr, bk)):
        out.append("Old Testament: the Septuagint, the Greek Old Testament read in the Orthodox Church, in Brenton's translation (1851).")
    if kj:
        names = kj[0] if len(kj) == 1 else ", ".join(kj[:-1]) + " and " + kj[-1]
        out.append(f"{names}: the King James Apocrypha, as printed with Brenton's Septuagint. The Orthodox churches read {'this book' if len(kj) == 1 else 'these books'} as Scripture.")
    lost = [e["ref"].replace("-", "–") for e, t in zip(entries, tr) if t == "asv" and re.match(r"(.+?) \d", e["ref"]).group(1) not in NT]
    if lost: out.append(f"{' and '.join(lost)}: not in the Septuagint, so from the American Standard Version.")
    if any(t == "asv" and b in NT for t, b in zip(tr, bk)): out.append("New Testament: the American Standard Version (1901).")
    if "q" in tr: out.append("1 Enoch and Jubilees: R. H. Charles." if len({b for b, t in zip(bk, tr) if t == "q"}) > 1 else f"{next(b for b, t in zip(bk, tr) if t == 'q')}: R. H. Charles.")
    out.append("All are in the public domain.")
    if any(greek_ref(e["ref"]).startswith("Greek") for e in entries): out.append("</p>\n  <p class=\"nc-tr\">" + NUMBERS)
    return '<p class="nc-tr">' + " ".join(out).replace(" </p>", "</p>") + "</p>"

NUMBERS = ("Numbers follow the RSV; the Greek numbers stand in brackets where they differ. "
           "In the Greek, most psalms are one number lower, and verses are often one higher.")

def link_refs(src, ids, entries):
    """Wrap references in the page's own words (outside quotations etc.) in links to their text below."""
    cover = {}
    for e in entries:
        b = re.match(r"(.+?) \d", e["ref"]).group(1)
        for _, vs in refs_in(e["ref"]):
            for v in vs: cover[v] = vid(e["ref"])
    out, stack = [], []
    head, main = src[:src.find("<main")], src[src.find("<main"):]
    for tok in re.split(r"(<[^>]+>)", main):
        if tok.startswith("<"):
            m = re.match(r"<(/?)([a-z0-9]+)([^>]*)>", tok)
            if m and m.group(2) not in ("br", "img", "wbr", "meta", "link", "input", "hr"):
                if m.group(1):
                    while stack:
                        if stack.pop()[0] == m.group(2): break
                elif not m.group(3).rstrip().endswith("/"):
                    c = re.search(r'class="([^"]*)"', m.group(3)); stack.append((m.group(2), c.group(1) if c else ""))
            out.append(tok); continue
        if any(t in SKIP_TAGS or any(k in cl.split() for k in SKIP_CLS) for t, cl in stack):
            out.append(tok); continue
        def rep(m):
            vs = refs_in(html.unescape(m.group(0)))[0][1]
            tgt = next((cover[v] for v in vs if v in cover), None)
            return f'<a class="sref" href="#{tgt}">{m.group(0)}</a>' if tgt else m.group(0)
        out.append(REF.sub(rep, tok))
    return head + "".join(out)

def prune_rsv():
    """Keep in glory/verses.json (published with the site) only RSV passages some page quotes; move the rest to the private cache.
    The RSV notice allows 500 verses: verses fetched only to match the Septuagint's numbering must not be published."""
    import glob, glory_check as gc
    used = set()
    for f in glob.glob(os.path.join(G, "nc-*.html")) + glob.glob(os.path.join(ROOT, "course", "*.html")):   # the course quotes the RSV too
        for r in re.findall(r'data-src="rsv:([^"]+)"', open(f, encoding="utf-8").read()): used |= gc.rsv_verses(r)
    vf = os.path.join(G, "verses.json"); store = json.load(open(vf, encoding="utf-8"))
    cache = json.load(open(RSV_CACHE, encoding="utf-8")) if os.path.exists(RSV_CACHE) else {}
    keep = {}
    for k, e in store.items():
        q = gc.parse_ref(k)
        if q and any((q[0], q[1], v) in used for v in range(q[2], q[3] + 1)): keep[k] = e
        else: cache[k] = e
    os.makedirs(CACHE, exist_ok=True)
    json.dump(cache, open(RSV_CACHE, "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)
    json.dump(keep, open(vf, "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)
    n = sum(len(e["verses"]) for e in keep.values())
    print(f"glory/verses.json: {len(keep)} RSV passages ({n} verses stored) kept for the pages' quotations; {len(cache)} match-only passages in tools/.pd/")

def main(argv):
    import glob
    files = [a for a in argv if a.endswith(".html")] or sorted(glob.glob(os.path.join(G, "nc-*.html")))
    store = json.load(open(PDF, encoding="utf-8")) if os.path.exists(PDF) else {}
    report = []
    for f in files:
        entries, refs = build(f, store, report, write="--report" not in argv)
        n = sum(len(e.get("verses", {})) for e in entries)
        print(f"{os.path.basename(f)}: {len(refs)} references; {len(entries)} passages ({n} verses) shown from "
              f"{sum(e['translation'] == 'lxx' for e in entries)} Septuagint, {sum(e['translation'] == 'asv' for e in entries)} ASV")
    if "--report" not in argv:
        json.dump(store, open(PDF, "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)
        prune_rsv()
    print("\n".join(report) or "no problems")

if __name__ == "__main__":
    main(sys.argv[1:])
