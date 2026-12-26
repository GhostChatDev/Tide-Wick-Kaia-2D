"""Makes a painted sheet small enough to keep in the repository: the best 256 colours (with their softness), the same size and places.
Run it after tools/render3d.py, before the import:  python3 tools/small_sheet.py hero
Needs: pip install imagequant zopfli. The JSON beside the picture stays as it is."""
import io
import os
import sys

import imagequant
import zopfli.png
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLOURS = 256
DITHER = 0.0        # no grain: it would flicker from picture to picture


def small(name):
    path = os.path.join(ROOT, "art", name + ".png")
    full = Image.open(path).convert("RGBA")
    before = os.path.getsize(path)
    picture = imagequant.quantize_pil_image(full, dithering_level=DITHER, max_colors=COLOURS, min_quality=0, max_quality=100)
    data = io.BytesIO()
    picture.save(data, "PNG", optimize=True)
    packed = zopfli.png.optimize(data.getvalue(), num_iterations=1, num_iterations_large=1)
    with open(path, "wb") as f:
        f.write(packed if len(packed) < len(data.getvalue()) else data.getvalue())
    print("art/%s.png %d KB -> %d KB, %s" % (name, before // 1024, os.path.getsize(path) // 1024, full.size))


if __name__ == "__main__":
    for body in sys.argv[1:] or ["hero"]:
        small(body)
