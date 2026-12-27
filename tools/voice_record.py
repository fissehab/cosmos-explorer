#!/usr/bin/env python3
"""Recorded read-aloud for the course, Natural Contemplation and everything the explorer's Play says: a natural voice instead of the device's speech.

The user's choice (2026-12-23): Kokoro-82M (Apache 2.0, hexgrad/Kokoro-82M) with the voice af_heart, a warm young American woman, at
speed 0.92. Each passage the Listen player reads, and each sentence Play can say, becomes one MP3 in audio/, named by voice.js's key() (a hash of the passage as heard,
with REC, the voice and its settings). A page whose text changes simply falls back to the device's voice for the changed passages
until this tool is run again.

  python3 -m http.server 8000                                   # in the repo root, in another shell
  python3 tools/voice_record.py collect                         # opens every page, writes audio/manifest.json (Python Playwright)
  <kokoro-python> tools/voice_record.py record                  # records every passage not yet in audio/ (about 2x faster than real time on an M-series Mac)
  python3 tools/voice_record.py prune                           # deletes recordings no page uses any more
  python3 tools/voice_record.py redo [regex]                    # deletes recordings to make again: those matching the regex, or with none, those a FIX touches
  python3 tools/voice_record.py keys                            # rewrites audio/keys.json from the files present
  python3 tools/voice_record.py check                           # lists passages with no recording; exit 1 if any

COSMOS_BASE sets the address (default http://localhost:8000). If REC in voice.js changes, change VOICE/SPEED here to match.

Setting up Kokoro (once, outside the repo; nothing of it is committed):
  python3 -m venv kvenv && kvenv/bin/pip install "kokoro>=0.9.4" soundfile
  kvenv/bin/pip uninstall -y spacy-curated-transformers curated-transformers curated-tokenizers   # they break on torch 2.16 and are not needed
  Model files, with curl from https://huggingface.co/hexgrad/Kokoro-82M/resolve/main/ : config.json, kokoro-v1_0.pth, voices/af_heart.pt,
  into a folder named by KOKORO_DIR (default ./kmodel). Needs ffmpeg on the PATH.
"""
import glob, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, "audio")
MAN = os.path.join(AUDIO, "manifest.json")
BASE = os.environ.get("COSMOS_BASE", "http://localhost:8000").rstrip("/") + "/"
VOICE, SPEED, REC = "af_heart", 0.92, "heart-0.92"
KBPS = "48k"


def pages():
    out = []
    for d in ("course", "glory"):
        for f in sorted(glob.glob(os.path.join(ROOT, d, "*.html"))):
            n = os.path.basename(f)
            if n == "scripture.html":  # the Scripture index has no player; the course and Natural Contemplation homes and the glossary do
                continue
            out.append(f"{d}/{n}")
    return out


def collect():
    from playwright.sync_api import sync_playwright
    clips, errs = {}, []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])  # the explorer needs WebGL
        pg = b.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        for path in pages():
            pg.goto(BASE + path, wait_until="load")
            try:
                pg.wait_for_function("window.COURSE&&COURSE.reader&&window.CosmosVoice", timeout=8000)
            except Exception:
                continue  # a page without the player
            rec = pg.evaluate("CosmosVoice.REC")
            if rec != REC:
                sys.exit(f"voice.js has REC={rec!r}, this tool records {REC!r}: change them together")
            # what the player can read: the page as it opens, then with every box open (a lesson's Deeper maths is read once opened)
            # and, on a home page, its "Start:" or "Continue: <title>" button for each lesson or meditation, which follows the reader's progress
            # (set by the pages visited before it in this same browser, so every wording is added here)
            for c in pg.evaluate("""(()=>{const m=new Map(),add=()=>COURSE.reader.clips().forEach(c=>m.set(c.key,c.text));add();
                document.querySelectorAll('details').forEach(x=>x.open=true);document.body.classList.remove('quiet');add();
                const cn=document.getElementById('continue'),L=document.body.dataset.series==='nc'?COURSE.NC:COURSE.LESSONS;if(cn){cn.textContent='Start: '+L[0].title;add();L.forEach(l=>{cn.textContent='Continue: '+l.title;add();});}
                return[...m].map(([key,text])=>({key,text}));})()"""):
                e = clips.setdefault(c["key"], {"text": c["text"], "pages": []})
                if path not in e["pages"]:
                    e["pages"].append(path)
        # the explorer's Play: every sentence it can say (__cosmos.sayings: all option orders, live numbers over dates and ages)
        pg = b.new_page()
        pg.goto(BASE, wait_until="load")
        pg.wait_for_function("window.__cosmos&&__cosmos.ready&&window.CosmosVoice", timeout=60000)
        for c in pg.evaluate("(()=>{const m=new Map();__cosmos.sayings().forEach(t=>CosmosVoice.parts(t).forEach(p=>m.set(p.key,p.text)));return[...m].map(([key,text])=>({key,text}));})()"):
            e = clips.setdefault(c["key"], {"text": c["text"], "pages": []})
            if "index.html" not in e["pages"]:
                e["pages"].append("index.html")
        # the cards: what the speaker on each one reads (__cosmos.cards), one recording per passage
        for c in pg.evaluate("__cosmos.cards().then(A=>A.flatMap(c=>c[2]).map(t=>({key:CosmosVoice.key(t),text:CosmosVoice.ear(t)})))"):
            e = clips.setdefault(c["key"], {"text": c["text"], "pages": []})
            if "cards" not in e["pages"]:
                e["pages"].append("cards")
        b.close()
    if errs:
        print("page errors:", *errs, sep="\n  ")
    os.makedirs(AUDIO, exist_ok=True)
    json.dump({"rec": REC, "voice": "Kokoro-82M " + VOICE, "speed": SPEED, "clips": dict(sorted(clips.items()))},
              open(MAN, "w"), ensure_ascii=False, indent=0)
    words = sum(len(c["text"].split()) for c in clips.values())
    print(f"{len(clips)} passages from {len(pages())} pages, {words} words (about {words / 150 / 60:.1f} h); missing: {len(missing(clips))}")


def missing(clips):
    return [k for k in clips if not os.path.exists(os.path.join(AUDIO, k + ".mp3"))]


def load():
    m = json.load(open(MAN))
    if m.get("rec") != REC:
        sys.exit("manifest is for another voice: run collect again")
    return m["clips"]


# Words spelt alike but said two ways, where Kokoro guesses wrong in context (checked one by one, 2026-12-23: every "read", "lives",
# "close", "use", "learned" and "blessed" in the recorded text). Each pattern's group 1 is the word; it is given its sounds with
# Kokoro's [word](/phonemes/) markup. The keys do not change: after adding a fix, run "redo <regex>" and then "record".
FIX = [
    (r"\b(?:and|More,|card,|you|Specialists|churches|Churches also|NET Bible|people) (read)\b(?! on \d)", "ɹˈid"),   # "Open Mercury and read", "Guess before you read"
    (r"\b[Ww]e (read) (?:it from|them all|the story)", "ɹˈid"),                                           # "we read it from many stars"
    (r"\bfirst one (read)\b", "ɹˈɛd"),
    (r"\b(Read) on \d{1,2} [A-Z][a-z]{2} \d{4}", "ɹˈɛd"),                                                # a card "Read on 22 Dec 2026"
    (r"\bknown (lives)\b", "lˈɪvz"),                                                                       # "everyone you have ever known lives on this ball"
    (r"\bin (close)\b", "klˈOs"),                                                                          # "its moons crowd in close"
    (r"\ball (use)\b", "jˈuz"),                                                                            # "Basil and Origen all use"
    (r"\b(?:were|their|and|the|of) (learned)\b(?! from| the| astronomy| the art)", "lˈɜɹnɪd"),           # "the Magi were learned men"
    (r"(?:^|[“\"] ?|\. |called |the )([Bb]lessed)\b(?= are| be| Augustine| and only)", "blˈɛsɪd"),          # "Blessed are you"
    # Greek θεωρία φυσική, as the Orthodox Church says it today (Wiktionary: /θe.oˈri.a/, /fi.siˈci/), not "FIZZ-ike" (user, 2026-12-25)
    (r"\b(physike)\b", "fˌisikˈi"),                                                                       # "theoria physike": fee-see-KEE
    (r"\b(theoria)\b", "θɛˌOɹˈiə"),                                                                       # theh-oh-REE-uh
]

# Names of stars, moons and people that Kokoro guesses wrong (heard as phonemes, 2026-12-27, when the cards were recorded)
NAMES = {
    "Thebe": "θˈibi", "Telesto": "təlˈɛstO", "Helene": "həlˈini", "Iapetus": "IˈæpɪTəs", "Makemake": "mˌɑkAmˈɑkA",
    "Haumea": "hWmˈAə", "Dimorphos": "dImˈɔɹfəs", "Didymos": "dˈɪdɪməs", "Itokawa": "ˌiTOkˈɑwə", "Hygiea": "hIʤˈiə",
    "Chariklo": "kəɹˈɪklO", "Alphecca": "ælfˈɛkə", "Mizar": "mˈIzɑɹ", "Dubhe": "dˈʌbi", "Kochab": "kˈOkæb",
    "Alphard": "ˈælfɑɹd", "Mirach": "mˈIɹæk", "Almach": "ˈælmæk", "Alcyone": "ælsˈIəni", "Merope": "mˈɛɹəpi",
    "Taygeta": "tAˈɪʤɪtə", "Pleione": "plˈIəni", "Celaeno": "səlˈinO", "Asterope": "æstˈɛɹəpi", "Bootes": "bOˈOtiz",
    "Ophiuchus": "ˌOfiˈukəs", "Ophiuchi": "ˌOfiˈukI", "Enif": "ˈɛnɪf", "Albireo": "ælbˈɪɹiO", "Algieba": "ælʤˈibə",
    "Thuban": "θˈubæn", "Meissa": "mˈIsə", "Yed": "jˈɛd", "Dschubba": "ʤˈʌbə", "Tawhirimatea": "tˌɑfɪɹimɑtˈAə",
    "Matariki": "mˌɑtɑɹˈiki", "Dinkinesh": "dˌɪŋkɪnˈɛʃ", "Kunitzsch": "kˈunɪʧ", "Hesiod": "hˈisiəd", "Aratus": "əɹˈATəs",
    "Hyginus": "hɪʤˈInəs", "Ouranos": "ˈʊɹənɑs", "Subaru": "sˈubəɹu",
}
FIX += [(rf"\b({n})\b", ph) for n, ph in NAMES.items()]


def fixed(t):
    for pat, ph in FIX:
        t = re.sub(pat, lambda m: m.group(0)[:m.start(1) - m.start(0)] + f"[{m.group(1)}](/{ph}/)" + m.group(0)[m.end(1) - m.start(0):], t)
    return t


def redo():
    """Deletes the recordings whose text matches a regex (or, with none, any FIX), so "record" makes them again."""
    pat = sys.argv[2] if len(sys.argv) > 2 else None
    n = 0
    for k, c in load().items():
        hit = re.search(pat, c["text"]) if pat else fixed(c["text"]) != c["text"]
        f = os.path.join(AUDIO, k + ".mp3")
        if hit and os.path.exists(f):
            os.unlink(f)
            n += 1
    print(f"{n} recordings to make again: run record")


def pieces(t, most=200):
    """Kokoro speeds up on long inputs (passages over about 400 characters came out 15-20% faster), so it gets a few sentences at a time."""
    out, cur = [], ""
    for p in re.split(r"(?<=[.!?;:])\s+(?=[A-Z\"'(“‘])", t):
        if cur and len(cur) + len(p) > most:
            out.append(cur)
            cur = p
        else:
            cur = (cur + " " + p).strip()
    if cur:
        out.append(cur)
    return "\n".join(out)


def record():
    import numpy as np, soundfile as sf, torch
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    from kokoro import KModel, KPipeline
    kd = os.environ.get("KOKORO_DIR", "kmodel")
    clips = load()
    todo = missing(clips)
    only = os.environ.get("ONLY_PAGE")  # e.g. index.html: record one page's passages, beside another run
    if only:
        todo = [k for k in todo if only in clips[k]["pages"]]
    shard = os.environ.get("SHARD")  # e.g. 0/4: one of four runs side by side (finish with "keys")
    if shard:
        i, n = map(int, shard.split("/"))
        todo = todo[i::n]
    print(f"{len(todo)} of {len(clips)} passages to record")
    if not todo:
        return
    model = KModel(repo_id="hexgrad/Kokoro-82M", config=f"{kd}/config.json", model=f"{kd}/kokoro-v1_0.pth").eval()
    pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M", model=model)
    voice = f"{kd}/voices/{VOICE}.pt"
    gap = np.zeros(int(24000 * 0.18), dtype=np.float32)  # a short breath between sentences Kokoro reads as separate pieces
    done = 0
    for k in todo:
        parts = []
        with torch.no_grad():
            for _, _, a in pipe(pieces(fixed(clips[k]["text"])), voice=voice, speed=SPEED, split_pattern=r"\n+"):
                if a is not None:
                    parts += [a.numpy().astype(np.float32), gap]
        if not parts:
            print("  nothing spoken for", k, repr(clips[k]["text"][:60]))
            continue
        audio = np.concatenate(parts[:-1])
        tail = np.zeros(int(24000 * 0.35), dtype=np.float32)  # the pause after a passage
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
            sf.write(t.name, np.concatenate([audio, tail]), 24000)
        out = os.path.join(AUDIO, k + ".mp3")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", t.name, "-ac", "1", "-ar", "24000", "-b:a", KBPS, out + ".part.mp3"], check=True)
        os.replace(out + ".part.mp3", out)
        os.unlink(t.name)
        done += 1
        if done % 50 == 0:
            keys()
            print(f"  {done}/{len(todo)}", flush=True)
    keys()
    print(f"recorded {done}")


def keys():
    """audio/keys.json: the passages recorded, which the pages fetch once so they never ask for a file that is not there."""
    have = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(AUDIO, "*.mp3")) if not f.endswith(".part.mp3"))
    json.dump(have, open(os.path.join(AUDIO, "keys.json"), "w"), separators=(",", ":"))


def prune():
    keep = set(load())
    gone = [f for f in glob.glob(os.path.join(AUDIO, "*.mp3")) if os.path.basename(f)[:-4] not in keep]
    for f in gone:
        os.unlink(f)
    keys()
    print(f"removed {len(gone)} unused recordings")


def check():
    clips = load()
    miss = missing(clips)
    size = sum(os.path.getsize(f) for f in glob.glob(os.path.join(AUDIO, "*.mp3")))
    print(f"{len(clips) - len(miss)} of {len(clips)} passages recorded, {size / 1e6:.1f} MB")
    for k in miss[:20]:
        print("  missing:", clips[k]["pages"][0], repr(clips[k]["text"][:70]))
    sys.exit(1 if miss else 0)


if __name__ == "__main__":
    {"collect": collect, "record": record, "prune": prune, "check": check, "keys": keys, "redo": redo}[sys.argv[1] if len(sys.argv) > 1 else "check"]()
