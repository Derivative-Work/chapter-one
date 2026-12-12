"""The record's grooves, cut by code from the track itself (human interventions 44: "use the track's actual audio to
make the displacement and reflection maps for the record").

The master (audio/mix/chapter-one-premix-m6f10k-nofallback.wav) is laid along one spiral groove at 33 1/3 turns a
minute, from the lead-in at the record's edge to the dead wax, as a cutting lathe lays it:
  the groove's sideways swing is the sum of the two channels below 400 Hz (what a lathe cuts sideways; higher notes
    are finer than a pixel of the map);
  its width and depth grow with the difference of the channels (what a lathe cuts up and down);
  its pitch widens where the bass is loud, so that neighbouring turns never touch (variable pitch);
  a silent lead-in of two turns before it and a silent, quicker lead-out after it, which ends at the dead wax where
    the run-out groove of scripts/record_art.py begins.
Two maps, unrolled (across: once round the record, anticlockwise from +X as blender/set_objects.py sees it; up: from
the dead wax to the edge):
  grooves_height.png  16-bit: the land white, the groove's floor dark (the displacement)
  grooves_gloss.png   8-bit: how much each spot scatters the light: the share of it that is groove wall, and how
                      loud the notes above 400 Hz are there (the reflection): loud passages are grey bands, quiet
                      ones black and shining, as on a record
  grooves.json        the radii, the turns, and where in the track each turn begins
Usage: .venv/bin/python -I scripts/record_grooves.py  -> assets/gen/code/record/, review/m5/record_grooves.jpg
"""
import json
import math
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image
from scipy import ndimage, signal

SRC = "audio/mix/chapter-one-premix-m6f10k-nofallback.wav"
OUT = Path("assets/gen/code/record")
R_IN, R_OUT = 0.0603, 0.1463  # the grooved band of blender/set_objects.py, metres
NA, NR = 8192, 4096  # the maps: round the record, and across the band
T = 60 / (100 / 3)  # seconds a turn
LEAD_IN, LEAD_OUT = (2.0, 0.0008), (2.0, 0.0015)  # turns, metres a turn
x, sr = sf.read(SRC)
mid, side = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2
lp = signal.butter(4, 400, "lp", fs=sr, output="sos")
hp = signal.butter(4, 400, "hp", fs=sr, output="sos")
env = lambda v, hz: np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(2, hz, "lp", fs=sr, output="sos"), v * v), 0))
lat = signal.sosfiltfilt(lp, mid)
loud_hi = env(signal.sosfiltfilt(hp, mid), 25) + env(signal.sosfiltfilt(hp, side), 25)
up_down = env(side, 25)
dur = len(x) / sr
# one sample of the groove for every column it crosses
n_music = int(round(dur / T * NA))
at = np.arange(n_music) * T / NA
sample = lambda v: np.interp(at, np.arange(len(v)) / sr, v)
lat_s, hi_s, ud_s = sample(lat), sample(loud_hi), sample(up_down)
lat_s /= np.abs(lat_s).max()
hi_s /= np.percentile(hi_s, 99.5)
ud_s /= np.percentile(ud_s, 99.5)
swing = ndimage.maximum_filter1d(np.abs(lat_s), 2 * NA + 1)  # the widest swing within a turn either way
music_band = (R_OUT - LEAD_IN[0] * LEAD_IN[1]) - (R_IN + LEAD_OUT[0] * LEAD_OUT[1])
rate = 1.0 + 1.6 * swing  # how fast the groove moves in: wider apart where the bass is loud
rate *= music_band / rate.sum()  # metres a column
pitch = rate * NA
r_music = (R_OUT - LEAD_IN[0] * LEAD_IN[1]) - np.cumsum(rate)
off = 0.36 * pitch.max() * lat_s  # the sideways swing, never more than 0.4 of the pitch where it is
half = 0.000024 + 0.000030 * np.clip(ud_s, 0, 1.3)  # half the groove's width at the top; its walls stand at 45 degrees
n_in, n_out = int(LEAD_IN[0] * NA), int(LEAD_OUT[0] * NA)
r_all = np.r_[R_OUT - np.arange(n_in) * LEAD_IN[1] / NA, r_music + off, r_music[-1] - (1 + np.arange(n_out)) * LEAD_OUT[1] / NA]
half_all = np.r_[np.full(n_in, 0.000024), half, np.full(n_out, 0.000024)]
hi_all = np.r_[np.zeros(n_in), hi_s, np.zeros(n_out)]
n_all = len(r_all)
col = (np.arange(n_all) - (n_all - 1)) % NA  # the last sample lies at +X, where the run-out groove takes over
PX = (R_OUT - R_IN) / NR  # metres a row
rc = (r_all - R_IN) / PX
DMAX = 0.00006
height = np.zeros((NR, NA), np.float32)  # depth below the land, metres
wall = np.zeros((NR, NA), np.float32)
hiss = np.zeros((NR, NA), np.float32)
for d in range(-4, 5):
    row = np.round(rc).astype(int) + d
    ok = (row >= 0) & (row < NR)
    depth = np.clip(half_all - np.abs(row - rc) * PX, 0, None)  # 45 degree walls: as deep as it is far inside the edge
    np.maximum.at(height, (row[ok], col[ok]), depth[ok])
    cover = np.clip((half_all - np.abs(row - rc) * PX) / PX + 0.5, 0, 1)
    np.maximum.at(wall, (row[ok], col[ok]), cover[ok])
    np.maximum.at(hiss, (row[ok], col[ok]), (cover * np.clip(hi_all, 0, 1.5))[ok])
OUT.mkdir(parents=True, exist_ok=True)
Image.fromarray(((1 - np.clip(height / DMAX, 0, 1)) * 65535).round().astype(np.uint16)[::-1]).save(OUT / "grooves_height.png")
# the reflection: over a few grooves, how much of the surface is wall, and how loud the fine notes cut in it are
wrap = lambda a, sy, sx: ndimage.gaussian_filter(a, (sy, sx), mode=("nearest", "wrap"))
gloss = wrap(wall, 14, 10) * 1.6 + wrap(hiss, 14, 10) * 3.2
gloss = np.clip(gloss / np.percentile(gloss, 99.7), 0, 1) ** 0.8
G = Image.fromarray((gloss * 255).round().astype(np.uint8)[::-1]).resize((NA // 4, NR // 4), Image.LANCZOS)
G.save(OUT / "grooves_gloss.png")
turns = n_all / NA
meta = {"source": SRC, "seconds": round(dur, 3), "r_in": R_IN, "r_out": R_OUT, "turns": round(turns, 3), "music_turns": round(dur / T, 3),
        "lead_in_turns": LEAD_IN[0], "lead_out_turns": LEAD_OUT[0], "pitch_mm": [round(float(pitch.min()) * 1000, 3), round(float(pitch.max()) * 1000, 3)],
        "depth_m": DMAX, "ends_at": "+X, at r_in, where the run-out groove of scripts/record_art.py begins; the needle goes round anticlockwise as the record turns clockwise"}
json.dump(meta, open(OUT / "grooves.json", "w"), indent=1)
print(json.dumps(meta))
# check sheet: the record from above as the maps make it (grey: the gloss), a stretch of the height map at the track's
# loudest and quietest turn, and the bass's swing over the track
S = 1100
yy, xx = np.mgrid[0:S, 0:S]
X, Y = (xx - S / 2) / (S / 2) * 0.152, (S / 2 - yy) / (S / 2) * 0.152
R, PH = np.hypot(X, Y), np.arctan2(Y, X) % (2 * math.pi)
g = np.asarray(G).astype(np.float32)[::-1] / 255
gi = g[np.clip(((R - R_IN) / (R_OUT - R_IN) * g.shape[0]).astype(int), 0, g.shape[0] - 1), (PH / (2 * math.pi) * g.shape[1]).astype(int) % g.shape[1]]
band = (R >= R_IN) & (R <= R_OUT)
wedge = np.abs(np.cos(PH - math.radians(62))) ** 14
disc = np.where(band, 0.04 + gi * (0.25 + 0.75 * wedge), np.where(R < 0.1508, 0.03, 0.12))
disc = np.where(R < 0.05, 0.25, disc)
sheet = Image.new("RGB", (S + 1000, S), (18, 18, 22))
sheet.paste(Image.fromarray((np.clip(disc, 0, 1) * 255).astype(np.uint8)).convert("RGB"), (0, 0))
hm = 1 - np.clip(height / DMAX, 0, 1)
turn_loud = np.array([swing[k * NA:(k + 1) * NA].mean() for k in range(int(dur / T))])
for i, k in enumerate((int(np.argmax(turn_loud)), int(np.argmin(turn_loud[5:-5])) + 5)):
    r_k = int((r_music[k * NA] - R_IN) / PX)
    crop = hm[max(r_k - 150, 0):max(r_k - 150, 0) + 300, 2000:2980][::-1]
    sheet.paste(Image.fromarray((crop * 255).astype(np.uint8)).convert("RGB"), (S + 10, 20 + i * 320))
curve = Image.new("L", (980, 300), 30)
c = np.asarray(curve).copy()
for xk in range(980):
    v = swing[int(xk / 980 * (n_music - 1))]
    c[int(299 - v * 290):, xk] = 200
sheet.paste(Image.fromarray(c).convert("RGB"), (S + 10, 680))
Path("review/m5").mkdir(parents=True, exist_ok=True)
sheet.save("review/m5/record_grooves.jpg", quality=90)
