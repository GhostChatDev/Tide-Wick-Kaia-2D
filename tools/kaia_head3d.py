"""The head of Kaia: a grown-up face, rose hair with short strands round it, the waist-long high tail with its red ribbon. Used by kaia3d.py."""
import math

from render3d import V, local
from kaia3d import HEAD, curve, lock

TURN = math.radians(20)                       # nearly from the side, as in the target picture: one eye, a nose and a chin that are read


def head(studio, p, stamps):
    up = local(0.0, 0.0, 0.6, 0.0, p.head_deg)              # the chin stays clear of the collar
    centre = V(p.head[0] + 0.2, p.head[1] + 0.5, -1.0) + up
    tilt, turn = p.head_deg, -TURN
    R = (7.3 * HEAD, 6.7 * HEAD, 8.3 * HEAD)

    def jaw(u):
        q = u.copy()
        if q.z < 0:                                          # narrow cheeks, a sharp chin that lies forward
            k = -q.z
            q.y *= 1.0 - 0.60 * k ** 1.7
            q.x = q.x * (1.0 - 0.46 * k ** 1.9) + 0.30 * k ** 1.8
        return q

    def near(x, y, z):
        return local(x * HEAD, y * HEAD, z * HEAD, turn, tilt)

    neck = p.trunk(0.0, -17.0)
    studio.tube("neck", [V(*neck, -0.4), V(p.head[0] - 0.7, p.head[1] + 3.6, -0.6)], [1.75, 1.6], "skin", 70)
    studio.ball("face", centre, R, "skin", 71, turn=turn, tilt=tilt, shape=jaw, sides=36, rings=26)
    studio.ball("cap", centre + near(-0.3, 0.0, 0.7), (7.9 * HEAD, 7.6 * HEAD, 8.6 * HEAD), "kaia_hair", 72, turn=turn, tilt=tilt, sides=40, rings=30,
                keep=lambda u: not (u.x > 0.40 and u.z < 0.40) and not (u.x > 0.02 and u.z < -0.12))
    # combed up and back into the tail: two lighter bands over the crown
    for i, side in enumerate((-4.6, -1.0)):
        pts = [centre + near(*q) for q in ((5.0, side * 0.8, 6.0), (1.6, side * 1.1, 8.0), (-3.6, side * 0.7, 7.8), (-6.6, side * 0.2, 6.2))]
        studio.tube("comb%d" % i, pts, [0.2, 1.1, 1.1, 0.4], "kaia_hair_light", 73, sides=12)
    studio.tube("nose", [centre + near(*q) for q in ((6.3, 0.0, 0.2), (6.75, 0.0, -1.2), (7.0, 0.0, -2.2), (6.2, 0.0, -2.9))], [0.5, 0.7, 0.8, 0.6], "skin", 71, sides=14)
    studio.tube("lips", [centre + near(*q) for q in ((5.2, -0.8, -4.7), (5.6, -0.2, -4.7))], [0.42, 0.5], "skin", 71, sides=12)
    # short strands on the forehead, longer ones beside the cheeks
    for i, (yaw, end, thick) in enumerate(((-66, 1.8, 1.4), (-44, 2.8, 1.5), (-22, 2.2, 1.4), (0, 1.8, 1.2))):
        a = math.radians(yaw)
        root = centre + near(math.cos(a) * 4.6, math.sin(a) * 4.6, 7.4)
        mid = centre + near(math.cos(a + 0.12) * 6.5, math.sin(a + 0.12) * 6.3, 5.2)
        tip = centre + near(math.cos(a + 0.30) * 7.3, math.sin(a + 0.30) * 6.9, end)
        studio.tube("bang%d" % i, [root, mid, tip], [thick, thick * 0.9, 0.2], "kaia_hair_light" if i % 2 else "kaia_hair", 74 + i % 2, sides=14,
                    depth_radii=[thick * 0.6, thick * 0.5, 0.2])
    for key, side, ahead, low in (("strand_n", -1, 0.2, -3.6), ("strand_f", 1, 1.0, -4.0)):
        pts = [centre + near(*q) for q in ((ahead, side * 6.4, 4.4), (ahead + 0.7, side * 7.2, 0.6), (ahead + 1.0, side * 6.9, -1.8), (ahead + 0.3, side * 5.6, low))]
        studio.tube(key, pts, [1.0, 0.85, 0.6, 0.15], "kaia_hair_light" if side < 0 else "kaia_hair", 77, sides=14)
    # loose wisps in the neck and a short tuft over the ribbon
    for i, pts in enumerate((((-5.0, -3.6, -3.4), (-6.6, -3.4, -5.6), (-8.4, -3.2, -6.4)), ((-3.6, -4.4, -4.6), (-4.6, -4.2, -7.2), (-6.0, -4.0, -8.6)),
                             ((-4.6, -1.0, 6.6), (-5.2, -1.2, 9.6), (-4.4, -1.2, 12.0)), ((-3.2, -1.0, 7.0), (-2.6, -1.2, 9.0), (-1.2, -1.2, 10.6)))):
        studio.tube("wisp%d" % i, [centre + near(*q) for q in pts], [1.3, 0.9, 0.15], "kaia_hair", 76, sides=12)
    studio.ball("ear", centre + near(-1.5, -6.9, -1.0), (1.05, 0.8, 1.6), "skin", 78, turn=turn, tilt=tilt)
    tail(studio, p)
    for name, yaw, z in (("eye_n", -39, -0.6), ("mouth", -27, -4.8), ("cheek", -54, -3.3)):
        a = math.radians(yaw)
        flat = math.sqrt(max(1.0 - (z * HEAD / R[2]) ** 2, 0.1))
        k = max(-z * HEAD / R[2], 0.0)
        x = math.cos(a) * R[0] * flat * (1.0 - 0.46 * k ** 1.9) + 0.30 * k ** 1.8 * R[0]
        y = math.sin(a) * R[1] * flat * (1.0 - 0.60 * k ** 1.7)
        normal = local(math.cos(a), math.sin(a), 0.0, turn, tilt).normalized()
        stamps.append((name, centre + local(x, y, z * HEAD, turn, tilt) + normal * 0.3, -normal.y))


def tail(studio, p):
    """The tail follows the chain the game has swung: a full middle, strands beside it and a pointed end."""
    line = curve(p.cloth["tail"], 5)
    z = 3.4
    lock(studio, "tail", line, [2.0, 3.3, 4.0, 3.9, 3.3, 2.2, 0.3], "kaia_hair", 10, z, flat=0.62)
    lock(studio, "tail_low", line, [1.2, 2.2, 2.6, 2.2, 1.4, 0.2], "kaia_hair", 11, z + 0.6, aside=2.9, start=0.10, end=0.88)
    lock(studio, "tail_high", line, [0.8, 1.7, 2.0, 1.6, 0.2], "kaia_hair", 11, z + 0.6, aside=-2.9, start=0.16, end=0.80)
    lock(studio, "shine_1", line, [0.3, 1.2, 1.4, 1.1, 0.2], "kaia_hair_light", 12, z - 2.2, aside=-1.5, start=0.05, end=0.72)
    lock(studio, "shine_2", line, [0.2, 0.9, 1.1, 0.8, 0.2], "kaia_hair_light", 12, z - 2.2, aside=1.3, start=0.28, end=0.94)
    # the red ribbon: a wound band, a knot with two loops and two loose ends
    a, b = line[0], line[2]
    studio.tube("band", [V(*a, z - 1.4), V(*b, z - 1.4)], [2.5, 2.7], "ribbon", 90)
    for i, (dx, dy) in enumerate(((-2.3, -2.4), (1.2, -2.7))):
        studio.tube("loop%d" % i, [V(a[0], a[1], z - 3.4), V(a[0] + dx * 0.7, a[1] + dy * 0.7, z - 3.8), V(a[0] + dx, a[1] + dy, z - 3.4)],
                    [0.7, 1.7, 0.8], "ribbon", 91 + i, depth_radii=[0.6, 0.9, 0.6], sides=14)
    ends = curve(p.cloth["bow"], 4)
    lock(studio, "bow_1", ends, [0.8, 1.4, 1.5, 0.9], "ribbon", 93, z - 3.2, flat=0.4)
    lock(studio, "bow_2", ends, [0.7, 1.2, 1.3, 0.7], "ribbon", 94, z - 2.8, aside=2.4, flat=0.4, end=0.8)
