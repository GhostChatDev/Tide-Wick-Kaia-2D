#!/usr/bin/env python3
"""The painted layers as the game stacks them, for a camera at (x, y): python3 tools/backdrop_preview.py 240 186 -> shots/back_preview.png"""
import math
import sys

from PIL import Image

cam = (int(sys.argv[1]) if len(sys.argv) > 1 else 240, int(sys.argv[2]) if len(sys.argv) > 2 else 186)
out = Image.new("RGBA", (480, 270), (0, 0, 0, 255))
for name, depth in (("sky", 0.06), ("far", 0.2), ("mid", 0.45)):
    im = Image.open("art/back/%s.png" % name)
    x = 16 + round(cam[0] * depth)
    y = int(math.ceil(186 * depth)) - round((186 - cam[1]) * depth)
    out.alpha_composite(im.crop((x, y, x + 480, y + 270)))
out.convert("RGB").resize((1440, 810), Image.NEAREST).save("shots/back_preview.png")
