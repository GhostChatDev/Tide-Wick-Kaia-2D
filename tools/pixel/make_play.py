#!/usr/bin/env python3
"""The pixel Kaia one plays: art/pixel/kaia_play.png and .json, a sheet as kit/sprite/spr_sheet.gd reads it. Needs numpy and Pillow.

    python3 tools/pixel/make_play.py        then: godot --headless --import

Poses: moves.py and play_moves.py (there: which pictures each clip of the game shows). One px of a pose is BIG px of the game and FINE px of the sheet."""
import hashlib
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from body import CX, FINE, GROUND, joints                 # noqa: E402
from make_kit import OUT, ROOT, faults, paint             # noqa: E402
from moves import MOVES, pose                             # noqa: E402
from play_moves import CALM, EXTRA, LINKS                 # noqa: E402

BIG = 1.5                    # she is 58 px tall, 87 in the game: GameData.PIXEL_HD is FINE / BIG
WIDE = 4096
GAP = 1
STRIDE = 2 * 17 / 0.38       # the run: a foot goes back 34 px in 0.38 of a round (gait in moves.py)
PARTS = ["body.py", "figure.py", "moves.py", "play_moves.py", "make_play.py"]


def mark():
    """What the sheet was painted from: tests/test_pixel_play.gd asks for the same."""
    text = "".join(open(os.path.join(HERE, p), encoding="utf-8", newline="").read().replace("\r\n", "\n") for p in PARTS)
    return hashlib.md5(text.encode("utf-8")).hexdigest()[:12]


def places(p):
    """Hand, blade, head and feet, in px of the game from where she stands."""
    j = joints(p)
    a = math.radians(p["sword"])
    f, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    sole = np.array([0, 3])
    at = {"hand": j["hand_n"], "hand_l": j["hand_f"], "base": j["hand_n"] + f * 3, "tip": j["hand_n"] + f * 35 - n * 5.4, "head": j["head"], "neck": j["neck"], "hip": j["hip"],
          "foot_l": j["foot_f"] + sole, "foot_r": j["foot_n"] + sole, "tail": j["tail"], "bow": j["tail"], "sash_far": j["waist"], "sash_near": j["waist"]}
    return {k: [round(float(v[0] - CX) * BIG, 1), round(float(v[1] - GROUND) * BIG, 1)] for k, v in at.items()}


def pack(pics):
    """Every picture without its empty edge, high ones first, in rows. Gives the sheet and {key: [x, y, w, h, feet x, feet y]}."""
    boxes = {k: im.getbbox() for k, im in pics.items()}
    at, x, y, row = {}, GAP, GAP, 0
    for k in sorted(pics, key=lambda k: (boxes[k][1] - boxes[k][3], k)):
        x0, y0, x1, y1 = boxes[k]
        w, h = x1 - x0, y1 - y0
        if x + w + GAP > WIDE:
            x, y, row = GAP, y + row + GAP, 0
        at[k] = [x, y, w, h, CX * FINE - x0, GROUND * FINE - y0]
        x, row = x + w + GAP, max(row, h)
    sheet = Image.new("RGBA", (WIDE, y + row + GAP))
    for k, n in at.items():
        sheet.paste(pics[k].crop(boxes[k]), (n[0], n[1]))
    return sheet, at


def row(move):
    MOVES.update(EXTRA)
    return paint(move, shadow=False, sub=1 if move in CALM else 2)


def main():
    MOVES.update(EXTRA)
    used = sorted({key for phases in LINKS.values() for keys in phases.values() for key in keys})
    with Pool() as pool:
        names = sorted({k[0] for k in used})
        rows = dict(zip(names, pool.map(row, names)))
    sheet, at = pack({k: rows[k[0]][round(k[1] * (1 if k[0] in CALM else 2))] for k in used})
    with open(os.path.join(ROOT, "art", "hero.json"), encoding="utf-8") as f:
        old = json.load(f)
    lacks = [(c, p) for c in old["clips"] for p in old["clips"][c] if p not in LINKS.get(c, {})]
    data = {"clips": {}, "points": {}, "ways": {}, "steps": {c: old["steps"][c] for c in LINKS if c in old.get("steps", {})},
            "strides": {"run": round(STRIDE * BIG, 2)}, "height_px": 87, "hd": round(FINE / BIG, 4), "painter": mark()}
    for clip, phases in LINKS.items():
        data["clips"][clip] = {p: [at[k] for k in keys] for p, keys in phases.items()}
        data["points"][clip] = {p: [places(pose(*k)) for k in keys] for p, keys in phases.items()}
        if "startup" in phases:
            way = []
            for phase, start in (("startup", -1.0), ("active", 0.0)):
                here = data["points"][clip][phase]
                way += [[round(start + i / len(here), 3), *q["tip"], *q["hand"]] for i, q in enumerate(here)]
            data["ways"][clip] = way + [[1.0, *way[-1][1:]]]
    sheet.save(os.path.join(OUT, "kaia_play.png"), optimize=True)
    with open(os.path.join(OUT, "kaia_play.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
    bad = faults(rows) + ["%s %s of the game has no pictures" % k for k in lacks]
    print("sheet", sheet.size, "pictures", len(used), "clips", len(LINKS))
    print("\n".join(bad) or "no faults found")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
