#!/usr/bin/env python3
"""Paints the backdrop: the flooded clock hall of Ossen's harbour tower. Tall arched windows onto a sunset over the drowned city, a great amber
clock, brass wheels, and through the broken roof the night, the moon and the clock towers. Our own painting, made by code.
    python3 tools/backdrop.py            writes art/back/sky.png, far.png, mid.png      (needs Pillow and numpy)
    godot --headless --import
Everything is drawn in picture px (480 x 270, one px of the game each) with a few tones and ordered dithering, so it stays pixel art.
Coordinates are those seen when the camera stands lowest: y 222 is the floor. A layer of depth d goes d px for each px of the camera,
so it needs 480*d more width and 186*d more height; the extra height is at the top. game/backdrop.gd shows them with the same numbers."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 480, 270
K = 2                            # px of the picture for one of the game (GameData.HD): coordinates below stay those of the game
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
        self.lift = int(math.ceil(PAN_Y * d))                 # game px above the lowest view
        self.wide = W + int(math.ceil(PAN_X * d)) + EDGE * 2
        self.high = H + self.lift
        self.w, self.h = self.wide * K, self.high * K
        self.px = np.zeros((self.h, self.w, 4), np.float32)
        self.yy, self.xx = (np.mgrid[0:self.h, 0:self.w].astype(np.float32) + 0.5) / K
        self.x = self.xx - EDGE                               # game coordinates of each px
        self.y = self.yy - self.lift

    def tones(self, field, ramp):
        """field 0..1 -> a colour of the ramp, sliding softly from tone to tone."""
        k = np.clip(field, 0, 1) * (len(ramp) - 1)
        low = np.clip(np.floor(k).astype(int), 0, len(ramp) - 2)
        t = np.clip(k - low, 0, 1)
        t = t * t * (3 - 2 * t)
        return ramp[low] * (1 - t[..., None]) + ramp[low + 1] * t[..., None]

    def put(self, mask, colours, alpha=1.0):
        a = (mask.astype(np.float32) * alpha)[..., None]
        self.px[..., :3] = self.px[..., :3] * (1 - a) + colours * a
        self.px[..., 3:] = np.maximum(self.px[..., 3:], a * 255)

    def wash(self, colour, amount):
        """A painterly veil over the whole layer: a soft colour wash with no alpha."""
        self.px[..., :3] += (np.array(colour, np.float32) - self.px[..., :3]) * np.asarray(amount, np.float32)[..., None]

    def streaks(self, seed, count, colour, alpha, wide=1.4, slant=0.35):
        """Diagonal rain streaks across the layer, like rain in the reference."""
        rng = np.random.default_rng(seed)
        for _ in range(count):
            x0, y0 = rng.uniform(-20, self.wide + 20), rng.uniform(-20, self.high + 20)
            length = rng.uniform(14, 30)
            x1, y1 = x0 - slant * length, y0 + length
            s = self.poly([(x0, y0), (x1, y1), (x1 + wide, y1), (x0 + wide, y0)])
            self.put(s, np.array(colour, np.float32), alpha)

    def glow(self, cx, cy, r, colour, strength=0.6):
        """Light round a point."""
        far = np.hypot(self.x - cx, (self.y - cy) * 1.15) / r
        k = np.clip(1 - far, 0, 1) ** 1.8 * strength
        on = self.px[..., 3] / 255.0
        self.px[..., :3] += (np.array(colour, np.float32) - self.px[..., :3]) * (np.clip(k, 0, 1) * on)[..., None]

    def poly(self, points):
        """A mask of a polygon given in game coordinates."""
        im = Image.new("1", (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([((x + EDGE) * K, (y + self.lift) * K) for x, y in points], fill=1)
        return np.array(im)

    def paint(self, seed, much=14.0):
        """The hand of a painter over all of it: soft dabs, a little lighter and darker."""
        dab = (fbm(self, 9, 5, seed, 3) - 0.5) + (fbm(self, 26, 18, seed + 5, 3) - 0.5) * 0.8
        self.px[..., :3] += (dab * much)[..., None]

    def haze(self, colour, amount):
        self.px[..., :3] += (np.array(colour, np.float32) - self.px[..., :3]) * np.asarray(amount, np.float32)[..., None]

    def save(self, blur=0.0, grain=0.0):
        os.makedirs(OUT, exist_ok=True)
        im = Image.fromarray(np.clip(self.px, 0, 255).astype(np.uint8), "RGBA")
        if grain:
            rng = np.random.default_rng(991)
            noise = rng.normal(0, grain, (im.height, im.width, 1)).astype(np.float32)
            arr = np.clip(np.array(im).astype(np.float32) + noise, 0, 255).astype(np.uint8)
            im = Image.fromarray(arr, "RGBA")
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        im.save(os.path.join(OUT, self.name + ".png"))


def noise(layer, cell_x, cell_y, seed):
    """Smooth value noise 0..1."""
    rng = np.random.default_rng(seed)
    grid = rng.random((int(layer.high / cell_y) + 3, int(layer.wide / cell_x) + 3)).astype(np.float32)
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
    dx, dy = dx * K, dy * K
    out = np.zeros_like(mask)
    h, w = mask.shape
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = mask[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


STONE = rgb("3a3a5a", "4a4a6a", "5a5a7c", "6a6a8c", "7a7a9c", "8a8abc", "9aa0c2", "c2c4d0", "d8d4cc")
WARM = rgb("7a6a88", "9a8aa4", "c2a8a8", "e8c8a0", "f8dca0", "fff0c8")
BRASS = rgb("26140c", "4a2a10", "7c4e1a", "b07c26", "e0ac3c", "ffd870", "fff0b8")
GLASS = rgb("5a1c12", "983a16", "d8661e", "f8942a", "ffbc48", "ffdc80", "fff2bc")


# ------------------------------------------------------------------------------------------------ night above, sunset below

def sky():
    s = Layer("sky")
    everywhere = np.ones((s.h, s.w), bool)
    ramp = rgb("5558a0", "6b6bb8", "7f83bd", "8a8bc8", "9a9ac9", "aab0cb", "c2b7c8", "d9b3ae", "ecb49a", "f8bd7e", "f8d78a", "ffeaa0")
    up = np.clip((s.y + 6) / 168, 0, 1)
    sun_x, sun_y = 250, 134
    glow = np.clip(1 - np.hypot((s.x - sun_x) / 1.7, s.y - sun_y) / 120, 0, 1)
    s.put(everywhere, s.tones(up ** 1.15 * 0.84 + glow * 0.26, ramp))
    rng = np.random.default_rng(2)
    for _ in range(90):
        sx, sy = rng.uniform(-10, s.wide - 20), rng.uniform(-12, 52)
        s.put((np.abs(s.x - sx) < 0.6) & (np.abs(s.y - sy) < 0.6), rgb("e8e4ff")[0], rng.uniform(0.35, 0.95))
    warp = (fbm(s, 70, 40, 3) - 0.5) * 60
    body = fbm(s, 110, 26, 11, 5) + warp / 200
    dense = body * 0.85 + np.clip(1 - np.abs(s.y - 84) / 62, 0, 1) * 0.26
    cloud = dense > 0.68
    lit = np.clip((dense - moved(dense, 0, -6)) * 6 + 0.34, 0, 1) * 0.7 + glow * 0.55 + np.clip((s.y - 40) / 260, 0, 0.3)
    cramp = rgb("6a6ca8", "7f83bd", "8a8bc8", "aab0cb", "c2b7c8", "d9b3ae", "ecb49a", "f8bd7e", "f8d78a")
    s.put(cloud, s.tones(lit, cramp))
    s.put(cloud & ~moved(cloud, 0, -2) & (glow > 0.1), s.tones(0.6 + glow * 0.6, cramp))
    disc = np.hypot(s.x - sun_x, s.y - sun_y) < 22
    s.put(disc, s.tones(0.55 + (sun_y - s.y) / 50, rgb("ffd98a", "ffeaa0", "fff2c4", "fff8dc")))
    s.glow(sun_x, sun_y, 90, (255, 228, 160), 0.5)
    s.paint(101, 10.0)
    s.wash((138, 139, 200), 0.10)
    s.save(1.1, grain=3.0)


# ------------------------------------------------------------------------------------------------ the city, the towers and the moon

def clock_face(layer, cx, cy, r, hour, minute):
    """A lit dial: brass rim, amber glass, twelve marks and two hands."""
    far = np.hypot(layer.x - cx, layer.y - cy)
    layer.put(far < r + 3, layer.tones(0.3 + (cy - layer.y) / (r * 3) + (cx - layer.x) / (r * 4), BRASS))
    layer.put(far < r, BRASS[1])
    layer.put(far < r - 1.5, layer.tones(1.0 - far / r * 0.55 + (cy - layer.y) / (r * 6), GLASS))
    for i in range(12):
        a = math.radians(i * 30)
        for k in np.linspace(0.72, 0.9 if i % 3 else 0.92, 8):
            px, py = cx + math.sin(a) * r * k, cy - math.cos(a) * r * k
            layer.put(np.hypot(layer.x - px, layer.y - py) < (1.3 if i % 3 == 0 and r > 20 else 0.7), BRASS[0])
    for turn, long, wide in ((hour * 30 + minute * 0.5, 0.5, 2.4), (minute * 6, 0.76, 1.4)):
        a = math.radians(turn)
        dx, dy = math.sin(a), -math.cos(a)
        nx, ny = -dy * wide * r / 56, dx * wide * r / 56
        layer.put(layer.poly([(cx - dx * r * 0.12 + nx, cy - dy * r * 0.12 + ny), (cx + dx * r * long, cy + dy * r * long),
                              (cx - dx * r * 0.12 - nx, cy - dy * r * 0.12 - ny)]), BRASS[0])
    layer.put(far < max(r * 0.08, 1.2), BRASS[4])


def far():
    s = Layer("far")
    rng = np.random.default_rng(7)
    # the moon, high over the roofs
    mx, my = 468, 18
    moon = np.hypot(s.x - mx, s.y - my) < 30
    s.put(np.hypot(s.x - mx, s.y - my) < 38, rgb("6a5a9c")[0], 0.28)
    s.put(np.hypot(s.x - mx, s.y - my) < 33, rgb("8c7cb4")[0], 0.35)
    s.put(moon, s.tones(0.72 + (mx - s.x + my - s.y) / 110 + (fbm(s, 9, 9, 71, 3) - 0.5) * 0.9, rgb("9c96b4", "c4bcc4", "e4dcc8", "fbf4d8")))
    city = np.zeros((s.h, s.w), bool)
    windows = []
    x = -EDGE
    while x < s.wide - EDGE:
        wide, high = int(rng.integers(12, 30)), int(rng.integers(14, 40))
        base = 176
        city |= s.poly([(x, 300), (x, base - high), (x + wide, base - high), (x + wide, 300)])
        if rng.random() < 0.6:
            city |= s.poly([(x - 2, base - high), (x + wide / 2, base - high - wide * 0.6), (x + wide + 2, base - high)])
        for _ in range(int(rng.integers(0, 3))):
            windows.append((x + int(rng.integers(3, max(wide - 4, 4))), base - int(rng.integers(6, max(high - 2, 7)))))
        x += wide + int(rng.integers(-4, 2))
    for tx, th, half in ((130, 132, 17), (330, 84, 11), (540, 108, 13)):                   # the clock towers
        top = 176 - th
        city |= s.poly([(tx - half - 2, 300), (tx - half, top), (tx + half, top), (tx + half + 2, 300)])
        city |= s.poly([(tx - half - 4, top + 3), (tx - half - 3, top - 4), (tx + half + 3, top - 4), (tx + half + 4, top + 3)])
        city |= s.poly([(tx - half + 2, top - 4), (tx - half + 3, top - 20), (tx + half - 3, top - 20), (tx + half - 2, top - 4)])
        city |= s.poly([(tx - half, top - 20), (tx, top - 20 - half * 2.1), (tx + half, top - 20)])
        city |= s.poly([(tx - 1, top - 20 - half * 2.6), (tx + 1, top - 20 - half * 2.6), (tx + 1, top - 18 - half * 2), (tx - 1, top - 18 - half * 2)])
        for side in (-1, 1):
            city |= s.poly([(tx + side * half - 2, top - 4), (tx + side * half, top - 18), (tx + side * half + 2, top - 4)])
        windows += [(tx - 4, top - 15), (tx + 2, top - 15), (tx - 1, top + half * 2 + 14)]
    s.put(city, s.tones(np.clip((s.y - 40) / 170, 0, 1) * 0.8 + (fbm(s, 4, 4, 5, 2) - 0.5) * 0.22, rgb("4c4a72", "5c5a82", "6a68a0", "7a78ac", "8a8abc", "9aa0c2")))
    near = np.clip(1 - np.abs(s.x - 250) / 280, 0, 1)
    s.put(city & ~moved(city, 0, 1) & (s.y > 60), s.tones(near, rgb("7a78ac", "aab0cb", "c2b7c8", "e8c8a0")))
    s.put(city & ~moved(city, 1, 0) & (s.y <= 60), rgb("9aa0c2")[0], 0.8)
    for wx, wy in windows:
        s.put(s.poly([(wx, wy), (wx + 2, wy), (wx + 2, wy + 3), (wx, wy + 3)]), rgb("ffe0a0")[0])
    clock_face(s, 130, 176 - 132 + 17, 11, 10, 8)
    clock_face(s, 540, 176 - 108 + 14, 8, 4, 40)
    s.haze((200, 190, 220), np.clip((s.y - 60) / 180, 0, 0.32))          # pale rainy air over the water
    s.paint(102, 12.0)
    s.streaks(201, 110, (200, 216, 255), 0.35, wide=1.2)
    s.save(1.1, grain=3.0)


# ------------------------------------------------------------------------------------------------ the hall

BAY = 132                        # from one window to the next
CLOCK_X = 348                    # the middle of the bay with the great clock: the middle of the screen when the fight begins
SPRING, SILL = 66, 178           # where the arches begin to bend, and the foot of the windows


def arch(layer, cx, half, spring, base):
    """A pointed arch as a mask."""
    r = half * 1.5
    pts = [(cx - half, base), (cx - half, spring)]
    top = spring - math.sqrt(max(r * r - (r - half) ** 2, 0))
    for i in range(1, 12):
        y = spring + (top - spring) * i / 11
        x = cx - half + r - math.sqrt(max(r * r - (spring - y) ** 2, 0))
        pts.append((x, y))
    pts += [(2 * cx - x, y) for x, y in pts[::-1]]
    return layer.poly(pts)


def blocks(layer, mask, ramp, base, seed, wide=19, high=10):
    """Cut stone: blocks in courses, each a little lighter or darker, with dark joints and a lit upper edge."""
    row = np.floor(layer.y / high).astype(int)
    col = np.floor((layer.x + (row % 2) * wide / 2) / wide).astype(int)
    each = ((np.sin(row * 12.9898 + col * 78.233 + seed) * 43758.5453) % 1.0).astype(np.float32)
    shade = base + (each - 0.5) * 0.14 + (fbm(layer, 22, 18, seed, 4) - 0.5) * 0.34
    joint = (np.mod(layer.y, high) < 1) | (np.mod(layer.x + (row % 2) * wide / 2, wide) < 1)
    lip = (np.mod(layer.y, high) >= 1) & (np.mod(layer.y, high) < 2) & (each > 0.45)
    shade = np.where(joint, shade - 0.17, shade)
    shade = np.where(lip, shade + 0.09, shade)
    layer.put(mask, layer.tones(shade, ramp))


def moulding(layer, x0, x1, y, rows):
    """Stacked stone courses that stand out: (height, how far it grows, tone)."""
    for high, grows, tone in rows:
        layer.put(layer.poly([(x0 - grows, y), (x1 + grows, y), (x1 + grows, y + high), (x0 - grows, y + high)]), STONE[tone])
        y += high


def wheel(layer, cx, cy, r, teeth, turn, shade=0.0):
    """A brass cogwheel with spokes."""
    far = np.hypot(layer.x - cx, layer.y - cy)
    angle = np.arctan2(layer.y - cy, layer.x - cx) + turn
    rim = r + np.where(np.mod(angle * teeth / (2 * math.pi), 1.0) < 0.5, 3.0, 0.0)
    ring = (far < rim) & (far > r * 0.68)
    spokes = (far <= r * 0.68) & (np.abs(np.sin(angle * 2.5)) * far < 2.4)
    mask = ring | spokes | (far < r * 0.2)
    light = 0.42 - shade + (cx - layer.x + cy - layer.y) / (r * 5) + (fbm(layer, 5, 5, 3, 2) - 0.5) * 0.35
    layer.put(mask, layer.tones(light, BRASS))
    layer.put(mask & ~moved(mask, 0, -1), BRASS[0])
    layer.put(mask & ~moved(mask, 0, 1) & (layer.x < cx + r), BRASS[max(int(4 - shade * 6), 1)])


def mid():
    s = Layer("mid")
    bays = [CLOCK_X + BAY * i for i in range(-3, 4)]
    wall = (s.y >= 14)
    holes = np.zeros((s.h, s.w), bool)
    for cx in bays:
        if cx != CLOCK_X:
            holes |= arch(s, cx, 44, SPRING, SILL)
    blocks(s, wall, STONE, 0.33 - np.clip((s.y - 150) / 260, 0, 0.14), 21)
    # the broken gallery above: stumps of pillars against the night
    crown = np.zeros((s.h, s.w), bool)
    rng = np.random.default_rng(5)
    for i, cx in enumerate(bays):
        px_ = cx - BAY // 2
        high = int(rng.integers(20, 74))
        crown |= s.poly([(px_ - 9, 16), (px_ - 9, 14 - high), (px_ - 4, 8 - high), (px_ + 1, 13 - high), (px_ + 9, 6 - high), (px_ + 9, 16)])
        if i % 2 == 0:
            span = arch(s, cx, 57, -22, 16) & ~arch(s, cx, 46, -18, 18) & (s.y < 16) & (s.x < cx + rng.integers(0, 50))
            crown |= span
    blocks(s, crown, STONE, 0.26, 33, 13, 8)
    s.put(crown & ~moved(crown, 1, 0), STONE[6], 0.6)
    s.put(crown & ~moved(crown, 0, 1), STONE[5], 0.7)
    # the windows: a stone ring round each, then the opening, then its tracery
    for cx in bays:
        if cx == CLOCK_X:
            continue
        ring = arch(s, cx, 52, SPRING, SILL) & ~arch(s, cx, 44, SPRING, SILL)
        blocks(s, ring, STONE, 0.52, 44, 9, 9)
        s.put(ring & ~moved(ring, 0, -1), STONE[1])
    s.px[..., 3] = np.where(holes, 0, s.px[..., 3])
    for cx in bays:
        if cx == CLOCK_X:
            continue
        hole = arch(s, cx, 44, SPRING, SILL)
        inner = arch(s, cx, 41, SPRING, SILL + 4)
        edge = hole & ~inner
        s.put(edge, STONE[1])
        s.put(edge & ~moved(edge, 1 if cx > CLOCK_X else -1, 0), s.tones(0.5 + (s.y - 40) / 260, WARM))      # the sunset on the jamb
        bars = hole & ((np.abs(s.x - cx) < 1.6) | (np.abs(np.abs(s.x - cx) - 22) < 0.9) | (np.abs(s.y - SPRING) < 1.6) | (np.abs(s.y - 122) < 0.9))
        rose = np.hypot(s.x - cx, s.y - (SPRING - 24))
        bars |= hole & (np.abs(rose - 13) < 1.5)
        bars |= hole & (rose < 13) & (np.abs(np.sin(np.arctan2(s.y - (SPRING - 24), s.x - cx) * 3)) * rose < 1.1)
        s.put(bars, STONE[0])
        s.put(bars & ~moved(bars, 1, 0) & hole, STONE[3])
    # the great clock: stone ring, brass wheels behind it, and the lit glass
    far_ = np.hypot(s.x - CLOCK_X, s.y - 88)
    ring = (far_ < 57) & (far_ >= 46)
    blocks(s, ring, STONE, 0.55, 55, 11, 11)
    for i in range(24):
        a = math.radians(i * 15)
        s.put(np.hypot(s.x - CLOCK_X - math.sin(a) * 51.5, s.y - 88 + math.cos(a) * 51.5) < 1.8, BRASS[4])
    s.put(ring & ~moved(ring, 0, -1), STONE[0])
    s.put(ring & ~moved(ring, 0, 1) & (s.y < 88), STONE[7])
    for dx, dy, r, t in ((-43, -36, 14, 0.2), (44, -38, 11, 0.7), (42, 42, 17, 0.1), (-44, 43, 10, 0.5)):
        wheel(s, CLOCK_X + dx, 88 + dy, r, int(r * 0.9), t)
    clock_face(s, CLOCK_X, 88, 40, 11, 52)
    s.glow(CLOCK_X, 88, 112, (255, 178, 80), 0.34)
    # pillars between the bays
    for cx in bays:
        px_ = cx - BAY // 2
        shaft = s.poly([(px_ - 11, 46), (px_ + 11, 46), (px_ + 11, 196), (px_ - 11, 196)])
        across = (s.x - px_) / 11
        towards = -np.sign(px_ - CLOCK_X)
        s.put(shaft, s.tones(0.34 + np.sqrt(np.clip(1 - across * across, 0, 1)) * 0.2 + across * towards * 0.16, STONE))
        for groove in (-5, 0, 5):
            s.put(shaft & (np.abs(s.x - px_ - groove) < 0.7), STONE[1], 0.8)
        s.put(shaft & (across * towards > 0.78), s.tones(0.45 + (s.y - 40) / 300, WARM))
        moulding(s, px_ - 11, px_ + 11, 34, ((3, 8, 6), (4, 6, 4), (3, 3, 5), (2, 1, 2)))       # capital
        moulding(s, px_ - 11, px_ + 11, 190, ((3, 2, 5), (4, 5, 4), (6, 8, 3)))                 # base
        s.put((np.hypot(s.x - px_, s.y - 40) < 3.2), BRASS[4])
    # the gallery floor over the windows, with a rail
    moulding(s, -40, s.wide + 40, 6, ((2, 0, 7), (3, 0, 5), (2, 0, 2), (4, 0, 4), (2, 0, 1)))
    for x in range(-12, s.wide, 11):
        s.put(s.poly([(x, -8), (x + 3, -8), (x + 3, 6), (x, 6)]), STONE[2])
        s.put(s.poly([(x, -8), (x + 1, -8), (x + 1, 6), (x, 6)]), STONE[5])
    moulding(s, -40, s.wide + 40, -11, ((1, 0, 6), (3, 0, 3)))
    # under the windows: a dark wainscot with blind arches, so that whoever fights there is seen
    low = s.y >= 196
    blocks(s, low, STONE, 0.14, 66, 24, 12)
    for x in range(-20, s.wide, 44):
        niche = arch(s, x + 22, 14, 222, 250)
        s.put(niche, STONE[1])
        s.put(niche & ~moved(niche, 0, 1), STONE[3])
    moulding(s, -40, s.wide + 40, 196, ((2, 0, 6), (3, 0, 3), (2, 0, 1)))
    # chains, and weights of the clockwork
    for x, long in ((CLOCK_X - 118, 62), (CLOCK_X + 118, 48), (CLOCK_X - 250, 38), (CLOCK_X + 250, 70)):
        for y in range(14, 14 + long, 5):
            s.put((np.abs(s.x - x) < (1.6 if y % 10 < 5 else 0.6)) & (np.abs(s.y - y) < 2.6), BRASS[2])
        weight = s.poly([(x - 5, 14 + long), (x + 5, 14 + long), (x + 4, 30 + long), (x - 4, 30 + long)])
        s.put(weight, s.tones(0.45 + (x - s.x) / 16, BRASS))
    s.paint(103, 17.0)
    s.haze((70, 72, 110), np.clip((s.y - 188) / 70, 0, 0.42))           # rainy haze to the floor, so fighters still stand out
    for cx in bays:                                                     # pale light comes in at every window
        if cx != CLOCK_X:
            s.glow(cx, 120, 84, (255, 220, 170), 0.18)
    s.streaks(301, 80, (200, 216, 255), 0.32, wide=1.1)
    s.save(0.9, grain=3.0)


if __name__ == "__main__":
    sky()
    far()
    mid()
    print("painted art/back: sky, far, mid")
