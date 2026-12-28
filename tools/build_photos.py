"""Photographs and short films shown from the cards (the "Photographs" row), Pictures and Search: builds tex/photo/ and data/photos.json.

  python3 tools/build_photos.py <folder with the originals> [ids…]   # pictures, thumbnails, films, data/photos.json
  python3 tools/build_photos.py --data                                # data/photos.json only (after editing a text)
  python3 tools/build_photos.py --credits                             # prints the CREDITS.md section
Originals: <source id>.jpg from the page named in each entry; films as named in `src` there (downloaded by hand). Needs Pillow and ffmpeg.
Captions: kilometers, never light-years (the user, 2026-12-26). `on` = "level:id or name". `spot` = [x, y] in parts of the picture: a ring.
Second set (2026-12-28, Fish's ruling in media/media-review-2026-12-28/): originals and ready-cut films (`cut`) are in its wave1-files/. `lines` = the figure's lines over a
photograph (Orion: the app's own lines, from data/figures.json, placed by fitting 7 bright stars and then all 19). `pageonly` = shown on that page only, never on a card.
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
PH = ["photo", "Photo"]
ART, G2 = ["illus", "Artist's picture"], "2026-12-28"
P = [
 dict(id="earthset", src="art002e009288", name="Earthset", on=["1:moon", "1:earth"], tag=PH, alt="A bright blue and white crescent Earth sinking behind the brown, cratered edge of the Moon.",
      line="Our home sinks behind the edge of the Moon. The Artemis II crew took this picture through their window on 6 April 2026.", words="artemis|earth set|moon", credit="NASA", lic=N, page=NP + "art002e009288", c=[.45, .5]),
 dict(id="earthrise", src="as08-14-2383", name="Earthrise", on=["1:earth", "1:moon"], tag=PH, alt="Half of the blue Earth shining in black space above the grey surface of the Moon.",
      line="Earth above the Moon, photographed by the crew of Apollo 8 on Christmas Eve, 1968.", words="apollo 8|earth rise|christmas eve", credit="NASA", lic=N, page=NP + "as08-14-2383", c=[.56, .52], tz=.62),
 dict(id="blue-marble", src="as17-148-22727", name="The Blue Marble", on=["1:earth"], tag=PH, alt="The whole Earth, fully lit: Africa and Arabia at the top, white clouds, blue sea and icy Antarctica below.",
      line="The whole Earth in sunlight, seen by the crew of Apollo 17 in 1972. Africa and Arabia are near the top.", words="apollo 17|africa|ethiopia|eritrea|whole earth", credit="NASA", lic=N, page=NP + "as17-148-22727", c=[.5, .5]),
 dict(id="holy-land", src="s115e07595", name="The Holy Land from space", short="The Holy Land", on=["1:earth"], tag=PH, alt="A wide view from orbit: brown desert, the triangle of Sinai at the top, the small blue Dead Sea, and the Mediterranean on the right.",
      line="Sinai, the Dead Sea, the Jordan valley and the Sea of Galilee in one view.", note="South is at the top, as the astronauts saw it. The Mediterranean Sea is on the right.", words="jerusalem|bethlehem|israel|sinai|jordan|galilee|dead sea|egypt|bible lands", credit="NASA", lic=N, page=NP + "s115e07595", c=[.4, .4]),
 dict(id="ethiopia-eritrea-red-sea", got=G2, src="ethiopia-eritrea-red-sea", name="Ethiopia, Eritrea and the Red Sea", short="Ethiopia and Eritrea", on=["1:earth"], tag=PH, alt="The curved edge of the Earth against black space: the Horn of Africa in brown and green, the dark blue Red Sea, and the desert of Arabia.",
      line="The Horn of Africa and Arabia shine on the edge of the Earth. The dark blue line between them is the Red Sea.", note="The crew of Apollo 17 took this picture on the way to the Moon, in December 1972.", words="ethiopia|eritrea|red sea|horn of africa|arabia|yemen|somalia|apollo 17|africa", credit="NASA", lic=N, page=NP + "as17-148-22718", c=[.45, .8]),
 dict(id="looking-back-at-home", got=G2, src="looking-back-at-home", name="Looking back at home", on=["1:earth"], tag=PH, alt="The dark outline of an astronaut's face at a window. Outside is the bright blue Earth.",
      line="On the way to the Moon, astronaut Christina Koch looks back at the whole Earth.", note="Artemis II, April 2026.", words="artemis|astronaut|window|christina koch", credit="NASA", lic=N, page=NP + "art002e008487", c=[.5, .45]),
 dict(id="space-station", got=G2, src="space-station", name="The real Space Station", short="The real Station", on=["1:iss"], tag=PH, alt="The Space Station with its long solar panels, above white clouds and brown land.",
      line="The whole Space Station floats above the Earth. People live and work inside it.", note="Photographed on 8 November 2021 by a crew on their way home.", words="iss|astronaut|station", credit="NASA", lic=N, page=NP + "iss066e081311", c=[.5, .5]),
 dict(id="repairing-hubble", got=G2, src="repairing-hubble", name="Repairing Hubble", on=["1:hubble"], tag=PH, alt="An astronaut on the end of a long robot arm beside the Hubble telescope, with the cloudy Earth behind.",
      line="High above the Earth, two astronauts repair the Hubble telescope, in December 1993.", note="A very wide lens bends the edge of the Earth.", words="astronaut|spacewalk|space walk|telescope", credit="NASA", lic=N, page=NP + "9401028", c=[.55, .5]),
 dict(id="man-on-moon", src="as11-40-5903", name="A man on the Moon", on=["1:moon", "1:apollo11"], tag=PH, alt="An astronaut in a white suit standing on grey dust, with the photographer reflected in his gold visor.",
      line="Buzz Aldrin walks on the Moon in July 1969. Neil Armstrong took the picture.", words="apollo 11|astronaut|armstrong|aldrin|moon landing", credit="NASA", lic=N, page=NP + "as11-40-5903", crop=[.035, 0, .965, 1], c=[.52, .3]),
 dict(id="sun-storm", src="GSFC_20171208_Archive_e001660", name="A storm leaves the Sun", on=["1:sun"], tag=["data", "Ultraviolet, false colour"], alt="A huge glowing arm of orange gas leaping from the edge of the Sun, with a tiny Earth beside it for size.",
      line="A huge arm of glowing gas leaps from the Sun, on 31 August 2012. It left at more than 1,400 kilometers every second.", note="The small Earth was added to show the size. It was not really that close. The orange colour stands for ultraviolet light.", words="solar storm|solar flare|eruption|sun fire", credit="NASA/GSFC/SDO", lic=N, page=NP + "GSFC_20171208_Archive_e001660", c=[.4, .5]),
 dict(id="sun-crown", src="eso1912z", name="The Sun's crown", on=["1:sun", "1:moon"], tag=PH, alt="The black disc of the Moon in front of the Sun, with fine silver threads of light spreading out all around it.",
      line="When the Moon hides the Sun, its silver crown appears. This is the total eclipse of 2 July 2019, seen from Chile.", note="Many exposures were joined to show the fine threads. To the eye the glow is softer.", words="solar eclipse|corona|eclipse", credit="P. Horálek/ESO", lic=CC, page="https://www.eso.org/public/images/eso1912z/", c=[.5, .5], max=1600),
 dict(id="mercury-north-pole", got=G2, src="mercury-north-pole", name="Mercury's north pole", on=["1:mercury"], tag=["photo", "Photo, black and white"], alt="Grey craters on the left half, black space on the right, and a bright arm of the spacecraft.",
      line="Long shadows fill the craters at the top of Mercury. The bright arm is part of the BepiColombo spacecraft.", note="Taken on 8 January 2025. We cropped the edges.", words="mercury|bepicolombo|craters", credit="ESA/BepiColombo/MTM", lic="CC BY-SA 3.0 IGO", page="https://www.esa.int/media/mercury-s-shadowy-north-pole-revealed-by-m-cam-1", c=[.35, .5]),
 dict(id="venus-ground", got=G2, src="venus-ground", name="The real ground of Venus", short="On the ground of Venus", on=["1:venus"], tag=["photo", "Photo, true colour uncertain"], alt="Flat brown stones and dark soil, with the teeth of the lander's edge below and a striped bar.",
      line="Real stones on Venus, seen by the Soviet lander Venera 13 in 1982.", note="The heat there would melt lead. The lander worked for about two hours. This is the right half of the picture.", words="venus|venera|landing|soviet", credit="Venera 13 lander (Soviet Union); image supplied by NASA's NSSDCA", lic="Public domain (NSSDCA)", page="https://nssdc.gsfc.nasa.gov/imgcat/html/object_page/v13_vg261_262.html", c=[.7, .5]),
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
 dict(id="uranus-rings", got=G2, src="uranus-rings", name="Uranus and its rings", on=["1:uranus"], tag=["ir", "Infrared, colours added"], alt="A glowing blue and white ball inside bright oval rings.",
      line="A glowing world inside bright rings. The Webb telescope saw it in 2023.", note="This is infrared light. To our eyes Uranus is a pale, quiet ball.", words="uranus|rings|webb", credit="NASA, ESA, CSA, STScI, J. DePasquale (STScI)", lic=CC, page="https://esawebb.org/images/weic2310a/", c=[.5, .5]),
 dict(id="miranda", got=G2, src="miranda", name="Miranda", on=["1:miranda"], tag=["photo", "Photo, black and white"], alt="A round grey moon with craters, and great patches of grooves and bright ridges.",
      line="A small moon of Uranus that looks broken and put together again.", note="Voyager 2 took these pictures in 1986. No spacecraft has gone back.", words="uranus moon|voyager", credit="NASA/JPL-Caltech", lic=N, page=NP + "PIA18185", c=[.5, .5]),
 dict(id="neptune-triton", got=G2, src="neptune-triton", name="Neptune and Triton", on=["1:neptune", "1:triton"], tag=["ir", "Infrared, colours added"], alt="A pale ball with thin rings, and above it a very bright point with six long rays.",
      line="Neptune has thin rings too. The bright star above it is not a star. It is Neptune's moon Triton.", note="The long rays are made by the telescope, not by Triton.", words="neptune|triton|rings|webb", credit="NASA, ESA, CSA, and STScI", lic=CC, page="https://esawebb.org/images/weic2214a/", c=[.55, .6], tz=.6),
 dict(id="pluto-mountains", src="PIA19947", name="Ice mountains on Pluto", on=["1:pluto", "1:newhorizons"], tag=PH, alt="Rough mountains and a smooth plain in low sunlight on Pluto, with thin layers of haze above the horizon.",
      line="Low sunlight on mountains of ice, up to 3,500 meters high. Thin layers of haze float above them.", note="A black and white picture, taken by the New Horizons spacecraft on 14 July 2015.", words="pluto mountains|new horizons", credit="NASA/Johns Hopkins University Applied Physics Laboratory/Southwest Research Institute", lic=N, page=NP + "PIA19947", c=[.35, .6]),
 dict(id="eris-artist", got=G2, src="eris-artist", name="Eris", on=["1:eris"], tag=ART, alt="A bright white, icy ball in black space, with fine cracks and marks.",
      line="A bright, icy world far beyond Pluto. No one has seen its face. An artist imagined it.", words="dwarf planet|eris|artist", credit="ESO/L. Calçada and Nick Risinger (skysurvey.org)", lic=CC, page="https://www.eso.org/public/images/eso1142a/", c=[.5, .5]),
 dict(id="dinkinesh-selam", got=G2, src="dinkinesh-selam", name="Dinkinesh and Selam", on=["1:lucy"], tag=["photo", "Photo, black and white"], alt="A grey stone shaped like a spinning top, with a much smaller stone beside it.",
      line="A small asteroid with an Ethiopian name, and its tiny moon Selam. Selam means peace.", note="The Lucy spacecraft passed them on 1 November 2023. Dinkinesh is about 800 meters wide. Dinkinesh is the Ethiopian name of the famous Lucy fossil.", words="ethiopia|amharic|asteroid|lucy|dinknesh", credit="NASA/Goddard/SwRI/Johns Hopkins APL/NOIRLab", lic=N, page="https://science.nasa.gov/solar-system/asteroids/dinkinesh/", c=[.5, .5]),
 dict(id="great-comet", src="mc_naught34", name="The great comet of 2007", short="The great comet", on=["1:halley"], tag=PH, alt="A bright comet low over the sea at dusk, with a huge feathered tail fanning across the stars.",
      line="Comet McNaught spreads its tail above the Pacific Ocean, in January 2007.", note="This is not Halley's Comet. It is another great comet, seen from Chile.", words="comet|mcnaught|comet tail", credit="S. Deiries/ESO", lic=CC, page="https://www.eso.org/public/images/mc_naught34/", c=[.4, .55], max=1600),
 dict(id="pale-blue-dot", src="PIA23645", name="Pale Blue Dot", on=["1:voyager1", "1:earth"], tag=PH, alt="Dark blue-grey space crossed by a pale beam of light. Inside the beam is one tiny bright dot: the Earth.",
      line="The tiny dot is the Earth. Voyager 1 took this in February 1990, from more than 6 billion kilometers away.", note="The beam is sunlight scattered inside the camera. NASA cleaned up the picture again in 2020.", words="voyager|small earth|dot", credit="NASA/JPL-Caltech", lic=N, page=NP + "PIA23645", c=[1141 / 1920, 986 / 1899], spot=[1141 / 1920, 986 / 1899], ring="Earth", zoom=7, btn="Closer look", tz=.09),
 dict(id="eta-carinae", src="heic1912a", name="Eta Carinae", on=["3:Eta Carinae"], tag=["photo", "Photo, false colour"], alt="Two round white and violet clouds, like a pair of balloons, inside ragged red and blue gas.",
      line="A giant star threw out two great clouds of gas and dust. It is about 71,000 trillion kilometers away.", note="Hubble took it in visible and ultraviolet light. The colours stand for different gases.", words="exploding star|homunculus|hubble", credit="NASA, ESA, N. Smith (University of Arizona, Tucson), and J. Morse (BoldlyGo Institute, New York)", lic=CC, page="https://esahubble.org/images/heic1912a/", c=[.5, .5]),
 dict(id="smile", src="GSFC_20171208_Archive_e000791", name="A smile in deep space", on=["6:Smiling lens (SDSS J1038+4849)"], tag=PH, alt="Two yellow galaxies like eyes, a small one like a nose, and curved blue arcs like a smile.",
      line="Two galaxies look like eyes. The smile is the light of galaxies far behind them, bent by gravity.", note="The bending is real. The face is only chance.", words="smiley|smiling|happy face|gravity|lens|hubble", credit="NASA & ESA. Acknowledgement: Judy Schmidt (geckzilla.org)", lic="CC BY 4.0", page="https://esahubble.org/images/potw1506a/", c=[.52, .5]),
 dict(id="orion-real-sky", got=G2, src="orion-real-sky", name="Orion in the real sky", on=["2:Orion"], tag=PH, alt="Hundreds of stars. In the middle are three in a short row, with bright stars above and below them.",
      line="The real stars of Orion. Can you find the three stars of the belt? They stand close together in a row.", note="The camera gathers more light than your eyes do, so it shows many more stars.", words="orion|hunter|belt|constellation|betelgeuse|rigel", credit="E. Slawik/NOIRLab/NSF/AURA/M. Zamani", lic=CC, page="https://noirlab.edu/public/images/orion/", c=[.52, .58], tz=.55, max=1400, lines=[[[0.4743, 0.6287], [0.4995, 0.6124]], [[0.4995, 0.6124], [0.5228, 0.5925]], [[0.35, 0.1388], [0.3031, 0.2686]], [[0.3031, 0.2686], [0.3279, 0.2566]], [[0.3279, 0.2566], [0.4019, 0.1363]], [[0.3031, 0.2686], [0.3554, 0.3726]], [[0.3554, 0.3726], [0.3952, 0.4231]], [[0.3952, 0.4231], [0.4743, 0.6287]], [[0.4743, 0.6287], [0.4346, 0.8026]], [[0.4346, 0.8026], [0.6201, 0.7697]], [[0.6201, 0.7697], [0.5228, 0.5925]], [[0.5228, 0.5925], [0.5606, 0.4471]], [[0.5606, 0.4471], [0.506, 0.3682]], [[0.506, 0.3682], [0.3952, 0.4231]], [[0.5606, 0.4471], [0.7552, 0.4312]], [[0.7552, 0.4312], [0.7477, 0.4616]], [[0.7477, 0.4616], [0.7338, 0.5325]], [[0.7338, 0.5325], [0.7075, 0.5483]], [[0.7552, 0.4312], [0.7506, 0.3877]], [[0.7506, 0.3877], [0.7267, 0.3602]], [[0.3279, 0.2566], [0.3554, 0.3726]]]),
 dict(id="proxima-b-sunset-artist", got=G2, src="proxima-b-sunset-artist", name="Sunset on Proxima b", on=["2:Proxima Centauri"], tag=ART, alt="A rocky land under a red evening sky, with a small pale Sun low on the horizon.",
      line="The nearest star after our Sun has a planet. An artist imagined evening there, about 40 trillion kilometers from us.", note="No one has seen this planet. No one knows whether it has air or water.", words="exoplanet|planets of other stars|alien world|artist", credit="ESO/M. Kornmesser", lic=CC, page="https://www.eso.org/public/images/eso1629a/", c=[.35, .5]),
 dict(id="trappist-1f-artist", got=G2, src="trappist-1f-artist", name="Standing on TRAPPIST-1 f", short="On TRAPPIST-1 f", on=["2:TRAPPIST-1"], tag=ART, alt="Cliffs of ice around a dark sea, under an orange sky with a large low sun and small crescent worlds.",
      line="Seven planets circle this small star. An artist imagined ice, a dark sea, and sister worlds in the sky.", note="No one has seen this planet. The sea is only an idea.", words="exoplanet|planets of other stars|alien world|artist", credit="NASA/JPL-Caltech", lic=N, page=NP + "PIA21423", c=[.6, .5]),
 dict(id="year-of-the-earth", got=G2, cut=1, at=6.5, name="A year of the Earth", on=["1:earth"], tag=["photo", "Real photos, one for each month"], alt="The whole round Earth with Africa in the middle. It leans one way and then the other through the year, and the clouds move.",
      line="Twelve real photographs, one a month. The Earth leans to the Sun and back, and the rain clouds move across Africa.", note="December 2023 to November 2024. The lean looks a little larger than it is, because the camera is not exactly between the Earth and the Sun.", words="seasons|year|africa|ethiopia|rain|kiremt|clouds", credit="NASA EPIC Team", lic="Free to reuse with credit (NASA EPIC)", page="https://epic.gsfc.nasa.gov/"),
 dict(id="month-of-the-moon", got=G2, cut=1, at=4, name="One month of the Moon", short="A month of the Moon", on=["1:moon"], tag=["data", "Computer picture from real Moon maps"], alt="The Moon growing from a thin crescent to a full Moon, then shrinking again.",
      line="The Moon grows from new to full, and fades again. This is January 2027.", note="This is how it looks from the northern half of the Earth.", words="phases|crescent|full moon|new moon|month", credit="NASA's Scientific Visualization Studio/Ernie Wright", lic=N, page="https://science.nasa.gov/svs/moon-phase-and-libration-2027/"),
 dict(id="webb-leaves-us", got=G2, cut=1, at=5, name="Webb leaves us", on=["1:jwst", "1:earth"], tag=["photo", "Real video, faster than life"], alt="The shining Webb telescope drifting away into black space above the blue Earth.",
      line="Christmas Day 2021: our last look at the Webb telescope as it drifts away. Below are Somalia, the Gulf of Aden and Yemen.", note="South is at the top.", words="webb|telescope|christmas|launch|somalia|yemen", credit="ESA/Arianespace", lic=CC, page="https://esawebb.org/videos/2110_035_BR_028/"),
 dict(id="saturn-behind-the-fountains", got=G2, cut=1, at=3, name="Saturn behind the fountains", short="Saturn and the fountains", on=["1:enceladus", "1:saturn"], tag=["illus", "Artist's film"], alt="A tall white fountain rising from an icy ground, with Saturn and its rings behind.",
      line="Imagine standing on icy Enceladus. A fountain of water ice shoots up in front of Saturn.", note="No one has stood there. Artists at NASA made this film.", words="enceladus|geyser|ice fountains|artist", credit="NASA's Goddard Space Flight Center/Jenny McElligott, Michael Lentz", lic=N, page="https://science.nasa.gov/svs/enceladus/"),
 dict(id="v838-light-echo", got=G2, cut=1, at=6, name="A flash of light in the dust", short="A flash in the dust", on=["3:V838 Monocerotis light echo"], tag=["photo", "Real Hubble pictures, blended by computer"], alt="Rings of glowing pink and brown dust that seem to grow around a red star.",
      line="In 2002 a star flashed. Year after year its light reached farther dust and made it shine.", note="The dust is not flying out. It is the light that travels.", words="light echo|hubble|exploding star|flash", credit="NASA, ESA, and H. Bond (STScI)", lic=N, page="https://science.nasa.gov/svs/hubble-sees-rare-stellar-light-echo/"),
 dict(id="around-a-black-hole", got=G2, cut=1, at=0, name="Around a black hole", on=["3:Sagittarius A* (the centre)", "5:M87* black hole (EHT)"], tag=["model", "Computer simulation"], alt="A glowing orange ring of gas around a black circle. The back of the ring seems to bend up over the top.",
      line="Hot gas circles a black hole. Gravity bends the light, so we see the back of the ring above the top.", note="A black hole in general, worked out by computer. It is not a picture of one real black hole.", words="black hole|gravity|simulation", credit="NASA's Goddard Space Flight Center/Jeremy Schnittman", lic=N, page="https://science.nasa.gov/svs/black-hole-accretion-disk-visualization/"),
 dict(id="into-andromeda", got=G2, cut=1, at=6, name="Into Andromeda", on=["4:Andromeda (M31)"], tag=["photo", "Real photos, joined as a zoom"], alt="A small smudge among the stars grows into a galaxy, then into countless points of light.",
      line="A faint smudge in the night becomes a galaxy. Then its mist becomes stars without number.", note="At the end the colours are stronger than the eye would see.", words="andromeda|m31|zoom|galaxy|hubble", credit="NASA, ESA, and M. Estacion and G. Bacon (STScI); acknowledgment: NASA, ESA, A. Mellinger, Digitized Sky Survey (STScI/AURA, Palomar/Caltech, and UKSTU/AAO), J. Dalcanton (University of Washington), the PHAT team, and R. Gendler", lic=N, page="https://science.nasa.gov/asset/hubble/zoom-into-m31-narrated/"),
 dict(id="two-galaxies-meet", got=G2, cut=1, at=9, name="When two galaxies meet", short="Two galaxies meet", on=["5:Antennae Galaxies (NGC 4038/4039)", "5:The Mice (NGC 4676)"], tag=["model", "Computer simulation"], alt="Two spiral galaxies swing past each other, throw out long curved tails, and join.",
      line="Two galaxies swing past each other, throw out long tails, and become one. It takes about two billion years.", note="Worked out by computer. It is not a forecast for our own galaxy.", words="collision|crash|merge|galaxies|simulation", credit="NCSA, NASA, B. Robertson, L. Hernquist", lic=N, page="https://science.nasa.gov/svs/jwst-science-simulation-galaxy-collision/"),
 dict(id="lalibela-sunset", got=G2, src="lalibela-sunset", pageonly="glory/nc-03-lights-seasons.html", name="Sunset over Lalibela", credit="Thomas Fuhrmann, SnowmanStudios", lic="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Ethiopia_-_sunset_at_Church_of_Saint_George,_Lalibela_02.jpg", max=1400, c=[.5, .5]),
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


def poster(e):
    from PIL import Image
    import io
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(e["at"]), "-i", os.path.join(OUT, e["id"] + "-l.mp4"), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], check=True, capture_output=True).stdout
    im = Image.open(io.BytesIO(png)).convert("RGB")
    save(im, e["id"])
    thumb(im, e["id"], e.get("c", [.5, .5]))


def make(e, src):
    from PIL import Image
    os.makedirs(os.path.join(OUT, "t"), exist_ok=True)
    if e.get("cut"):
        import shutil
        for k in "sl":
            shutil.copyfile(os.path.join(src, f"{e['id']}-{k}.mp4"), os.path.join(OUT, f"{e['id']}-{k}.mp4"))
        return poster(e)
    if "film" in e:
        f, ss, t, vf, big = e["film"]
        f = os.path.join(src, "films", f)
        for w, crf in ((big, 25), (480, 27)):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(t), "-i", f, "-an", "-vf", f"{vf},scale={w}:-2:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", str(crf), "-preset", "slow", "-profile:v", "high",
                            "-movflags", "+faststart", os.path.join(OUT, f"{e['id']}-{'l' if w == big else 's'}.mp4")], check=True)
        return poster(e)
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
        if "pageonly" in e:
            continue
        d = {k: e[k] for k in ("id", "name", "short", "on", "tag", "alt", "line", "note", "words", "credit", "lic", "page", "ring", "zoom", "btn", "lines", "got") if k in e}
        d["w"], d["h"] = Image.open(os.path.join(OUT, e["id"] + ".webp")).size
        if "spot" in e:
            d["spot"] = [round(v, 4) for v in e["spot"]]
        if "film" in e or e.get("cut"):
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
        print(f"- {e['name']}{' (film)' if 'film' in e or e.get('cut') else ''}{' (on ' + e['pageonly'] + ')' if 'pageonly' in e else ''}: {e['credit']}. {e['lic']}. {e['page']}.{' Edges trimmed.' if 'crop' in e else ''}{x}")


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
