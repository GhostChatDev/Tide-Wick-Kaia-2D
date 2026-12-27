"""Every move as key poses. hip and feet: px from the spot she stands on, y up. Hands: px from the shoulder, y down. Angles: 0 forward, 90 down.
two: 1 puts her second hand on the katana's grip as well."""
import math

from body import GROUND, joints

# The guard of a samurai: low and wide, front knee bent, both hands on the grip, the point at the foe's throat.
STAND = {"hip": (1, 23.5), "lean": 4, "head": (0, 0), "face": "calm", "hand_n": (14, 10), "elbow_n": 1, "hand_f": (6, 12), "elbow_f": 1, "sword": -30, "two": 1.0, "gun": None,
         "foot_n": (-18, 0, 0), "foot_f": (17, 0, 0)}


def P(base=STAND, **kw):
    return {**base, **kw}


ONE = P(two=0.0)                                        # the katana in one hand, the other is free
LOW = P(ONE, hip=(0, 17), lean=18, foot_n=(-16, 0, 0), foot_f=(15, 0, 0), hand_n=(-13, 6), hand_f=(10, 12), sword=-174)
# The gunslinger: side on, weight on the back foot, the katana low behind her.
AIM = P(ONE, lean=-6, gun=0, hand_f=(19.5, 1), hand_n=(-11, 13), sword=152, foot_n=(-15, 0, 0), foot_f=(16, 0, 0), hip=(-3, 25))
HIP = P(AIM, lean=-11, hip=(-4, 23.5), hand_f=(13, 9))
AIR = P(ONE, hip=(0, 34), lean=8, foot_n=(-11, 8, 50), foot_f=(8, 15, 15), hand_n=(-15, 3), hand_f=(13, -4), sword=-164)
RUNARM = {"hand_n": (-14, 6), "sword": 182}
KICK = P(ONE, hand_n=(-13, 7), sword=170, hand_f=(9, 2))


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
    return P(hip=(1 + 0.3 * s, 23.3 + 0.8 * s), lean=4 - 1.5 * s, head=(0, 0.5 * late), hand_n=(14 + 0.4 * late, 10 - 1.2 * late), sword=-30 - 3 * late,
             face="shut" if 0.60 < t < 0.70 else "calm")


# Each: pictures a second, does it loop, wind [x, y] on the cloth, how many pictures, and the keys [picture, pose].
# The first entry of "fx" is the picture it shows on.
MOVES = {
    "idle": {"fps": 10, "loop": True, "wind": (-13, -5), "n": 12, "live": breathe},
    "walk": {"fps": 12, "loop": True, "wind": (-14, -4), "n": 10, "live": lambda t: gait(t, 11, 5, 25, 0.9, 6, 0.60, 4, P(hand_n=(13, 11), sword=-24))},
    "run": {"fps": 15, "loop": True, "wind": (-21, -7), "n": 10, "live": lambda t: gait(t, 17, 12, 24.5, 2.0, 20, 0.38, 11, P(ONE, open=True, **RUNARM))},
    "jump": {"fps": 14, "loop": False, "wind": (-10, 9), "n": 6, "keys": [
        (0, P(LOW, hip=(0, 16))), (1, P(AIR, hip=(1, 30), lean=6, foot_n=(-9, 0, 62), foot_f=(4, 3, 40), hand_f=(9, -14), hand_n=(-12, 10), sword=-220)),
        (3, P(AIR, hip=(1, 36), foot_n=(-10, 10, 60), foot_f=(9, 20, 10), hand_f=(12, -10))), (5, AIR)]},
    "fall": {"fps": 12, "loop": True, "wind": (-7, -21), "n": 6, "live": lambda t: P(
        AIR, hip=(0, 35 + 0.6 * math.sin(2 * math.pi * t)), lean=4, foot_n=(-9, 9 + math.sin(2 * math.pi * t), 30), foot_f=(7, 12, 22), hand_f=(14, -9 + math.sin(2 * math.pi * t)), hand_n=(-15, -5), sword=-148)},
    "land": {"fps": 14, "loop": False, "wind": (-7, -14), "calm": (-13, -5), "n": 7, "from": P(AIR, lean=4, hand_n=(-15, -5), sword=-148), "keys": [
        (0, P(LOW, hip=(0, 14), lean=26, face="shut")), (1, P(LOW, hip=(0, 13.5), lean=28)), (3, P(LOW, hip=(0, 17), lean=14, hand_n=(-12, -4), sword=-150)),
        (5, P(hip=(1, 20), hand_n=(9, 2), sword=-68)), (6, STAND)]},
    "slash_1": {"fps": 16, "loop": False, "wind": (-12, -4), "n": 8, "keys": [
        (0, P(hip=(-3, 22), lean=-6, hand_n=(-3, -12), sword=-118)), (1, P(hip=(-4, 21), lean=-10, hand_n=(-6, -14), sword=-132)),
        (2, P(hip=(5, 21), lean=12, hand_n=(18, 9), sword=28, foot_f=(20, 0, 0), foot_n=(-16, 0, 18), face="shout")),
        (4, P(hip=(6, 20), lean=20, hand_n=(13, 13), sword=70, foot_f=(20, 0, 0), foot_n=(-16, 0, 18))), (7, P())],
        "fx": {2: ("arc", -118, 30, 47), 3: ("arc", -20, 50, 47)}},
    "slash_2": {"fps": 16, "loop": False, "wind": (-12, -4), "n": 8, "keys": [
        (0, P(hip=(-2, 20), lean=12, hand_n=(-6, 16), sword=112)), (1, P(hip=(-3, 19), lean=14, hand_n=(-9, 15), sword=128)),
        (2, P(hip=(5, 25), lean=2, hand_n=(15, -11), sword=-52, foot_f=(18, 0, 0), foot_n=(-14, 0, 24), face="shout")),
        (4, P(hip=(5, 26), lean=-6, hand_n=(8, -17), sword=-98, foot_f=(18, 0, 0), foot_n=(-14, 0, 24))), (7, P())],
        "fx": {2: ("arc", 118, -50, 47), 3: ("arc", 10, -78, 47)}},
    "slash_3": {"fps": 16, "loop": False, "wind": (-12, -4), "n": 11, "keys": [
        (0, P(hip=(-3, 18), lean=8, hand_n=(8, 2), sword=-70)), (2, P(hip=(-3, 28), lean=-14, hand_n=(-1, -19), sword=-148, foot_n=(-12, 0, 0), foot_f=(10, 6, -14))),
        (3, P(hip=(-3, 29), lean=-17, hand_n=(-2, -19), sword=-158, foot_n=(-12, 0, 0), foot_f=(12, 8, -14))),
        (4, P(hip=(9, 17), lean=32, hand_n=(16, 9), sword=22, foot_f=(24, 0, 0), foot_n=(-15, 0, 36), face="shout")),
        (6, P(hip=(10, 15), lean=36, hand_n=(14, 13), sword=30, foot_f=(24, 0, 0), foot_n=(-15, 0, 36))), (10, P())],
        "fx": {4: ("arc", -150, 26, 52), 5: ("arc", -50, 34, 52)}},
    "dash": {"fps": 16, "loop": False, "wind": (-62, -17), "calm": (-30, -8), "n": 7, "keys": [
        (0, P(LOW, lean=24, hip=(-2, 18))), (1, P(ONE, hip=(6, 19), lean=44, hand_n=(-18, 2), hand_f=(-10, 11), sword=-176, foot_n=(-22, 6, 62), foot_f=(16, 5, 8))),
        (4, P(ONE, hip=(6, 18), lean=46, hand_n=(-18, 1), hand_f=(-11, 10), sword=-178, foot_n=(-22, 7, 66), foot_f=(17, 4, 4))), (5, P(LOW, lean=8, hip=(-2, 18), hand_n=(-10, -6), sword=-140, foot_f=(18, 0, -10))),
        (6, P(lean=0, hip=(-1, 20), hand_n=(9, 3), sword=-62))]},
    "parry": {"fps": 14, "loop": False, "wind": (-13, -5), "n": 6, "keys": [
        (0, P(hip=(-2, 21), lean=-2, hand_n=(11, 3), sword=-60)), (1, P(hip=(-3, 20.5), lean=-7, hand_n=(14, -1), sword=-82, foot_n=(-19, 0, 0))),
        (3, P(hip=(-5, 20), lean=-10, hand_n=(12, -2), sword=-88, foot_n=(-20, 0, 0))), (5, P())],
        "fx": {1: ("spark", (3, -15), 9), 2: ("spark", (3, -15), 14), 3: ("spark", (4, -16), 7)}},
    # hand to the holster, draw, aim (the sign before the shot), fire, the kick throws arm and body back, one turn round the finger, holster
    "shoot": {"fps": 16, "loop": False, "wind": (-13, -5), "n": 14, "keys": [
        (0, P(AIM, gun="reach", hand_f=(4, 13), hand_n=(6, 14), sword=70, lean=5, hip=(0, 23))), (1, P(AIM, gun="reach", hand_f=(-4, 14), hand_n=(-4, 16), sword=120, lean=8, hip=(0, 23))),
        (2, P(AIM, gun=78, hand_f=(3, 10), lean=3, hip=(-1, 23.5))), (3, P(AIM, gun=16, hand_f=(15, 5), lean=-3)), (4, AIM), (5, P(AIM, gun=-3, hand_f=(18, 0), lean=-7)),
        (6, P(AIM, gun=-34, hand_f=(12, -8), lean=-15, head=(-1, 0), hip=(-6, 22.5), face="shut")), (7, P(AIM, gun=-42, hand_f=(11, -9), lean=-16, head=(-1, 0), hip=(-7, 22))),
        (8, P(AIM, gun=-20, hand_f=(14, -2), lean=-9, hip=(-4, 24))), (9, P(AIM, gun=-120, hand_f=(14, 3))), (10, P(AIM, gun=-215, hand_f=(14, 4))), (11, P(AIM, gun=-300, hand_f=(12, 6), lean=-3)),
        (12, P(AIM, gun="reach", hand_f=(-4, 14), lean=5, hip=(0, 24), sword=120)), (13, P(ONE, hand_n=(10, 13), hand_f=(3, 14), sword=10, hip=(1, 22.5)))],
        "fx": {5: ("flash", 1.25), 6: ("smoke", 0.0), 7: ("smoke", 0.35), 8: ("smoke", 0.8)}},
    "hurt": {"fps": 12, "loop": False, "wind": (-6, -8), "n": 5, "keys": [
        (0, P(ONE, hip=(-5, 23), lean=-22, head=(-2, 1), hand_n=(9, 9), hand_f=(14, -6), sword=60, foot_f=(12, 3, -20), face="shut")),
        (1, P(ONE, hip=(-7, 21), lean=-26, head=(-2, 2), hand_n=(8, 10), hand_f=(15, -8), sword=66, foot_f=(12, 4, -22), foot_n=(-16, 0, 0), face="shut")), (4, P())]},
    "defeat": {"fps": 10, "loop": False, "wind": (-7, -6), "calm": (-2, 2), "n": 9, "keys": [
        (0, P(ONE, hip=(-4, 22), lean=-20, head=(-2, 1), hand_n=(6, 12), hand_f=(12, -6), sword=70, face="shut")), (2, P(ONE, hip=(-3, 17), lean=10, hand_n=(12, 12), hand_f=(6, 14), sword=88, face="shut")),
        (4, P(ONE, hip=(-3, 11), lean=16, head=(1, 1), hand_n=(15, 6), hand_f=(10, 13), sword=90, foot_n=(-16, 0, 70), foot_f=(9, 0, 0), face="shut")),
        (6, P(ONE, hip=(-3, 10), lean=26, head=(2, 3), hand_n=(15, 3), hand_f=(9, 13), sword=90, foot_n=(-16, 0, 72), foot_f=(9, 0, 0), face="shut")),
        (8, P(ONE, hip=(-3, 10), lean=28, head=(2, 4), hand_n=(15, 3), hand_f=(9, 13), sword=90, foot_n=(-16, 0, 72), foot_f=(9, 0, 0), face="shut"))]},
    # three quick shots from the hip, each kicks and comes back
    "hip_shots": {"fps": 16, "loop": False, "wind": (-13, -5), "n": 13, "keys": [
        (0, P(AIM, gun="reach", hand_f=(-4, 14), hand_n=(-2, 16), sword=110, lean=6, hip=(0, 22))), (1, P(HIP, gun=50, hand_f=(6, 11), lean=-4)), (2, HIP),
        (3, HIP), (4, P(HIP, gun=-26, hand_f=(9, 6), lean=-14)), (5, P(HIP, hand_f=(13, 7), gun=-6)), (6, P(HIP, gun=-32, hand_f=(9, 4), lean=-16)),
        (7, P(HIP, hand_f=(14, 5), gun=-10)), (8, P(HIP, gun=-48, hand_f=(9, -2), lean=-19, hip=(-7, 22), face="shut")), (9, P(HIP, gun=-50, hand_f=(9, -3), lean=-18, hip=(-7, 22))),
        (10, P(HIP, gun=-150, hand_f=(12, 6), lean=-8)), (11, P(HIP, gun=-290, hand_f=(9, 9), lean=0)), (12, P(AIM, gun="reach", hand_f=(-4, 14), lean=5, hip=(0, 23), sword=110))],
        "fx": {3: ("flash", 1.0), 4: ("smoke", 0.2), 5: ("flash", 1.0), 6: ("smoke", 0.2), 7: ("flash", 1.35), 8: ("smoke", 0.0), 9: ("smoke", 0.5)}},
    # the knee comes up, the heel drives out at belly height, back into the guard
    "kick": {"fps": 16, "loop": False, "wind": (-12, -4), "n": 9, "keys": [
        (0, P(KICK, hip=(-1, 21), lean=8, foot_n=(-14, 0, 20))), (1, P(KICK, hip=(2, 26), lean=-4, foot_n=(5, 17, 10), foot_f=(8, 0, 0))), (2, P(KICK, hip=(3, 27), lean=-10, foot_n=(8, 21, -30), foot_f=(7, 0, 0))),
        (3, P(KICK, hip=(5, 27.5), lean=-24, foot_n=(34, 27, -78), foot_f=(6, 0, 0), hand_f=(2, 11), face="shout")), (5, P(KICK, hip=(5, 27.5), lean=-22, foot_n=(33, 26, -74), foot_f=(6, 0, 0), hand_f=(2, 11))),
        (6, P(KICK, hip=(3, 26), lean=-6, foot_n=(12, 14, -10), foot_f=(8, 0, 0))), (7, P(hip=(2, 23), hand_n=(4, 12), sword=60, foot_n=(-10, 0, 10), foot_f=(14, 0, 0))), (8, P())],
        "fx": {3: ("spark", (9, -5), 10, "foot_n"), 4: ("spark", (9, -5), 6, "foot_n")}},
    # out of the holster and down with the butt of the revolver, for a foe who stands too near to cut
    "gun_strike": {"fps": 16, "loop": False, "wind": (-12, -4), "n": 9, "keys": [
        (0, P(AIM, gun="reach", hand_f=(-4, 14), hand_n=(-4, 15), sword=120, lean=8, hip=(-1, 22))), (1, P(AIM, gun=-60, hand_f=(4, -10), lean=-8, hip=(-4, 24))), (2, P(AIM, gun=-105, hand_f=(-1, -15), lean=-14, hip=(-5, 24))),
        (3, P(AIM, gun=-62, hand_f=(19, 3), lean=22, hip=(7, 20), foot_f=(22, 0, 0), foot_n=(-14, 0, 26), face="shout")), (5, P(AIM, gun=-40, hand_f=(17, 8), lean=26, hip=(8, 19), foot_f=(22, 0, 0), foot_n=(-14, 0, 26))),
        (6, P(AIM, gun=30, hand_f=(10, 10), lean=10, hip=(3, 21))), (7, P(AIM, gun="reach", hand_f=(-4, 14), lean=5, hip=(1, 22), sword=110)), (8, P(ONE, hand_n=(10, 13), hand_f=(3, 14), sword=10))],
        "fx": {3: ("spark", (6, 4), 12, "hand_f"), 4: ("spark", (6, 4), 7, "hand_f")}},
    # sword and gun in one breath: cut up, shoot along the way the blade went, cut down
    "cut_and_shoot": {"fps": 16, "loop": False, "wind": (-14, -5), "n": 14, "keys": [
        (0, P(hip=(-3, 19), lean=14, hand_n=(-9, 15), sword=128)), (1, P(ONE, hip=(5, 25), lean=2, hand_n=(15, -11), hand_f=(2, 14), sword=-52, foot_f=(18, 0, 0), foot_n=(-14, 0, 24), face="shout")),
        (2, P(ONE, hip=(4, 25), lean=-4, gun="reach", hand_n=(6, -18), hand_f=(-4, 14), sword=-100)), (3, P(HIP, gun=20, hand_f=(14, 8), hand_n=(-8, -15), sword=-150)), (4, P(HIP, gun=-4, hand_f=(18, 4), hand_n=(-10, -14), sword=-156)),
        (5, P(HIP, gun=-4, hand_f=(18, 4), hand_n=(-10, -14), sword=-156, face="shout")), (6, P(HIP, gun=-40, hand_f=(11, -5), lean=-18, hip=(-7, 23), hand_n=(-10, -14), sword=-160)),
        (7, P(HIP, gun=60, hand_f=(5, 10), lean=-10, hip=(-5, 25), hand_n=(-8, -16), sword=-160)),
        (8, P(ONE, hip=(9, 17), lean=30, hand_n=(17, 8), hand_f=(-9, 10), sword=22, foot_f=(24, 0, 0), foot_n=(-15, 0, 36), face="shout")),
        (10, P(ONE, hip=(10, 15), lean=34, hand_n=(14, 13), hand_f=(-10, 10), sword=34, foot_f=(24, 0, 0), foot_n=(-15, 0, 36))), (13, P())],
        "fx": {1: ("arc", 118, -50, 47), 2: ("arc", 10, -78, 47), 5: ("flash", 1.3), 6: ("smoke", 0.1), 8: ("arc", -150, 26, 50), 9: ("arc", -50, 34, 50)}},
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


BLOWS = ("slash_1", "slash_2", "slash_3", "up_cut")          # cuts with her feet on the floor


def clear(p):
    """The katana never goes into the floor: turned up as little as it needs."""
    hand = joints(p)["hand_n"][1]
    deg = p["sword"]
    way = -1 if math.cos(math.radians(deg)) >= 0 else 1
    for _ in range(90):
        a = math.radians(deg)
        if hand + 35 * math.sin(a) - 5.4 * math.cos(a) <= GROUND - 1:
            break
        deg += way
    return {**p, "sword": deg}


def step_back(p, a, b, t):
    """Back to the guard one foot after the other, each lifted while it moves, so nothing slides."""
    out = dict(p)
    for foot, start in (("foot_f", 0.0), ("foot_n", 0.5)):
        if abs(a[foot][0] - b[foot][0]) < 0.5:
            continue
        u = min(max((t - start) * 2, 0.0), 1.0)
        x, y, turn = (v + (w - v) * u for v, w in zip(a[foot], b[foot]))
        out[foot] = (x, y + 2.5 * math.sin(math.pi * u), turn)
    return out


def pose(move, f):
    """The pose at picture f (it may lie between two)."""
    if move not in BLOWS:
        return between(move, f)
    p, keys = between(move, f), MOVES[move]["keys"]
    (fa, a), (fb, b) = keys[-2:]
    if fa < f < fb:
        p = step_back(p, a, b, (f - fa) / (fb - fa))
    return clear(p)


def between(move, f):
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
