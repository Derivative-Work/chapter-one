"""The record's grooves, cut by code from the track itself (human interventions 44: "use the track's actual audio to
make the displacement and reflection maps for the record"), as a stereo cut (human interventions 53: "looks like
it's just going side-to-side with the waveform. Do an actual stereo groove in the displacement and reflection maps
with the 'V' and distinct left and right channels").

The master (audio/mix/chapter-one-premix-m6f10k-nofallback.wav) is laid along one spiral groove at 33 1/3 turns a
minute, from the lead-in at the record's edge to the dead wax, as a 45/45 lathe lays it:
  the groove is a V whose two walls stand at 45 degrees. The wall on the spindle's side carries the left channel
    and the wall on the edge's side the right: each wall's top edge is moved sideways by its own channel. So where
    the channels agree the whole groove swings sideways, and where they differ it grows wider and deeper or
    narrower and shallower, as on a record;
  what moves the walls is the channel as a lathe cuts it: as it is up to 500 Hz and falling off above (a note twice
    as high swings half as far), and nothing above 1.5 kHz, which is finer than the map;
  the groove is cut hot, about a third of the way from one turn to the next, so that its two walls can be told
    apart from close by; its pitch widens where the bass is loud (variable pitch), and the script checks that no
    turn touches the next;
  a silent lead-in of two turns before it and a silent, quicker lead-out after it, which ends at the dead wax where
    the run-out groove of scripts/record_art.py begins.
Three maps, unrolled (across: once round the record, anticlockwise from +X as blender/set_objects.py sees it; up:
from the dead wax to the edge):
  grooves_height.png  the land white, the V's floor dark (the displacement)
  grooves_walls.png   the reflection, wall by wall: red is the left channel's wall and green the right's, each as
                      bright as that wall turns to the light along the groove (its own channel's slope there) and
                      as the fine notes are loud; blue is all that is wall. Seen from far these run together into
                      the grey bands of the loud passages; from close by each groove is two bands
  grooves_gloss.png   small: how much each spot scatters the light over a few grooves (the roughness)
  grooves.json        the radii, the turns, the groove's widths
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
NA, NR = 16384, 8192  # the maps: round the record, and across the band (10.5 micrometres a row)
T = 60 / (100 / 3)  # seconds a turn
LEAD_IN, LEAD_OUT = (2.0, 0.0008), (2.0, 0.0015)  # turns, metres a turn
x, sr = sf.read(SRC)
mid, side = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2
lp = signal.butter(4, 400, "lp", fs=sr, output="sos")
hp = signal.butter(4, 400, "hp", fs=sr, output="sos")
env = lambda v, hz: np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(2, hz, "lp", fs=sr, output="sos"), v * v), 0))
loud_hi = env(signal.sosfiltfilt(hp, mid), 25) + env(signal.sosfiltfilt(hp, side), 25)
# what the cutter's two coils are fed: each channel, even up to 500 Hz and falling above it, nothing over 1.5 kHz
cut = lambda v: signal.sosfiltfilt(signal.butter(8, 1500, "lp", fs=sr, output="sos"), signal.sosfiltfilt(signal.butter(1, 500, "lp", fs=sr, output="sos"), v))
cl, cr = cut(x[:, 0]), cut(x[:, 1])
dur = len(x) / sr
# one sample of the groove for every column it crosses
n_music = int(round(dur / T * NA))
at = np.arange(n_music) * T / NA
sample = lambda v: np.interp(at, np.arange(len(v)) / sr, v)
l_s, r_s, hi_s = sample(cl), sample(cr), sample(loud_hi)
k = np.abs((l_s + r_s) / 2).max()
l_s, r_s = l_s / k, r_s / k
hi_s /= np.percentile(hi_s, 99.5)
lat_s = signal.sosfiltfilt(signal.butter(4, 400 / (NA / T / 2), "lp", output="sos"), (l_s + r_s) / 2)
swing = ndimage.maximum_filter1d(np.abs(lat_s), 2 * NA + 1)  # the widest swing of the bass within a turn either way
music_band = (R_OUT - LEAD_IN[0] * LEAD_IN[1]) - (R_IN + LEAD_OUT[0] * LEAD_OUT[1])
rate = 1.0 + 1.6 * swing  # how fast the groove moves in: wider apart where the bass is loud
rate *= music_band / rate.sum()  # metres a column
pitch = rate * NA
r_music = (R_OUT - LEAD_IN[0] * LEAD_IN[1]) - np.cumsum(rate)
SW = 0.24 * pitch.max()  # the sideways swing of a wall at the track's loudest
W0 = 0.17 * pitch  # half the groove's width at the top where both channels are silent: a third of the pitch in all
n_in, n_out = int(LEAD_IN[0] * NA), int(LEAD_OUT[0] * NA)
W_QUIET = float(W0.min())
c_all = np.r_[R_OUT - np.arange(n_in) * LEAD_IN[1] / NA, r_music, r_music[-1] - (1 + np.arange(n_out)) * LEAD_OUT[1] / NA]
fade = lambda n, a: np.linspace(a, 1 - a, n)  # the lead-in's groove widens into the music's, the lead-out's narrows from it
w_all = np.r_[W_QUIET + (W0[0] - W_QUIET) * fade(n_in, 0) ** 4, W0, W_QUIET + (W0[-1] - W_QUIET) * (1 - fade(n_out, 0)) ** 4]
zl = np.r_[np.zeros(n_in), l_s, np.zeros(n_out)]
zr = np.r_[np.zeros(n_in), r_s, np.zeros(n_out)]
hi_all = np.r_[np.zeros(n_in), hi_s, np.zeros(n_out)]
# the two walls' top edges, measured from the spindle: the inner one is the left channel's, the outer the right's.
# A wall is never cut away altogether: the groove keeps a floor 12 micrometres down
x_in, x_out = c_all - w_all + SW * zl, c_all + w_all + SW * zr
thin = (x_out - x_in) < 0.000024
mid_ = (x_in + x_out) / 2
x_in, x_out = np.where(thin, mid_ - 0.000012, x_in), np.where(thin, mid_ + 0.000012, x_out)
floor_ = (x_in + x_out) / 2
n_all = len(c_all)
gap = x_in[:-NA] - x_out[NA:]  # between a turn's inner edge and the next turn's outer edge
assert gap.min() > 0, f"two turns touch: {gap.min() * 1e6:.1f} micrometres"
col = (np.arange(n_all) - (n_all - 1)) % NA  # the last sample lies at +X, where the run-out groove takes over
PX = (R_OUT - R_IN) / NR  # metres a row
# how each wall turns to the light along the groove: the slope of its edge, which is its own channel's
ds = 2 * math.pi * c_all / NA
turn = lambda e: np.clip(0.5 + 2.2 * np.gradient(e) / ds, 0.06, 1.0)
loud = 0.45 + 0.55 * np.clip(hi_all, 0, 1.3) / 1.3
b_in, b_out = turn(x_in) * loud, turn(x_out) * loud
DMAX = float(((x_out - x_in) / 2).max())
height = np.zeros((NR, NA), np.float32)  # depth below the land, metres
walls = np.zeros((NR, NA, 3), np.uint8)
LO = 8
wall_lo = np.zeros((NR // LO, NA // LO), np.float32)
hiss_lo = np.zeros((NR // LO, NA // LO), np.float32)
rc = (floor_ - R_IN) / PX
reach = int(math.ceil(DMAX / PX)) + 2
for d in range(-reach, reach + 1):
    row = np.round(rc).astype(int) + d
    rho = R_IN + row * PX
    depth = np.clip(np.minimum(rho - x_in, x_out - rho), 0, None)  # 45 degree walls: as deep as it is far inside the nearer edge
    over = lambda a, b: np.clip(np.minimum(rho + PX / 2, b) - np.maximum(rho - PX / 2, a), 0, PX) / PX  # the share of the row between a and b
    ci, co = over(x_in, floor_), over(floor_, x_out)
    ok = (row >= 0) & (row < NR) & ((ci + co) > 0)
    rr, cc = row[ok], col[ok]
    height[rr, cc] = depth[ok]
    walls[rr, cc, 0] = (ci * b_in * 255).round().astype(np.uint8)[ok]
    walls[rr, cc, 1] = (co * b_out * 255).round().astype(np.uint8)[ok]
    walls[rr, cc, 2] = ((ci + co) * 255).round().clip(0, 255).astype(np.uint8)[ok]
    np.add.at(wall_lo, (rr // LO, cc // LO), (ci + co)[ok] / LO ** 2)
    np.add.at(hiss_lo, (rr // LO, cc // LO), ((ci + co) * np.clip(hi_all, 0, 1.5))[ok] / LO ** 2)
OUT.mkdir(parents=True, exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
# a row is as wide as a tenth of a wall, and where the groove runs slantwise across the rows its edges are stepped:
# the relief is softened by less than a row, which leaves the V and takes the steps off its edges
height = ndimage.gaussian_filter(height, (0.8, 0.8), mode=("nearest", "wrap"))
Image.fromarray(((1 - np.clip(height / DMAX, 0, 1)) * 65535).round().astype(np.uint16)[::-1]).save(OUT / "grooves_height.png")  # 16-bit: in 8 the walls are terraced
Image.fromarray(walls[::-1]).save(OUT / "grooves_walls.png")
# the roughness: over a few grooves, how much of the surface is wall, and how loud the fine notes cut in it are
wrap = lambda a, sy, sx: ndimage.gaussian_filter(a, (sy, sx), mode=("nearest", "wrap"))
gloss = wrap(wall_lo, 3.5, 2.5) * 1.6 + wrap(hiss_lo, 3.5, 2.5) * 3.2
gloss = np.clip(gloss / np.percentile(gloss, 99.7), 0, 1) ** 0.8
G = Image.fromarray((gloss * 255).round().astype(np.uint8)[::-1])
G.save(OUT / "grooves_gloss.png")
turns = n_all / NA
meta = {"source": SRC, "seconds": round(dur, 3), "r_in": R_IN, "r_out": R_OUT, "turns": round(turns, 3), "music_turns": round(dur / T, 3),
        "lead_in_turns": LEAD_IN[0], "lead_out_turns": LEAD_OUT[0], "pitch_mm": [round(float(pitch.min()) * 1000, 3), round(float(pitch.max()) * 1000, 3)],
        "depth_m": DMAX, "width_mm": [round(float((x_out - x_in).min()) * 1000, 3), round(float(np.median(x_out - x_in)) * 1000, 3), round(float((x_out - x_in).max()) * 1000, 3)],
        "least_land_mm": round(float(gap.min()) * 1000, 3), "walls": "inner (spindle side): left channel, red; outer: right channel, green",
        "map": [NA, NR], "ends_at": "+X, at r_in, where the run-out groove of scripts/record_art.py begins; the needle goes round anticlockwise as the record turns clockwise"}
json.dump(meta, open(OUT / "grooves.json", "w"), indent=1)
print(json.dumps(meta))
# check sheet: the record from above as the maps make it (grey: the gloss), a stretch of the height map at the track's
# loudest and quietest turn, and the bass's swing over the track
S = 1100
yy, xx = np.mgrid[0:S, 0:S]
X, Y = (xx - S / 2) / (S / 2) * 0.152, (S / 2 - yy) / (S / 2) * 0.152
R, PH = np.hypot(X, Y), np.arctan2(Y, X) % (2 * math.pi)
g = np.asarray(G).astype(np.float32)[::-1] / 255  # the small map
gi = g[np.clip(((R - R_IN) / (R_OUT - R_IN) * g.shape[0]).astype(int), 0, g.shape[0] - 1), (PH / (2 * math.pi) * g.shape[1]).astype(int) % g.shape[1]]
band = (R >= R_IN) & (R <= R_OUT)
wedge = np.abs(np.cos(PH - math.radians(62))) ** 14
disc = np.where(band, 0.04 + gi * (0.25 + 0.75 * wedge), np.where(R < 0.1508, 0.03, 0.12))
disc = np.where(R < 0.05, 0.25, disc)
sheet = Image.new("RGB", (S + 1000, S), (18, 18, 22))
sheet.paste(Image.fromarray((np.clip(disc, 0, 1) * 255).astype(np.uint8)).convert("RGB"), (0, 0))
# a stretch of the track's loudest turn and of a quiet one, 2 mm by 0.98 mm of the record each: the height (the V:
# white land, dark floor) over the walls (red the left channel's, green the right's)
turn_loud = np.array([swing[k * NA:(k + 1) * NA].mean() for k in range(int(dur / T))])
for i, k in enumerate((int(np.argmax(turn_loud)), int(np.argmin(turn_loud[5:-5])) + 5)):
    r_k = int((r_music[k * NA] - R_IN) / PX)
    y0_ = max(r_k - 47, 0)
    crop = (1 - np.clip(height[y0_:y0_ + 94, 4000:4490] / DMAX, 0, 1))[::-1]
    sheet.paste(Image.fromarray((crop * 255).astype(np.uint8)).convert("RGB").resize((980, 150), Image.NEAREST), (S + 10, 20 + i * 320))
    sheet.paste(Image.fromarray(walls[y0_:y0_ + 94, 4000:4490][::-1]).resize((980, 150), Image.NEAREST), (S + 10, 172 + i * 320))
curve = Image.new("L", (980, 300), 30)
c = np.asarray(curve).copy()
for xk in range(980):
    v = swing[int(xk / 980 * (n_music - 1))]
    c[int(299 - v * 290):, xk] = 200
sheet.paste(Image.fromarray(c).convert("RGB"), (S + 10, 680))
Path("review/m5").mkdir(parents=True, exist_ok=True)
sheet.save("review/m5/record_grooves.jpg", quality=90)
