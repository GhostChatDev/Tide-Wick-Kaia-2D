#!/usr/bin/env python3
"""Puts an older sheet and today's sheet next to each other: before on the left, after on the right.

    python3 tools/pixel/compare.py OLD.png OLD.json design/kaia-before-after.png"""
import json
import os
import sys

from PIL import Image, ImageDraw

from make_kit import H, OUT, W, on_grey

ROWS = [("Stance", "idle", 0, 0), ("Run", "run", 3, 3), ("Cut", "slash_1", 2, 2), ("Shot", "shoot", 2, 5), ("Recoil", "shoot", 3, 6)]
SCALE, TOP, SIDE = 3, 34, 90


def main():
    old, new = Image.open(sys.argv[1]).convert("RGBA"), Image.open(os.path.join(OUT, "kaia.png")).convert("RGBA")
    with open(sys.argv[2]) as f:
        old_rows = json.load(f)["moves"]
    with open(os.path.join(OUT, "kaia.json")) as f:
        new_rows = json.load(f)["moves"]
    cw, ch = (W - 16) * SCALE, (H - 12) * SCALE
    sheet = Image.new("RGB", (SIDE + 2 * cw, TOP + ch * len(ROWS)), (28, 28, 32))
    pen = ImageDraw.Draw(sheet)
    pen.text((SIDE + 12, 6), "BEFORE", fill="white", font_size=20)
    pen.text((SIDE + cw + 12, 6), "AFTER", fill="white", font_size=20)
    for y, (label, move, a, b) in enumerate(ROWS):
        pen.text((8, TOP + y * ch + ch // 2), label, fill="white", font_size=20)
        for x, (pic, rows, f) in enumerate(((old, old_rows, a), (new, new_rows, b))):
            left, top = f * W + 8, rows[move]["row"] * H + 6
            sheet.paste(on_grey(pic.crop((left, top, left + W - 16, top + H - 12)), SCALE), (SIDE + x * cw + x * 2, TOP + y * ch + 1))
    sheet.save(sys.argv[3], optimize=True)


if __name__ == "__main__":
    main()
