"""Kaia in monoline: flat colours and one ink line of one width round every part. One call of figure.draw() paints one picture from a pose and the cloth.
All lengths are in px of the pose (she is 58 high); the picture itself has FINE times as many."""
import math

import numpy as np
from PIL import Image, ImageDraw

W, H = 176, 128              # one cell
CX, GROUND = 84, 112         # where she stands
FINE = 3                     # px of the picture for one px of the pose
K = 6                        # painted this fine, then brought down to FINE: that makes the edges smooth
LINE = 0.55                  # the one width of every line: thin enough that her face and the folds still show


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


C = {k: rgb(v) for k, v in {
    "line": "160f2c",
    "robe0": "1b2558", "robe1": "2a3f8e", "robe2": "3f62bd", "robe3": "6b93e0",
    "far0": "141b45", "far1": "1f2c68",
    "trim": "e8ae58", "wrap": "7a1c36", "wrap2": "a83048",
    "hair0": "a83c70", "hair1": "d9648f", "hair2": "f48fb0", "hair3": "ffc4d2",
    "skin0": "c98068", "skin1": "eeb48e", "skin2": "fdd8b8",
    "leg0": "24243c", "leg1": "3a3b5c", "smoke": "a8acb4", "shoe0": "5a3220", "shoe1": "8f5a34",
    "steel0": "7f9aa6", "steel1": "c6dcda", "steel2": "f6fcf0", "gold": "e08c2c", "gold2": "ffc860",
    "hide0": "5a3220", "hide1": "9a6038", "red": "d8344a", "red0": "8c1830", "gun0": "4a5468", "gun1": "9aa8b4",
    "teal": "18a8ae", "white": "fffaf0", "ink": "2a1026", "shadow": "0a0a12", "fire": "ff9a30", "spark": "fff0a0"}.items()}


def smooth(pts, steps=6):
    out, n = [], len(pts)
    for i in range(n):
        a, b, c, d = (np.array(pts[(i + k) % n], float) for k in (-1, 0, 1, 2))
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def spine(pts, steps=5):
    """A smooth open line through the points."""
    p = [np.array(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


class Canvas:
    """Colours in px, and in ids which part each px belongs to: where two parts meet, finish() draws the line."""

    def __init__(self):
        self.px = np.zeros((H * K, W * K, 4), np.uint8)
        self.ids = np.zeros((H * K, W * K), np.int16)
        self.count = 0
        self.id = 0
        self.lines = []

    def part(self):
        """What follows is a new part with a line round it."""
        self.count += 1
        self.id = self.count

    def free(self):
        """What follows has no line: light, smoke."""
        self.id = 0

    def mask(self, polys):
        im = Image.new("1", (W * K, H * K))
        d = ImageDraw.Draw(im)
        for poly in polys:
            d.polygon([(round(x * K), round(y * K)) for x, y in poly], fill=1)
        return np.array(im)

    def put(self, mask, colour):
        self.px[mask] = C[colour] + (255,)
        self.ids[mask] = self.id

    def shape(self, pts, colour, clip=None, curved=False):
        m = self.mask([smooth(pts) if curved else pts])
        if clip is not None:
            m &= clip
        self.put(m, colour)
        return m

    def ribbon(self, pts, widths, shift=0.0, scale=1.0):
        line = spine(pts)
        ws = np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(widths)), widths)
        a, b = [], []
        for i, p in enumerate(line):
            t = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
            t = t / (np.hypot(*t) + 1e-6)
            n = np.array([-t[1], t[0]])
            mid = p + n * shift * ws[i]
            a.append(mid + n * ws[i] * scale)
            b.append(mid - n * ws[i] * scale)
        return self.mask([[a[i], a[i + 1], b[i + 1], b[i]] for i in range(len(a) - 1)])

    def strip(self, pts, widths, colour, clip=None, shift=0.0, scale=1.0):
        """A ribbon along a line. shift: to its left (-) or right (+) side, as a part of the width."""
        m = self.ribbon(pts, widths, shift, scale)
        if clip is not None:
            m &= clip
        self.put(m, colour)
        return m

    def line(self, pts, clip=None, colour="line", width=LINE):
        """A fold or a strand: a line on this part, hidden where another part lies over it."""
        m = self.ribbon(pts, [width / 2, width / 2])
        if clip is not None:
            m &= clip
        self.lines.append((m, self.id, colour))

    def dot(self, x, y, colour, w=1.0, h=1.0):
        """A round spot with its upper left corner at x, y."""
        ring = [(x + w / 2 + w / 2 * math.cos(i * math.pi / 8), y + h / 2 + h / 2 * math.sin(i * math.pi / 8)) for i in range(16)]
        return self.shape(ring, colour)

    def finish(self):
        """Draws all lines and gives the picture, FINE px for one."""
        for m, part, colour in self.lines:
            self.px[m & (self.ids == part)] = C[colour] + (255,)
        ids = self.ids
        edge = np.zeros(ids.shape, bool)
        edge[:, 1:] |= ids[:, 1:] != ids[:, :-1]
        edge[1:] |= ids[1:] != ids[:-1]
        r = LINE * K / 2
        ink = np.zeros(ids.shape, bool)
        for y in range(-math.ceil(r), math.ceil(r) + 1):
            for x in range(-math.ceil(r), math.ceil(r) + 1):
                if x * x + y * y <= r * r:
                    ink |= np.roll(np.roll(edge, y, 0), x, 1)
        self.px[ink] = C["line"] + (255,)
        self.px[round((GROUND + 1.4) * K):] = 0                 # nothing sinks into the floor
        return down(self.px)


def down(px):
    """From K to FINE: the edges become smooth, no dark or light seam."""
    n = K // FINE
    p = px.astype(np.float32)
    a = p[..., 3:] / 255
    small = np.concatenate([p[..., :3] * a, a], 2).reshape(H * FINE, n, W * FINE, n, 4).mean((1, 3))
    alpha = small[..., 3:]
    colour = np.divide(small[..., :3], alpha, out=np.zeros_like(small[..., :3]), where=alpha > 0)
    return np.concatenate([colour, alpha * 255], 2).round().astype(np.uint8)


def bend(a, b, l1, l2, way):
    """The knee or elbow between a and b; b comes back nearer when it is out of reach."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    dist = np.hypot(*d) + 1e-6
    if dist > (l1 + l2) * 0.995:
        b = a + d / dist * (l1 + l2) * 0.995
        d = b - a
        dist = np.hypot(*d)
    k = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - k * k, 0.0))
    n = np.array([-d[1], d[0]]) / dist
    return a + d / dist * k + n * h * way, b


def joints(p):
    """Every place of the body from the pose."""
    hip = np.array([CX + p["hip"][0], GROUND - p["hip"][1]], float)
    ln = math.radians(p["lean"])
    up = np.array([math.sin(ln), -math.cos(ln)])
    side = np.array([up[1] * -1, up[0]])
    j = {"hip": hip, "up": up, "side": side, "neck": hip + up * 19, "chest": hip + up * 14}
    j["head"] = j["neck"] + up * 6 + np.array(p["head"], float)
    j["sh_n"], j["sh_f"] = j["neck"] - side * 3.5 - up * 1.5, j["neck"] + side * 4 - up * 2
    j["back"] = j["neck"] - side * 3 - up * 0.5
    j["tail"] = j["head"] + np.array([-6.5, -5.0])
    j["waist"] = hip + up * 3
    for s in "nf":
        want = j["sh_" + s] + np.array(p["hand_" + s])
        if s == "f" and p["two"] > 0 and p["sword"] is not None:        # her second hand goes to the end of the grip
            a = math.radians(p["sword"])
            want = want + (j["hand_n"] - np.array([math.cos(a), math.sin(a)]) * 6.5 - want) * p["two"]
        j["elb_" + s], j["hand_" + s] = bend(j["sh_" + s], want, 10, 10, p["elbow_" + s])
        x, y, turn = p["foot_" + s]
        a = math.radians(turn)
        low = max(7.2 * math.sin(a), -2.8 * math.sin(a)) + 3 * math.cos(a)          # how far toe or heel reaches below the ankle
        foot = np.array([CX + x, GROUND - max(3 + y, low)], float)
        j["knee_" + s], j["foot_" + s] = bend(hip + np.array([-1.5 if s == "n" else 1.5, 1]), foot, 14.5, 14.5, -1)
        j["knee_" + s][1] = min(j["knee_" + s][1], GROUND - 3.5)
    return j


def fist(c, at, axis, near):
    """A closed hand round something that lies along axis: fingers side by side, the thumb across the front end."""
    light, dark = ("skin2", "skin0") if near else ("skin1", "skin0")
    f = np.array(axis, float) / (np.hypot(*axis) + 1e-6)
    n = np.array([-f[1], f[0]])

    def p(x, y):
        return np.array(at, float) + f * x + n * y
    c.part()
    m = c.shape([p(-2.9, -1.6), p(-1.6, -2.7), p(1.6, -2.7), p(2.9, -1.4), p(2.9, 1.4), p(1.6, 2.7), p(-1.6, 2.7), p(-2.9, 1.6)], light, curved=True)
    for x in (-1.0, 0.7):
        c.line([p(x, -0.6), p(x, 2.6)], m, dark, 0.55)


def sword(c, hand, deg):
    a = math.radians(deg)
    f, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])

    def at(x, y):
        return hand + f * x + n * y
    c.part()
    c.shape([at(-11, -1.2), at(3, -1.2), at(3, 1.2), at(-11, 1.2)], "wrap2")
    c.part()
    blade = [at(3, -1.6), at(16, -2.2), at(28, -3.8), at(35.6, -5.8), at(30, -1.2), at(17, 1.3), at(3, 1.7)]
    m = c.shape(blade, "steel2")
    c.shape([at(3, 0.2), at(18, -0.4), at(35, -4.8), at(30, 0), at(3, 3)], "steel0", clip=m)
    c.part()
    c.shape([at(1.4, -3.2), at(3.4, -3.2), at(3.4, 3.2), at(1.4, 3.2)], "gold2")


def pistol(c, hand, deg):
    a = math.radians(deg)
    f, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])

    def at(x, y):
        return hand + f * x + n * y
    c.part()
    c.shape([at(-1.5, -2), at(2, -2), at(0.5, 4), at(-3.5, 4)], "hide1")
    c.part()
    c.shape([at(-3.6, -7.4), at(-1, -6.4), at(-1, -4), at(-2.6, -4)], "gun0")     # the hammer
    m = c.shape([at(-2, -6), at(17, -6), at(17, -2.2), at(9, -1.6), at(8, 0), at(-2, 0)], "gun0")
    c.shape([at(-2, -8), at(18, -8), at(18, -3.6), at(-2, -3.6)], "gun1", clip=m)
    c.part()
    c.shape([at(3.4, -5.4), at(8, -5.4), at(8, 0.4), at(3.4, 0.4)], "gold")         # the drum
