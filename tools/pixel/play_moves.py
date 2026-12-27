"""The moves only the game asks for (moves.py has the rest), and LINKS: which pictures each clip and phase of the game shows. Used by make_play.py."""
import math

from moves import AIM, AIR, LOW, MOVES, ONE, STAND, P

SKY = P(AIR, hip=(0, 34), lean=6)                                    # the middle of an air cut
AIRGUN = P(AIR, hip=(-1, 34), lean=-8, gun=0, hand_f=(19, 1), hand_n=(-12, 8), sword=164)
CROUCH = P(LOW, hip=(-1, 14), lean=22, hand_n=(12, 8), hand_f=(6, 12), sword=-14)
DIVE = P(AIR, hip=(0, 34), lean=16, hand_n=(8, 12), hand_f=(2, 6), sword=82, foot_n=(-13, 18, 60), foot_f=(4, 22, 30))
WALL = P(AIR, hip=(-3, 32), lean=-8, foot_n=(9, 16, -40), foot_f=(10, 3, -50), hand_f=(13, -8), hand_n=(-13, 8), sword=150)


def crouching(t):
    s = math.sin(2 * math.pi * t)
    return P(CROUCH, hip=(-1, 14 + 0.6 * s), lean=22 - s, hand_n=(12, 8 - 0.6 * s))


def sliding(t):
    s = math.sin(2 * math.pi * t)
    return P(WALL, hip=(-3, 32 + 0.5 * s), sword=150 + 3 * s)


def cut(wind, keys, fx, n=8, **kw):
    return {"fps": 16, "loop": False, "wind": wind, "n": n, "keys": keys, "fx": fx, **kw}


EXTRA = {
    "crouch": {"fps": 10, "loop": True, "wind": (-10, -3), "n": 6, "live": crouching},
    "wall_slide": {"fps": 12, "loop": True, "wind": (-5, -18), "n": 6, "live": sliding},
    "turn": {"fps": 20, "loop": False, "wind": (12, -4), "calm": (-13, -5), "n": 4, "keys": [
        (0, P(ONE, hip=(-3, 22), lean=-12, hand_n=(-8, 10), sword=160, foot_n=(-12, 0, 0), foot_f=(18, 0, -14))), (3, P(ONE, hip=(1, 23), lean=10, hand_n=(-12, 7), sword=178))]},
    "skid": {"fps": 20, "loop": False, "wind": (-22, -6), "calm": (-10, -4), "n": 5, "keys": [
        (0, P(ONE, hip=(-5, 21), lean=-14, hand_n=(-14, 4), sword=-172, foot_f=(20, 0, -16))), (2, P(ONE, hip=(-5, 20), lean=-10, hand_n=(-10, 8), sword=170, foot_f=(20, 0, -8))), (4, STAND)]},
    "start": {"fps": 20, "loop": False, "wind": (-13, -5), "calm": (-21, -7), "n": 4, "keys": [
        (0, P(ONE, hip=(1, 21), lean=12, hand_n=(-4, 12), sword=150)), (3, P(ONE, hip=(3, 23), lean=22, hand_n=(-14, 6), sword=180, foot_n=(-20, 0, 40), foot_f=(12, 8, 0), open=True))]},
    "air_cut_1": cut((-8, -10), [
        (0, P(SKY, hand_n=(-6, -12), sword=-126)), (1, P(SKY, lean=-4, hand_n=(-8, -14), sword=-140)), (2, P(SKY, lean=16, hand_n=(18, 7), sword=22, face="shout")),
        (4, P(SKY, lean=20, hand_n=(12, 13), sword=66)), (7, SKY)], {2: ("arc", -126, 26, 47), 3: ("arc", -30, 50, 47)}, **{"from": AIR}),
    "air_cut_2": cut((-8, -10), [
        (0, P(SKY, lean=14, hand_n=(-4, 15), sword=108)), (1, P(SKY, lean=16, hand_n=(-8, 14), sword=126)), (2, P(SKY, lean=0, hand_n=(15, -10), sword=-46, face="shout")),
        (4, P(SKY, lean=-8, hand_n=(7, -16), sword=-96)), (7, SKY)], {2: ("arc", 118, -44, 47), 3: ("arc", 10, -76, 47)}, **{"from": AIR}),
    "air_cut_3": cut((-6, -14), [
        (0, P(SKY, lean=-10, hand_n=(-2, -17), sword=-120)), (2, P(SKY, lean=-18, hand_n=(-4, -17), sword=-156)), (3, P(SKY, lean=30, hand_n=(16, 9), sword=30, foot_n=(-18, 16, 70), face="shout")),
        (5, P(SKY, lean=34, hand_n=(10, 15), sword=82, foot_n=(-18, 16, 70))), (8, SKY)], {3: ("arc", -156, 34, 48), 4: ("arc", -40, 72, 48)}, n=9, **{"from": AIR}),
    "up_cut": cut((-8, 12), [
        (0, P(hip=(-2, 16), lean=20, hand_n=(-6, 15), sword=110)), (1, P(hip=(-2, 15), lean=22, hand_n=(-9, 14), sword=130)),
        (2, P(ONE, hip=(5, 28), lean=-4, hand_n=(14, -12), hand_f=(-8, 10), sword=-58, foot_f=(12, 0, 0), foot_n=(-12, 0, 40), face="shout")),
        (4, P(ONE, hip=(5, 30), lean=-10, hand_n=(6, -17), hand_f=(-10, 9), sword=-92, foot_f=(10, 0, 20), foot_n=(-10, 0, 50))), (8, STAND)],
        {2: ("arc", 120, -56, 48), 3: ("arc", 16, -84, 48)}, n=9),
    "down_cut": cut((-4, -30), [(0, P(DIVE, lean=-6, hand_n=(4, -16), sword=-96)), (2, P(DIVE, lean=2, hand_n=(8, -10), sword=20)), (3, DIVE), (5, P(DIVE, foot_n=(-13, 20, 66)))], {}, n=6, **{"from": AIR}),
    "down_land": cut((-6, -16), [
        (0, P(LOW, hip=(0, 13), lean=30, hand_n=(12, 8), sword=62, face="shout")), (2, P(LOW, hip=(0, 14), lean=24, hand_n=(10, 8), sword=50)), (5, STAND)], {}, n=6, **{"from": DIVE}),
    "shoot_up": cut((-13, -5), [
        (0, P(AIM, gun=-52, hand_f=(11, -13), lean=-10)), (1, P(AIM, gun=-82, hand_f=(6, -15), lean=-16, face="shut")), (3, P(AIM, gun=-58, hand_f=(10, -13), lean=-11))],
        {0: ("flash", 1.25), 1: ("smoke", 0.0), 2: ("smoke", 0.5)}, n=4, **{"from": AIM}),
    "shoot_down": cut((-8, -10), [
        (0, P(AIRGUN, gun=52, hand_f=(12, 13), lean=8)), (1, P(AIRGUN, gun=26, hand_f=(14, 6), lean=0, face="shut")), (3, P(AIRGUN, gun=46, hand_f=(12, 12), lean=6))],
        {0: ("flash", 1.25), 1: ("smoke", 0.0), 2: ("smoke", 0.5)}, n=4, **{"from": AIRGUN}),
    "shoot_air": cut((-8, -10), [
        (0, AIRGUN), (1, P(AIRGUN, gun=-34, hand_f=(12, -7), lean=-16, face="shut")), (3, P(AIRGUN, gun=-8, hand_f=(18, 0), lean=-9))],
        {0: ("flash", 1.25), 1: ("smoke", 0.0), 2: ("smoke", 0.5)}, n=4, **{"from": AIRGUN}),
}


CALM = ("idle", "crouch", "wall_slide", "fall", "defeat")        # slow enough: these have no pictures between the pictures


def R(move, first, last):
    """The pictures first to last, and the ones between them: 1, 1.5, 2, 2.5 ... The one after the last leads over to what follows."""
    if move in CALM:
        return [(move, i) for i in range(first, last + 1)]
    m = {**MOVES, **EXTRA}[move]
    end = last if not m["loop"] and last == m["n"] - 1 else last + 0.5
    return [(move, i / 2) for i in range(first * 2, round(end * 2) + 1)]


# Clip and phase as kit/action asks for them. "idle" comes first: the sheet shows it when a clip is missing.
LINKS = {
    "idle": {"loop": R("idle", 0, 11)},
    "run": {"loop": R("run", 0, 9)},
    "start": {"active": R("start", 0, 3)},
    "skid": {"active": R("skid", 0, 4)},
    "turn": {"active": R("turn", 0, 3)},
    "crouch": {"loop": R("crouch", 0, 5)},
    "jump": {"active": R("jump", 1, 5)},
    "apex": {"active": R("jump", 5, 5) + R("fall", 0, 1)},
    "fall": {"loop": R("fall", 0, 5)},
    "land": {"recovery": R("land", 2, 6)},
    "land_hard": {"recovery": R("land", 0, 6)},
    "wall_slide": {"loop": R("wall_slide", 0, 5)},
    "dash": {"active": R("dash", 0, 4)},
    "dash_end": {"recovery": R("dash", 5, 6)},
    "block_high": {"loop": R("parry", 1, 3)},
    "hurt": {"stun": R("hurt", 0, 4)},
    "ko": {"stun": R("defeat", 0, 8)},
    "shoot": {"active": R("shoot", 5, 8)},
    "shoot_first": {"active": R("shoot", 3, 3) + R("shoot", 5, 8)},             # out of the holster, then the same shot
    "holster": {"active": R("shoot", 9, 13)},                                   # once round the finger and away
    "shoot_up": {"active": R("shoot_up", 0, 3)},
    "shoot_down": {"active": R("shoot_down", 0, 3)},
    "shoot_air": {"active": R("shoot_air", 0, 3)},
    "sword_1": {"startup": R("slash_1", 0, 1), "active": R("slash_1", 2, 3), "recovery": R("slash_1", 4, 7)},
    "sword_2": {"startup": R("slash_2", 0, 1), "active": R("slash_2", 2, 3), "recovery": R("slash_2", 4, 7)},
    "sword_3": {"startup": R("slash_3", 0, 3), "active": R("slash_3", 4, 5), "recovery": R("slash_3", 6, 10)},
    "sword_up": {"startup": R("up_cut", 0, 1), "active": R("up_cut", 2, 4), "recovery": R("up_cut", 5, 8)},
    "sword_air": {"startup": R("air_cut_1", 0, 1), "active": R("air_cut_1", 2, 3), "recovery": R("air_cut_1", 4, 7)},
    "sword_air_2": {"startup": R("air_cut_2", 0, 1), "active": R("air_cut_2", 2, 3), "recovery": R("air_cut_2", 4, 7)},
    "sword_air_3": {"startup": R("air_cut_3", 0, 2), "active": R("air_cut_3", 3, 4), "recovery": R("air_cut_3", 5, 8)},
    "sword_down": {"startup": R("down_cut", 0, 2), "active": R("down_cut", 3, 5), "recovery": R("down_land", 0, 5)},
    "sword_final": {"startup": R("slash_3", 0, 3), "active": R("slash_3", 4, 5), "recovery": R("slash_3", 6, 10)},
}
