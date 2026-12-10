"""The pane of glass and the voice in it, apart (shot 39: "the light in the glass drifts up and out of frame, leaving
the pane dark"): the picked pop-up cut-out `popup_glass` split by colour. The voice is the only warm thing in the
picture (the glass is grey, its frame dark blue): how much redder than blue a pixel is, is how much of it is voice.
The empty pane gets the glass that was behind the light, each column run from the glass above the light to the
glass below it.
Usage: .venv/bin/python -I scripts/glass_split.py   -> assets/gen/cutouts/popup_voice.png, popup_glass_empty.png, review/m4/glass_split.jpg
"""
import numpy as np
from PIL import Image
from scipy import ndimage

C = "assets/gen/cutouts/"
src = Image.open(C + "popup_glass.png").convert("RGBA")
a = np.asarray(src).astype(np.float32)
warm = np.clip((a[..., 0] - a[..., 2] - 14) / 50, 0, 1) * (a[..., 3] > 128)
lab, n = ndimage.label(warm > 0.2)
size = ndimage.sum(warm > 0.2, lab, range(1, n + 1))
warm *= ndimage.binary_dilation(lab == 1 + int(np.argmax(size)), iterations=30)  # the wave and its glow, not a warm fleck elsewhere
warm = ndimage.gaussian_filter(warm, 1.2)
ys, xs = np.where(warm > 0.05)
voice = a.copy()
core = np.clip(warm * 1.6, 0, 1)[..., None]  # the glow's pale outer pixels are mostly glass: out of the glass they are the light's own amber
voice[..., :3] = a[..., :3] * core + np.array([255, 186, 84], np.float32) * (1 - core)
voice[..., 3] = 255 * np.clip(ndimage.gaussian_filter(warm, 3.0) * 1.3, 0, 1) * (a[..., 3] > 128)  # a soft rim to the glow
Image.fromarray(voice.astype(np.uint8)).crop((xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 7)).save(C + "popup_voice.png")
gone = ndimage.binary_dilation(warm > 0.03, iterations=4)
empty = a.copy()
for x in np.where(gone.any(0))[0]:
    col = np.where(gone[:, x])[0]
    y0, y1 = col[0] - 1, col[-1] + 1
    t = ((np.arange(y0 + 1, y1) - y0) / (y1 - y0))[:, None]
    empty[y0 + 1:y1, x, :3] = a[y0 - 3:y0 + 1, x, :3].mean(0) * (1 - t) + a[y1:y1 + 4, x, :3].mean(0) * t
empty[..., :3] = np.where(gone[..., None], ndimage.gaussian_filter(empty[..., :3], (2, 2, 0)), empty[..., :3])
e = Image.fromarray(empty.astype(np.uint8))
e.save(C + "popup_glass_empty.png")
v = Image.open(C + "popup_voice.png")
sheet = Image.new("RGB", (src.size[0] * 3 + 80, src.size[1] + 40), (40, 30, 90))
sheet.paste(src, (20, 20), src)
sheet.paste(e, (src.size[0] + 40, 20), e)
sheet.paste(v, (src.size[0] * 2 + 60, 20 + int(ys.min()) - 6), v)
sheet.save("review/m4/glass_split.jpg", quality=90)
print("voice", v.size, "at", (int(xs.min()) - 6, int(ys.min()) - 6), "of", src.size)
