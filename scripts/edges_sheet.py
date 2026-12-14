"""M6: the cut-outs' edges before and after (human interventions 64, 66; production log 124, 125): a piece of one
full-size frame of each shot at its true size, the old frame (archive/m6/cutout_edges/frames/) at the left and the
new (renders/m6/) at the right, and under them the frames of the Author's turn in shot 8, old over new.
Usage: .venv/bin/python -I scripts/edges_sheet.py  -> review/m6/cutout_edges.jpg, review/m6/turn_s8.jpg"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OLD, NEW = ROOT / "archive/m6/cutout_edges/frames", ROOT / "renders/m6"
W, H = 640, 440
PAIRS = [("library", "s9", 58, 700, 480), ("library", "s18", 58, 640, 310), ("library", "s27", 46, 400, 300), ("library", "s34", 77, 1060, 490),
         ("library", "s68", 38, 1100, 520), ("library", "s70", 23, 420, 240), ("library", "s70", 23, 900, 0), ("towertop", "s47", 65, 966, 640),
         ("towertop", "s48", 34, 1159, 443), ("towertop", "s54", 41, 728, 640), ("exterior", "s21", 45, 554, 398), ("objects", "s67", 47, 531, 445)]
font = ImageFont.load_default(size=20)


def pair(st, shot, f, x, y):
    r = Image.new("RGB", (W * 2 + 6, H + 30), (20, 20, 20))
    for i, d in enumerate((OLD, NEW)):
        r.paste(Image.open(d / st / f"{shot}_{f:04d}.png").convert("RGB").crop((x, y, x + W, y + H)), (i * (W + 6), 30))
    ImageDraw.Draw(r).text((6, 3), f"shot {shot[1:]}, frame {f} of the shot: before | after (true size, from x {x}, y {y})", fill=(240, 240, 240), font=font)
    return r


tiles = [pair(*p) for p in PAIRS]
cols = 2
sheet = Image.new("RGB", (cols * tiles[0].width + 10, -(-len(tiles) // cols) * (tiles[0].height + 8)), (20, 20, 20))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * (t.width + 10), (i // cols) * (t.height + 8)))
sheet.save(ROOT / "review/m6/cutout_edges.jpg", quality=92)

frames = list(range(32, 56, 2))
tw, th = 320, 270
turn = Image.new("RGB", (len(frames) * tw, 2 * (th + 26)), (20, 20, 20))
for row, (d, name) in enumerate(((OLD, "before: three poses"), (NEW, "after: six poses"))):
    for i, f in enumerate(frames):
        c = Image.open(d / "library" / f"s8_{f:04d}.png").convert("RGB").crop((760, 380, 1160, 717)).resize((tw, th), Image.LANCZOS)
        turn.paste(c, (i * tw, row * (th + 26) + 26))
        ImageDraw.Draw(turn).text((i * tw + 5, row * (th + 26) + 3), f"8 f{f}" + (f"  {name}" if i == 0 else ""), fill=(240, 240, 240), font=font)
turn.save(ROOT / "review/m6/turn_s8.jpg", quality=92)
print("review/m6/cutout_edges.jpg", sheet.size, "review/m6/turn_s8.jpg", turn.size)
