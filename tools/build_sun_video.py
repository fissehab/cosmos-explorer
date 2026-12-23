#!/usr/bin/env python3
"""The Sun close up (user, 2026-12-23: "the high-definition footage of the Sun NASA found, with sound, when zoomed into it").

Video: NASA SVS 4963, "Fifty Days of Continuous Sun from Solar Dynamics Observatory (171A filter)", SDO/AIA 171 Å (gold is false
colour for extreme-ultraviolet light from gas near 600,000 °C), visualised by Tom Bridgman, NASA's Goddard Space Flight Center
Scientific Visualization Studio. 1024 x 1024, one image every 2 minutes, solar north up, 30 frames a second (1 s = 1 hour).
We take 12 hours from 12 April 2014 00:00 TAI and blend the last 2 seconds into the first 2, so it loops without a jump.
The disc's edge (the bright 171 Å limb) is 401.5 px from the centre of the 1024 px frame: SUN_R = 0.392 of the width (index.html).

Sound: Stanford Solar Center, "Sounds of solar oscillations" (solar-center.stanford.edu/singing/SOUNDS/): all low-degree modes
(l = 0-3), from 40 days of SOHO/MDI disc-averaged Doppler data (ESA and NASA), processed by A. Kosovichev, sped up 42,000 times.
Space carries no sound: this is the Sun's surface rising and falling in its 5-minute ripples, made audible. Made mono, a little
quieter, with a 1.5 s blend at the loop point.

  python3 tools/build_sun_video.py            # writes tex/sun_sdo171_1024.mp4, tex/sun_sdo171_512.mp4 and tex/sun_sounds.mp3 (needs ffmpeg)
"""
import os, subprocess, tempfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = "https://assets.science.nasa.gov/content/dam/science/cds/svs/a000000/a004900/a004963/ExtendedRun_AIA171-noPSF_1024p30.mp4"
SND = "https://solar-center.stanford.edu/singing/SOUNDS/all_modes_l_0_1_2.mp3"
START, LOOP, BLEND = 0, 12, 2  # seconds of the source (1 s = 1 hour of the Sun)


def run(*a):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)


def video():
    with tempfile.TemporaryDirectory() as t:
        clip = os.path.join(t, "clip.mp4")
        run("-ss", str(START), "-t", str(LOOP + BLEND), "-i", SRC, "-an", "-c:v", "libx264", "-crf", "12", "-preset", "fast", clip)
        # out = clip[BLEND, LOOP+BLEND) with its last BLEND seconds faded into clip[0, BLEND): the end flows into the start
        fc = (f"[0:v]fps=30,settb=1/30,split[a][b];[a]trim=start={BLEND}:end={LOOP + BLEND},setpts=PTS-STARTPTS,fps=30[body];"
              f"[b]trim=start=0:end={BLEND},setpts=PTS-STARTPTS,fps=30[head];"
              f"[body][head]xfade=transition=fade:duration={BLEND}:offset={LOOP - BLEND},format=yuv420p[v]")
        for size, crf in ((1024, 20), (512, 23)):
            out = os.path.join(ROOT, "tex", f"sun_sdo171_{size}.mp4")
            run("-i", clip, "-filter_complex", fc + f";[v]scale={size}:{size}:flags=lanczos[o]", "-map", "[o]",
                "-c:v", "libx264", "-crf", str(crf), "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", "-an", out)
            print(out, os.path.getsize(out) // 1024, "KB")


def sound():
    out = os.path.join(ROOT, "tex", "sun_sounds.mp3")
    with tempfile.TemporaryDirectory() as t:
        src = os.path.join(t, "s.mp3")
        subprocess.run(["curl", "-sSfL", "-o", src, SND], check=True)
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                                 capture_output=True, text=True, check=True).stdout)
        b, sr = 1.5, 22050
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-af", "loudnorm=I=-24:TP=-3", "-ac", "1", "-ar", str(sr),
                              "-f", "s16le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
        n = int(b * sr)
        w = np.linspace(0, 1, n, dtype=np.float32)
        y = x[n:].copy()                       # starts at b; its last b seconds fade into the first b, so the end flows into the start
        y[-n:] = y[-n:] * (1 - w) + x[:n] * w
        wav = os.path.join(t, "s.raw")
        np.clip(y, -32768, 32767).astype(np.int16).tofile(wav)
        run("-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", wav, "-b:a", "48k", out)
    print(out, os.path.getsize(out) // 1024, "KB", f"({d - b:.1f} s loop)")


if __name__ == "__main__":
    video()
    sound()
