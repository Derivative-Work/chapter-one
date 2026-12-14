"""M6: the browsing, page-turn and stamp sounds made again without a pitch (human interventions 58: "all of them are
too tonal. Give me examples of them more broadband").

The placeholders of scripts/sfx_synth.py are a swept sine under a narrow band of noise (the stamp, the sleeve) or
noise through a band-pass under a smooth swell (the page): each has a note. Here every sound is noise alone, shaped
by first-order slopes only (6 dB an octave: nothing resonates), struck or broken into grains as the thing itself is:
a rubber stamp is a dull knock with a click on top, a sleeve is a slide and a flap of card, a page is a rustle of
many small crackles and a soft landing. Three takes of each (a, b, c) -> audio/sfx/trial/<sound>_<take>.wav (48 kHz
mono, 24-bit, each at its placeholder's peak level), seeds from config/seeds.json "sfx".

With `audition`: review/m6/sounds_broadband.mp4: for each sound, the placeholder and the three takes alone (twice
each), then each of them in the edit where it falls (the browsing in shot 2, the first stamp in shot 11, the page in
shot 35), a label on screen throughout. The edit's file is not changed: a take is swapped in by taking the
placeholder out of the edit's sound and laying the take in at the same times and gains.

With `final` (human interventions 59: "bin: B (but make a few more takes of this so it doesn't sound repetitive)",
"stamp: B (also make more takes)", "page turn: C"): the picked takes become the edit's sounds -> audio/sfx/
sleeve_flick_1..5.wav, stamp_thump_1..6.wav (one for each time the sound falls in the edit; the first is the take
that was heard, the others are the same recipe from other seeds, their times, lengths and levels a little apart) and
page_turn.wav, with their lengths in timing/sfx.json. The old placeholders lie in archive/m6/sfx_v1/.

With `slam` (human interventions 63: "the sound from the book slam is also too tonal; give me more options for that
as well"): four takes of the book slam of shot 40, made the same way -> audio/sfx/trial/book_slam_<a..d>.wav, and
review/m6/sounds_slam.mp4: the slam as it is and each take, alone and in the edit where it falls.
Usage: .venv/bin/python -I scripts/sfx_broadband.py [audition] [final] [slam]
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
SEED = json.load(open(ROOT / "config/seeds.json"))["sfx"]
PEAK = {"stamp_thump": -6.0, "sleeve_flick": -14.0, "page_turn": -18.0, "book_slam": -3.0}  # the placeholders' own (timing/sfx.json)
DUR = {"stamp_thump": 0.45, "sleeve_flick": 0.3, "page_turn": 0.55, "book_slam": 0.8}
ORDER = {"page_turn": 0, "sleeve_flick": 1, "stamp_thump": 2, "book_slam": 3}  # each sound's place in its seed: never renumbered
TAKES = {
    "stamp_thump": {"a": "rubber on card: a dull knock, a small click", "b": "a self-inking stamp: clack, knock, spring",
                    "c": "a heavy pad: lower and longer, hardly a click"},
    "sleeve_flick": {"a": "a slide and a flap of card", "b": "the same in a plastic outer sleeve",
                     "c": "a heavier row: duller, lower"},
    "page_turn": {"a": "light paper: a rustle and a soft landing", "b": "stiff old paper: more crackle",
                  "c": "a slow slide, then the page lands"},
    "book_slam": {"a": "boards slap, a deep knock",
                  "b": "the same, and the lectern's wood answers",
                  "c": "a great tome: slower, lower, pages flutter",
                  "d": "dry and sharp: more crack than thud"},
}


def shape(x, lo=None, hi=None, tilt=0.0):
    """A gentle spectrum without a phase of its own: first-order corners at lo and hi, a tilt in dB an octave."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    f[0] = f[1]
    g = (f / 1000.0) ** (tilt / 6.02)
    if lo:
        g *= (f / lo) / np.sqrt(1 + (f / lo) ** 2)
    if hi:
        g /= np.sqrt(1 + (f / hi) ** 2)
    return np.fft.irfft(X * g, len(x))


class Maker:
    def __init__(self, name, take, var=0):
        self.var = var  # 0: the take as it was heard; more: the same recipe from another seed, a little apart
        self.rng = np.random.default_rng([SEED, ORDER[name], "abcd".index(take)] + ([var] if var else []))
        self.n = int(DUR[name] * SR)
        self.y = np.zeros(self.n)

    def noise(self, n, lo, hi, tilt=0.0):
        x = shape(self.rng.standard_normal(max(n, 2048)), lo, hi, tilt)[:n]
        return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)

    def hit(self, at, tau, lo, hi, tilt=0.0, amp=1.0, attack=0.0004):
        """A struck burst: noise that dies away over tau seconds."""
        i = int(at * SR)
        n = min(self.n - i, int(tau * 9 * SR))
        t = np.arange(n) / SR
        self.y[i:i + n] += amp * self.noise(n, lo, hi, tilt) * np.exp(-t / tau) * np.minimum(1, t / attack)

    def swell(self, a, b, lo, hi, tilt=0.0, amp=1.0, peak=0.5, rough=0.0, power=1.5):
        """Friction: noise that rises to `peak` of the way from a to b and falls, its level uneven by `rough`."""
        i, n = int(a * SR), int((b - a) * SR)
        u = np.arange(n) / n
        env = np.where(u < peak, u / peak, (1 - u) / (1 - peak)) ** power
        if rough:
            m = np.abs(shape(self.rng.standard_normal(n), None, 60.0))
            env = env * ((1 - rough) + rough * m / m.max())
        self.y[i:i + n] += amp * self.noise(n, lo, hi, tilt) * env

    def grains(self, a, b, count, lo, hi, amp=1.0, tau=(0.0003, 0.003), peak=0.5):
        """Crackle: many small bursts, thickest at `peak` of the way from a to b, no two alike."""
        for _ in range(count):
            u = self.rng.triangular(0, peak, 1)
            self.hit(a + u * (b - a) * 0.98, self.rng.uniform(*tau), lo, hi,
                     amp=amp * self.rng.uniform(0.15, 1.0) ** 2 * (0.4 + 0.6 * (1 - abs(u - peak))))

    def j(self, x, by=0.15):
        """x, or in a further take x moved by up to `by` of itself."""
        return x * (1 + self.rng.uniform(-by, by)) if self.var else x

    def out(self, name):
        k = int(0.004 * SR)
        self.y[-k:] *= np.linspace(1, 0, k)
        level = PEAK[name] - (self.rng.uniform(0, 1.5) if self.var else 0)
        return self.y / np.abs(self.y).max() * 10 ** (level / 20)


def stamp_thump(take, var=0):
    m = Maker("stamp_thump", take, var)
    j = m.j
    if take == "a":
        m.hit(0, 0.030, 50, 400, -3, 1.0)
        m.hit(0, 0.012, 200, 4000, -3, 0.7)
        m.hit(0, 0.003, 1500, 14000, 0, 0.35)
        m.hit(0.004, 0.080, 80, 1200, -6, 0.12)
    elif take == "b":
        m.hit(0, j(0.004), 800, 12000, 0, j(0.45, 0.25))
        d = j(0.018, 0.25)                                    # the frame's clack, then the rubber on the card
        m.hit(d, j(0.028), 55, 450, -3, 1.0)
        m.hit(d, j(0.011), 250, 5000, -3, j(0.7, 0.2))
        m.hit(d, j(0.0025), 2000, 14000, 0, j(0.3, 0.3))
        up = j(0.21, 0.12)                                    # the spring lets it up
        m.hit(up, 0.006, 600, 9000, -1.5, j(0.16, 0.3))
        m.hit(up + 0.015 if m.var else 0.225, 0.015, 150, 2500, -3, j(0.08, 0.3))  # 0.225: to the sample, the take as heard
    else:
        m.hit(0, 0.055, 35, 250, -3, 1.0)
        m.hit(0, 0.020, 120, 2500, -4.5, 0.5)
        m.hit(0, 0.004, 1200, 9000, -1.5, 0.12)
        m.hit(0.006, 0.110, 60, 700, -6, 0.15)
    return m.out("stamp_thump")


def sleeve_flick(take, var=0):
    m = Maker("sleeve_flick", take, var)
    j = m.j
    slap = j(0.055, 0.2)
    if take in "ab":
        m.swell(0, slap + 0.005, 1200, 12000, -1.5, j(0.22, 0.3), peak=0.9, power=2.0)
        m.hit(slap, j(0.018), 150, j(9000, 0.2), -3, 1.0)
        m.hit(slap + j(0.036, 0.25), 0.010, 250, 7000, -3, j(0.28, 0.4))
        if take == "b":
            m.grains(0.01, 0.2, int(j(45, 0.25)), 3000, 16000, j(0.5, 0.25), tau=(0.0003, 0.002), peak=j(0.3, 0.3))
            m.swell(slap, 0.24, 2500, 14000, 0, j(0.06, 0.3), peak=0.1, rough=0.8)
    else:
        m.swell(0, slap + 0.005, 700, 7000, -3, 0.15, peak=0.9, power=2.0)
        m.hit(slap, 0.030, 90, 3500, -4.5, 1.0)
        m.hit(slap + 0.045, 0.016, 120, 3000, -4.5, 0.3)
    return m.out("sleeve_flick")


def page_turn(take):
    m = Maker("page_turn", take)
    if take == "a":
        m.swell(0, 0.46, 600, 14000, -1.5, 0.5, peak=0.45, rough=0.7)
        m.grains(0.02, 0.44, 70, 1500, 16000, 1.0, peak=0.45)
        m.hit(0.43, 0.015, 120, 3000, -3, 0.5, attack=0.003)
    elif take == "b":
        m.swell(0, 0.47, 300, 9000, -3, 0.35, peak=0.4, rough=0.85)
        m.grains(0.01, 0.45, 130, 700, 12000, 1.3, tau=(0.0005, 0.005), peak=0.4)
        m.hit(0.44, 0.022, 90, 2500, -3, 0.7, attack=0.003)
    else:
        m.swell(0, 0.42, 900, 15000, -1.5, 0.6, peak=0.7, rough=0.5, power=1.0)
        m.grains(0.05, 0.40, 22, 2000, 16000, 0.6, peak=0.7)
        m.hit(0.41, 0.020, 100, 3500, -3, 0.8, attack=0.004)
        m.swell(0.42, 0.54, 800, 9000, -3, 0.12, peak=0.1, rough=0.6)
    return m.out("page_turn")


def book_slam(take):
    """A book shut hard: the cover's fall pushes air ahead of it, the boards meet with a crack, the block of pages
    takes the weight as a knock, and what it lies on answers. All of it noise that dies away; nothing rings."""
    m = Maker("book_slam", take)
    at = 0.075                                                  # the cover falls for this long before it lands
    if take in "ab":
        m.swell(0, at + 0.004, 300, 6000, -3, 0.20, peak=0.95, power=2.5)   # air ahead of the cover
        m.hit(at, 0.0025, 1500, 14000, 0, 0.55)                 # the boards' crack
        m.hit(at, 0.014, 250, 5000, -3, 0.9)                    # the slap
        m.hit(at, 0.050, 35, 300, -3, 1.0, attack=0.001)        # the weight
        m.hit(at + 0.006, 0.120, 50, 600, -6, 0.22)             # its tail
        if take == "b":
            m.hit(at + 0.022, 0.035, 90, 1200, -4.5, 0.5, attack=0.002)     # the lectern's wood
            m.hit(at + 0.060, 0.060, 60, 500, -6, 0.25, attack=0.004)
            m.swell(at, 0.55, 1500, 12000, -1.5, 0.05, peak=0.08, rough=0.5)  # air and dust
    elif take == "c":
        at = 0.14
        m.swell(0, at + 0.004, 200, 4000, -3, 0.22, peak=0.95, power=2.0)
        m.grains(0.0, at, 26, 1500, 12000, 0.20, tau=(0.0004, 0.003), peak=0.8)  # pages as the cover comes over
        m.hit(at, 0.004, 900, 9000, -1.5, 0.35)
        m.hit(at, 0.022, 180, 3500, -4.5, 0.8)
        m.hit(at, 0.075, 28, 220, -3, 1.0, attack=0.0015)
        m.hit(at + 0.008, 0.160, 40, 450, -6, 0.25)
        m.hit(at + 0.045, 0.050, 70, 900, -4.5, 0.35, attack=0.003)         # the pages settle
        m.grains(at + 0.01, at + 0.20, 18, 1200, 9000, 0.12, tau=(0.0005, 0.004), peak=0.15)
        m.swell(at, 0.75, 1000, 9000, -3, 0.04, peak=0.08, rough=0.5)
    else:
        at = 0.05
        m.swell(0, at + 0.003, 600, 9000, -1.5, 0.15, peak=0.95, power=3.0)
        m.hit(at, 0.0018, 2000, 16000, 0, 0.9)
        m.hit(at, 0.009, 400, 8000, -3, 1.0)
        m.hit(at, 0.030, 60, 500, -3, 0.7, attack=0.0008)
        m.hit(at + 0.004, 0.070, 80, 900, -6, 0.15)
        m.hit(at + 0.028, 0.004, 1200, 10000, -1.5, 0.18)       # the cover's edge bounces once
    return m.out("book_slam")


MAKE = {"stamp_thump": stamp_thump, "sleeve_flick": sleeve_flick, "page_turn": page_turn, "book_slam": book_slam}
SHOWN = {"stamp_thump": "The stamp", "sleeve_flick": "Browsing the bin", "page_turn": "The page turn", "book_slam": "The book slam"}
CONTEXT = {"sleeve_flick": (3.4, 8.2, "shot 2, before the music"), "stamp_thump": (53.5, 58.5, "shot 11, the first stamp"),
           "page_turn": (134.5, 139.0, "shot 35"), "book_slam": (163.5, 170.5, "shot 40")}


def flatness(y):
    """How noise-like the spectrum is between 60 Hz and 12 kHz (1 = white noise, 0 = one sine), and the share of the
    energy within a third of an octave of the strongest frequency."""
    X = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 16)) ** 2
    f = np.fft.rfftfreq(1 << 16, 1 / SR)
    k = (f >= 60) & (f <= 12000)
    X, f = X[k], f[k]
    top = f[np.argmax(X)]
    near = (f > top / 2 ** (1 / 6)) & (f < top * 2 ** (1 / 6))
    return float(np.exp(np.mean(np.log(X + 1e-20))) / np.mean(X)), float(top), float(X[near].sum() / X.sum())


def slate(path, head, line, sub, font):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (960, 540), (24, 22, 20))
    d = ImageDraw.Draw(im)
    d.text((60, 160), head, font=ImageFont.truetype(font, 32), fill=(200, 190, 170))
    d.text((60, 230), line, font=ImageFont.truetype(font, 64), fill=(245, 240, 228))
    d.text((60, 330), sub, font=ImageFont.truetype(font, 34), fill=(170, 160, 140))
    im.save(path)


OLD = ROOT / "archive/m6/sfx_v1"  # the placeholders of scripts/sfx_synth.py that these took the place of


def old_file(name):
    """The sound a set of takes is heard against: the slam is still the edit's own, the others were archived."""
    return ROOT / "audio/sfx/book_slam.wav" if name == "book_slam" else OLD / f"{name}.wav"
PICKED = {"sleeve_flick": ("b", 5), "stamp_thump": ("b", 6), "page_turn": ("c", 1)}  # take, how many (human interventions 59)


def final():
    """The picked takes as the edit's sounds: one file for each time a sound falls (config/edl.json names them)."""
    out = ROOT / "audio/sfx"
    p = ROOT / "timing/sfx.json"
    meta = json.load(open(p))
    for name in PICKED:
        meta["files"].pop(name, None)
    for name, (take, n) in PICKED.items():
        for v in range(n):
            key = name if n == 1 else f"{name}_{v + 1}"
            y = MAKE[name](take, v) if n > 1 else MAKE[name](take)
            sf.write(str(out / f"{key}.wav"), y.astype("float32"), SR, subtype="PCM_24")
            fl, top, share = flatness(y)
            meta["files"][key] = {"dur_s": round(len(y) / SR, 3), "peak_dbfs": round(float(20 * np.log10(np.abs(y).max())), 1),
                                  "made_by": f"scripts/sfx_broadband.py, take {take}" + (f", variant {v}" if v else "")}
            print(f"audio/sfx/{key}.wav  peak {meta['files'][key]['peak_dbfs']:6.1f} dBFS  flatness {fl:.3f}  strongest near {top:.0f} Hz ({share * 100:.1f}%)")
    meta["_doc"] = ("Lengths and peaks of the added sounds. Made in code: scripts/sfx_synth.py (seed config/seeds.json sfx), "
                    "and scripts/sfx_broadband.py final for the browsing, the stamp and the page turn (human interventions 59).")
    json.dump(meta, open(p, "w"), indent=1)


def audition(sounds, names=("sleeve_flick", "stamp_thump", "page_turn"), out_name="sounds_broadband"):
    m = json.load(open(ROOT / "timing/map.json"))
    gain = 10 ** (json.load(open(ROOT / "timing/audio_edit.json"))["nofallback"]["gain_db"] / 20)
    edit, sr = sf.read(str(ROOT / "edit/audio/chapter-one-edit-nofallback.wav"), dtype="float64", always_2d=True)
    assert sr == SR
    font = subprocess.run(["fc-match", "-f", "%{file}", "DejaVu Sans:bold"], capture_output=True, text=True).stdout
    tmp = ROOT / "scratch/n8/sounds"
    tmp.mkdir(parents=True, exist_ok=True)
    parts, shots = [], []

    def add(x, head, line, sub):
        p = tmp / f"slate_{len(parts):02d}.png"
        slate(p, head, line, sub, font)
        parts.append(x)
        shots.append((p, len(x) / SR))

    quiet = lambda s: np.zeros((int(s * SR), 2))  # noqa: E731
    for name in names:
        old, _ = sf.read(str(old_file(name)), dtype="float64")
        takes = {"now": old, **sounds[name]}
        words = {"now": "as it is in the edit now", **TAKES[name]}
        for k, y in takes.items():
            one = np.r_[np.zeros(int(0.5 * SR)), y, np.zeros(int(0.7 * SR)), y, np.zeros(int(0.8 * SR))]
            add(np.repeat(one[:, None], 2, axis=1) * gain, f"{SHOWN[name]}, alone", f"{k.upper()}", words[k])
        a, b, where = CONTEXT[name]
        for k, y in takes.items():
            x = edit[int(a * SR):int(b * SR)].copy()
            for s in m["sounds"]:
                if s["source"] != name or not a - 1 < s["edit_start"] < b:
                    continue
                g = gain * 10 ** (s["gain_db"] / 20)
                i = int(round(s["edit_start"] * SR)) - int(a * SR)
                for z, sign in ((old, -1.0), (y, 1.0)):
                    j0, j1 = max(i, 0), min(i + len(z), len(x))
                    x[j0:j1] += sign * g * z[j0 - i:j1 - i, None]
            k_ = int(0.05 * SR)
            x[:k_] *= np.linspace(0, 1, k_)[:, None]
            x[-k_:] *= np.linspace(1, 0, k_)[:, None]
            add(np.r_[quiet(0.3), x, quiet(0.5)], f"{SHOWN[name]}, in the edit ({where})", f"{k.upper()}", words[k])
    wav = tmp / "audition.wav"
    sf.write(str(wav), np.concatenate(parts), SR, subtype="PCM_24")
    lst = tmp / "slates.txt"
    lst.write_text("".join(f"file '{p}'\nduration {d:.6f}\n" for p, d in shots) + f"file '{shots[-1][0]}'\n")
    out = ROOT / f"review/m6/{out_name}.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-i", str(wav), "-vf", "fps=12,format=yuv420p", "-c:v", "libx264", "-crf", "28", "-c:a", "aac",
                    "-b:a", "256k", "-shortest", str(out)], check=True)
    t = 0.0
    for (p, d), part in zip(shots, parts):
        print(f"  {int(t // 60)}:{t % 60:04.1f}  {p.name}")
        t += d
    print(out, f"{t:.1f} s")


def main():
    out = ROOT / "audio/sfx/trial"
    out.mkdir(parents=True, exist_ok=True)
    sounds, meta = {}, {}
    slam = "slam" in sys.argv[1:]
    for name in (["book_slam"] if slam else [n for n in TAKES if n != "book_slam"]):
        old, _ = sf.read(str(old_file(name)), dtype="float64")
        fl, top, share = flatness(old)
        print(f"{name:13s} now  flatness {fl:.3f}  strongest at {top:6.0f} Hz holding {share * 100:4.1f}% of the energy")
        sounds[name] = {}
        for take, what in TAKES[name].items():
            y = MAKE[name](take)
            sounds[name][take] = y
            sf.write(str(out / f"{name}_{take}.wav"), y.astype("float32"), SR, subtype="PCM_24")
            fl, top, share = flatness(y)
            meta[f"{name}_{take}"] = {"what": what, "dur_s": round(len(y) / SR, 3), "flatness": round(fl, 3),
                                      "strongest_hz": round(top), "share_near_it": round(share, 3)}
            print(f"{name:13s} {take}    flatness {fl:.3f}  strongest at {top:6.0f} Hz holding {share * 100:4.1f}%  ({what})")
    tp = ROOT / "timing/sfx_trial.json"
    kept = json.load(open(tp))["takes"] if tp.exists() else {}
    json.dump({"_doc": "Broadband takes of the placeholder sounds (scripts/sfx_broadband.py): trials, not in the edit.",
               "takes": {**kept, **meta}}, open(tp, "w"), indent=1)
    if slam:
        audition(sounds, ("book_slam",), "sounds_slam")
        return
    if "audition" in sys.argv[1:]:
        audition(sounds)  # against the edit's sound as it was before the takes went in (production log 115)
    if "final" in sys.argv[1:]:
        final()


if __name__ == "__main__":
    main()
