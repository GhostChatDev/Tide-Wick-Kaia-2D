#!/usr/bin/env python3
"""Kaia's pixel art sprite kit. Needs numpy and Pillow.

    python3 tools/pixel/make_kit.py                    paints art/pixel/: kaia.png (sheet), kaia.json, kaia_frames.tres (Godot), preview.gif
    python3 tools/pixel/make_kit.py look run slash_1   only a large picture of these moves, shots/pixel.png

Poses: moves.py. Shapes, colours and face: body.py. How the parts lie over each other, cloak and hair: figure.py."""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from body import CX, FINE, GROUND, H, W, joints    # noqa: E402
from figure import Cloth, draw, ground_shadow      # noqa: E402
from moves import MOVES, STAND, pose               # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "art", "pixel")
COLUMNS = 14
CELL = (W * 3 // 2, H * 3 // 2)      # of the kit; the game's own sheet is FINE px for one
STEPS = 4                    # steps of the cloth between two pictures


def light(m, at):
    """The blade's light, flash or smoke at picture `at`, which may lie between two: there it goes over into the next."""
    fx, i, part = m.get("fx", {}), int(at), at - int(at)
    here, then = fx.get(i), fx.get(i + 1)
    if part == 0:
        return here
    if here is None:                                           # the blade is on its way: a short light behind it
        return ("arc", then[1], then[1] + (then[2] - then[1]) * 0.45, then[3]) if then and then[0] == "arc" else None
    if here[0] == "arc":
        if then and then[0] == "arc":
            return ("arc",) + tuple((a + b) / 2 for a, b in zip(here[1:], then[1:]))
        return ("arc", here[1] + (here[2] - here[1]) * 0.6, here[2], here[3])
    if here[0] == "flash":
        return ("flash", here[1] * 0.6)
    if here[0] == "smoke":
        return ("smoke", (here[1] + then[1]) / 2 if then and then[0] == "smoke" else min(here[1] + 0.15, 0.95))
    return here[:2] + (here[2] * 0.75,) + here[3:]


def paint(move, shadow=True, sub=1):
    """All pictures of one move. sub: 2 paints one more between every two."""
    m = MOVES[move]
    n, wind = m["n"], m["wind"]
    first = m.get("from") or (pose(move, 0) if m["loop"] else STAND)
    cloth = Cloth(joints(first))
    out = []
    calm = MOVES["idle"]["wind"] if not m["loop"] and "from" not in m else wind
    for i in range(480):                                       # the cloth comes to rest in the wind first
        if m["loop"]:
            f = i / STEPS
            cloth.step(joints(pose(move, f)), wind, f / n % 1.0)
        else:
            cloth.step(joints(first), calm, i / 48 % 1.0)
    for tick in range(1 - STEPS, (n if m["loop"] else n - 1) * STEPS + (0 if m["loop"] else 1)):
        at = tick / STEPS
        part = max(at, 0) / max(n - 1, 1)
        end = m.get("calm", wind)
        w = tuple(a + (b - a) * max(0, part * 2 - 1) for a, b in zip(wind, end))
        if m["loop"]:
            cloth.step(joints(pose(move, at % n)), w, at / n % 1.0)
        else:
            cloth.step(joints(pose(move, max(at, 0))), w, at / 12 % 1.0)
        if tick < 0 or tick * sub % STEPS:
            continue
        p = pose(move, at)
        px = draw(p, cloth, light(m, at))
        if shadow:
            j = joints(p)
            air = max(0.0, GROUND - 3 - max(j["foot_n"][1], j["foot_f"][1]))
            px = ground_shadow(px, j, air)
        out.append(Image.fromarray(px, "RGBA"))
    return out


def on_grey(im, scale, colour=(68, 68, 68, 255)):
    back = Image.new("RGBA", im.size, colour)
    back.alpha_composite(im)
    return back.convert("RGB").resize((im.width * scale, im.height * scale), Image.NEAREST)


def look(names):
    rows = [[small(im) for im in paint(k)] for k in names]
    wide = max(len(r) for r in rows)
    sheet = Image.new("RGBA", (CELL[0] * wide, CELL[1] * len(rows)))
    for y, r in enumerate(rows):
        for x, im in enumerate(r):
            sheet.paste(im, (x * CELL[0], y * CELL[1]))
    os.makedirs(os.path.join(ROOT, "shots"), exist_ok=True)
    on_grey(sheet, 1).save(os.path.join(ROOT, "shots", "pixel.png"))


def small(im):
    """A picture of the kit: a cell small enough that the whole kit stays under 4096 px."""
    return im.resize(CELL, Image.LANCZOS)


def godot_file(rows):
    """The kit as SpriteFrames: put it in an AnimatedSprite2D."""
    parts, anims, k = [], [], 0
    for y, (name, pics) in enumerate(rows.items()):
        frames = []
        for x in range(len(pics)):
            k += 1
            parts.append('[sub_resource type="AtlasTexture" id="p%d"]\natlas = ExtResource("1")\nregion = Rect2(%d, %d, %d, %d)\n' % (k, x * CELL[0], y * CELL[1], *CELL))
            frames.append('{\n"duration": 1.0,\n"texture": SubResource("p%d")\n}' % k)
        anims.append('{\n"frames": [%s],\n"loop": %s,\n"name": &"%s",\n"speed": %.1f\n}' % (", ".join(frames), str(MOVES[name]["loop"]).lower(), name, MOVES[name]["fps"]))
    head = '[gd_resource type="SpriteFrames" load_steps=%d format=3]\n\n[ext_resource type="Texture2D" path="res://art/pixel/kaia.png" id="1"]\n\n' % (k + 2)
    return head + "\n".join(parts) + "\n[resource]\nanimations = [" + ", ".join(anims) + "]\n"


def faults(rows):
    """What a machine can see: cut off at an edge of the cell, a loop that jumps."""
    found = []
    for name, pics in rows.items():
        a = [np.asarray(i) for i in pics]
        for i, p in enumerate(a):
            on = p[..., 3] > 0
            if on[0].any() or on[-1].any() or on[:, 0].any() or on[:, -1].any():
                found.append("%s %d touches the edge of its cell" % (name, i))
        if MOVES[name]["loop"]:
            d = [int((a[i] != a[(i + 1) % len(a)]).any(2).sum()) for i in range(len(a))]
            if d[-1] > 1.35 * max(d[:-1]):
                found.append("%s jumps where the loop closes: %s" % (name, d))
    return found


def main():
    if sys.argv[1:2] == ["look"]:
        look(sys.argv[2:])
        return
    os.makedirs(OUT, exist_ok=True)
    rows = {k: [small(im) for im in paint(k)] for k in MOVES}
    sheet = Image.new("RGBA", (CELL[0] * COLUMNS, CELL[1] * len(rows)))
    for y, pics in enumerate(rows.values()):
        for x, im in enumerate(pics):
            sheet.paste(im, (x * CELL[0], y * CELL[1]))
    sheet.save(os.path.join(OUT, "kaia.png"), optimize=True)
    data = {"cell": CELL, "feet": [CX * 3 // 2, GROUND * 3 // 2], "moves": {k: {"row": y, "pictures": len(v), "fps": MOVES[k]["fps"], "loop": MOVES[k]["loop"]} for y, (k, v) in enumerate(rows.items())}}
    with open(os.path.join(OUT, "kaia.json"), "w") as f:
        json.dump(data, f, indent=1)
    with open(os.path.join(OUT, "kaia_frames.tres"), "w") as f:
        f.write(godot_file(rows))
    film, times = [], []
    for k, pics in rows.items():
        for im in pics * (3 if MOVES[k]["loop"] else 1):
            film.append(on_grey(im, 1).quantize(48, dither=Image.Dither.NONE))
            times.append(round(1000 / MOVES[k]["fps"] / 10) * 10)
        times[-1] += 0 if MOVES[k]["loop"] else 250
    film[0].save(os.path.join(OUT, "preview.gif"), save_all=True, append_images=film[1:], duration=times, loop=0, optimize=False, disposal=1)
    print("sheet", sheet.size, "pictures", sum(map(len, rows.values())), "one px of a pose is %d in the game's sheet" % FINE)
    bad = faults(rows)
    print("\n".join(bad) or "no faults found")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
