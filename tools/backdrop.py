#!/usr/bin/env python3
"""Paints the backdrop: a flooded sea cave under Ossen that opens onto a sunset over the drowned city. Our own painting, made by code.
    python3 tools/backdrop.py            writes art/back/sky.png, far.png, mid.png      (needs Pillow and numpy)
    godot --headless --import
Everything is drawn in picture px (480 x 270, one px of the game each) with a few tones and ordered dithering, so it stays pixel art.
Coordinates are those seen when the camera stands lowest: y 222 is the floor. A layer of depth d goes d px for each px of the camera,
so it needs 480*d more width and 186*d more height; the extra height is at the top. game/backdrop.gd shows them with the same numbers."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

W, H = 480, 270
PAN_X, PAN_Y = 480, 186          # how far the camera goes in this room
EDGE = 16                        # px to spare left and right, for the dodge view that slides the layers
DEPTH = {"sky": 0.06, "far": 0.2, "mid": 0.45}
WATERLINE = 184                  # where the drowned city stands in the sea
OUT = os.path.join(os.path.dirname(__file__), "..", "art", "back")
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0


def rgb(*names):
    return np.array([[int(n[i:i + 2], 16) for i in (0, 2, 4)] for n in names], np.float32)


class Layer:
    def __init__(self, name):
        d = DEPTH[name]
        self.name = name
        self.lift = int(math.ceil(PAN_Y * d))                 # rows above the lowest view
        self.w = W + int(math.ceil(PAN_X * d)) + EDGE * 2
        self.h = H + self.lift
        self.px = np.zeros((self.h, self.w, 4), np.float32)
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.x = self.xx - EDGE                               # picture coordinates of each px
        self.y = self.yy - self.lift
        self.dither = np.tile(BAYER, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w]

    def tones(self, field, ramp):
        """field 0..1 -> a colour of the ramp for each px, dithered between two tones."""
        k = np.clip(field, 0, 1) * (len(ramp) - 1)
        low = np.floor(k)
        i = (low + ((k - low - 0.5) * 2.2 + 0.5 > self.dither)).astype(int)
        return ramp[np.clip(i, 0, len(ramp) - 1)]

    def put(self, mask, colours, alpha=1.0):
        a = (mask.astype(np.float32) * alpha)[..., None]
        self.px[..., :3] = self.px[..., :3] * (1 - a) + colours * a
        self.px[..., 3:] = np.maximum(self.px[..., 3:], a * 255)

    def glow(self, cx, cy, r, colour, strength=0.6, steps=5):
        """Light round a point, in rings of a few strengths."""
        far = np.hypot(self.x - cx, (self.y - cy) * 1.15) / r
        k = np.clip(1 - far, 0, 1) ** 1.6 * steps
        k = np.floor(k + self.dither) / steps * strength
        on = self.px[..., 3] > 0
        self.px[..., :3] += (np.array(colour, np.float32) - self.px[..., :3]) * np.clip(k, 0, 1)[..., None] * on[..., None]

    def poly(self, points):
        """A mask of a polygon given in picture coordinates."""
        im = Image.new("1", (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([(x + EDGE, y + self.lift) for x, y in points], fill=1)
        return np.array(im)

    def save(self):
        os.makedirs(OUT, exist_ok=True)
        Image.fromarray(np.clip(self.px, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, self.name + ".png"))


def noise(layer, cell_x, cell_y, seed):
    """Smooth value noise 0..1."""
    rng = np.random.default_rng(seed)
    grid = rng.random((int(layer.h / cell_y) + 3, int(layer.w / cell_x) + 3)).astype(np.float32)
    gx, gy = layer.xx / cell_x, layer.yy / cell_y
    ix, iy = gx.astype(int), gy.astype(int)
    fx, fy = gx - ix, gy - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    top = grid[iy, ix] * (1 - fx) + grid[iy, ix + 1] * fx
    bottom = grid[iy + 1, ix] * (1 - fx) + grid[iy + 1, ix + 1] * fx
    return top * (1 - fy) + bottom * fy


def fbm(layer, cell_x, cell_y, seed, octaves=4):
    out, total, k = 0, 0, 1.0
    for o in range(octaves):
        out = out + noise(layer, max(cell_x / 2 ** o, 1), max(cell_y / 2 ** o, 1), seed + o) * k
        total += k
        k *= 0.55
    return out / total


def moved(mask, dx, dy):
    out = np.zeros_like(mask)
    h, w = mask.shape
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = mask[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


def jagged(points, rough, seed, step=6):
    """A ragged outline along the points."""
    rng = np.random.default_rng(seed)
    out = []
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        n = max(int(math.hypot(x1 - x0, y1 - y0) / step), 1)
        for i in range(n):
            t = i / n
            out.append((x0 + (x1 - x0) * t + rng.uniform(-rough, rough), y0 + (y1 - y0) * t + rng.uniform(-rough, rough)))
    return out


def stone(layer, mask, ramp, rim, sun_x, seed, base=0.42):
    """Paints rock: streaked from top to bottom as water runs down it, darker inward, a lit rim on the side that looks at the sun."""
    streak = fbm(layer, 5, 46, seed, 3)
    lump = fbm(layer, 34, 28, seed + 9, 4)
    shade = base + (streak - 0.5) * 1.1 + (lump - 0.5) * 0.9
    for d, k in ((3, 0.10), (8, 0.08), (16, 0.08)):          # nearer to its lower edge it catches light off the water
        shade = shade + k * (mask & ~moved(mask, 0, -d))
    layer.put(mask, layer.tones(shade, ramp))
    toward = np.where(layer.x < sun_x, -1, 1)
    side = np.where(toward < 0, mask & ~moved(mask, -3, 0), mask & ~moved(mask, 3, 0))
    under = mask & ~moved(mask, 0, -2)
    lit = (side | under) & (streak > 0.36)
    near = np.clip(1.15 - np.abs(layer.x - sun_x) / 300, 0.15, 1)
    layer.put(lit, layer.tones(near * (0.55 + lump * 0.7), rim))
    layer.put((mask & ~moved(mask, 0, 1)) & (lump > 0.55), layer.tones(near * 0.5, rim))


def spike(layer, x, top, length, wide, seed, up=False):
    """A stalactite from the roof, or with up a stalagmite from below."""
    rng = np.random.default_rng(seed)
    way = -1 if up else 1
    left, right = [], []
    n = max(int(length / 7), 3)
    lean = rng.uniform(-0.08, 0.08)
    for i in range(n + 1):
        t = i / n
        half = wide / 2 * (1 - t) ** 0.85 + 0.6
        mid = x + lean * length * t + rng.uniform(-1.6, 1.6)
        left.append((mid - half + rng.uniform(-1.2, 1.2), top + way * length * t))
        right.append((mid + half + rng.uniform(-1.2, 1.2), top + way * length * t))
    return layer.poly(left + right[::-1])


def crystal(layer, x, y, high, wide, lean, ramp):
    """A crystal with three faces: dark, middle, bright, and a white edge."""
    a, tip = math.radians(lean), None
    dx, dy = math.sin(a), -math.cos(a)
    nx, ny = -dy, dx
    tip = (x + dx * high, y + dy * high)
    shoulder = high * 0.74
    pts = [(x - nx * wide / 2, y - ny * wide / 2), (x + dx * shoulder - nx * wide / 2, y + dy * shoulder - ny * wide / 2), tip,
           (x + dx * shoulder + nx * wide / 2, y + dy * shoulder + ny * wide / 2), (x + nx * wide / 2, y + ny * wide / 2)]
    whole = layer.poly(pts)
    layer.put(whole, ramp[1])
    layer.put(layer.poly([pts[0], pts[1], tip, (x + dx * shoulder, y + dy * shoulder), (x, y)]), ramp[2])
    layer.put(layer.poly([(x + nx * wide / 6, y + ny * wide / 6), (x + dx * shoulder + nx * wide / 6, y + dy * shoulder + ny * wide / 6), tip, pts[3], pts[4]]), ramp[0])
    layer.put(whole & ~moved(whole, 1, 0), ramp[3])


def cluster(layer, x, y, ramp, size=1.0, seed=1):
    rng = np.random.default_rng(seed)
    layer.glow(x, y - 8 * size, 34 * size, ramp[2], 0.45)
    for i, lean in enumerate((-48, 34, -22, 14, -4)):
        crystal(layer, x + (i - 2) * 3.2 * size + rng.uniform(-2, 2), y + rng.uniform(-1, 2), (9 + i * 3.4) * size * rng.uniform(0.8, 1.1),
                (3.6 + i * 0.5) * size, lean + rng.uniform(-7, 7), ramp)


CYAN = rgb("12506e", "1f8fa8", "66e0dc", "e4fff6")
VIOLET = rgb("3b2068", "7a3fa8", "d281e0", "ffe4ff")
GOLD = rgb("7a3a14", "d07a1c", "ffc24a", "fff0b8")


# ------------------------------------------------------------------------------------------------ the sunset

def sky():
    s = Layer("sky")
    everywhere = np.ones((s.h, s.w), bool)
    # from deep violet above to gold on the sea
    ramp = rgb("140a2e", "22104a", "3a1761", "5c2070", "8a2c70", "b84466", "dc6650", "f08c3c", "fab23c", "ffd25a", "ffe88c")
    up = np.clip((s.y + 30) / 172, 0, 1)
    sun_x, sun_y = 236, 126
    glow = np.clip(1 - np.hypot((s.x - sun_x) / 1.7, s.y - sun_y) / 130, 0, 1)
    s.put(everywhere, s.tones(up ** 1.25 * 0.86 + glow * 0.28, ramp))
    # great clouds, lit from below by the low sun
    warp = (fbm(s, 70, 40, 3) - 0.5) * 60
    body = fbm(s, 120, 34, 11, 5) + (warp / 200)
    bands = np.clip(1 - np.abs(s.y - 46) / 105, 0, 1)
    dense = body * 0.85 + bands * 0.28
    cloud = dense > 0.66
    lit = np.clip((dense - moved(dense, 0, -7)) * 6 + 0.34, 0, 1) * 0.7 + glow * 0.55 + np.clip(s.y / 260, 0, 0.3)
    cramp = rgb("1c0c34", "351252", "571c5e", "85285c", "b83c4c", "dc5c30", "f4862c", "ffb342", "ffdc7a")
    s.put(cloud, s.tones(lit, cramp))
    s.put(cloud & ~moved(cloud, 0, -2) & (glow > 0.12), s.tones(0.62 + glow * 0.6, cramp))
    small = (fbm(s, 60, 9, 23, 4) > 0.64) & (s.y > 60) & (s.y < 132)
    s.put(small, s.tones(0.52 + glow * 0.6, cramp))
    # the sun
    disc = np.hypot(s.x - sun_x, s.y - sun_y) < 19
    s.put(disc, s.tones(0.75 + (sun_y - s.y) / 60, rgb("ffb43c", "ffd86a", "fff0b4", "fffbe4")))
    s.glow(sun_x, sun_y, 70, (255, 214, 110), 0.55)
    # the sea and the light on it
    sea = s.y >= 142
    s.put(sea, s.tones(np.clip((s.y - 142) / 70, 0, 1), rgb("b8506a", "7a3a74", "48286a", "2a1c56", "1a1644", "101232")))
    ripple = noise(s, 9, 1.2, 41)
    path = np.clip(1 - np.abs(s.x - sun_x) / (16 + (s.y - 142) * 1.3), 0, 1)
    s.put(sea & (ripple + path * 0.5 - np.clip((s.y - 184) / 60, 0, 0.45) > 0.9) & (path > 0), s.tones(path - np.clip((s.y - 190) / 80, 0, 0.5), rgb("c8506a", "f08c3c", "ffd25a", "fff0b4")))
    s.save()


# ------------------------------------------------------------------------------------------------ the city and the mouth of the cave

def far():
    s = Layer("far")
    rng = np.random.default_rng(7)
    # the drowned city: towers, gables and an old aqueduct, black against the glow
    city = np.zeros((s.h, s.w), bool)
    windows = []
    x = -EDGE
    while x < s.w - EDGE:
        wide, high = int(rng.integers(14, 34)), int(rng.integers(16, 46))
        base = 176
        city |= s.poly([(x, WATERLINE), (x, base - high), (x + wide, base - high), (x + wide, WATERLINE)])
        if rng.random() < 0.5:
            city |= s.poly([(x - 2, base - high), (x + wide / 2, base - high - wide * 0.55), (x + wide + 2, base - high)])
        for _ in range(int(rng.integers(0, 3))):
            windows.append((x + int(rng.integers(3, max(wide - 4, 4))), base - int(rng.integers(8, max(high - 2, 9)))))
        x += wide + int(rng.integers(-2, 12))
    for tx, th in ((92, 104), (330, 82), (486, 96)):                       # towers
        city |= s.poly([(tx - 9, WATERLINE), (tx - 8, 176 - th), (tx + 8, 176 - th), (tx + 9, WATERLINE)])
        city |= s.poly([(tx - 12, 178 - th), (tx - 11, 172 - th), (tx + 11, 172 - th), (tx + 12, 178 - th)])
        city |= s.poly([(tx - 10, 172 - th), (tx, 150 - th), (tx + 10, 172 - th)])
        windows += [(tx - 2, 188 - th), (tx - 2, 204 - th)]
    for ax in range(352, 470, 30):                                          # the arches of the aqueduct
        city |= s.poly([(ax, WATERLINE), (ax, 140), (ax + 30, 140), (ax + 30, WATERLINE), (ax + 24, WATERLINE), (ax + 24, 164), (ax + 19, 154), (ax + 15, 152), (ax + 11, 154), (ax + 6, 164), (ax + 6, WATERLINE)])
    s.put(city, s.tones(np.clip((s.y - 110) / 120, 0, 1) * 0.8 + (fbm(s, 4, 4, 5, 2) - 0.5) * 0.25, rgb("6a2a62", "48205c", "2e1a52", "1c1646", "141238")))
    near = np.clip(1 - np.abs(s.x - 236) / 250, 0, 1)
    s.put(city & ~moved(city, 0, 1), s.tones(near, rgb("5c2a6c", "a8446c", "f08c4c", "ffc86a")))
    for wx, wy in windows:
        w = s.poly([(wx, wy), (wx + 2, wy), (wx + 2, wy + 3), (wx, wy + 3)])
        s.put(w, rgb("ffc24a")[0])
    # the water under the city: its image broken into rows, and gold from the windows
    flipped = np.zeros_like(city)
    line = WATERLINE + s.lift
    for row in range(line, s.h):
        src = line - 1 - int((row - line) * 1.3)
        if src >= 0:
            flipped[row] = np.roll(city[src], int(round(math.sin(row * 1.7) * min((row - line) * 0.12, 4))))
    ripple = noise(s, 7, 1.0, 55)
    s.put(flipped & (ripple < 0.66), s.tones(np.clip((s.y - WATERLINE) / 60, 0, 1), rgb("3a1c58", "241a50", "181844", "101234")), 0.92)
    for wx, wy in windows:
        ry = WATERLINE + int((WATERLINE - wy) * 0.75)
        for k in range(5):
            streak = s.poly([(wx - 2 + k % 2, ry + k * 4), (wx + 3 + k % 2, ry + k * 4), (wx + 3 + k % 2, ry + k * 4 + 1), (wx - 2 + k % 2, ry + k * 4 + 1)])
            s.put(streak, rgb("d07a1c")[0], 1.0 - k * 0.18)
    s.put((s.y == WATERLINE) & city, rgb("a8446c")[0], 0.8)
    # low mist on the water, so that whoever stands before it is seen
    mist = np.clip(1 - np.abs(s.y - 196) / 24, 0, 1) * (0.35 + fbm(s, 70, 8, 61) * 0.8)
    s.put((mist > s.dither * 0.9 + 0.15) & (s.y > 172), rgb("2a3670")[0], 0.75)
    # the mouth of the cave: roof and walls that frame the light
    rock = rgb("120a26", "1b1138", "261848", "352058", "452a66", "583474")
    rim = rgb("6a2a70", "a8385c", "e0603c", "ff9a3c", "ffd46a")
    roof = s.poly(jagged([(-20, -90), (s.w, -90), (s.w, 44), (500, 26), (448, 40), (392, 12), (330, 30), (262, -2), (190, 24), (128, 6), (70, 46), (-20, 30)], 5, 3))
    for i, (sx, ln, wd) in enumerate([(28, 62, 26), (62, 40, 16), (104, 74, 22), (150, 28, 14), (196, 46, 18), (302, 34, 16), (356, 62, 24), (384, 26, 12), (430, 48, 18),
                                       (478, 80, 28), (522, 38, 18), (560, 56, 22), (8, 30, 14), (240, 16, 10)]):
        roof |= spike(s, sx, 14 + (i * 7) % 18, ln, wd, 100 + i)
    left = s.poly(jagged([(-20, 20), (30, 34), (54, 80), (34, 118), (58, 156), (44, 190), (74, 214), (66, 300), (-20, 300)], 6, 5))
    right = s.poly(jagged([(s.w, 16), (500, 40), (470, 96), (492, 130), (458, 168), (478, 196), (440, 224), (446, 300), (s.w, 300)], 6, 6))
    stone(s, roof | left | right, rock, rim, 236, 17, 0.4)
    pillars = np.zeros((s.h, s.w), bool)
    for i, (px_, h_, w_) in enumerate([(66, 58, 26), (92, 30, 16), (430, 66, 24), (408, 34, 18), (520, 50, 28)]):
        pillars |= spike(s, px_, 226, h_, w_, 200 + i, up=True)
    stone(s, pillars, rock, rim, 236, 29, 0.45)
    cluster(s, 52, 150, VIOLET, 0.9, 3)
    cluster(s, 470, 132, CYAN, 0.9, 4)
    s.glow(236, 118, 170, (255, 150, 70), 0.16)
    s.save()


# ------------------------------------------------------------------------------------------------ the near rocks and crystals

def mid():
    s = Layer("mid")
    rock = rgb("080a1c", "0d1230", "131c42", "1b2a56", "25396a", "31507e")
    rim = rgb("24406e", "2a6a92", "3ea6ac", "86e4cc")
    hung = np.zeros((s.h, s.w), bool)
    for i, (sx, ln, wd) in enumerate([(14, 92, 34), (46, 46, 18), (118, 34, 16), (146, 58, 20), (268, 30, 14), (398, 44, 18), (430, 96, 32), (466, 52, 20),
                                       (584, 70, 28), (620, 34, 16), (666, 84, 30), (706, 40, 18)]):
        hung |= spike(s, sx, -s.lift - 4, ln + s.lift * 0.62, wd, 300 + i)
    hung |= s.poly(jagged([(-20, -200), (s.w, -200), (s.w, -44), (600, -32), (500, -52), (380, -30), (250, -58), (120, -34), (-20, -44)], 6, 8))
    stone(s, hung, rock, rim, 250, 33, 0.38)
    banks = s.poly(jagged([(-20, 132), (26, 150), (40, 186), (86, 204), (104, 228), (100, 300), (-20, 300)], 4, 9))
    banks |= s.poly(jagged([(232, 300), (262, 228), (275, 210), (284, 222), (296, 216), (326, 300)], 3, 10, 4))
    banks |= s.poly(jagged([(s.w, 124), (652, 154), (640, 190), (592, 204), (574, 232), (580, 300), (s.w, 300)], 4, 11))
    stone(s, banks, rock, rim, 250, 39, 0.4)
    # a drowned arch and a broken post of the old quarter
    arch = s.poly([(486, 240), (486, 150), (494, 132), (508, 122), (524, 120), (540, 124), (550, 134), (538, 140), (526, 134), (512, 136), (502, 146), (500, 162), (500, 240)])
    arch |= s.poly([(482, 150), (504, 150), (504, 156), (482, 156)])
    stone(s, arch, rock, rim, 250, 45, 0.55)
    cluster(s, 30, 156, CYAN, 1.25, 11)
    cluster(s, 88, 212, VIOLET, 0.8, 12)
    cluster(s, 279, 216, GOLD, 0.55, 13)
    cluster(s, 660, 160, VIOLET, 1.2, 14)
    cluster(s, 596, 210, CYAN, 0.8, 15)
    cluster(s, 430, -s.lift + 118, CYAN, 0.45, 16)
    s.save()


if __name__ == "__main__":
    sky()
    far()
    mid()
    print("painted art/back: sky, far, mid")
