"""Kaia Harrow as a 3D model, after docs/indigo/art/kaia_target.jpg. tools/render3d.py builds and paints her; see there for the commands.

She stands on the joints that the game poses (game/hero_body.gd), so moves, timing and hit places stay those of the game.
Places: x forward, y down, in px of the body; depth: less is nearer to us. Colours: PAINT in render3d.py, the names with kaia_."""
import math

from render3d import V, add, turned, limb, joint, torso, blade_frame, local, FACE_TURN

HEAD = 0.89                                   # her head beside her body as in the target picture
ROBE = 33.0                                   # how long the skirt of the robe is, from the hip: to below the knee
ROWS, COLUMNS = 22, 40                        # of the cloth of the skirt
SWORD = -11.0                                 # how near to us Low Tide lies: before the sleeves


# ------------------------------------------------------------------------------------------------ small helpers

def unit(x, y):
    n = math.hypot(x, y)
    return (x / n, y / n) if n > 1e-5 else (0.0, 1.0)


def mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def along(row, t):
    """A value of a row of numbers at 0..1."""
    at = min(max(t, 0.0), 1.0) * (len(row) - 1)
    i = min(int(at), len(row) - 2)
    return row[i] + (row[i + 1] - row[i]) * (at - i)


def curve(points, steps=4):
    """A soft line through the points (Catmull-Rom)."""
    out = []
    for i in range(len(points) - 1):
        a, b, c, d = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                    + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    out.append(tuple(points[-1]))
    return out


def lock(studio, key, line, widths, paint, group, depth, aside=0.0, flat=0.6, start=0.0, end=1.0):
    """A strand of hair along a soft line; aside: px beside it (as a part of its width there)."""
    n = len(line) - 1
    picked = [i for i in range(n + 1) if start <= i / n <= end]
    pts, radii = [], []
    for i in picked:
        a, b = line[max(i - 1, 0)], line[min(i + 1, n)]
        ux, uy = unit(b[0] - a[0], b[1] - a[1])
        t = (i - picked[0]) / max(len(picked) - 1, 1)
        off = aside * math.sin(math.pi * min(0.15 + t * 0.85, 1.0))
        pts.append(V(line[i][0] - uy * off, line[i][1] + ux * off, depth))
        radii.append(along(widths, t))
    studio.tube(key, pts, radii, paint, group, sides=16, depth_radii=[r * flat for r in radii])


# ------------------------------------------------------------------------------------------------ the robe

def skirt_guides(p):
    """For t 0..1 down the skirt: its back and its front in the picture. The cloth lies round both legs; its back swings with the sash."""
    legs = []
    top = p.trunk(0.0, -6.0)
    down = unit(p.pelvis[0] - top[0], p.pelvis[1] - top[1])
    for side in ("_n", "_f"):
        hip, knee = p.lines["thigh" + side]
        ankle = p.lines["shin" + side][1]
        thigh = unit(knee[0] - hip[0], knee[1] - hip[1])
        shin = unit(ankle[0] - knee[0], ankle[1] - knee[1])
        hang = unit(thigh[0] * 0.55 + shin[0] * 0.45, thigh[1] * 0.55 + shin[1] * 0.45 + 0.25)
        legs.append((hip, knee, thigh, hang, math.hypot(knee[0] - hip[0], knee[1] - hip[1])))
    d = unit(legs[0][2][0] + legs[1][2][0] + down[0] * 0.5, legs[0][2][1] + legs[1][2][1] + down[1] * 0.5)
    ahead = (d[1], -d[0])                                    # forward, across the cloth
    chain = p.cloth["sash_near"]
    swing = unit(chain[-1][0] - chain[0][0], chain[-1][1] - chain[0][1])
    if swing[0] * d[0] + swing[1] * d[1] < 0.35:             # it never flies up over her back
        side = -1.0 if swing[0] * ahead[0] + swing[1] * ahead[1] < 0 else 0.0
        swing = unit(d[0] * 0.42 + ahead[0] * side, d[1] * 0.42 + ahead[1] * side)

    def forward(q):
        return (q[0] - p.pelvis[0]) * ahead[0] + (q[1] - p.pelvis[1]) * ahead[1]

    def at(t):
        far = ROBE * t
        spots = []
        for hip, knee, thigh, hang, long in legs:
            q = add(hip, (thigh[0] * far, thigh[1] * far)) if far <= long else add(knee, (hang[0] * (far - long), hang[1] * (far - long)))
            spots.append(q)
        room = 4.6 + 1.6 * t
        backs = [add(q, (-ahead[0] * room, -ahead[1] * room)) for q in spots]
        backs.append(add(p.trunk(-3.4, 0.0), (swing[0] * far, swing[1] * far)))
        fronts = [add(q, (ahead[0] * room, ahead[1] * room)) for q in spots]

        def blend(list_, way):                               # softly the outermost
            weights = [math.exp(way * forward(q) * 0.55 - way * 0.55 * (max if way > 0 else min)(forward(r) for r in list_)) for q in list_]
            total = sum(weights)
            return (sum(q[0] * w for q, w in zip(list_, weights)) / total, sum(q[1] * w for q, w in zip(list_, weights)) / total)
        back, front = blend(backs, -1), blend(fronts, 1)
        k = ease(t / 0.22)
        return mix(p.trunk(-3.9, -3.6), back, k), mix(p.trunk(3.9, -3.6), front, k)
    return at


def skirt(studio, p):
    """One long robe, open in front: a near half and a far half that meet at the back. The leg steps out through the opening."""
    at = skirt_guides(p)
    sway = p.wind[0] * 0.06
    for key, way, group in (("robe_near", -1.0, 30), ("robe_far", 1.0, 19)):
        verts, faces, paints = [], [], []
        for i in range(ROWS + 1):
            t = i / ROWS
            back, front = at(t)
            wide = math.hypot(front[0] - back[0], front[1] - back[1])
            deep = 4.6 + 5.0 * ease(t / 0.35)
            # the near half steps back from the leg, the far one shows its edge ahead of it
            opening = (0.05 + 0.20 * ease((t - 0.15) / 0.85)) if way < 0 else -0.02
            for k in range(COLUMNS + 1):
                s = k / COLUMNS
                part = opening + (1.0 - opening) * math.sin(s * math.pi / 2) ** 0.9
                q = mix(front, back, part)
                folds = math.sin(part * 23.0 + 0.8 + sway * 4.0 + t * 1.4) * 0.75 + math.sin(part * 11.0 - 0.6 + t) * 0.45
                size = min(wide / 26.0, 1.3) * 2.0 * ease((t - 0.08) / 0.9)
                z = way * (deep * math.cos(math.pi / 2 * s ** 2.6) + folds * size * (1.0 - s ** 6))
                if way < 0:                                  # low down the cloth stays before the near boot, also at its back edge
                    z = min(z, -6.8 * ease((t - 0.25) / 0.35))
                hem = (math.sin(part * 9.0 + 0.5) * 0.8 + (0.5 - part) * 1.6) * ease((t - 0.7) / 0.3)
                verts.append(V(q[0], min(q[1] + hem, -1.0), z))      # the floor is at 0
        n = COLUMNS + 1
        for i in range(ROWS):
            for k in range(COLUMNS):
                a = i * n + k
                faces.append((a, a + 1, a + n + 1, a + n) if way < 0 else (a, a + n, a + n + 1, a + 1))
                edge = i >= ROWS - 2 or k < 5
                if way < 0:
                    paints.append("kaia_trim" if edge else "kaia_skirt")
                else:
                    paints.append("kaia_trim" if edge else "kaia_skirt_back" if k < 13 else "kaia_in")
        studio.mesh(key, verts, faces, "kaia_skirt", group, face_paint=paints)


def legs(studio, p):
    """Slim dark leggings and brown ankle boots."""
    for side, depth, far, group in (("_f", 3.0, True, 20), ("_n", -3.0, False, 24)):
        hip, knee = p.lines["thigh" + side]
        ankle = p.lines["shin" + side][1]
        limb(studio, "thigh" + side, hip, knee, [4.2, 4.1, 3.4, 2.8], "kaia_legs", group, depth, far, stops=[0, 0.3, 0.75, 1.0])
        joint(studio, "knee" + side, knee, 2.8, "kaia_legs", group, depth, far)
        limb(studio, "shin" + side, knee, ankle, [2.8, 3.1, 2.3, 1.9], "kaia_legs", group, depth, far, stops=[0, 0.28, 0.66, 1.0])
        top = mix(knee, ankle, 0.60)
        limb(studio, "boot" + side, top, ankle, [2.9, 2.6, 2.5], "kaia_leather", group + 2, depth, far)
        limb(studio, "cuff" + side, mix(knee, ankle, 0.57), mix(knee, ankle, 0.67), [3.2, 3.1], "kaia_strap", group + 1, depth, far)
        foot, deg = p.__dict__["foot" + side], p.__dict__["foot" + side + "_deg"]

        def on(x, y):
            return V(*add(foot, turned(x, y, deg)), depth)
        studio.tube("foot" + side, [on(*q) for q in ((-2.4, -0.8), (0.8, -0.9), (3.6, 0.7), (6.6, 1.5))], [2.3, 2.5, 1.8, 1.1], "kaia_leather", group + 2, far)
        studio.tube("sole" + side, [on(*q) for q in ((-3.4, 1.9), (1.0, 1.9), (7.0, 2.1))], [1.1, 1.1, 0.9], "kaia_strap", group + 2, far,
                    depth_radii=[2.2, 2.2, 1.6])


# ------------------------------------------------------------------------------------------------ what she wears

def dress(studio, p):
    """The top of the robe with its crossed collar, the dark sash, the brown belt with rounds in it."""
    torso(studio, "robe_top", p, [(3.0, 3.7, 4.5, 0), (6.4, 3.0, 3.9, 0.1), (9.0, 3.3, 4.1, 0.3), (12.0, 4.4, 4.7, 0.8), (14.4, 4.0, 4.8, 0.4),
                                  (16.6, 3.0, 4.4, -0.1), (18.0, 1.9, 2.8, 0)], "kaia_robe", 33, turn=0.42)
    torso(studio, "sash", p, [(1.8, 4.3, 5.4, 0), (4.4, 3.8, 4.9, 0), (8.0, 3.4, 4.4, 0.15)], "kaia_sash", 34)
    torso(studio, "belt", p, [(0.4, 4.9, 6.2, 0), (2.7, 4.6, 5.8, 0)], "kaia_leather", 35)
    torso(studio, "collar", p, [(16.6, 2.6, 3.0, 0.0), (19.0, 1.9, 2.2, 0.0)], "kaia_trim", 36)
    studio.tube("inner", [V(*p.trunk(x, y), z) for x, y, z in ((1.7, -17.6, -2.6), (3.4, -14.8, -3.5), (3.6, -12.4, -3.6))], [0.9, 1.2, 0.3], "kaia_cream", 37)
    studio.tube("lapel", [V(*p.trunk(x, y), z) for x, y, z in ((-0.4, -18.4, -3.0), (2.0, -14.8, -4.9), (3.0, -11.0, -4.8), (2.0, -7.6, -4.6))],
                [0.9, 1.15, 1.05, 0.8], "kaia_trim", 38)
    for i in range(3):
        x = 2.0 + i * 1.25
        z = -6.5 + i * 0.9
        studio.tube("round%d" % i, [V(*p.trunk(x, -3.1), z), V(*p.trunk(x, -0.6), z)], [0.45, 0.5], "gold", 39 + i % 2, sides=10)
    studio.ball("buckle", V(*p.trunk(4.9, -1.6), -2.6), (0.9, 1.6, 1.4), "gold", 41)
    chain_ends = curve(p.cloth["sash_far"], 3)
    lock(studio, "sash_end", chain_ends, [1.3, 1.6, 1.7, 1.2], "kaia_sash", 18, 6.0, flat=0.3)


def holster(studio, p):
    """The brown leather holster on her near hip with Bellwether in it. It hangs from the belt and swings a little with the leg."""
    hip, knee = p.lines["thigh_n"]
    a, b = p.trunk(0.0, 0.0), p.trunk(0.0, -6.0)
    down, leg = unit(a[0] - b[0], a[1] - b[1]), unit(knee[0] - hip[0], knee[1] - hip[1])
    d = unit(down[0] * 0.65 + leg[0] * 0.35, down[1] * 0.65 + leg[1] * 0.35)
    f = (d[1], -d[0])
    root = p.trunk(-0.4, 0.6)

    def on(x, y, z=0.0):
        return V(root[0] + f[0] * x + d[0] * y, root[1] + f[1] * x + d[1] * y, -10.6 + z)
    studio.tube("holster", [on(-0.9, 0.8), on(-0.5, 4.0), on(0.5, 8.6), on(1.4, 13.4)], [3.5, 3.4, 2.7, 1.9], "kaia_leather", 80,
                depth_radii=[1.8, 1.7, 1.5, 1.2])
    studio.tube("holster_lip", [on(-1.0, 0.4), on(-0.9, 1.9)], [3.8, 3.7], "kaia_strap", 81, depth_radii=[2.1, 2.1])
    studio.tube("holster_strap", [on(-4.0, 5.2, -1.2), on(-0.3, 5.6, -2.1), on(3.2, 5.2, -1.2)], [1.0, 1.05, 1.0], "kaia_strap", 82, sides=12)
    studio.tube("holster_strap_low", [on(-2.4, 9.8, -1.0), on(0.6, 10.1, -1.8), on(3.2, 9.8, -1.0)], [0.75, 0.8, 0.75], "kaia_strap", 82, sides=12)
    ring = [on(x, y, -2.9) for x, y in ((-1.2, 4.1), (1.6, 4.1), (1.6, 7.1), (-1.2, 7.1), (-1.2, 4.1))]
    for i in range(4):
        studio.tube("holster_ring%d" % i, [ring[i], ring[i + 1]], [0.5, 0.5], "gold", 84, sides=10)
    studio.tube("holster_tip", [on(1.3, 12.6), on(1.7, 14.8)], [2.15, 1.7], "gold", 82, depth_radii=[1.5, 1.2])
    studio.ball("holster_stud", on(-0.8, 1.6, -2.2), (0.8, 0.6, 0.8), "gold", 83)
    studio.tube("hanger", [on(-1.4, -2.6, 2.4), on(-1.2, 1.0, 0.2)], [1.5, 1.6], "kaia_strap", 79, depth_radii=[0.7, 0.8])
    if p.loose < 0.1:                                        # drawn, it is in her hand
        studio.tube("holstered_frame", [on(0.0, 1.2, -0.6), on(0.6, -2.2, -0.6)], [2.5, 2.3], "gun", 84, depth_radii=[1.2, 1.2])
        studio.ball("holstered_drum", on(1.0, -1.0, -1.4), (1.7, 0.9, 1.3), "gun", 85)
        studio.tube("holstered_grip", [on(-0.2, -2.6, -0.8), on(-1.1, -5.2, -0.8), on(-2.9, -8.0, -0.8)], [1.45, 1.5, 1.7], "kaia_wood", 86,
                    depth_radii=[1.0, 1.0, 1.1])
        studio.ball("holstered_cap", on(-3.2, -8.5, -0.9), (1.7, 1.1, 1.1), "gold", 87)


def sheath_and_wick(studio, p):
    """The empty sheath of Low Tide behind her, and Wick in the brass cage at the back of the belt."""
    line = [V(*p.trunk(x, y), 7.0) for x, y in ((2.0, -4.0), (-10.0, 0.4), (-21.0, 6.0), (-31.0, 13.0))]
    studio.tube("sheath", line, [1.5, 1.5, 1.4, 1.1], "kaia_sash", 14, depth_radii=[1.0] * 4)
    studio.tube("sheath_tip", [line[3], line[3] + (line[3] - line[2]) * 0.16], [1.35, 1.1], "gold", 15)
    cage = p.trunk(5.6, 2.6)                                 # at the front of the belt: behind her it hid the free hand
    z = -8.2
    studio.ball("wick", V(*cage, z), (1.1, 1.1, 1.5), "glow", 88)
    for i, dx in enumerate((-1.7, 1.7)):
        studio.tube("bar%d" % i, [V(cage[0] + dx, cage[1] - 2.0, z - 0.4), V(cage[0] + dx, cage[1] + 2.0, z - 0.4)], [0.45, 0.45], "brass", 89, sides=8)
    for i, dy in enumerate((-2.2, 2.2)):
        studio.tube("lid%d" % i, [V(cage[0] - 2.0, cage[1] + dy, z - 0.4), V(cage[0] + 2.0, cage[1] + dy, z - 0.4)], [0.6, 0.6], "brass", 89, sides=8)


def arms(studio, p):
    """Wide sleeves with dark edges that open at the wrist and hang a little; slim wrists, bare hands."""
    for side, depth, far, group in (("_f", 5.4, True, 5), ("_n", -6.4, False, 50)):
        shoulder, elbow = p.lines["upper" + side]
        hand = p.lines["lower" + side][1]
        joint(studio, "shoulder" + side, shoulder, 2.9, "kaia_robe", group, depth, far)
        ux, uy = hand[0] - elbow[0], hand[1] - elbow[1]
        w = unit(ux, uy)
        sag = 2.6 * abs(w[0])                                # an arm held level: the cloth hangs under it
        half = mix(shoulder, elbow, 0.55)
        end = add(mix(elbow, hand, 0.56 if far else 0.48), (0.0, sag))
        rim = add(mix(elbow, hand, 0.74 if far else 0.66), (0.0, sag * 1.15))
        turn_ = add(elbow, (0.0, sag * 0.4))
        # the elbow bends softly inside the wide cloth
        line = curve([shoulder, half, mix(mix(half, end, 0.4), turn_, 0.55), end], 5)
        steps = [i / (len(line) - 1) for i in range(len(line))]
        studio.tube("sleeve" + side, [V(*q, depth) for q in line], [along([2.3, 2.3, 3.0, 4.5] if far else [2.9, 3.4, 4.6, 6.0], t) for t in steps], "kaia_robe", group, far,
                    depth_radii=[along([2.6, 2.8, 3.2, 3.6], t) for t in steps])
        studio.tube("sleeve_edge" + side, [V(*q, depth) for q in (mix(line[-2], end, 0.4), rim)], [4.55, 4.9] if far else [6.05, 6.5], "kaia_trim", group + 1, far,
                    depth_radii=[3.7, 3.9], cap=False)
        studio.tube("sleeve_in" + side, [V(*mix(end, rim, 0.2), depth), V(*mix(end, rim, 0.75), depth)], [3.9, 4.2] if far else [5.4, 5.8], "kaia_in", group + 2, far,
                    depth_radii=[3.2, 3.4])
        limb(studio, "wrist" + side, mix(elbow, hand, 0.5), hand, [1.7, 1.5, 1.2], "skin", group + 3, depth, far)
        if far:
            loose_hand(studio, p, hand, w, depth, group + 4)
        else:
            sword_hand(studio, p, elbow, hand)


def loose_hand(studio, p, hand, w, depth, group):
    """The free hand: a soft fist with four curled fingers and the thumb laid over them. Holding Bellwether it lies along the gun."""
    if p.loose >= 0.1:
        w = turned(1.0, 0.0, p.hand_f_deg)
    across = (-w[1], w[0])
    if across[0] < 0.0:                                      # the thumb is always on the side she looks to
        across = (-across[0], -across[1])

    def at(x, y, z=0.0):                                     # x along the arm, y toward her front, z less: nearer to us
        return V(hand[0] + w[0] * x + across[0] * y, hand[1] + w[1] * x + across[1] * y, depth - 0.4 + z)
    studio.tube("palm_f", [at(-1.9, 0.0), at(-0.4, 0.0), at(1.0, 0.0), at(2.0, 0.0)], [1.35, 1.95, 2.05, 1.5], "kaia_skin_low", group, depth_radii=[1.1, 1.4, 1.4, 1.0])
    studio.tube("back_f", [at(-2.0, -0.2, -0.5), at(-0.4, -0.2, -0.8), at(0.7, -0.1, -0.8)], [1.3, 1.75, 1.7], "skin", group, depth_radii=[1.0, 1.2, 1.1])
    for i in range(4):
        y = -1.55 + i * 1.02
        low = 2.5 - 0.22 * abs(i - 1.3)
        studio.tube("finger%d_f" % i, [at(0.7, y, -1.6), at(low - 0.5, y * 1.03, -2.0), at(low, y, -1.2), at(low - 0.5, y * 0.95, -0.2)], [0.5, 0.56, 0.52, 0.4], "skin", group, sides=12)
    studio.tube("thumb_f", [at(-0.9, 1.5, -1.5), at(0.4, 1.95, -2.5), at(1.4, 1.0, -3.0)], [0.62, 0.68, 0.5], "skin", group, sides=12)


def sword_hand(studio, p, elbow, hand):
    """The near hand closed round the grip of Low Tide: the back of the hand toward the arm, four fingers over the grip, the thumb at the guard."""
    grip = blade_frame(p)
    root, top = grip(0.0, 0.0), grip(-4.0, 0.0)
    g = unit(root[0] - top[0], root[1] - top[1])             # along the grip, to the guard
    side = (-g[1], g[0])
    arm = (elbow[0] - hand[0], elbow[1] - hand[1])
    if side[0] * arm[0] + side[1] * arm[1] < 0.0:            # the palm comes from the side of the arm
        side = (-side[0], -side[1])

    def at(x, y, z=0.0):                                     # x along the grip, y toward the arm
        return V(hand[0] + g[0] * x + side[0] * y, hand[1] + g[1] * x + side[1] * y, SWORD + z)
    studio.tube("palm_n", [at(-2.6, 0.5, -0.6), at(-0.8, 0.6, -0.8), at(1.0, 0.5, -0.6)], [1.5, 1.85, 1.5], "kaia_skin_low", 64, depth_radii=[1.0, 1.1, 1.0])
    studio.tube("back_n", [at(-1.9, 1.3, -1.0), at(-0.7, 1.4, -1.2), at(0.6, 1.2, -1.0)], [1.0, 1.25, 1.0], "skin", 64, depth_radii=[0.9, 1.0, 0.9])
    for i in range(4):
        x = -2.75 + i * 1.06
        long = 1.55 - 0.18 * abs(i - 1.7)
        studio.tube("finger%d_n" % i, [at(x, 1.1, -1.5), at(x + 0.05, 0.1, -2.2), at(x + 0.05, -long + 0.3, -1.9), at(x, -long, -0.9)], [0.52, 0.57, 0.53, 0.42], "skin", 64, sides=12)
    studio.tube("thumb_n", [at(-0.1, 1.5, -2.0), at(1.0, 0.7, -2.7), at(1.35, -0.7, -2.4)], [0.62, 0.62, 0.46], "skin", 64, sides=12)


def weapons(studio, p):
    """Bellwether in her far hand while she shoots; Low Tide: a bound grip, a small guard, a long curved blade with a bright edge."""
    if p.loose >= 0.1:
        def g(x, y):
            return add(p.hand_f, turned(x, y, p.hand_f_deg))
        studio.slab("barrel", [g(*q) for q in ((0.4, -3.4), (12.6, -3.2), (12.6, -0.8), (5.6, -0.6), (4.6, 1.2), (0.0, 1.0))], -7.4, 1.8, "gun", 46)
        studio.slab("handle", [g(*q) for q in ((1.6, 0.4), (0.6, 4.8), (-1.9, 4.6), (-1.2, 0.0))], -7.4, 1.6, "kaia_wood", 47)
        studio.ball("drum", V(*g(3.6, -1.9), -7.8), (2.1, 1.7, 2.1), "gold", 48)
    at = blade_frame(p)
    studio.tube("grip", [V(*at(-6.4, 0), SWORD), V(*at(2.0, 0), SWORD)], [1.15, 1.3], "grip", 60)
    studio.ball("pommel", V(*at(-6.8, 0), SWORD), (1.4, 1.4, 1.4), "gold", 61)
    studio.slab("guard", [at(*q) for q in ((1.8, -2.9), (3.3, -2.9), (3.3, 2.9), (1.8, 2.9))], SWORD - 0.4, 2.6, "gold", 61)
    back = [(3, -1.5), (14, -1.9), (26, -2.9), (36, -4.5), (46, -7.0)]
    edge = [(43, -3.0), (34, -0.4), (22, 1.0), (12, 1.5), (3, 1.5)]
    middle = [(45.0, -5.4), (35, -2.4), (24, -0.6), (13, 0.1), (3, 0.2)]
    studio.slab("blade", [at(*q) for q in back + middle], SWORD - 0.2, 1.0, "blade", 62)
    studio.slab("edge", [at(*q) for q in [(46, -7.0)] + edge + middle[::-1]], SWORD - 0.4, 1.0, "edge", 62)


def hero(studio, p, stamps):
    from kaia_head3d import head
    legs(studio, p)
    skirt(studio, p)
    dress(studio, p)
    sheath_and_wick(studio, p)
    holster(studio, p)
    arms(studio, p)
    weapons(studio, p)
    head(studio, p, stamps)
