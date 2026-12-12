"""Shot 40: the lectern book's back board, painted (human interventions 52: "40: same for the book's cover", after
"the dragon needs repainting so it doesn't look CG either"). The board carried a flat leather colour with ruled gilt
lines (scripts/covers.py). The image model paints the closed back cover in the book painting's hand
(config/stills.json surf_book_back: worn red leather, two gilt lines, a lozenge in each corner, no words); here the
book's own edge is cut off all round and the board brought to the lectern book's proportions
(blender/set_book.py BOARD: 0.41 across, 0.471 up).
Usage: .venv/bin/python -I scripts/book_back.py <take.png> [crop=x0,y0,x1,y1 in fractions]
  -> assets/gen/code/book_back_paint.png, review/m4/book_back_paint.jpg (the take, the board, the board as it was)
"""
import sys
from pathlib import Path

from PIL import Image

src = Path(sys.argv[1])
kv = dict(a.split("=", 1) for a in sys.argv[2:])
im = Image.open(src).convert("RGB")
x0, y0, x1, y1 = (float(v) for v in kv.get("crop", "0.03,0.012,0.975,0.985").split(","))
cut = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
H = 1380
board = cut.resize((round(H * 0.41 / 0.471), H), Image.LANCZOS)
out = Path("assets/gen/code/book_back_paint.png")
board.save(out)
old = Image.open("assets/gen/code/book_album_back.png").convert("RGB")
sheet = Image.new("RGB", (3 * 620, 720), (30, 30, 34))
for i, p in enumerate((im, board, old)):
    q = p.copy()
    q.thumbnail((600, 700))
    sheet.paste(q, (i * 620 + 10, 10))
Path("review/m4").mkdir(parents=True, exist_ok=True)
sheet.save("review/m4/book_back_paint.jpg", quality=90)
print(out, board.size, f"stretched {board.width / board.height / (cut.width / cut.height):.2f} times across")
