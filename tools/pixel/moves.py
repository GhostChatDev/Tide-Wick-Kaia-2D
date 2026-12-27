"""Every move as key poses. hip and feet: px from the spot she stands on, y up. Hands: px from the shoulder, y down. Angles: 0 forward, 90 down."""
import math

STAND = {"hip": (0, 28.6), "lean": 2, "head": (0, 0), "face": "calm", "hand_n": (-11, 13), "elbow_n": 1, "hand_f": (13, 5), "elbow_f": 1, "sword": 168, "gun": None,
         "foot_n": (-13, 0, 0), "foot_f": (13, 0, 0)}


def P(base=STAND, **kw):
    return {**base, **kw}


LOW = P(hip=(0, 17), lean=18, foot_n=(-16, 0, 0), foot_f=(15, 0, 0), hand_n=(-13, 6), hand_f=(10, 12), sword=186)
AIM = P(lean=-4, gun=0, hand_f=(19.5, 1), hand_n=(-10, 14), sword=150, foot_n=(-14, 0, 0), foot_f=(14, 0, 0), hip=(-1, 27.6))
AIR = P(hip=(0, 34), lean=8, foot_n=(-11, 8, 50), foot_f=(8, 15, 15), hand_n=(-15, 3), hand_f=(13, -4), sword=196)
RUNARM = {"hand_n": (-14, 6), "sword": 182}


def gait(t, stride, lift, height, bob, lean, step_part, swing, base):
    """One step of a walk or run at t (0 to 1): the feet go back on the floor in a straight line and swing forward in the air."""
    def foot(u):
        u %= 1.0
        if u < step_part:
            k = u / step_part
            return stride * (1 - 2 * k), 0.0, (22 * max(0, k - 0.6) / 0.4) - 12 * max(0, 0.15 - k) / 0.15
        k = (u - step_part) / (1 - step_part)
        e = (1 - math.cos(math.pi * k)) / 2
        return stride * (2 * e - 1), lift * math.sin(math.pi * k) ** 0.8 * (1.15 - 0.4 * k), 58 * math.sin(math.pi * min(1, k * 1.25)) * (1 - k) - 14 * k * k
    a, b = foot(t), foot(t + 0.5)
    s = math.sin(2 * math.pi * t)
    c = math.cos(2 * math.pi * t)
    p = dict(base)
    p.update(hip=(2, height + bob * math.cos(4 * math.pi * (t - step_part / 2 - 0.25))), lean=lean + 2 * math.sin(4 * math.pi * t), foot_n=a, foot_f=b,
             hand_f=(3 + swing * c, 12 - 4 * abs(c)), hand_n=(base["hand_n"][0] - swing * 0.22 * c, base["hand_n"][1] + 1.6 * s), sword=base["sword"] + 5 * s)
    return p


def breathe(t):
    s, late = math.sin(2 * math.pi * t), math.sin(2 * math.pi * t - 0.9)
    return P(hip=(0.3 * s, 28.4 + 0.7 * s), lean=2 - 1.5 * s, head=(0, 0.5 * late), hand_n=(-11 - 0.6 * late, 13 - 1.0 * late), hand_f=(13 + 0.5 * late, 5 - 1.2 * late), sword=168 + 3 * late,
             face="shut" if 0.60 < t < 0.70 else "calm")


# Each: pictures a second, does it loop, wind [x, y] on the cloth, how many pictures, and the keys [picture, pose, light, wind].
# The first entry of "fx" is the picture it shows on.
MOVES = {
    "idle": {"fps": 10, "loop": True, "wind": (-13, -5), "n": 12, "live": breathe},
    "walk": {"fps": 12, "loop": True, "wind": (-14, -4), "n": 10, "live": lambda t: gait(t, 11, 5, 26.5, 0.9, 4, 0.60, 7, P())},
    "run": {"fps": 15, "loop": True, "wind": (-21, -7), "n": 10, "live": lambda t: gait(t, 17, 12, 24.5, 2.0, 20, 0.38, 11, P(**RUNARM))},
    "jump": {"fps": 14, "loop": False, "wind": (-10, 9), "n": 6, "keys": [
        (0, P(LOW, hip=(0, 16))), (1, P(AIR, hip=(1, 30), lean=6, foot_n=(-9, 0, 62), foot_f=(4, 3, 40), hand_f=(9, -14), hand_n=(-12, 10), sword=140)),
        (3, P(AIR, hip=(1, 36), foot_n=(-10, 10, 60), foot_f=(9, 20, 10), hand_f=(12, -10))), (5, AIR)]},
    "fall": {"fps": 12, "loop": True, "wind": (-7, -21), "n": 6, "live": lambda t: P(
        AIR, hip=(0, 35 + 0.6 * math.sin(2 * math.pi * t)), lean=4, foot_n=(-9, 9 + math.sin(2 * math.pi * t), 30), foot_f=(7, 12, 22), hand_f=(14, -9 + math.sin(2 * math.pi * t)), hand_n=(-15, -5), sword=212)},
    "land": {"fps": 14, "loop": False, "wind": (-7, -14), "calm": (-13, -5), "n": 6, "from": P(AIR, lean=4, hand_n=(-15, -5), sword=212), "keys": [
        (0, P(LOW, hip=(0, 14), lean=26, face="shut")), (1, P(LOW, hip=(0, 13.5), lean=28)), (3, P(LOW, hip=(0, 20), lean=12)), (5, STAND)]},
    "slash_1": {"fps": 16, "loop": False, "wind": (-12, -4), "n": 8, "keys": [
        (0, P(hip=(-3, 23), lean=-8, hand_n=(-13, -9), hand_f=(12, 6), sword=-140)), (1, P(hip=(-4, 22), lean=-12, hand_n=(-13, -12), hand_f=(13, 4), sword=-130)),
        (2, P(hip=(5, 22), lean=16, hand_n=(17, 4), hand_f=(-9, 9), sword=28, foot_f=(19, 0, 0), foot_n=(-15, 0, 18), face="shout")),
        (4, P(hip=(6, 21), lean=20, hand_n=(12, 14), hand_f=(-11, 8), sword=74, foot_f=(19, 0, 0), foot_n=(-15, 0, 18))), (7, P())],
        "fx": {2: ("arc", -118, 30, 47), 3: ("arc", -20, 50, 47)}},
    "slash_2": {"fps": 16, "loop": False, "wind": (-12, -4), "n": 8, "keys": [
        (0, P(hip=(-2, 21), lean=12, hand_n=(-9, 16), hand_f=(10, 8), sword=128)), (1, P(hip=(-3, 20), lean=14, hand_n=(-11, 15), hand_f=(10, 8), sword=136)),
        (2, P(hip=(5, 25), lean=2, hand_n=(15, -11), hand_f=(-10, 8), sword=-52, foot_f=(18, 0, 0), foot_n=(-13, 0, 24), face="shout")),
        (4, P(hip=(5, 26), lean=-6, hand_n=(8, -18), hand_f=(-11, 9), sword=-98, foot_f=(18, 0, 0), foot_n=(-13, 0, 24))),
        (5, P(hip=(3, 26), lean=-4, hand_n=(-8, -15), sword=-140, foot_f=(16, 0, 0))), (6, P(hip=(1, 26), lean=0, hand_n=(-15, 2), sword=-172)), (7, P(sword=-192))],
        "fx": {2: ("arc", 118, -50, 47), 3: ("arc", 10, -78, 47)}},
    "slash_3": {"fps": 16, "loop": False, "wind": (-12, -4), "n": 11, "keys": [
        (0, P(hip=(-4, 18), lean=10, hand_n=(-12, 8), hand_f=(6, 12), sword=170)), (2, P(hip=(-3, 29), lean=-16, hand_n=(-6, -18), hand_f=(3, -17), sword=-158, foot_n=(-11, 0, 0), foot_f=(10, 6, -14))),
        (3, P(hip=(-3, 30), lean=-19, hand_n=(-7, -18), hand_f=(2, -17), sword=-164, foot_n=(-11, 0, 0), foot_f=(12, 8, -14))),
        (4, P(hip=(9, 17), lean=32, hand_n=(16, 9), hand_f=(11, 13), sword=22, foot_f=(24, 0, 0), foot_n=(-15, 0, 36), face="shout")),
        (6, P(hip=(10, 15), lean=36, hand_n=(14, 13), hand_f=(10, 15), sword=30, foot_f=(24, 0, 0), foot_n=(-15, 0, 36))), (10, P())],
        "fx": {4: ("arc", -150, 26, 52), 5: ("arc", -50, 34, 52)}},
    "dash": {"fps": 16, "loop": False, "wind": (-62, -17), "calm": (-30, -8), "n": 7, "keys": [
        (0, P(LOW, lean=24, hip=(-2, 18))), (1, P(hip=(6, 19), lean=44, hand_n=(-18, 2), hand_f=(-10, 11), sword=184, foot_n=(-22, 6, 62), foot_f=(16, 5, 8))),
        (4, P(hip=(6, 18), lean=46, hand_n=(-18, 1), hand_f=(-11, 10), sword=182, foot_n=(-22, 7, 66), foot_f=(17, 4, 4))), (5, P(LOW, lean=8, hip=(-2, 18), foot_f=(18, 0, -10))), (6, P(lean=0, hip=(-1, 23)))]},
    "parry": {"fps": 14, "loop": False, "wind": (-13, -5), "n": 6, "keys": [
        (0, P(hip=(-2, 23), lean=-4, hand_n=(8, 3), hand_f=(9, 4), sword=-60)), (1, P(hip=(-3, 22), lean=-7, hand_n=(12, -1), hand_f=(10, 2), sword=-82, foot_n=(-17, 0, 0))),
        (3, P(hip=(-5, 21), lean=-10, hand_n=(10, -2), hand_f=(8, 2), sword=-88, foot_n=(-18, 0, 0))), (5, P())],
        "fx": {1: ("spark", (3, -15), 9), 2: ("spark", (3, -15), 14), 3: ("spark", (4, -16), 7)}},
    # hand to the holster, draw, aim (the sign before the shot), fire, the kick throws arm and body back, settle, holster
    "shoot": {"fps": 16, "loop": False, "wind": (-13, -5), "n": 12, "keys": [
        (0, P(gun="reach", hand_f=(4, 13), lean=5, hip=(0, 27))), (1, P(gun="reach", hand_f=(-4, 14), lean=8, hip=(0, 25.5))), (2, P(AIM, gun=78, hand_f=(3, 10), lean=5, hip=(0, 25.5))),
        (3, P(AIM, gun=24, hand_f=(15, 6), lean=0)), (4, AIM), (5, P(AIM, gun=-3, hand_f=(18, 0), lean=-5)),
        (6, P(AIM, gun=-34, hand_f=(12, -8), lean=-14, head=(-1, 0), hip=(-4, 24), face="shut")), (7, P(AIM, gun=-42, hand_f=(11, -9), lean=-15, head=(-1, 0), hip=(-5, 23.5))),
        (8, P(AIM, gun=-16, hand_f=(16, -3), lean=-8, hip=(-3, 26))), (9, P(AIM, gun=4, hand_f=(18, 2), lean=-2)), (10, P(AIM, gun=70, hand_f=(4, 10), lean=5, hip=(0, 26.5))),
        (11, P(gun="reach", hand_f=(-4, 14), lean=5, hip=(0, 27.5)))],
        "fx": {5: ("flash", 1.25), 6: ("smoke", 0.0), 7: ("smoke", 0.35), 8: ("smoke", 0.8)}},
    "hurt": {"fps": 12, "loop": False, "wind": (-6, -8), "n": 5, "keys": [
        (0, P(hip=(-5, 23), lean=-22, head=(-2, 1), hand_n=(9, 9), hand_f=(14, -6), sword=60, foot_f=(12, 3, -20), face="shut")),
        (1, P(hip=(-7, 21), lean=-26, head=(-2, 2), hand_n=(8, 10), hand_f=(15, -8), sword=66, foot_f=(12, 4, -22), foot_n=(-16, 0, 0), face="shut")), (4, P())]},
    "defeat": {"fps": 10, "loop": False, "wind": (-7, -6), "calm": (-2, 2), "n": 9, "keys": [
        (0, P(hip=(-4, 22), lean=-20, head=(-2, 1), hand_n=(6, 12), hand_f=(12, -6), sword=70, face="shut")), (2, P(hip=(-3, 17), lean=10, hand_n=(12, 12), hand_f=(6, 14), sword=88, face="shut")),
        (4, P(hip=(-3, 11), lean=16, head=(1, 1), hand_n=(15, 6), hand_f=(10, 13), sword=90, foot_n=(-16, 0, 70), foot_f=(9, 0, 0), face="shut")),
        (6, P(hip=(-3, 10), lean=26, head=(2, 3), hand_n=(15, 3), hand_f=(9, 13), sword=90, foot_n=(-16, 0, 72), foot_f=(9, 0, 0), face="shut")),
        (8, P(hip=(-3, 10), lean=28, head=(2, 4), hand_n=(15, 3), hand_f=(9, 13), sword=90, foot_n=(-16, 0, 72), foot_f=(9, 0, 0), face="shut"))]},
}


def mix(a, b, t):
    out = {}
    for k in a:
        x, y = a[k], b[k]
        if isinstance(x, tuple):
            out[k] = tuple(p + (q - p) * t for p, q in zip(x, y))
        elif isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
            out[k] = x + (y - x) * t
        else:
            out[k] = y if t >= 0.999 else x
    return out


def pose(move, f):
    """The pose at picture f (it may lie between two)."""
    m = MOVES[move]
    if "live" in m:
        return m["live"](f / m["n"] % 1.0)
    keys = m["keys"]
    if f <= keys[0][0]:
        return keys[0][1]
    for (fa, a), (fb, b) in zip(keys, keys[1:]):
        if f <= fb:
            t = (f - fa) / (fb - fa)
            return mix(a, b, t * t * (3 - 2 * t) if fb - fa < 3 else 1 - (1 - t) ** 2)
    return keys[-1][1]
