"""Puts Kaia together, back to front, and lets her cloak, hair and hem swing."""
import math

import numpy as np

from body import C, FINE, GROUND, Canvas, fist, joints, pistol, sword


class Cloth:
    """Lines of points that hang from her and follow late. wind: px a frame, [x, y]."""
    LINES = {"cloak": ("back", 9, 6.4, 1.75, 0.9), "hair": ("tail", 7, 5.2, 0.34, 0.8), "bow": ("tail", 4, 3.2, 0.3, 1.3), "sash": ("waist", 4, 4.4, 0.4, 1.0)}

    def __init__(self, j):
        self.at = {k: np.array([j[v[0]] + np.array([-i * v[2], i * 1.0]) for i in range(v[1])]) for k, v in self.LINES.items()}
        self.old = {k: v.copy() for k, v in self.at.items()}
        self.hem = np.array([j["hip"][0], 0.0])
        self.speed = 0.0

    def step(self, j, wind, beat):
        for k, (anchor, n, seg, heavy, catch) in self.LINES.items():
            p, old = self.at[k], self.old[k]
            v = (p - old) * (0.88 if k == "cloak" else 0.80)     # heavy cloth keeps its swing longer: it comes after her
            self.old[k] = p.copy()
            for i in range(1, n):
                wave = math.sin(beat * 2 * math.pi - i * 1.05 + (1.4 if k == "hair" else 0))
                gust = np.array([wind[0] * 0.075 * catch * (1 + 0.25 * wave), wind[1] * 0.075 * catch + heavy + wave * (0.16 + 0.03 * abs(wind[0])) * catch])
                p[i] += v[i] + gust
            for _ in range(6):
                p[0] = j[anchor]
                for i in range(1, n):
                    d = p[i] - p[i - 1]
                    d = d / (np.hypot(*d) + 1e-6)
                    if i == 1 and k in ("cloak", "hair"):          # leaves her backwards, never through her
                        d[0] = min(d[0], -0.55 if k == "hair" else -0.35)
                        d /= np.hypot(*d)
                    p[i] = p[i - 1] + d * seg
                p[:, 1] = np.minimum(p[:, 1], GROUND - (7.5 if k == "cloak" else 2))      # the cloak is wide: its hem must not reach the floor
                if k in ("cloak", "hair"):
                    p[1:, 0] = np.minimum(p[1:, 0], p[0][0] - 1.6 * np.arange(1, n))
        want = j["hip"][0] + wind[0] * 0.55 + math.sin(beat * 2 * math.pi) * 0.7
        self.speed = (self.speed + (want - self.hem[0]) * 0.22) * 0.70
        self.hem[0] += self.speed
        self.hem[1] += (-wind[1] * 0.5 - self.hem[1]) * 0.25


def leg(c, j, s):
    hip = j["hip"] + np.array([-1.5 if s == "n" else 1.5, 1])
    tone = "leg1" if s == "n" else "leg0"
    c.part()
    m = c.strip([hip, j["knee_" + s], j["foot_" + s]], [4.6, 3.5, 2.2], tone)
    if s == "n":
        c.strip([hip, j["knee_" + s], j["foot_" + s]], [4.6, 3.5, 2.2], "leg0", clip=m, shift=0.75, scale=0.45)


def foot(c, p, j, s):
    a, o = math.radians(p["foot_" + s][2]), j["foot_" + s]
    f, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])

    def at(x, y):
        return o + f * x + n * y
    c.part()
    m = c.shape([at(-2.8, -4.6), at(2.4, -4.6), at(3.4, -0.8), at(6.6, 0.4), at(7.6, 1.8), at(7.4, 3), at(-2.8, 3)], "shoe1" if s == "n" else "shoe0")
    c.shape([at(-4, 1.7), at(9, 1.7), at(9, 5), at(-4, 5)], "shoe0", clip=m)
    c.shape([at(-4, -5), at(4, -5), at(4, -3.4), at(-4, -3.4)], "trim" if s == "n" else "gold", clip=m)      # the gold edge of her boot


def arm(c, j, s, near, holds=None):
    """holds: the angle of the thing in her hand; without it the fist is closed at the end of the arm."""
    sh, el, ha = j["sh_" + s], j["elb_" + s], j["hand_" + s]
    base, dark, light = ("robe2", "robe1", "robe3") if near else ("robe1", "robe0", "robe1")
    d = (ha - el) / (np.hypot(*(ha - el)) + 1e-6)
    c.part()
    c.strip([el, ha + d * 1.5], [1.7, 1.7], "skin2" if near else "skin1")
    c.part()
    end = el + d * 7.2
    n = np.array([-d[1], d[0]])
    lo = 1 if n[1] > 0 else -1
    body = c.strip([sh, el, end], [4.2, 4.2, 4.6], base)
    droop = [el + n * lo * 2, end + n * lo * 4, end + n * lo * 5 + np.array([-0.5, 3.2]), el + n * lo * 3 + d * 1.5 + np.array([0, 2.4])]
    body |= c.shape(droop, base)
    c.strip([sh, el, end], [4.2, 4.2, 4.6], dark, clip=body, shift=0.8 * lo, scale=0.55)
    if near:
        c.strip([sh, el, end], [4.2, 4.2, 4.6], light, clip=body, shift=-0.75 * lo, scale=0.22)
        c.line([el - n * lo * 1.0, el + d * 1.5 + n * lo * 3.5], body)                      # one fold in the crook of her arm
    c.strip([end - d * 1.1 - n * 9, end - d * 1.1 + n * 9], [1.2, 1.2], "trim" if near else "gold", clip=body)
    if holds is None:
        fist(c, ha + d * 1.2, (-d[1], d[0]), near)
    else:
        hold(c, ha, holds, near)


def hold(c, hand, deg, near):
    """A fist round a grip that points along deg: behind the guard, the grip goes in and comes out again."""
    grip = np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])
    fist(c, hand - grip * 1.4, grip, near)


def cloak(c, j, line):
    """A long flat cloth, widest at its hem, with folds that run down its whole length."""
    w = [4.0, 5.8, 6.8, 7.4, 7.8, 8.2, 8.6, 8.8, 8.4]
    c.part()
    m = c.strip(line, w, "robe1")
    c.strip(line, w, "robe0", clip=m, shift=-0.75, scale=0.40)          # its underside
    end = line[-1] - line[-2]
    end = end / (np.hypot(*end) + 1e-6)
    side = np.array([-end[1], end[0]])
    along = np.array(line)
    t = np.gradient(along, axis=0)
    t /= np.hypot(t[:, 0], t[:, 1])[:, None] + 1e-6
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    for part, first in ((0.42, 2), (-0.2, 4)):                              # two folds that run down to the hem
        c.line([along[i] + n[i] * w[i] * part for i in range(first, len(w))], m)
    c.strip([line[-1] - side * 11 - end * 1.6, line[-1] + side * 11 - end * 1.6], [1.0, 1.0], "trim", clip=m)      # the gold hem


def hair(c, line):
    w = [2.4, 4.6, 5.6, 5.4, 4.4, 2.8, 0.6]
    c.part()
    c.strip([line[2] + (line[3] - line[2]) * 0.4, line[4] + np.array([1.5, 4.0]), line[5] + np.array([2.0, 5.5])], [2.4, 1.9, 0.4], "hair1")      # a lock of its own
    c.part()
    m = c.strip(line, w, "hair2")
    c.strip(line, w, "hair1", clip=m, shift=-0.70, scale=0.45)
    c.strip(line[1:5], [0.5, 4, 4, 0.5], "hair3", clip=m, shift=0.55, scale=0.2)
    c.line([line[1] + (0, -0.5), line[2] + (0, 0.6), line[3] + (0, 1.0), line[4] + (0, 0.8), line[5]], m)      # one strand line down its length


def skirt(c, j, cloth, p):
    hip, up, side = j["hip"], j["up"], j["side"]
    kn, kf = j["knee_n"], j["knee_f"]
    y = min(GROUND - 9, max(kn[1], kf[1]) + (1 if p.get("open") else 9) - cloth.hem[1])      # open: she runs, the robe flies up off her shins
    y = max(y, hip[1] + 13)
    pull = cloth.hem[0] - hip[0]
    back = min(kn[0], kf[0], hip[0] - 3) - 7 + pull * 0.8
    front = max(kn[0], kf[0], hip[0] + 3) + 5 + pull * 0.35
    top_b, top_f = hip + up * 4 - side * 5, hip + up * 4 + side * 5.5
    far = [top_b, top_f, (front, (kf[1] + y) / 2 - 2), (front - 1.5, y - 1), (back + 6, y - 2)]
    c.part()
    m = c.shape(far, "far1", curved=True)
    c.shape([(back, y - 2.6), (front + 9, y - 2.6), (front + 9, y + 9), (back, y + 9)], "gold", clip=m)

    def near():
        cut = hip[0] + 0.32 * (kn[0] - hip[0]) + 1 + pull * 0.5
        shape = [top_b, hip + up * 4 + side * 3, (max(cut, kn[0] - 1 if kn[0] > hip[0] + 4 else cut) + 1, (hip[1] + y) / 2),
                 (max(cut, kn[0] - 1 if kn[0] > hip[0] + 4 else cut) + 1, y - 1), ((cut + back) / 2, y + 1.5), (back - 1, y - 2), ((back + top_b[0]) / 2 - 2, (hip[1] + y) / 2)]
        c.part()
        m2 = c.shape(shape, "robe2", curved=True)
        c.shape([(back - 9, hip[1] - 9), hip + up * 4 - side * 2.5, (back + 6, y + 9), (back - 9, y + 9)], "robe1", clip=m2)
        mid = (cut + back) / 2
        from body import K
        hem = m2 & ~np.roll(m2, -round(2.0 * K), 0)
        hem[:round((hip[1] + 9) * K)] = False
        c.put(hem, "trim")
        c.line([hip + side * 0.5, (mid + 2, (hip[1] + y) / 2 + 2), (mid, y + 3)], m2)
        c.line([hip - side * 3, ((mid + back) / 2, (hip[1] + y) / 2 + 3), ((mid + back) / 2 - 2, y + 3)], m2)
    return near


def head(c, j, p):
    """Her face from the side, a grown woman's: sharp chin, one big teal eye, the hair pulled back to the ribbon."""
    o = j["head"] - np.array([7.0, 9.0])

    def at(*pts):
        return [o + np.array(q, float) for q in pts]
    c.part()
    m = c.shape(at((9, 4), (13.0, 5.6), (13.3, 8.4), (13.2, 9.6), (14.7, 11.2), (13.6, 11.9), (13.8, 12.7), (13.2, 13.4), (12.6, 15.1), (10.9, 15.5), (7.4, 13.4), (6.2, 10.6), (6.4, 6)), "skin2", curved=True)
    c.shape(at((5, 9), (7.6, 10.6), (9.2, 13.4), (11.4, 15.0), (11, 18), (4, 16)), "skin1", clip=m)           # shade under her jaw
    if p["face"] == "shut":
        c.line(at((10.6, 10.0), (11.7, 10.6), (13.0, 10.1)), m, "ink")
    else:
        c.shape(at((10.7, 9.3), (11.6, 8.6), (13.1, 8.7), (13.2, 10.6), (11.5, 11.0)), "white", clip=m)
        c.shape(at((11.5, 8.6), (13.0, 8.6), (13.1, 10.8), (11.8, 10.9)), "teal", clip=m, curved=True)
        c.dot(*(o + (12.1, 9.1)), "ink", 0.8, 1.2)
        c.dot(*(o + (12.5, 8.9)), "white", 0.5, 0.5)
        c.line(at((10.3, 9.7), (11.3, 8.6), (13.2, 8.6)), m, "ink", 0.9)
    frown = 0.7 if p["face"] == "shout" else 0.0
    c.line(at((10.6, 7.1), (11.8, 6.8 + frown * 0.3), (13.0, 7.0 + frown)), m, "hair0", 0.6)
    if p["face"] == "shout":
        c.shape(at((11.8, 12.5), (13.7, 12.2), (13.3, 14.0), (12.2, 13.9)), "red0", clip=m, curved=True)
    else:
        c.line(at((12.2, 13.0), (13.6, 12.8)), m, "skin0", 0.6)
    c.part()
    c.shape(at((5.6, 9.2), (7.2, 9.0), (7.4, 11.2), (6.2, 12.0)), "skin1", curved=True)                    # her ear
    c.part()
    h = c.shape(at((13.4, 4.6), (10.8, 1.0), (6.6, -0.2), (2.6, 1.6), (0.7, 5.6), (1.4, 9.8), (3.8, 12.4), (5.2, 11.8), (5.9, 9.4), (7.6, 7.6), (9.0, 6.4), (9.9, 8.2), (11.0, 5.8), (13.9, 7.8)), "hair2", curved=True)
    c.shape(at((-1, 5.5), (3, 7.2), (6.4, 6.6), (6.4, 14), (0, 14)), "hair1", clip=h)
    c.strip(at((4.4, 2.2), (7.4, 1.6), (10.4, 2.8)), [0.2, 0.8, 0.2], "hair3", clip=h)
    c.line(at((11.2, 4.4), (6.8, 3.6), (1.0, 4.6)), h)
    c.line(at((7.6, 7.2), (4.6, 6.8), (1.0, 5.8)), h)
    c.part()
    c.strip(at((7.9, 6.8), (7.3, 9.6), (7.7, 12.4), (9.0, 15.4)), [0.9, 1.3, 1.0, 0.2], "hair2")                # the lock before her ear


def draw(p, cloth, fx=None):
    """One picture of the pose p (see moves.py) as an array of pixels."""
    j, c = joints(p), Canvas()
    if fx and fx[0] == "arc":
        arc(c, j, fx)
    cloak(c, j, cloth.at["cloak"])
    hair(c, cloth.at["hair"])
    c.part()
    c.strip(cloth.at["bow"] + np.array([0, 1.0]), [1.8, 2.2, 1.8, 0.6], "red")
    both = p["two"] > 0.6 and p["sword"] is not None and p["gun"] is None      # two hands on the katana
    if p["gun"] is None and not both:
        arm(c, j, "f", False)
    near_skirt = skirt(c, j, cloth, p)
    leg(c, j, "f")
    foot(c, p, j, "f")
    kicks = p["foot_n"][0] > 0 and (p["foot_n"][1] > 15 or p.get("open", False))              # a leg that comes up in front parts the robe
    if kicks:
        near_skirt()
    leg(c, j, "n")
    foot(c, p, j, "n")
    if not kicks:
        near_skirt()
    hip, up, side, neck = j["hip"], j["up"], j["side"], j["neck"]
    c.part()
    c.shape([neck - side * 1.8 + up * 5, neck + side * 1.8 + up * 5, neck + side * 2.2, neck - side * 2.2], "skin0")
    chest = [neck - side * 5, neck + side * 1 + up, neck + side * 5.5 - up * 2, hip + up * 11 + side * 6.8, hip + up * 3 + side * 4.6, hip + up * 3 - side * 4.8, hip + up * 11 - side * 5.6]
    c.part()
    m = c.shape(chest, "robe2", curved=True)
    c.shape([neck - side * 9 + up * 3, neck - side * 3, hip - side * 1.5, hip - side * 9], "robe1", clip=m)
    c.shape([neck + up * 2 - side * 0.5, neck + up + side * 5, hip + up * 11 + side * 5.4, hip + up * 5 + side * 4.4, hip + up * 11 + side * 1.4], "wrap", clip=m)
    c.strip([neck + up * 1 - side * 0.5, hip + up * 11 + side * 1.6, hip + up * 5 + side * 3.6], [0.6, 0.6, 0.6], "trim", clip=m)
    c.shape([neck + up * 1.2 + side * 0.6, neck + up * 1 + side * 3, neck - up * 4 + side * 2.2], "skin2")
    c.part()
    c.strip([hip + up * 5.8 - side * 5.4, hip + up * 5.8 + side * 5.2], [2.2, 2.2], "wrap2")
    c.part()
    c.strip([hip + up * 2.4 - side * 5.6, hip + up * 2.4 + side * 5.2], [1.6, 1.6], "hide1")
    c.part()
    c.dot(*(hip + up * 3.6 + side * 2.4), "gold2", 2.8, 2.8)
    c.part()
    c.strip(cloth.at["sash"], [1.6, 2.0, 1.8, 0.7], "wrap2")
    h = hip - side * 1.6 - up * 0.5
    lag = np.array([np.clip((cloth.hem[0] - hip[0]) * 0.25, -3, 2), 0])
    c.part()
    pouch = c.shape([h + (-3.0, -1), h + (3.2, -1), h + (2.8, 8) + lag, h + (-0.8, 9.4) + lag], "hide1")
    c.shape([h + (-3.0, -1), h + (-1.0, -1), h + (0.6, 9.4) + lag, h + (-1.0, 9.4) + lag], "hide0", clip=pouch)
    c.shape([h + (-4, 6.6) + lag, h + (4, 6.2) + lag, h + (4, 10) + lag, h + (-4, 10) + lag], "gold2", clip=pouch)
    if p["gun"] in (None, "reach"):
        c.part()
        c.shape([h + (-1, -1), h + (2.6, -1), h + (3.8, -5.4), h + (0.6, -5.8)], "gun1")
    c.part()
    c.strip([j["back"] + up * 1.5, neck + side * 3 + up * 0.6], [2.0, 1.4], "robe3")      # the cloak's collar, under her chin
    high = {s: p["hand_" + s][1] < -8 for s in "nf"}                # raised arms pass behind her face, never over it
    if high["f"] and p["gun"] not in (None, "reach"):
        arm(c, j, "f", False, p["gun"] + 100)
    if high["n"]:
        if both:
            arm(c, j, "f", False, p["sword"])
        arm(c, j, "n", True, p["sword"])
    head(c, j, p)
    c.part()
    c.dot(*(j["tail"] + (-1.2, -0.6)), "red", 3.6, 5)
    c.part()
    c.dot(*(neck + side * 2.4 + up * 1.4), "gold2", 2.6, 2.6)
    if p["gun"] is not None:
        if p["gun"] == "reach":                                  # her hand is on the grip, the gun still in its holster
            arm(c, j, "f", False)
        else:
            pistol(c, j["hand_f"], p["gun"])
            if high["f"]:
                hold(c, j["hand_f"], p["gun"] + 100, False)
            else:
                arm(c, j, "f", False, p["gun"] + 100)
            finger(c, j["hand_f"], p["gun"])
            if fx and fx[0] == "flash":
                flash(c, j["hand_f"], p["gun"], fx[1])
            if fx and fx[0] == "smoke":
                smoke(c, j["hand_f"], p["gun"], fx[1])
    if p["sword"] is not None:
        sword(c, j["hand_n"], p["sword"])
    if not high["n"]:
        if both:
            arm(c, j, "f", False, p["sword"])
        arm(c, j, "n", True, p["sword"])
    if both:
        hold(c, j["hand_f"], p["sword"], False)
    hold(c, j["hand_n"], p["sword"], True)
    if fx and fx[0] == "spark":
        c.free()
        at = j[fx[3] if len(fx) > 3 else "hand_n"] + np.array(fx[1])
        for i in range(8):
            a = i * math.pi / 4 + 0.3
            r = fx[2] * (1.0 if i % 2 else 0.6)
            t = np.array([math.cos(a), math.sin(a)])
            c.strip([at + t * r * 0.35, at + t * r], [1.3, 0.3], "spark" if i % 2 else "fire", )
        c.dot(*(at - 1), "white", 3, 3)
    return c.finish()


def arc(c, j, fx):
    """The path of the blade: ("arc", from, to, size): a crescent, two flat tones."""
    _, a0, a1, r = fx
    o = (j["sh_n"] * 0.7 + j["hand_n"] * 0.3)
    c.free()
    n = 22
    t = np.linspace(0, 1, n)
    ang = np.radians(a0 + (a1 - a0) * t)
    ring = np.stack([np.cos(ang), np.sin(ang)], 1)
    body = np.where(t < 0.72, (t / 0.72) ** 1.3, 1 - ((t - 0.72) / 0.28) ** 2)      # thin, thick, and to a point again at the blade
    for tone, inner in (("steel1", 0.80), ("steel2", 0.45)):
        thick = 14 * inner * body
        out = [o + ring[i] * r for i in range(n)]
        c.shape(out + [o + ring[i] * (r - thick[i] - 0.4) for i in reversed(range(n))], tone)


def flash(c, hand, deg, big):
    a = math.radians(deg)
    f, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    o = hand + f * 17 - n * 4
    c.free()
    c.shape([o, o + f * 5 * big - n * 5 * big, o + f * 7 * big - n * 1.5, o + f * 15 * big, o + f * 7 * big + n * 1.5, o + f * 5 * big + n * 5 * big], "fire")
    c.shape([o, o + f * 5 * big - n * 1.8, o + f * 10 * big, o + f * 5 * big + n * 1.8], "spark")


def finger(c, hand, deg):
    """The pointing finger along the trigger."""
    a = math.radians(deg)
    f, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    c.part()
    c.shape([hand + f * 1 - n * 1.9, hand + f * 5 - n * 1.9, hand + f * 5 + n * 0.2, hand + f * 1 + n * 0.2], "skin1")


def smoke(c, hand, deg, age):
    """What the shot leaves at the muzzle: two puffs that rise, part and get smaller. age: 0 to 1."""
    a = math.radians(deg)
    o = hand + np.array([math.cos(a), math.sin(a)]) * 20 + np.array([math.sin(a), -math.cos(a)]) * 4
    c.free()
    for x, y, r in ((0, -2, 3.4), (4, -6, 2.6)):
        r *= 1 - 0.6 * age
        at = o + np.array([x + 2 * age, y - 7 * age])
        c.shape([at + r * np.array([math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)]) for i in range(8)], "smoke")


def tidy(px):
    """Takes away single stray pixels that float in the air."""
    on = px[..., 3] > 0
    near = sum(np.roll(np.roll(on, y, 0), x, 1).astype(int) for x in (-1, 0, 1) for y in (-1, 0, 1)) - on
    px[on & (near < 2)] = 0
    return px


def ground_shadow(px, j, air):
    """Flat steps of shadow on the floor, as wide as her stance."""
    x0, x1 = min(j["foot_n"][0], j["foot_f"][0]) - 14 + air * 0.2, max(j["foot_n"][0], j["foot_f"][0]) + 11 - air * 0.2
    for y, inset in ((GROUND - 1, 8), (GROUND, 0), (GROUND + 1, 14)):
        a, b = int(round(x0 + inset)), int(round(x1 - inset))
        if b > a:
            row = px[y, max(a, 0):b]
            row[row[:, 3] == 0] = C["shadow"] + (255,)
    return px
