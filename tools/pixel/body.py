"""Kaia as chunky pixel art: flat colours, no outline, a big cloak. One call of draw() paints one picture from a pose and the cloth."""
import math

import numpy as np
from PIL import Image, ImageDraw

W, H = 176, 128              # one cell
CX, GROUND = 84, 112         # where she stands
SS = 4                       # shapes are cut out this much finer, then snapped to whole pixels


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


C = {k: rgb(v) for k, v in {
    "robe0": "141b45", "robe1": "22347a", "robe2": "3350a6", "robe3": "5078c8",
    "far0": "0d1230", "far1": "171f4c",
    "trim": "d99a4a", "wrap": "8a1a30", "wrap2": "b52b40",
    "hair0": "8a2f5c", "hair1": "cf5a86", "hair2": "f08cac", "hair3": "ffbfca",
    "skin0": "b8705c", "skin1": "eeb48e", "skin2": "fbd3b0",
    "leg0": "0c0c16", "leg1": "1c1c2c", "rim0": "2c4a7c", "rim1": "4a74b4", "smoke": "a8acb4", "shoe0": "4a2818", "shoe1": "85502c",
    "steel0": "6f8a94", "steel1": "b8d0cc", "steel2": "f0f8e8", "gold": "e08c2c", "gold2": "ffc860",
    "hide0": "4a2818", "hide1": "8a5430", "red": "d02c40", "red0": "8c1830", "gun0": "3c4454", "gun1": "8a98a4",
    "teal": "22b4b4", "white": "fffaf0", "ink": "2a1026", "shadow": "0a0a12", "fire": "ff9a30", "spark": "fff0a0"}.items()}

HEAD = """
....hhpppp.....
..hhppqqqpph...
.hhppqqqqpppp..
khhppppppppppp.
khhpppppppppph.
khhpppppphpphp.
khhppphpphfphp.
kkhpphhphfffhf.
.khpphsphffddd.
.khphssshffweef
.kkhphsfhffweef
..khphsfffffffff
..khhhssffffff.
...khh.sffffmm.
...kh...sffff..
....h...ss.....
""".strip("\n").split("\n")                    # seen from the side: she looks where she goes and strikes
EYE = [(11, 9), (12, 9), (13, 9), (11, 10), (12, 10), (13, 10)]
MOUTH = (11, 13)
KEY = {"k": "hair0", "h": "hair1", "p": "hair2", "q": "hair3", "s": "skin0", "f": "skin2", "d": "ink", "w": "white", "e": "teal", "m": "skin0"}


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
    def __init__(self):
        self.px = np.zeros((H, W, 4), np.uint8)

    def mask(self, polys, need=0.5):
        im = Image.new("L", (W * SS, H * SS))
        d = ImageDraw.Draw(im)
        for poly in polys:
            d.polygon([(x * SS, y * SS) for x, y in poly], fill=255)
        a = np.asarray(im, float).reshape(H, SS, W, SS).mean((1, 3)) / 255
        return a >= need

    def put(self, mask, colour):
        self.px[mask] = C[colour] + (255,)

    def shape(self, pts, colour, clip=None, curved=False, need=0.5):
        m = self.mask([smooth(pts) if curved else pts], need)
        if clip is not None:
            m &= clip
        self.put(m, colour)
        return m

    def strip(self, pts, widths, colour, clip=None, shift=0.0, scale=1.0):
        """A ribbon along a line. shift: to its left (-) or right (+) side, as a part of the width."""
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
        quads = [[a[i], a[i + 1], b[i + 1], b[i]] for i in range(len(a) - 1)]
        m = self.mask(quads)
        if clip is not None:
            m &= clip
        self.put(m, colour)
        return m

    def dot(self, x, y, colour, w=1, h=1):
        x, y = int(round(x)), int(round(y))
        self.px[max(y, 0):y + h, max(x, 0):x + w] = C[colour] + (255,)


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
    """A closed hand round something that lies along axis: fingers side by side with a dark line between them, the thumb across the front end."""
    light, dark = ("skin2", "skin0") if near else ("skin1", "skin0")
    x0, y0 = int(round(at[0])) - 3, int(round(at[1])) - 3
    ax, ay = abs(axis[0]), abs(axis[1])
    way = "across" if ax > 2.2 * ay else "down" if ay > 2.2 * ax else "slant"
    w, h = {"across": (6, 5), "down": (5, 6), "slant": (6, 6)}[way]
    slope = 1 if axis[0] * axis[1] < 0 else -1
    for y in range(h):
        for x in range(w):
            if (x in (0, w - 1)) and (y in (0, h - 1)):
                continue
            line = {"across": x % 2 == 1 and y > 0, "down": y % 2 == 1 and x > 0, "slant": (x - slope * y) % 3 == 0 and 0 < x + slope * y * 0 < w - 1}[way]
            c.dot(x0 + x, y0 + y, dark if line else light)
    tip = np.array([x0 + (w - 1) / 2, y0 + (h - 1) / 2]) + np.array(axis) * 1.8
    c.dot(tip[0], tip[1], light, 2, 2)


def sword(c, hand, deg):
    a = math.radians(deg)
    f, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])

    def at(x, y):
        return hand + f * x + n * y
    c.shape([at(-11, -1), at(3, -1), at(3, 1), at(-11, 1)], "hide0", need=0.4)
    blade = [at(3, -1.4), at(16, -2.0), at(28, -3.6), at(35, -5.4), at(30, -1.4), at(17, 1.1), at(3, 1.5)]
    m = c.shape(blade, "steel1", need=0.42)
    c.shape([at(3, 0.2), at(18, -0.4), at(35, -4.6), at(30, 0), at(3, 3)], "steel0", clip=m)
    c.shape([at(12, -3), at(28, -5), at(35, -7), at(27, -2.6), at(12, -0.8)], "steel2", clip=m)
    c.shape([at(1.6, -3), at(3.4, -3), at(3.4, 3), at(1.6, 3)], "gold", need=0.4)


def pistol(c, hand, deg):
    a = math.radians(deg)
    f, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])

    def at(x, y):
        return hand + f * x + n * y
    c.shape([at(-1.5, -2), at(2, -2), at(0.5, 4), at(-3.5, 4)], "hide1", need=0.4)
    m = c.shape([at(-2, -6), at(17, -6), at(17, -2.2), at(9, -1.6), at(8, 0), at(-2, 0)], "gun0", need=0.4)
    c.shape([at(-2, -8), at(18, -8), at(18, -4), at(-2, -4)], "gun1", clip=m)
    c.shape([at(3.4, -5.4), at(8, -5.4), at(8, 1), at(3.4, 1)], "gold", clip=m)         # the drum
    c.shape([at(-3.4, -7), at(-1, -6.4), at(-1, -4), at(-2.6, -4)], "gun0", need=0.4)     # the hammer
