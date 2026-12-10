"""Shot 42: "keynote constellations draw themselves in brushstrokes across the 3D sky over the tower". Four figures of
stars joined by brushed lines, made by code: the four wonders the Founder shows (the crystal on its plinth, the hall
of gold under its hill, the mirror's arch, the pane of glass with its voice), two to each side of the tower, laid out for shot 42's frame (the tower fills its middle third). No words,
no real constellation, no emblem. A second picture gives every dab of every line the moment it is laid (grey: black
first, white last), so the set can let each figure draw itself, line after line (seed m4_windows + 1).
Usage: .venv/bin/python -I scripts/constellations.py
  -> assets/gen/code/constellations.png (RGBA 2048x1152), constellations_order.png, review/m4/constellations.jpg
"""
import json
import math

import numpy as np
from PIL import Image

rng = np.random.default_rng(json.load(open("config/seeds.json"))["m4_windows"] + 1)
W, H = 2048, 1152
rgb = np.zeros((H, W, 3), np.float32)
alpha = np.zeros((H, W), np.float32)
order = np.ones((H, W), np.float32)
LINE, STAR = np.array([255, 232, 168], np.float32), np.array([255, 250, 232], np.float32)


def dab(x, y, r, a, col, when):
    x0, x1, y0, y1 = int(max(x - r - 2, 0)), int(min(x + r + 3, W)), int(max(y - r - 2, 0)), int(min(y + r + 3, H))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m = np.clip(r + 0.5 - np.hypot(xx - x, yy - y), 0, 1) * a
    old = alpha[y0:y1, x0:x1]
    new = np.maximum(old, m)
    w = (m >= old)[..., None]
    rgb[y0:y1, x0:x1] = np.where(w, col, rgb[y0:y1, x0:x1])
    order[y0:y1, x0:x1] = np.where((m > 0.05) & (when < order[y0:y1, x0:x1]), when, order[y0:y1, x0:x1])
    alpha[y0:y1, x0:x1] = new


def star(x, y, size, when):
    for k in range(-int(size * 3), int(size * 3) + 1):  # four points, long across and up
        t = 1 - abs(k) / (size * 3)
        dab(x + k, y, 0.4 + size * 0.35 * t ** 2, 0.95, STAR, when)
        dab(x, y + k * 0.8, 0.4 + size * 0.35 * t ** 2, 0.95, STAR, when)
    dab(x, y, size * 0.75, 1.0, STAR, when)


def figure(cx, cy, scale, pts, edges, t0):
    """pts: the figure's stars in its own units; edges: pairs of stars in the order they are joined."""
    p = [(cx + x * scale, cy - y * scale) for x, y in pts]
    seen, n = set(), len(edges)
    for k, (a, b) in enumerate(edges):
        w0, w1 = t0 + (0.97 - t0) * k / n, t0 + (0.97 - t0) * (k + 1) / n
        (xa, ya), (xb, yb) = p[a], p[b]
        if a not in seen:
            star(xa, ya, 8 + 4 * rng.random(), w0)
            seen.add(a)
        length = math.hypot(xb - xa, yb - ya)
        nx, ny = -(yb - ya) / length, (xb - xa) / length
        bow, ph, dry = rng.uniform(-0.03, 0.03) * length, rng.uniform(0, 6.28), rng.uniform(0, 6.28)
        steps = int(length / 1.2)
        for i in range(steps + 1):
            t = i / steps
            off = bow * math.sin(math.pi * t) + 2.2 * math.sin(ph + t * 9)  # a hand's line: a little bowed, a little unsteady
            r = 2.0 + 3.0 * math.sin(math.pi * min(t * 1.6, 1.0)) ** 0.7 * (1 - 0.5 * t)  # the brush loaded at the start, running dry
            a_ = 0.8 * (0.55 + 0.45 * math.sin(dry + t * 23) ** 2) * (1 - 0.35 * t)
            dab(xa + (xb - xa) * t + nx * off, ya + (yb - ya) * t + ny * off, r, a_, LINE, w0 + (w1 - w0) * t)
        if b not in seen:
            star(xb, yb, 8 + 4 * rng.random(), w1)
            seen.add(b)


ring = lambda n, r, cx=0.0, cy=0.0, a0=0.0: [(cx + r * math.cos(a0 + 2 * math.pi * i / n), cy + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]
# the crystal on its plinth
orb = ring(7, 1.0, 0, 1.6, 0.4)
figure(210, 450, 120, orb + [(-0.7, 0.45), (0.7, 0.45), (0.95, -0.7), (-0.95, -0.7)],
       [(i, (i + 1) % 7) for i in range(7)] + [(7, 8), (8, 9), (9, 10), (10, 7)], 0.02)
# the hall of gold under its hill: the hill's arc, its floor, two pillars and the heap
hill = [(-1.6, 0.0), (-1.2, 0.85), (-0.45, 1.35), (0.45, 1.35), (1.2, 0.85), (1.6, 0.0)]
figure(470, 790, 125, hill + [(-0.6, 0.0), (-0.6, 0.8), (0.6, 0.0), (0.6, 0.8), (-0.3, 0.0), (0.0, 0.4), (0.3, 0.0)],
       [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (6, 7), (8, 9), (10, 11), (11, 12)], 0.1)
# the mirror: a tall arch, and a smaller one inside it
arch = lambda w, h: [(-w, 0.0), (-w, h), (-w * 0.7, h + w * 0.7), (0.0, h + w), (w * 0.7, h + w * 0.7), (w, h), (w, 0.0)]
figure(1570, 500, 130, arch(0.8, 1.5) + arch(0.4, 1.0),
       [(i, i + 1) for i in range(6)] + [(6, 0)] + [(7 + i, 8 + i) for i in range(6)], 0.06)
# the pane of glass and the voice in it
figure(1850, 640, 115, [(-0.75, -1.2), (-0.75, 1.1), (0.0, 1.5), (0.75, 1.1), (0.75, -1.2), (-0.55, 0.0), (-0.28, 0.4), (0.0, -0.35), (0.28, 0.4), (0.55, 0.0)],
       [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (5, 6), (6, 7), (7, 8), (8, 9)], 0.14)
out = np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8)
Image.fromarray(out).save("assets/gen/code/constellations.png")
Image.fromarray((order * 255).clip(0, 255).astype(np.uint8)).save("assets/gen/code/constellations_order.png")
sky = Image.new("RGBA", (W, H), (34, 30, 96, 255))
half = out.copy()
half[..., 3] = half[..., 3] * (order <= 0.5)
sheet = Image.new("RGB", (W, H), (0, 0, 0))
a_ = Image.alpha_composite(sky, Image.fromarray(half)).resize((W // 2, H // 2), Image.LANCZOS)
b_ = Image.alpha_composite(sky, Image.fromarray(out)).resize((W // 2, H // 2), Image.LANCZOS)
sheet = Image.new("RGB", (W, H // 2))
sheet.paste(a_.convert("RGB"), (0, 0))
sheet.paste(b_.convert("RGB"), (W // 2, 0))
sheet.save("review/m4/constellations.jpg", quality=90)
print("constellations", out.shape, "drawn", round(float((alpha > 0.1).mean()) * 100, 2), "% of the sky")
