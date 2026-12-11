"""Shot 40's arm, long enough to leave the frame (human interventions 35: the hand that shuts the book reaches across
it from the right, so its sleeve must run out of the picture wherever the hand is). The picked take's sleeve ends at
the picture's edge; its plain stretch is drawn out to two and a half times its length.
Usage: .venv/bin/python -I scripts/arm_long.py  ->  assets/gen/cutouts/fig_founder_arm_long.png, review/m4/arm_long.jpg
"""
from PIL import Image

src = Image.open("assets/gen/cutouts/fig_founder_arm.png").convert("RGBA")
w, h = src.size
# the cut-out's feathered right end is left off; the plain sleeve, clear of the cuff, is drawn out to 2.5 times its
# length: its taper carries on evenly and there is no seam (laid on again mirrored, the brushwork met itself in a
# line and the outline kinked)
END, START, F = w - 30, 900, 2.5
sleeve = src.crop((START, 0, END, h)).resize((int((END - START) * F), h), Image.LANCZOS)
out = Image.new("RGBA", (START + sleeve.size[0], h), (0, 0, 0, 0))
out.paste(src.crop((0, 0, START, h)), (0, 0))
out.paste(sleeve, (START, 0))
out.save("assets/gen/cutouts/fig_founder_arm_long.png")
sheet = Image.new("RGBA", (out.size[0] + 20, h + 20), (70, 60, 110, 255))
sheet.alpha_composite(out, (10, 10))
sheet.convert("RGB").resize((sheet.size[0] // 2, sheet.size[1] // 2), Image.LANCZOS).save("review/m4/arm_long.jpg", quality=90)
print(out.size, "palm at", round(0.27 * w / out.size[0], 3), "of the width")
