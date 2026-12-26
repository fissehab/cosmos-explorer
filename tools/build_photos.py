"""Photographs and short films shown from the cards (the "Photographs" row), Pictures and Search: builds tex/photo/ and data/photos.json.

  python3 tools/build_photos.py <folder with the originals> [ids…]   # pictures, thumbnails, films, data/photos.json
  python3 tools/build_photos.py --data                                # data/photos.json only (after editing a text)
  python3 tools/build_photos.py --credits                             # prints the CREDITS.md section
Originals: <source id>.jpg from the page named in each entry; films as named in `src` there (downloaded by hand). Needs Pillow and ffmpeg.
Captions: kilometers, never light-years (the user, 2026-12-26). `on` = "level:id or name". `spot` = [x, y] in parts of the picture: a ring.
"""
import json, os, subprocess, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "tex", "photo")
N = "NASA image, not copyrighted in the US"
CC = "CC BY 4.0"
NP = "https://images.nasa.gov/details/"
SSI = "NASA/JPL-Caltech/Space Science Institute"
EOL = "https://eol.jsc.nasa.gov/BeyondThePhotography/CrewEarthObservationsVideos/"
EOLC = "Video courtesy of the Earth Science and Remote Sensing Unit, NASA Johnson Space Center"
PH, FC = ["photo", "Photo"], "False colour"
P = [
 dict(id="earthset", src="art002e009288", name="Earthset", on=["1:moon", "1:earth"], tag=PH, alt="A bright blue and white crescent Earth sinking behind the brown, cratered edge of the Moon.",
      line="Our home sinks behind the edge of the Moon. The Artemis II crew took this picture through their window on 6 April 2026.", words="artemis|earth set|moon", credit="NASA", lic=N, page=NP + "art002e009288", c=[.45, .5]),
 dict(id="earthrise", src="as08-14-2383", name="Earthrise", on=["1:earth", "1:moon"], tag=PH, alt="Half of the blue Earth shining in black space above the grey surface of the Moon.",
      line="Earth above the Moon, photographed by the crew of Apollo 8 on Christmas Eve, 1968.", words="apollo 8|earth rise|christmas eve", credit="NASA", lic=N, page=NP + "as08-14-2383", c=[.56, .52], tz=.62),
 dict(id="blue-marble", src="as17-148-22727", name="The Blue Marble", on=["1:earth"], tag=PH, alt="The whole Earth, fully lit: Africa and Arabia at the top, white clouds, blue sea and icy Antarctica below.",
      line="The whole Earth in sunlight, seen by the crew of Apollo 17 in 1972. Africa and Arabia are near the top.", words="apollo 17|africa|ethiopia|eritrea|whole earth", credit="NASA", lic=N, page=NP + "as17-148-22727", c=[.5, .5]),
 dict(id="holy-land", src="s115e07595", name="The Holy Land from space", short="The Holy Land", on=["1:earth"], tag=PH, alt="A wide view from orbit: brown desert, the triangle of Sinai at the top, the small blue Dead Sea, and the Mediterranean on the right.",
      line="Sinai, the Dead Sea, the Jordan valley and the Sea of Galilee in one view.", note="South is at the top, as the astronauts saw it. The Mediterranean Sea is on the right.", words="jerusalem|bethlehem|israel|sinai|jordan|galilee|dead sea|egypt|bible lands", credit="NASA", lic=N, page=NP + "s115e07595", c=[.4, .4]),
 dict(id="man-on-moon", src="as11-40-5903", name="A man on the Moon", on=["1:moon", "1:apollo11"], tag=PH, alt="An astronaut in a white suit standing on grey dust, with the photographer reflected in his gold visor.",
      line="Buzz Aldrin walks on the Moon in July 1969. Neil Armstrong took the picture.", words="apollo 11|astronaut|armstrong|aldrin|moon landing", credit="NASA", lic=N, page=NP + "as11-40-5903", crop=[.035, 0, .965, 1], c=[.52, .3]),
 dict(id="sun-storm", src="GSFC_20171208_Archive_e001660", name="A storm leaves the Sun", on=["1:sun"], tag=["data", "Ultraviolet, false colour"], alt="A huge glowing arm of orange gas leaping from the edge of the Sun, with a tiny Earth beside it for size.",
      line="A huge arm of glowing gas leaps from the Sun, on 31 August 2012. It left at more than 1,400 kilometers every second.", note="The small Earth was added to show the size. It was not really that close. The orange colour stands for ultraviolet light.", words="solar storm|solar flare|eruption|sun fire", credit="NASA/GSFC/SDO", lic=N, page=NP + "GSFC_20171208_Archive_e001660", c=[.4, .5]),
 dict(id="sun-crown", src="eso1912z", name="The Sun's crown", on=["1:sun", "1:moon"], tag=PH, alt="The black disc of the Moon in front of the Sun, with fine silver threads of light spreading out all around it.",
      line="When the Moon hides the Sun, its silver crown appears. This is the total eclipse of 2 July 2019, seen from Chile.", note="Many exposures were joined to show the fine threads. To the eye the glow is softer.", words="solar eclipse|corona|eclipse", credit="P. Horálek/ESO", lic=CC, page="https://www.eso.org/public/images/eso1912z/", c=[.5, .5], max=1600),
 dict(id="mars-sunset", src="PIA19400", name="A blue sunset on Mars", short="Blue sunset on Mars", on=["1:mars"], tag=PH, alt="A small white Sun setting behind dark hills, with a blue glow in a grey sky.",
      line="On Mars, the sky around the setting Sun turns blue. The Curiosity rover saw this on 15 April 2015.", note="Fine dust in the air lets blue light through more easily.", words="mars sunset|curiosity", credit="NASA/JPL-Caltech/MSSS/Texas A&M Univ.", lic=N, page=NP + "PIA19400", c=[.4, .6]),
 dict(id="mars-selfie", src="PIA24542", name="A robot's selfie on Mars", short="A selfie on Mars", on=["1:mars"], tag=PH, alt="The Perseverance rover on brown, stony ground, looking at the camera, with a very small helicopter behind it.",
      line="The Perseverance rover takes its own picture on 6 April 2021. Its little helicopter, Ingenuity, stands behind it.", note="62 pictures were joined to make this one.", words="perseverance|rover|robot|helicopter|ingenuity", credit="NASA/JPL-Caltech/MSSS", lic=N, page=NP + "PIA24542", c=[.72, .5]),
 dict(id="jupiter-south", src="PIA21641", name="Jupiter from below", on=["1:jupiter", "1:juno"], tag=["photo", "Photo, colours strengthened"], alt="Jupiter seen from under its south pole: a blue centre crowded with round storms, inside cream and brown bands.",
      line="From below, striped Jupiter becomes a blue whirlpool of storms. Some of them are 1,000 kilometers wide.", note="Pictures from three passes of the Juno spacecraft were joined, so nobody could see it all at once.", words="jupiter storms|juno|south pole", credit="NASA/JPL-Caltech/SwRI/MSSS/Betsy Asher Hall/Gervasio Robles", lic=N, page=NP + "PIA21641", c=[.5, .5]),
 dict(id="io-jupiter", src="PIA02879", name="Io and giant Jupiter", on=["1:io", "1:jupiter"], tag=PH, alt="A small brown moon in front of the huge striped clouds of Jupiter.",
      line="The moon Io looks like a marble in front of Jupiter. Io is a little bigger than our own Moon.", note="They are not touching. Io is about 350,000 kilometers above the clouds.", words="jupiter moon", credit="NASA/JPL/University of Arizona", lic=N, page=NP + "PIA02879", c=[.3, .45]),
 dict(id="earth-smiled", src="PIA17172", name="The day the Earth smiled", on=["1:saturn", "1:earth"], tag=PH, alt="Saturn from behind, dark, with sunlight glowing through its wide golden and blue rings.",
      line="Saturn hides the Sun, and its rings glow. The Cassini spacecraft took this on 19 July 2013. Our Earth is in the picture too.", words="saturn rings|cassini|earth from saturn", credit="NASA/JPL-Caltech/SSI", lic=N, page=NP + "PIA17172", c=[.5, .5],
      near=dict(src="PIA17171", btn="Find the Earth", ring="Earth", spot=[610 / 838, 496 / 958], alt="A blue dot below the bright rings of Saturn: the Earth.", line="The blue dot is the Earth, 1.44 billion kilometers away. Everyone alive that day is in it.", credit=SSI)),
 dict(id="saturn-storm", src="PIA12826", name="Saturn's great storm", on=["1:saturn"], tag=PH, alt="Golden Saturn with a long white storm curling around its northern half.",
      line="A white storm grew until it circled the whole planet and met its own tail. The Cassini spacecraft saw it in 2011.", words="saturn storm|cassini", credit=SSI, lic=N, page=NP + "PIA12826", c=[.5, .45]),
 dict(id="titan-dione", src="PIA14910", name="Two moons and Saturn", on=["1:titan", "1:dione", "1:saturn"], tag=PH, alt="A large hazy orange moon and a small white one in front of golden Saturn and its thin rings.",
      line="Orange Titan and little white Dione pass in front of golden Saturn.", words="titan|dione|saturn moons|cassini", credit=SSI, lic=N, page=NP + "PIA14910", c=[.55, .5]),
 dict(id="enceladus-jets", src="PIA11688", name="Fountains of Enceladus", on=["1:enceladus"], tag=PH, alt="The bright, icy edge of a dark moon, with pale fountains rising from it into space.",
      line="A small moon of Saturn sprays water ice into space.", note="A black and white picture, by the Cassini spacecraft.", words="ice fountains|geysers|jets|cassini", credit="NASA/JPL/Space Science Institute", lic=N, page=NP + "PIA11688", c=[.55, .6]),
 dict(id="pluto-mountains", src="PIA19947", name="Ice mountains on Pluto", on=["1:pluto", "1:newhorizons"], tag=PH, alt="Rough mountains and a smooth plain in low sunlight on Pluto, with thin layers of haze above the horizon.",
      line="Low sunlight on mountains of ice, up to 3,500 meters high. Thin layers of haze float above them.", note="A black and white picture, taken by the New Horizons spacecraft on 14 July 2015.", words="pluto mountains|new horizons", credit="NASA/Johns Hopkins University Applied Physics Laboratory/Southwest Research Institute", lic=N, page=NP + "PIA19947", c=[.35, .6]),
 dict(id="great-comet", src="mc_naught34", name="The great comet of 2007", short="The great comet", on=["1:halley"], tag=PH, alt="A bright comet low over the sea at dusk, with a huge feathered tail fanning across the stars.",
      line="Comet McNaught spreads its tail above the Pacific Ocean, in January 2007.", note="This is not Halley's Comet. It is another great comet, seen from Chile.", words="comet|mcnaught|comet tail", credit="S. Deiries/ESO", lic=CC, page="https://www.eso.org/public/images/mc_naught34/", c=[.4, .55], max=1600),
 dict(id="pale-blue-dot", src="PIA23645", name="Pale Blue Dot", on=["1:voyager1", "1:earth"], tag=PH, alt="Dark blue-grey space crossed by a pale beam of light. Inside the beam is one tiny bright dot: the Earth.",
      line="The tiny dot is the Earth. Voyager 1 took this in February 1990, from more than 6 billion kilometers away.", note="The beam is sunlight scattered inside the camera. NASA cleaned up the picture again in 2020.", words="voyager|small earth|dot", credit="NASA/JPL-Caltech", lic=N, page=NP + "PIA23645", c=[1141 / 1920, 986 / 1899], spot=[1141 / 1920, 986 / 1899], ring="Earth", zoom=7, btn="Closer look", tz=.09),
 dict(id="eta-carinae", src="heic1912a", name="Eta Carinae", on=["3:Eta Carinae"], tag=["photo", "Photo, false colour"], alt="Two round white and violet clouds, like a pair of balloons, inside ragged red and blue gas.",
      line="A giant star threw out two great clouds of gas and dust. It is about 71,000 trillion kilometers away.", note="Hubble took it in visible and ultraviolet light. The colours stand for different gases.", words="exploding star|homunculus|hubble", credit="NASA, ESA, N. Smith (University of Arizona, Tucson), and J. Morse (BoldlyGo Institute, New York)", lic=CC, page="https://esahubble.org/images/heic1912a/", c=[.5, .5]),
 dict(id="smile", src="GSFC_20171208_Archive_e000791", name="A smile in deep space", on=["6:Smiling lens (SDSS J1038+4849)"], tag=PH, alt="Two yellow galaxies like eyes, a small one like a nose, and curved blue arcs like a smile.",
      line="Two galaxies look like eyes. The smile is the light of galaxies far behind them, bent by gravity.", note="The bending is real. The face is only chance.", words="smiley|smiling|happy face|gravity|lens|hubble", credit="NASA & ESA. Acknowledgement: Judy Schmidt (geckzilla.org)", lic="CC BY 4.0", page="https://esahubble.org/images/potw1506a/", c=[.52, .5]),
 dict(id="nile-night", film=("eolv/129.mp4", 12.5, 10.5, "crop=1008:680:8:60,fps=24", 720), at=4.5, name="The Nile by night", on=["1:earth", "1:iss"], tag=["photo", "Real photos, played as a film"], alt="City lights at night from space: the river Nile is a bright golden thread that opens into its delta.",
      line="Fly over the Nile by night. The river is a thread of light, then comes its delta, then the coast of the Holy Land.", words="nile|egypt|night lights|city lights|holy land|space station", credit=EOLC, lic=N, page=EOL),
 dict(id="southern-lights", film=("eolv/132.mp4", 5, 14, "crop=1024:680:0:44,fps=24", 720), at=6, name="Over the southern lights", on=["1:earth", "1:iss"], tag=["photo", "Real photos, played as a film"], alt="Green and red curtains of light rippling over the dark Earth, seen from the Space Station.",
      line="Green and red curtains of light ripple below the Space Station.", note="It plays much faster than life.", words="aurora|northern lights|southern lights|space station", credit=EOLC, lic=N, page=EOL),
 dict(id="moon-crosses", film=("src/epic.mov", 2, 16, "crop=1000:1000:394:76,fps=15", 720), at=6, name="The Moon passes Earth", on=["1:moon", "1:earth"], tag=["photo", "Real photos, played as a film"], alt="The grey far side of the Moon moving across the bright blue Earth.",
      line="The far side of the Moon crosses the sunlit Earth. We never see this side from home.", note="Photographed by the DSCOVR spacecraft from about 1.6 million kilometers away, in July 2015.", words="far side|dark side|dscovr", credit="NASA/NOAA", lic=N, page="https://svs.gsfc.nasa.gov/11971"),
 dict(id="mars-landing", film=("src/percyL.mp4", 171.6, 9.5, "crop=692:518:142:557,fps=30", 692), at=2, name="Landing on Mars", on=["1:mars"], tag=["photo", "Real video"], alt="Looking down at the Perseverance rover as it hangs from cables above the dusty ground of Mars.",
      line="A real rover is lowered to the ground of Mars on cables, on 18 February 2021.", words="perseverance|rover|robot|mars landing", credit="NASA/JPL-Caltech", lic=N, page=NP + "JPL-20210222-M2020f-0001-Perseverance%20Rover%E2%80%99s%20Descent%20and%20Touchdown%20on%20Mars"),
]


def save(im, name, q=80):
    f = os.path.join(OUT, name + ".webp")
    im.save(f, "WEBP", quality=q, method=6)
    return im.size


def thumb(im, name, c, z=1):
    w, h = im.size
    s = int(min(w, h) * z)
    x, y = (min(max(0, int(c[i] * d - s / 2)), d - s) for i, d in enumerate((w, h)))
    from PIL import Image
    save(im.crop((x, y, x + s, y + s)).resize((240, 240), Image.LANCZOS), "t/" + name, 78)


def make(e, src):
    from PIL import Image
    os.makedirs(os.path.join(OUT, "t"), exist_ok=True)
    if "film" in e:
        f, ss, t, vf, big = e["film"]
        f = os.path.join(src, "films", f)
        for w, crf in ((big, 25), (480, 27)):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(t), "-i", f, "-an", "-vf", f"{vf},scale={w}:-2:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", str(crf), "-preset", "slow", "-profile:v", "high",
                            "-movflags", "+faststart", os.path.join(OUT, f"{e['id']}-{'l' if w == big else 's'}.mp4")], check=True)
        png = os.path.join(src, e["id"] + "-poster.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(e["at"]), "-i", os.path.join(OUT, e["id"] + "-l.mp4"), "-frames:v", "1", "-update", "1", png], check=True)
        im = Image.open(png).convert("RGB")
        save(im, e["id"])
        return thumb(im, e["id"], e.get("c", [.5, .5]))
    im = Image.open(os.path.join(src, e["src"] + ".jpg")).convert("RGB")
    if "crop" in e:
        w, h = im.size
        im = im.crop(tuple(int(v * d) for v, d in zip(e["crop"], (w, h, w, h))))
    m = e.get("max", 1920)
    if max(im.size) > m:
        im.thumbnail((m, m), Image.LANCZOS)
    save(im, e["id"])
    thumb(im, e["id"], e["c"], e.get("tz", 1))
    if e["id"] == "pale-blue-dot":   # the close-up on the meditation nc-06
        x, y = (int(v * d) for v, d in zip(e["spot"], im.size))
        save(im.crop((x - 110, y - 110, x + 110, y + 110)).resize((660, 660), Image.LANCZOS), e["id"] + "-near", 82)
    if "near" in e:
        save(Image.open(os.path.join(src, e["near"]["src"] + ".jpg")).convert("RGB"), e["id"] + "-near", 85)


def data():
    from PIL import Image
    out = []
    for e in P:
        d = {k: e[k] for k in ("id", "name", "short", "on", "tag", "alt", "line", "note", "words", "credit", "lic", "page", "ring", "zoom", "btn") if k in e}
        d["w"], d["h"] = Image.open(os.path.join(OUT, e["id"] + ".webp")).size
        if "spot" in e:
            d["spot"] = [round(v, 4) for v in e["spot"]]
        if "film" in e:
            d["film"] = [round(os.path.getsize(os.path.join(OUT, f"{e['id']}-{k}.mp4")) / 1e6, 1) for k in "sl"]
        if "near" in e:
            n = dict(e["near"])
            n.pop("src")
            n["w"], n["h"] = Image.open(os.path.join(OUT, e["id"] + "-near.webp")).size
            n["spot"] = [round(v, 4) for v in n["spot"]]
            d["near"] = n
        out.append(d)
    json.dump(out, open(os.path.join(ROOT, "data", "photos.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    tot = sum(os.path.getsize(os.path.join(p, f)) for p, _, fs in os.walk(OUT) for f in fs)
    print(len(out), "items,", round(tot / 1e6, 1), "MB in tex/photo")


def credits():
    print("## Photographs and films on the cards (`tex/photo/`, built by `tools/build_photos.py`)\n\nResized, and cropped where noted; films cut, cropped and without sound. NASA's name does not mean NASA endorses this site.\n")
    for e in P:
        x = " Second picture: PIA17171, " + e["near"]["credit"] + " (" + NP + "PIA17171)." if "near" in e else ""
        print(f"- {e['name']}{' (film)' if 'film' in e else ''}: {e['credit']}. {e['lic']}. {e['page']}.{' Edges trimmed.' if 'crop' in e else ''}{x}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--credits"]:
        credits()
    else:
        if a and a != ["--data"]:
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(4) as T:
                list(T.map(lambda e: make(e, a[0]), [e for e in P if len(a) < 2 or e["id"] in a[1:]]))
        data()
