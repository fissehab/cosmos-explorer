#!/usr/bin/env python3
"""Build glory/index.html (the Natural Contemplation home) and glory/scripture.html (every passage quoted or referred to,
by book in canonical order and by meditation) from the NC list in course/course.js and the meditation pages.

  python3 tools/glory_index.py
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "glory")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from glory_verses import with_greek
FONT = "../fonts/fonts.css"   # served from this site; see fonts/README.md
RSV = ("Scripture quotations are from the Revised Standard Version of the Bible, copyright © 1946, 1952, and 1971 the Division of Christian "
       "Education of the National Council of the Churches of Christ in the United States of America. Used by permission. All rights reserved.")
def nc_list():
    js = open(os.path.join(ROOT, "course", "course.js"), encoding="utf-8").read()
    parts = dict((int(k), v) for k, v in re.findall(r'(\d):"([^"]+)"', js[js.index("NC_PARTS"):js.index("const NC=")]))
    rows = re.findall(r'\["(nc-[a-z0-9-]+)","([^"]+)",(\d),(\d+)\]', js)
    return parts, [(s, t, int(p), int(m)) for s, t, p, m in rows]

def book_of(ref):
    m = re.match(r"^(.+?) \d", ref)
    return m.group(1) if m else ref

def book_key(ref):
    b = book_of(ref).replace("Psalms", "Psalm")
    canon = """Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|1 Samuel|2 Samuel|1 Kings|2 Kings|1 Chronicles|2 Chronicles|Ezra|Nehemiah|Tobit|Judith|Esther|1 Maccabees|2 Maccabees|3 Maccabees|4 Maccabees|Job|Psalm|Proverbs|Ecclesiastes|Song of Solomon|Wisdom|Sirach|Isaiah|Jeremiah|Lamentations|Baruch|Ezekiel|Daniel|Song of the Three Young Men|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Prayer of Manasseh|1 Esdras|2 Esdras|1 Enoch|Jubilees|Matthew|Mark|Luke|John|Acts|Romans|1 Corinthians|2 Corinthians|Galatians|Ephesians|Philippians|Colossians|1 Thessalonians|2 Thessalonians|1 Timothy|2 Timothy|Titus|Philemon|Hebrews|James|1 Peter|2 Peter|1 John|2 John|3 John|Jude|Revelation""".split("|")
    i = canon.index(b) if b in canon else 999
    nums = [int(x) for x in re.findall(r"\d+", ref[len(b):])] + [0, 0, 0]
    end = nums[2] if re.search(r"\d+:\d+[-–]\d+", ref) else nums[1]   # sort by start verse, then end verse
    return (i, nums[0], nums[1], end)

def head(title, desc, slug):
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title><meta name="description" content="{desc}">
<link href="{FONT}" rel="stylesheet">
<link rel="stylesheet" href="../course/course.css"><script src="../course/course.js" defer></script></head>
<body data-series="nc" data-lesson="{slug}" class="quiet">
<a class="skip" href="#main">Skip to the content</a>
<header class="c-top"><a class="c-home" href="./"{' aria-current="page"' if slug == "index" else ""}>Natural Contemplation</a><button class="c-quiet" type="button" aria-pressed="true" aria-label="Quiet reading">Aa</button><button class="c-toc-btn" type="button" aria-controls="toc" aria-expanded="false">Contents</button><a class="c-app" href="../"><span aria-hidden="true">✦</span><span class="lbl">Open the 3D explorer</span></a></header>
<nav id="toc" aria-label="Contents"></nav>
'''

FOOT = '<footer class="c-foot">Part of <a href="../">Cosmos explorer</a>. Scripture: Revised Standard Version (notice on the <a href="./#credits">home page</a>). Progress is kept only in this browser.</footer>\n</body></html>\n'

def sync_minutes():
    """Set each meditation's minutes in course.js from its length: slow reading (130 words a minute) plus about 3 minutes to look."""
    p = os.path.join(ROOT, "course", "course.js"); js = open(p, encoding="utf-8").read()
    def fix(m):
        f = os.path.join(G, m.group(1) + ".html")
        if not os.path.exists(f): return m.group(0)
        src = open(f, encoding="utf-8").read(); body = src[src.find("<main"):src.find('class="sources"')]
        n = len(html.unescape(re.sub(r"<[^>]+>", " ", body)).split())
        return f'["{m.group(1)}","{m.group(2)}",{m.group(3)},{round(n / 130) + 3}]'
    new = re.sub(r'\["(nc-[a-z0-9-]+)","([^"]+)",(\d),(\d+)\]', fix, js)
    if new != js: open(p, "w", encoding="utf-8").write(new)

def hours(minutes):
    """To the nearest half hour: 388 → '6½'"""
    h = round(minutes / 30) / 2; return f"{int(h)}½" if h % 1 else str(int(h))

def main():
    sync_minutes()
    parts, rows = nc_list()
    # what each page quotes and refers to
    used = {}
    for s, t, p, m in rows:
        f = os.path.join(G, s + ".html")
        if not os.path.exists(f): continue
        src = open(f, encoding="utf-8").read()
        q = re.findall(r'data-src="rsv:([^"]+)"', src)
        enoch = re.findall(r'data-src="q:([^"]+)"', src)
        # passages shown in full in the "More from Scripture" block (Septuagint, ASV, Charles), with their anchors
        block = [(html.unescape(lab).replace("–", "-").strip(), "#" + i) for i, lab in re.findall(r'<div class="vv" id="([^"]+)"><p class="vref">(.*?) <span', src)]   # the span holds the Greek number or the translation
        used[s] = (sorted(set(q), key=book_key), block, enoch)
    quotes = json.load(open(os.path.join(G, "quotes.json"), encoding="utf-8")) if os.path.exists(os.path.join(G, "quotes.json")) else {}
    tot = sum(m for *_, m in rows)
    out = [head("Natural Contemplation · Cosmos explorer", "Meditations on Scripture and the Fathers while looking at the real cosmos: God's glory in creation.", "index")]
    out.append(f''' <main id="main" class="lesson hero">
 <p class="kicker">Cosmos explorer · {len(rows)} meditations · about {hours(tot)} hours</p>
 <h1>Natural Contemplation</h1>
 <p class="sub">Beholding God's glory in creation.</p>
 <p>The Fathers called it <i>theoria physike</i>, natural contemplation: looking at created things until they point beyond themselves, to the One who made them. These meditations follow the explorer's journey outward, from Earth to the edge of what can be seen. Each one joins a real view of the cosmos, what science has measured there, and what Scripture and the Church's tradition say in response.</p>
 <p>The thread through them all: the more we come to know of the cosmos, the more there is to wonder at. The Fathers saw a few thousand stars; we now count galaxies by the billions. Their praise still fits, and it has grown.</p>
 <p><a class="btn-3d" id="continue" href="{rows[0][0]}.html">Start: {html.escape(rows[0][1])}</a> <span class="progress" id="progress" aria-live="polite"></span></p>
 <section aria-labelledby="how"><h2 id="how">How each meditation works</h2>
  <ol><li><b>Look</b>: the green button opens the explorer at the view. A gold “Back to meditation” button brings you back.</li>
  <li><b>What we see</b>: a few plain sentences of science, with how we know it and what we don't know yet.</li>
  <li><b>The Word</b>: the passage of Scripture, quoted exactly, with further passages to read.</li>
  <li><b>Reflection</b>: what the passage meant to its first hearers, what the Fathers and monastics saw in it, and what it invites us to see now.</li>
  <li><b>Ponder</b>, a few <b>questions</b> to check your understanding (never scored), and a closing <b>prayer</b>.</li></ol>
  <p>Text is set large and calm for slow reading; the <b>Aa</b> button switches to standard text. Every page can be read aloud.</p>
 </section>
 <section aria-labelledby="voices"><h2 id="voices">Three voices, kept apart</h2>
  <div class="nc-voices"><p><span class="tag data">Measured</span> <span class="tag photo">Photo</span> <span class="tag model">Model</span> Science: what has been measured, and how sure we are. The numbers come from the explorer.</p>
  <p><span class="tag scripture">Scripture</span> The Word of God, quoted exactly from the Revised Standard Version (1 Enoch and Jubilees from R. H. Charles's translations; further passages from Brenton's Septuagint, the King James Apocrypha printed with it, and the American Standard Version).</p>
  <p><span class="tag reflect">Reflection</span> Meditation: the Fathers, the monastics, the Church's prayers, and our own reflection.</p></div>
  <p>Science does not prove God, and these pages never read modern science back into a verse. The heavens do not compel faith; to those who believe, they declare the glory of the One who made them. Where Christians or scholars disagree, the page says so. The pages are written for all Christians, with respect for every visitor.</p>
 </section>''')
    for pn in sorted(parts):
        rs = [r for r in rows if r[2] == pn]
        out.append(f'  <div class="module"><h3>Part {pn}: {html.escape(parts[pn])}</h3><ol>')
        for s, t, p, m in rs:
            out.append(f'   <li><a href="{s}.html" data-slug="{s}"><span class="tick" aria-hidden="true"></span><span class="t">{html.escape(t)}</span><span class="m">{m} min</span></a></li>')
        out.append("  </ol></div>")
    out.append(f''' <section aria-labelledby="canon"><h2 id="canon">Which books</h2>
  <p>The meditations draw on the whole Bible as the Orthodox churches read it, Eastern and Oriental. That includes books such as Wisdom, Sirach, Baruch and the Song of the Three Young Men, which the Orthodox churches count as Scripture. It also includes 1 Enoch and Jubilees, which are in the canon of the Ethiopian and Eritrean Orthodox Tewahedo churches; the epistle of Jude quotes Enoch (Jude 14–15). Each page names the book it quotes. See the <a href="scripture.html">Scripture index</a>.</p>
 </section>
 <section class="sources" aria-labelledby="credits"><h2 id="credits">Credits</h2><ul class="small">
  <li>{RSV}</li>
  <li>“More from Scripture”, Old Testament: <i>The Septuagint Version of the Old Testament</i>, tr. Sir Lancelot C. L. Brenton (London: Samuel Bagster and Sons, 1851). Wisdom, Sirach and Baruch there are the King James Apocrypha, as printed with Brenton’s Septuagint, not Brenton’s own translation. New Testament, and the verses of Jeremiah 33 that the Septuagint lacks: American Standard Version (1901). Texts: <a href="https://ebible.org/eng-Brenton/">ebible.org/eng-Brenton</a> and <a href="https://ebible.org/eng-asv/">ebible.org/eng-asv</a>, public domain.</li>
  <li>1 Enoch and Jubilees: R. H. Charles, <i>The Book of Enoch</i> (London: SPCK, 1917) and <i>The Book of Jubilees</i>, in <i>The Apocrypha and Pseudepigrapha of the Old Testament</i> (Oxford: Clarendon Press, 1913), public domain.</li>
  <li>The Fathers: <i>Nicene and Post-Nicene Fathers</i> and <i>Ante-Nicene Fathers</i>, edited by Philip Schaff, Henry Wace and others (1885–1900), public domain; texts as given on each page.</li>
  <li>Further reading: St Maximus the Confessor, <i>On the Cosmic Mystery of Jesus Christ: Selected Writings</i>, tr. Paul M. Blowers and Robert Louis Wilken (St Vladimir’s Seminary Press, 2003), the classic statement of the theme of these pages: all things hold together in Christ.</li>
  <li>Science and pictures: from Cosmos explorer; full credits in the explorer's Sources dialog and in <a href="https://github.com/fissehab/cosmos-explorer/blob/main/CREDITS.md">CREDITS.md</a>.</li>
 </ul></section>
</main>
''')
    out.append(FOOT)
    open(os.path.join(G, "index.html"), "w", encoding="utf-8").write("\n".join(out))
    # Scripture index
    allq, allr, by = {}, {}, []
    for s, t, p, m in rows:
        if s not in used: continue
        q, r, e = used[s]
        for x in q: allq.setdefault(x, []).append((s, t, ""))
        for x, a in r: allr.setdefault(x, []).append((s, t, a))
        for k in e:   # 1 Enoch and Jubilees (Charles) quoted in the meditation itself
            x = quotes.get(k)
            if x and x.get("kind") == "scripture": allq.setdefault(f'{x["author"]} {x["section"]}', []).append((s, t, ""))
        by.append((s, t, q, r))
    def link(ref): return html.escape(with_greek(ref))
    o = [head("Scripture index · Natural Contemplation", "Every passage of Scripture quoted or cited in the Natural Contemplation meditations.", "scripture")]
    o.append(' <main id="main" class="lesson">\n <p class="kicker">Reference</p>\n <h1>Scripture index</h1>\n <p>Every passage of Scripture given in the meditations, in the order of the Bible, with the meditations that give it. Passages in bold are quoted in a meditation itself (from the Revised Standard Version); the others are given in full in a meditation’s “More from Scripture” section. Those come from Brenton’s Septuagint (1851), the King James Apocrypha printed with it (Wisdom, Sirach and Baruch) and the American Standard Version (1901); 1 Enoch and Jubilees from R. H. Charles (1917 and 1913).</p>\n <p>Numbers follow the RSV; the Greek numbers stand in brackets where they differ. In the Greek, most psalms are one number lower, and verses are often one higher. The Greek calls 1 and 2 Kings the third and fourth books of Kingdoms.</p>')
    allrefs = sorted(set(allq) | set(allr), key=book_key)
    cur = None
    for ref in allrefs:
        b = book_of(ref)
        if b != cur:
            if cur: o.append("  </ul>")
            o.append(f'  <h2>{html.escape(b)}</h2><ul class="srefs">'); cur = b
        ms = allq.get(ref, []) + allr.get(ref, [])
        seen = []; [seen.append(x) for x in ms if x not in seen]
        txt = f"<b>{link(ref)}</b>" if ref in allq else link(ref)
        o.append(f'   <li>{txt}: ' + ", ".join(f'<a href="{s}.html{a}">{html.escape(t)}</a>' for s, t, a in seen) + "</li>")
    if cur: o.append("  </ul>")
    o.append(f' <section class="sources"><h2>Notice</h2><p class="small">{RSV}</p></section>\n </main>')
    o.append(FOOT)
    open(os.path.join(G, "scripture.html"), "w", encoding="utf-8").write("\n".join(o))
    print(f"glory/index.html ({len(rows)} meditations), glory/scripture.html ({len(allrefs)} passages from {len(used)} pages)")

if __name__ == "__main__":
    main()
