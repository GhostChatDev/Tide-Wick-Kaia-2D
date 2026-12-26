#!/usr/bin/env python3
"""The characters of Tidewick as 3D models, built and lit in Blender, then painted for the game.

    python3 tools/render3d.py hero watch lamp              bakes art/<name>.png and .json (then: godot --headless --import)
    python3 tools/render3d.py hero preview=shots/p.png     only a few pictures, large, to look at

Godot poses (tools/pose_export.gd: every picture of every move, the joints in px), Blender builds the body on those joints and renders it with
soft cel shading with a painter's wandering edges and a warm rim light from the sunset; this script smooths it, draws a thin dark line round the
figure and between parts that lie over each other, and paints the eyes, mouth and cheeks by hand. One px of the game is GameData.HD px of
the sheet. Moves, timing and hit places stay exactly those of the game.

Needs Blender as a module of Python (in the studio: node tools/setup.mjs blender), numpy, Pillow and Godot."""
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for place in [os.environ.get("BLENDER_PATH", ""), os.path.expanduser("~/.local/share/remi-tools/blender-5.3.1")]:
    if place and os.path.isdir(place):
        sys.path.append(place)
import bpy                                    # noqa: E402
import numpy as np                            # noqa: E402
from mathutils import Vector                  # noqa: E402
from PIL import Image, ImageDraw              # noqa: E402

SS = 3                                        # render px for one px of the sheet, each way
LINE = (23, 11, 32)                           # the outline
LIGHT = Vector((0.55, -0.62, 0.56)).normalized()      # from the front, above (x forward, y away from the camera, z up)
RIM = Vector((-0.86, 0.30, 0.42)).normalized()        # the sunset behind her
FACE_TURN = math.radians(46)                  # the head is turned so far to the camera: both eyes are seen
BODY_TURN = math.radians(24)


# ------------------------------------------------------------------------------------------------ colours and materials

def linear(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgba(hex_):
    return (linear(int(hex_[0:2], 16)), linear(int(hex_[2:4], 16)), linear(int(hex_[4:6], 16)), 1.0)


# shadow, body, light, shine, rim
PAINT = {
    "skin": ("b8685e", "e89c80", "ffcfae", "ffe6d2", "ffd0a0"),
    "hair": ("7a2258", "b8457c", "e56f9e", "ffa8c6", "ffc890"),
    "top": ("641646", "9c266a", "d8468a", "ff86ae", "ffb478"),
    "dark": ("1c1930", "2e2b48", "454164", "6a6590", "e07a5a"),
    "legs": ("1a1b30", "2a2c48", "41446a", "646a98", "e07a5a"),
    "boot": ("140f1e", "241d32", "3a3150", "6a5c86", "d8704e"),
    "ribbon": ("8f1230", "c81e3a", "f23c4e", "ff8a86", "ffb478"),
    "gold": ("7c5018", "b8862c", "eebc50", "fff0b0", "ffe9a0"),
    "steel": ("3660a8", "6aa6e0", "b8e6ff", "ffffff", "ffffff"),
    "grip": ("14101e", "262036", "3a3352", "5c5478", "d8704e"),
    "gun": ("2b2e44", "4f566e", "8c95ab", "e4ebf5", "ffc890"),
    "glow": ("2a90c0", "3cb4e0", "58d8f0", "d8fbff", "d8fbff"),
    "blade": ("3660a8", "4c82cc", "6aa6e0", "b8e6ff", "b8e6ff"),
    "edge": ("b8e6ff", "d8f2ff", "f0fbff", "ffffff", "ffffff"),
    "oil": ("5e3416", "935c22", "c98a30", "f0bc58", "ffd890"),
    "tar": ("10161e", "202c36", "344450", "5a7078", "e07a5a"),
    "drown": ("1c4644", "356e60", "60a488", "a6dcc0", "ffc890"),
    "wood": ("341e10", "57381c", "85582e", "bc8c50", "ffc080"),
    "iron": ("28303f", "4e5c74", "8695aa", "d4e0ec", "ffc890"),
    "weed": ("0e2a1c", "1c4a2c", "34703e", "6aa468", "c8c060"),
    "robe": ("2e1440", "522264", "80367e", "b860a4", "ff9a7a"),
    "brass": ("5a3810", "8e601c", "d09a34", "ffe088", "fff0b0"),
    "lamp": ("ffb02c", "ffd04c", "ffee9c", "fffbe0", "fffbe0"),
    "eyeglow": ("40d8c8", "80f0e0", "c8fff4", "ffffff", "ffffff"),
}
FLAT = {"glow", "lamp", "eyeglow", "blade", "edge"}            # these shine by themselves


def make_material(name, far):
    ramp = PAINT[name]
    m = bpy.data.materials.new(name + ("_far" if far else ""))
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    new = nt.nodes.new
    out = new("ShaderNodeOutputMaterial")
    emit = new("ShaderNodeEmission")
    nt.links.new(emit.outputs[0], out.inputs[0])
    dim = 0.66 if far else 1.0

    def colour(hex_):
        c = rgba(hex_)
        return (c[0] * dim, c[1] * dim, c[2] * dim * (1.12 if far else 1.0), 1.0)

    if name in FLAT:
        emit.inputs["Color"].default_value = colour(ramp[2])
        return m
    geo = new("ShaderNodeNewGeometry")

    def dot(vector):
        d = new("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        nt.links.new(geo.outputs["Normal"], d.inputs[0])
        d.inputs[1].default_value = vector
        return d.outputs["Value"]

    def math_(op, a, b):
        n = new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, float):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    lit = math_("ADD", math_("MULTIPLY", dot(LIGHT), 0.5), 0.5)
    brush = new("ShaderNodeTexNoise")                    # the hand of a painter: the edges of the shades wander a little
    brush.inputs["Scale"].default_value = 0.34
    brush.inputs["Detail"].default_value = 3.0
    brush.inputs["Roughness"].default_value = 0.62
    nt.links.new(geo.outputs["Position"], brush.inputs["Vector"])
    lit = math_("ADD", lit, math_("MULTIPLY", math_("SUBTRACT", brush.outputs["Fac"], 0.5), 0.30))
    bands = new("ShaderNodeValToRGB")
    bands.color_ramp.interpolation = "LINEAR"
    stops = bands.color_ramp.elements
    stops[0].position, stops[0].color = 0.34, colour(ramp[0])
    stops[1].position, stops[1].color = 0.46, colour(ramp[1])
    for at, c in ((0.66, ramp[1]), (0.76, ramp[2]), (0.93, ramp[2]), (1.0, ramp[3])):
        e = stops.new(at)
        e.color = colour(c)
    nt.links.new(lit, bands.inputs["Fac"])
    # the rim: an edge (turned away from the camera) on the side of the sunset
    edge = math_("LESS_THAN", math_("ABSOLUTE", dot((0.0, 1.0, 0.0)), 0.0), 0.32)
    toward = math_("GREATER_THAN", dot(RIM), 0.62)
    mix = new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(math_("MULTIPLY", edge, toward), mix.inputs["Factor"])
    nt.links.new(bands.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = colour(ramp[4])
    nt.links.new(mix.outputs[2], emit.inputs["Color"])
    return m


def id_material():
    """For the second picture: which part (red) and how deep it lies (green)."""
    m = bpy.data.materials.new("id")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    new = nt.nodes.new
    info = new("ShaderNodeObjectInfo")
    geo = new("ShaderNodeNewGeometry")
    split = new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], split.inputs[0])

    def math_(op, a, b):
        n = new("ShaderNodeMath")
        n.operation = op
        nt.links.new(a, n.inputs[0])
        n.inputs[1].default_value = b
        return n.outputs[0]

    both = new("ShaderNodeCombineColor")
    nt.links.new(math_("DIVIDE", info.outputs["Object Index"], 255.0), both.inputs["Red"])
    nt.links.new(math_("ADD", math_("DIVIDE", split.outputs["Y"], 100.0), 0.5), both.inputs["Green"])
    emit = new("ShaderNodeEmission")
    nt.links.new(both.outputs[0], emit.inputs["Color"])
    out = new("ShaderNodeOutputMaterial")
    nt.links.new(emit.outputs[0], out.inputs[0])
    return m


# ------------------------------------------------------------------------------------------------ shapes

def V(x, y_down, depth=0.0):
    """A place of the game (px from the feet, y down) as a place in Blender."""
    return Vector((x, depth, -y_down))


class Studio:
    """The parts of one body: each is an object that gets a new mesh for every picture."""

    def __init__(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.materials = {}
        self.parts = {}
        self.used = set()
        sc = self.scene
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 1
        sc.cycles.use_denoising = False
        sc.cycles.use_adaptive_sampling = False
        sc.cycles.filter_width = 0.01
        sc.cycles.max_bounces = 0
        sc.cycles.transparent_max_bounces = 2
        sc.render.film_transparent = True
        sc.render.dither_intensity = 0.0
        sc.render.use_persistent_data = False
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGBA"
        cam = bpy.data.cameras.new("eye")
        cam.type = "ORTHO"
        self.camera = bpy.data.objects.new("eye", cam)
        sc.collection.objects.link(self.camera)
        sc.camera = self.camera
        self.camera.rotation_euler = (math.pi / 2, 0.0, 0.0)
        self.ids = id_material()
        self.file = os.path.join(tempfile.mkdtemp(prefix="render3d-"), "r.png")

    def material(self, name, far=False):
        key = (name, far)
        if key not in self.materials:
            self.materials[key] = make_material(name, far)
        return self.materials[key]

    def mesh(self, key, verts, faces, paint, group, far=False, smooth=True, face_paint=None):
        """paint: one name; or face_paint: a name for each face."""
        ob = self.parts.get(key)
        if ob is None:
            ob = bpy.data.objects.new(key, bpy.data.meshes.new(key))
            self.scene.collection.objects.link(ob)
            self.parts[key] = ob
        me = ob.data
        me.clear_geometry()
        me.from_pydata([tuple(v) for v in verts], [], faces)
        me.materials.clear()
        if face_paint:
            names = sorted(set(face_paint))
            for n in names:
                me.materials.append(self.material(n, far))
            me.polygons.foreach_set("material_index", [names.index(n) for n in face_paint])
        else:
            me.materials.append(self.material(paint, far))
        if smooth:
            me.shade_smooth()
        ob.pass_index = group
        ob.hide_render = False
        self.used.add(key)
        return ob

    def tube(self, key, points, radii, paint, group, far=False, sides=20, depth_radii=None, paints=None, cap=True):
        """A round form along points, a radius at each; depth_radii flattens it front to back; paints: a name for each stretch."""
        verts, faces, of_face = [], [], []
        n = len(points)
        for i, (p, r) in enumerate(zip(points, radii)):
            along = (points[min(i + 1, n - 1)] - points[max(i - 1, 0)])
            along = along.normalized() if along.length > 1e-4 else Vector((0, 0, 1))
            side = along.cross(Vector((0, 1, 0)))
            side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
            deep = along.cross(side).normalized()
            rd = depth_radii[i] if depth_radii else r
            for k in range(sides):
                a = 2 * math.pi * k / sides
                verts.append(p + side * math.cos(a) * r + deep * math.sin(a) * rd)
        for i in range(n - 1):
            for k in range(sides):
                a, b = i * sides + k, i * sides + (k + 1) % sides
                faces.append((a, b, b + sides, a + sides))
                if paints:
                    of_face.append(paints[i])
        if cap:
            for end, ring, way in ((0, 0, -1), (n - 1, (n - 1) * sides, 1)):
                along = (points[min(end + 1, n - 1)] - points[max(end - 1, 0)]).normalized()
                verts.append(points[end] + along * way * radii[end] * 0.6)
                tip = len(verts) - 1
                for k in range(sides):
                    a, b = ring + k, ring + (k + 1) % sides
                    faces.append((a, tip, b) if way < 0 else (a, b, tip))
                    if paints:
                        of_face.append(paints[min(end, n - 2)])
        faces = [tuple(reversed(f)) for f in faces]
        return self.mesh(key, verts, faces, paint, group, far, face_paint=of_face or None)

    def ball(self, key, centre, radii, paint, group, far=False, turn=0.0, tilt=0.0, sides=26, rings=18, shape=None, keep=None):
        """An egg shape; turn round the up axis, tilt in the picture (degrees, + is down in front). shape changes a unit point,
        keep says which points of the unit ball stay."""
        rx, ry, rz = radii
        t = math.radians(tilt)
        verts, unit = [], []
        for i in range(rings + 1):
            lat = -math.pi / 2 + math.pi * i / rings
            for k in range(sides):
                lon = 2 * math.pi * k / sides
                u = Vector((math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)))
                unit.append(u.copy())
                p = shape(u) if shape else u
                x, y, z = p.x * rx, p.y * ry, p.z * rz
                x, y = x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)
                x, z = x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)
                verts.append(centre + Vector((x, y, z)))
        faces = []
        for i in range(rings):
            for k in range(sides):
                f = (i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k)
                if keep is None or all(keep(unit[v]) for v in f):
                    faces.append(f)
        return self.mesh(key, verts, faces, paint, group, far)

    def slab(self, key, outline, depth, thick, paint, group, far=False):
        """A flat shape of the picture (places x, y down) with a little thickness."""
        n = len(outline)
        verts = [V(x, y, depth - thick / 2) for x, y in outline] + [V(x, y, depth + thick / 2) for x, y in outline]
        area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
        front = tuple(range(n)) if area < 0 else tuple(range(n - 1, -1, -1))
        faces = [front, tuple(v + n for v in reversed(front))]
        for i in range(n):
            faces.append((i, (i + 1) % n, (i + 1) % n + n, i + n))
        return self.mesh(key, verts, faces, paint, group, far, smooth=False)

    def clear(self):
        for key, ob in self.parts.items():
            if key not in self.used:
                ob.hide_render = True
        self.used = set()

    def shoot(self, left, top, wide, high, size):
        """Both pictures of a box of the picture: left, top, wide, high in px of the game; one unit of the body is `size` px."""
        sc = self.scene
        sc.render.resolution_x, sc.render.resolution_y = wide * SS, high * SS
        self.camera.data.ortho_scale = max(wide, high) / size
        self.camera.location = ((left + wide / 2.0) / size, -400.0, -(top + high / 2.0) / size)
        layer = sc.view_layers[0]
        out = []
        for override, view in ((None, "Standard"), (self.ids, "Raw")):
            layer.material_override = override
            sc.view_settings.view_transform = view
            sc.render.filepath = self.file
            bpy.ops.render.render(write_still=True)
            out.append(np.asarray(Image.open(self.file).convert("RGBA")).copy())
        return out


# ------------------------------------------------------------------------------------------------ poses

def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def turned(x, y, degrees):
    a = math.radians(degrees)
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


class Pose:
    def __init__(self, data, bones):
        self.__dict__.update(data)
        self.bones = bones

    def trunk(self, x, y):
        """A place on the upright trunk (y up is negative) in this pose, as DrwBody.on_trunk has it: it leans at the hip and curls."""
        y = y * (self.stretch if y < 0 else 1.0)
        if self.curl == 0.0 or y >= 0.0:
            return add(self.pelvis, turned(x, y, self.lean))
        part = min(-y / -self.bones["neck"][1], 1.0)
        at = (0.0, 0.0)
        for i in range(4):
            at = add(at, turned(0.0, y / 4.0, self.lean + self.curl * part * (i + 0.5) / 4.0))
        return add(add(self.pelvis, at), turned(x, 0.0, self.lean + self.curl * part))


def limb(studio, key, a, b, radii, paint, group, depth, far, paints=None, stops=None):
    """A leg or an arm from a to b with its own thickness along it: radii at the stops 0..1."""
    stops = stops or [i / (len(radii) - 1) for i in range(len(radii))]
    pts = [V(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, depth) for t in stops]
    studio.tube(key, pts, radii, paint, group, far, paints=paints)


def joint(studio, key, p, r, paint, group, depth, far):
    studio.ball(key, V(p[0], p[1], depth), (r, r, r), paint, group, far, sides=20, rings=14)


def torso(studio, key, pose, rows, paint, group, sides=28, turn=BODY_TURN, paints=None):
    """rows: (height over the hip in px, half depth forward/back, half width, shift forward). Turned a little to the camera."""
    verts, faces, of_face = [], [], []
    for height, deep, wide, shift in rows:
        mid = pose.trunk(shift, -height)
        ahead = pose.trunk(shift + 1.0, -height)
        fx, fy = ahead[0] - mid[0], ahead[1] - mid[1]
        for k in range(sides):
            a = 2 * math.pi * k / sides + turn
            f, s = math.cos(a) * deep, math.sin(a) * wide          # forward along the figure, sideways into the depth
            verts.append(V(mid[0] + fx * f, mid[1] + fy * f, s))
    for i in range(len(rows) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
            if paints:
                of_face.append(paints[i])
    for ring, way in ((0, False), (len(rows) - 1, True)):
        idx = [ring * sides + k for k in range(sides)]
        faces.append(tuple(idx) if way else tuple(reversed(idx)))
        if paints:
            of_face.append(paints[min(ring, len(rows) - 2)])
    studio.mesh(key, verts, faces, paint, group, face_paint=of_face or None)


def chain_tube(studio, key, chain, widths, paint, group, depth, flat=0.6, far=False):
    """Hair and cloth along the chain the game has swung."""
    pts, rs = [], []
    n = len(chain) - 1
    for i in range(n + 1):
        pts.append(V(chain[i][0], chain[i][1], depth))
        if i < n:
            pts.append(V((chain[i][0] + chain[i + 1][0]) / 2, (chain[i][1] + chain[i + 1][1]) / 2, depth))
    for i in range(len(pts)):
        t = i / (len(pts) - 1) * (len(widths) - 1)
        k = int(min(t, len(widths) - 2))
        rs.append(widths[k] + (widths[k + 1] - widths[k]) * (t - k))
    studio.tube(key, pts, rs, paint, group, far, sides=18, depth_radii=[r * flat for r in rs])


def blade_frame(pose):
    """Places along the sword or pole: (along, across) -> picture place."""
    hand, angle, reach = pose.hand_n, pose.blade, pose.reach

    def at(x, y):
        x = x * reach if x > 0 else x
        bow = pose.__dict__.get("bow", 0.0) * max(x, 0.0) / max(pose.bones["reach"], 1.0)
        return add(hand, turned(x, y, angle - bow))
    return at


# ------------------------------------------------------------------------------------------------ Kaia

def hero(studio, pose, stamps):
    p = pose
    # legs: slim, a calf, tall boots with a wine cuff and a heel, a strap round each thigh
    for side, depth, far, group in (("_f", 3.4, True, 20), ("_n", -3.4, False, 24)):
        hip, knee = p.lines["thigh" + side]
        ankle = p.lines["shin" + side][1]
        limb(studio, "thigh" + side, hip, knee, [4.7, 4.4, 3.4, 2.8], "legs", group, depth, far, stops=[0, 0.3, 0.75, 1.0])
        sx, sy = hip[0] + (knee[0] - hip[0]) * 0.40, hip[1] + (knee[1] - hip[1]) * 0.40
        tx, ty = hip[0] + (knee[0] - hip[0]) * 0.52, hip[1] + (knee[1] - hip[1]) * 0.52
        studio.tube("strap" + side, [V(sx, sy, depth), V(tx, ty, depth)], [4.4, 4.1], "top", group + 1, far, cap=False)
        joint(studio, "knee" + side, knee, 2.5, "legs", group, depth, far)
        limb(studio, "shin" + side, knee, ankle, [2.8, 3.1, 2.5, 2.2], "legs", group, depth, far, stops=[0, 0.25, 0.6, 1.0])
        bx, by = knee[0] + (ankle[0] - knee[0]) * 0.30, knee[1] + (ankle[1] - knee[1]) * 0.30
        limb(studio, "boot" + side, (bx, by), ankle, [3.6, 3.45, 2.75, 2.6], "boot", group + 2, depth, far, stops=[0, 0.3, 0.8, 1.0])
        cx, cy = knee[0] + (ankle[0] - knee[0]) * 0.40, knee[1] + (ankle[1] - knee[1]) * 0.40
        studio.tube("cuff" + side, [V(bx, by, depth), V(cx, cy, depth)], [3.95, 3.8], "top", group + 1, far, cap=False)
        foot = p.__dict__["foot" + side]
        deg = p.__dict__["foot" + side + "_deg"]
        sole = [(-2.6, -1.0), (1.0, -1.4), (3.4, 0.6), (6.4, 1.8)]
        studio.tube("foot" + side, [V(*add(foot, turned(x, y, deg)), depth) for x, y in sole], [2.4, 2.6, 2.0, 1.2], "boot", group + 2, far)
        heel = [add(foot, turned(x, y, deg)) for x, y in ((-2.4, 0.4), (-2.6, 3.0))]
        studio.tube("heel" + side, [V(*heel[0], depth), V(*heel[1], depth)], [1.3, 0.9], "boot", group + 2, far)
    # hips and trousers, bare waist, the cropped jacket with a dark high collar
    torso(studio, "hips", p, [(-2.6, 2.6, 3.2, 0), (-0.5, 4.4, 4.9, -0.2), (2.2, 4.3, 5.0, -0.2), (4.6, 3.4, 4.0, 0)], "legs", 30)
    torso(studio, "waist", p, [(4.3, 3.2, 3.8, 0), (6.6, 2.55, 3.1, 0.1), (9.0, 2.8, 3.4, 0.2), (11.2, 3.4, 3.9, 0.2)], "skin", 31)
    torso(studio, "belt", p, [(3.6, 3.75, 4.35, 0), (5.1, 3.5, 4.05, 0)], "dark", 32)
    torso(studio, "jacket", p, [(10.4, 3.9, 4.4, 0.2), (12.4, 4.6, 4.9, 0.5), (14.6, 4.0, 4.8, 0.2), (16.6, 2.9, 4.6, -0.2), (17.8, 2.0, 3.2, 0)], "top", 33)
    torso(studio, "collar", p, [(16.4, 2.5, 2.8, 0.1), (19.4, 2.0, 2.2, 0.2)], "dark", 34)
    buckle = p.trunk(3.4, -4.4)
    studio.ball("buckle", V(*buckle, -3.6), (1.1, 0.8, 1.1), "gold", 35)
    brooch = p.trunk(4.0, -13.6)
    studio.ball("brooch", V(*brooch, -3.8), (1.0, 0.8, 1.0), "gold", 35)
    # Wick's cage on the belt
    cage = p.trunk(-4.4, -1.0)
    studio.ball("wick", V(*cage, -5.0), (1.2, 1.2, 1.6), "glow", 36)
    for i, dx in enumerate((-2.0, 2.0)):
        studio.tube("bar%d" % i, [V(cage[0] + dx, cage[1] - 2.2, -5.4), V(cage[0] + dx, cage[1] + 2.2, -5.4)], [0.55, 0.55], "brass", 37)
    for i, dy in enumerate((-2.4, 2.4)):
        studio.tube("lid%d" % i, [V(cage[0] - 2.4, cage[1] + dy, -5.4), V(cage[0] + 2.4, cage[1] + dy, -5.4)], [0.7, 0.7], "brass", 37)
    # two ribbons of the jacket behind
    chain_tube(studio, "sash_far", p.cloth["sash_far"], [1.9, 2.4, 2.2, 0.3], "top", 38, 2.4, 0.3, True)
    chain_tube(studio, "sash_near", p.cloth["sash_near"], [2.1, 2.8, 2.6, 0.3], "top", 39, -1.2, 0.3)
    # arms: a short wine sleeve, a dark tight one, a wine cuff, bare hands
    for side, depth, far, group in (("_f", 5.2, True, 40), ("_n", -6.2, False, 50)):
        shoulder, elbow = p.lines["upper" + side]
        hand = p.lines["lower" + side][1]
        joint(studio, "shoulder" + side, shoulder, 2.9, "top", group, depth, far)
        mx, my = shoulder[0] + (elbow[0] - shoulder[0]) * 0.55, shoulder[1] + (elbow[1] - shoulder[1]) * 0.55
        limb(studio, "sleeve" + side, shoulder, (mx, my), [2.8, 2.6, 2.3], "top", group + 1, depth, far)
        limb(studio, "upper" + side, (mx, my), elbow, [1.85, 1.7], "dark", group, depth, far)
        joint(studio, "elbow" + side, elbow, 1.7, "dark", group, depth, far)
        limb(studio, "lower" + side, elbow, hand, [1.75, 1.9, 1.35], "dark", group + 2, depth, far)
        cx, cy = elbow[0] + (hand[0] - elbow[0]) * 0.52, elbow[1] + (hand[1] - elbow[1]) * 0.52
        ex, ey = elbow[0] + (hand[0] - elbow[0]) * 0.88, elbow[1] + (hand[1] - elbow[1]) * 0.88
        studio.tube("wrist" + side, [V(cx, cy, depth), V(ex, ey, depth)], [2.25, 2.05], "top", group + 3, far, cap=False)
        studio.ball("hand" + side, V(*hand, depth - 0.2), (1.9, 1.7, 1.9), "skin", group + 4, far)
    # the revolver: only while she shoots
    if p.loose >= 0.1:
        deg = p.hand_f_deg
        def g(x, y):
            return add(p.hand_f, turned(x, y, deg))
        studio.slab("barrel", [g(*q) for q in ((0.4, -3.4), (12.6, -3.2), (12.6, -0.8), (5.6, -0.6), (4.6, 1.2), (0.0, 1.0))], -7.4, 1.8, "gun", 46)
        studio.slab("handle", [g(*q) for q in ((1.6, 0.4), (0.6, 4.8), (-1.9, 4.6), (-1.2, 0.0))], -7.4, 1.6, "grip", 46)
        studio.ball("drum", V(*g(3.6, -1.9), -7.8), (2.1, 1.7, 2.1), "gold", 47)
    # Low Tide: bound grip, small guard, a long curved blade with a bright edge
    at = blade_frame(p)
    studio.tube("grip", [V(*at(-8.0, 0), -8.0), V(*at(2.0, 0), -8.0)], [1.25, 1.35], "grip", 60)
    studio.ball("pommel", V(*at(-8.6, 0), -8.0), (1.7, 1.7, 1.7), "gold", 61)
    studio.slab("guard", [at(*q) for q in ((1.4, -3.3), (3.4, -3.3), (3.4, 3.3), (1.4, 3.3))], -8.4, 2.6, "gold", 61)
    back = [(3, -1.5), (14, -1.9), (26, -2.9), (36, -4.5), (46, -7.0)]
    edge = [(43, -3.0), (34, -0.4), (22, 1.0), (12, 1.5), (3, 1.5)]
    middle = [(45.0, -5.4), (35, -2.4), (24, -0.6), (13, 0.1), (3, 0.2)]
    studio.slab("blade", [at(*q) for q in back + middle], -8.2, 1.0, "blade", 62)
    studio.slab("edge", [at(*q) for q in [(46, -7.0)] + edge + middle[::-1]], -8.4, 1.0, "edge", 62)
    head_and_hair(studio, p, stamps)


HEAD = 1.16                                   # her head, against one of life: a little more, as in the cartoon the owner showed


def head_and_hair(studio, p, stamps):
    centre = V(p.head[0], p.head[1] - 1.8, -1.0)
    tilt = p.head_deg
    turn = -FACE_TURN
    R = (7.3 * HEAD, 7.0 * HEAD, 8.0 * HEAD)

    def face_shape(u):
        q = u.copy()
        if q.z < 0:                                      # soft cheeks taper to a small, rounded chin
            k = -q.z
            q.y *= 1.0 - 0.36 * k * k
            q.x = q.x * (1.0 - 0.43 * k ** 1.6) + 0.28 * k * k
            q.z *= 1.0 - 0.08 * k
        if 0.05 < q.z < 0.65:
            q.x *= 1.0 - 0.05 * math.sin((q.z - 0.05) / 0.60 * math.pi)
        return q

    def near(x, y, z, turn, tilt):
        return local(x * HEAD, y * HEAD, z * HEAD, turn, tilt)

    neck = p.trunk(0.2, -17.2)
    studio.tube("neck", [V(*neck, -0.4), V(p.head[0] - 0.6, p.head[1] + 4.0, -0.8)], [2.0, 1.9], "skin", 70)
    studio.ball("face", centre, R, "skin", 71, turn=turn, tilt=tilt, shape=face_shape, sides=36, rings=26)
    big = (7.85 * HEAD, 7.75 * HEAD, 8.35 * HEAD)
    # A close hair cap with an open, curved hairline; separate locks keep it from reading as a helmet.
    studio.ball("cap", centre + near(-0.5, 0.0, 0.8, turn, tilt), big, "hair", 72, turn=turn, tilt=tilt, sides=40, rings=30,
                keep=lambda u: not (u.x > 0.12 + 0.20 * max(u.z, 0.0) and u.z < 0.72) and not (u.x > -0.15 and u.z < -0.50))
    # Swept, separated bangs: short in the middle and longer at the temples.
    for i, (yaw, long, thick) in enumerate(((-68, 9.8, 1.55), (-42, 6.8, 1.65), (-17, 4.9, 1.45), (8, 4.2, 1.35), (34, 5.2, 1.45), (61, 7.4, 1.35), (86, 10.2, 1.4))):
        a = math.radians(yaw)
        root = centre + near(math.cos(a) * 4.9 - 0.5, math.sin(a) * 4.9, 6.7, turn, tilt)
        mid = centre + near(math.cos(a + 0.12) * 7.2 - 0.3, math.sin(a + 0.12) * 7.2, 3.9, turn, tilt)
        tip = centre + near(math.cos(a + 0.23) * 7.6, math.sin(a + 0.23) * 7.5, 6.6 - long, turn, tilt)
        studio.tube("bang%d" % i, [root, mid, tip], [thick, thick * 0.82, 0.16], "hair", 73, sides=14,
                    depth_radii=[thick * 0.48, thick * 0.38, 0.12])
    # Fine face-framing locks, tucked behind the cheek instead of covering it.
    for side, name in ((-1, "lock_n"), (1, "lock_f")):
        ahead = 0.8 if side < 0 else -1.8
        root = centre + near(ahead, side * 6.7, 3.8, turn, tilt)
        low = centre + near(ahead + 0.8, side * 7.0, -2.4, turn, tilt)
        end = centre + near(ahead - 0.4, side * 6.0, -9.8, turn, tilt)
        studio.tube(name, [root, low, end], [1.35, 1.2, 0.16], "hair", 73, side > 0, sides=14,
                    depth_radii=[0.85, 0.7, 0.12])
    # The back mass sits behind the neck, leaving the jaw and cheek silhouette visible.
    studio.ball("back", centre + near(-3.0, 0.0, -0.2, turn, tilt), (7.0 * HEAD, 7.35 * HEAD, 7.55 * HEAD), "hair", 72, turn=turn, tilt=tilt,
                keep=lambda u: u.x < 0.30)
    # A fuller, tapered tail with a separate fine strand and a small red bow.
    tail = p.cloth["tail"]
    chain_tube(studio, "tail", tail, [3.0, 5.4, 5.0, 3.4, 0.22], "hair", 77, 0.9, 0.68)
    strand = [[x + 0.8 * min(i, 2), y + 1.9 * min(i, 2)] for i, (x, y) in enumerate(tail)]
    chain_tube(studio, "strand", strand[:-1], [1.2, 1.8, 1.25, 0.16], "hair", 78, -1.6, 0.52)
    root = tail[0]
    studio.ball("tie", V(root[0] - 0.6, root[1] + 0.2, -1.0), (2.2, 6.0, 2.8), "ribbon", 79, tilt=30)
    bow = p.cloth["bow"]
    chain_tube(studio, "bow", bow, [1.6, 1.9, 0.6], "ribbon", 80, -6.0, 0.35)
    # where the eyes, the mouth and the cheek go, for the hand-set face
    for name, yaw, z in (("eye_n", -31, -0.9), ("eye_f", 9, -0.9), ("mouth", -10, -5.0), ("cheek_n", -52, -3.4), ("cheek_f", 27, -3.4)):
        a = math.radians(yaw)
        flat = math.sqrt(max(1.0 - (z / R[2]) ** 2, 0.1))
        spot = centre + local(math.cos(a) * R[0] * flat, math.sin(a) * R[1] * flat, z * HEAD, turn, tilt)
        normal = near(math.cos(a), math.sin(a), 0.0, turn, tilt).normalized()
        stamps.append((name, spot + normal * 0.3, -normal.y))


def local(x, y, z, turn, tilt):
    """A place seen from the middle of a turned and tilted head."""
    x, y = x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)
    t = math.radians(tilt)
    return Vector((x * math.cos(t) + z * math.sin(t), y, -x * math.sin(t) + z * math.cos(t)))


# the face, px by px (drawn for GameData.SIZE 1.3): l lash, w white, i iris, e dark of the iris, m mouth, b cheek
HAND = {"l": (44, 10, 40), "w": (255, 255, 255), "i": (84, 220, 222), "e": (16, 92, 122), "m": (178, 70, 92), "b": (246, 140, 140)}
EYES = {"eye_n": ["lllll", "lwiee", ".wiee", ".wee.", "..ii."], "eye_f": ["llll", "wiee", "wiee", ".ee.", ".ii."], "mouth": ["mmm"], "cheek": ["bbb"]}
DROWNED_EYES = {"eye_n": ["ggg", "ggg"], "eye_f": ["gg", "gg"]}


# ------------------------------------------------------------------------------------------------ the drowned

def watch(studio, p, stamps):
    for side, depth, far, group in (("_f", 4.5, True, 20), ("_n", -4.5, False, 24)):
        hip, knee = p.lines["thigh" + side]
        ankle = p.lines["shin" + side][1]
        limb(studio, "thigh" + side, hip, knee, [5.0, 4.6, 3.8], "tar", group, depth, far)
        joint(studio, "knee" + side, knee, 3.6, "tar", group, depth, far)
        limb(studio, "shin" + side, knee, ankle, [3.6, 3.4, 3.0], "tar", group, depth, far)
        bx, by = knee[0] + (ankle[0] - knee[0]) * 0.45, knee[1] + (ankle[1] - knee[1]) * 0.45
        limb(studio, "boot" + side, (bx, by), ankle, [4.4, 3.9, 3.8], "wood", group + 1, depth, far)
        foot, deg = p.__dict__["foot" + side], p.__dict__["foot" + side + "_deg"]
        sole = [(-3.4, -0.8), (1.5, -1.0), (6.6, 1.0)]
        studio.tube("foot" + side, [V(*add(foot, turned(x, y, deg)), depth) for x, y in sole], [3.4, 3.6, 2.4], "wood", group + 1, far)
    # the wet oilskin: a round back, a belt, a skirt that hangs over the thighs
    torso(studio, "coat", p, [(-2.0, 6.6, 7.6, 0), (3.0, 7.4, 8.4, -0.2), (9.0, 7.0, 8.2, 0), (16.0, 8.6, 9.0, -0.4), (21.0, 7.6, 9.2, -0.8), (25.0, 4.4, 6.0, -0.4)], "oil", 30)
    torso(studio, "skirt", p, [(-10.0, 7.4, 8.4, -0.6), (-4.0, 7.0, 8.0, -0.2), (1.0, 7.2, 8.2, 0)], "oil", 31)
    torso(studio, "belt", p, [(2.4, 7.6, 8.7, 0), (5.4, 7.5, 8.6, 0)], "tar", 32)
    torso(studio, "collar", p, [(22.0, 6.4, 7.6, -0.2), (27.0, 4.4, 5.0, 0.4)], "oil", 33)
    studio.ball("button", V(*p.trunk(7.4, -4.0), -3.0), (1.6, 1.2, 1.6), "iron", 34)
    lamp = p.trunk(-2.0, 2.0)
    studio.ball("deadlamp", V(*lamp, -9.0), (2.8, 2.8, 3.4), "tar", 35)
    studio.ball("deadglass", V(lamp[0] + 0.6, lamp[1], -11.4), (1.2, 0.8, 1.6), "drown", 36)
    studio.ball("deadcap", V(lamp[0], lamp[1] - 3.6, -9.0), (2.2, 2.2, 1.1), "iron", 36)
    chain_tube(studio, "tail", p.cloth["tail"], [6.4, 7.8, 8.4, 6.6], "oil", 37, 2.0, 0.45)
    for i, (x, h, long) in enumerate(((-7.6, 21.0, 9.0), (-5.0, 23.0, 7.0), (-8.4, 15.0, 6.0))):
        a, b = p.trunk(x, -h), p.trunk(x - 1.0, -h + long)
        studio.tube("weed%d" % i, [V(*a, -7.0), V((a[0] + b[0]) / 2 - 1.2, (a[1] + b[1]) / 2, -8.2), V(*b, -7.4)], [1.6, 1.3, 0.3], "weed", 38, sides=8)
    for side, depth, far, group in (("_f", 8.0, True, 40), ("_n", -10.0, False, 50)):
        shoulder, elbow = p.lines["upper" + side]
        hand = p.lines["lower" + side][1]
        joint(studio, "shoulder" + side, shoulder, 4.8, "oil", group, depth, far)
        limb(studio, "upper" + side, shoulder, elbow, [4.6, 4.0, 3.5], "oil", group, depth, far)
        cx, cy = elbow[0] + (hand[0] - elbow[0]) * 0.45, elbow[1] + (hand[1] - elbow[1]) * 0.45
        limb(studio, "cuff" + side, elbow, (cx, cy), [3.6, 4.2], "oil", group + 1, depth, far)
        limb(studio, "lower" + side, (cx, cy), hand, [2.8, 2.4], "drown", group + 2, depth, far)
        studio.ball("hand" + side, V(*hand, depth), (3.4, 3.0, 3.4), "drown", group + 3, far)
    # the boathook
    at = blade_frame(p)
    studio.tube("pole", [V(*at(-13.0, 0), -12.0), V(*at(31.0, 0), -12.0)], [1.5, 1.5], "wood", 60)
    studio.slab("spike", [at(*q) for q in ((27.4, -2.6), (34.0, -2.4), (45.0, -0.8), (34.0, 1.6), (27.4, 2.6))], -12.4, 1.8, "iron", 61)
    studio.slab("hook", [at(*q) for q in ((30.0, 1.0), (33.8, 1.0), (35.0, 8.0), (31.0, 11.8), (25.2, 9.2), (27.6, 6.4), (30.4, 8.2), (31.6, 6.4))], -12.4, 1.8, "iron", 61)
    for i, x in enumerate((27.0, 1.0)):
        studio.tube("band%d" % i, [V(*at(x - 1.2, 0), -12.0), V(*at(x + 1.2, 0), -12.0)], [2.2, 2.2], "iron", 62)
    # the head: drowned, weed for a beard, a tar hat
    centre = V(p.head[0], p.head[1], -2.0)
    tilt, turn = p.head_deg, -FACE_TURN
    studio.ball("face", centre, (6.4, 6.0, 6.6), "drown", 71, turn=turn, tilt=tilt, shape=lambda u: Vector((u.x + (0.22 if u.z < -0.2 and u.x > 0 else 0.0), u.y, u.z)), sides=20, rings=14)
    studio.ball("nose", centre + local(6.4, -0.4, -1.2, turn, tilt), (2.0, 1.4, 1.6), "drown", 71, turn=turn, tilt=tilt)
    for i, (yaw, long) in enumerate(((-40, 7.0), (-12, 10.0), (14, 8.0), (40, 6.0))):
        a = math.radians(yaw)
        root = centre + local(math.cos(a) * 5.4, math.sin(a) * 5.0, -3.4, turn, tilt)
        tip = root + Vector((0.6 * (i % 2) - 0.5, 0.0, -long))
        studio.tube("beard%d" % i, [root, (root + tip) / 2 + Vector((1.0, -0.4, 0.0)), tip], [2.0, 1.6, 0.3], "weed", 73 + i % 2, sides=8)
    studio.ball("crown", centre + local(-0.6, 0.0, 4.0, turn, tilt), (7.2, 7.2, 5.6), "tar", 75, turn=turn, tilt=tilt - 6, keep=lambda u: u.z > -0.25)
    studio.ball("brim", centre + local(-0.4, 0.0, 3.2, turn, tilt), (11.0, 10.2, 1.3), "tar", 76, turn=turn, tilt=tilt - 6, sides=24, rings=8)
    studio.ball("band", centre + local(-0.6, 0.0, 4.6, turn, tilt), (7.5, 7.5, 1.0), "wood", 77, turn=turn, tilt=tilt - 6, sides=24, rings=6)
    for name, yaw in (("eye_n", -22), ("eye_f", 26)):
        a = math.radians(yaw)
        spot = centre + local(math.cos(a) * 6.6, math.sin(a) * 6.3, 0.4, turn, tilt)
        stamps.append((name, spot, -local(math.cos(a), math.sin(a), 0.0, turn, tilt).y))


def lamp(studio, p, stamps):
    for side, depth, far, group in (("_f", 3.6, True, 20), ("_n", -3.6, False, 24)):
        hip, knee = p.lines["thigh" + side]
        ankle = p.lines["shin" + side][1]
        limb(studio, "thigh" + side, hip, knee, [3.8, 3.0, 2.4], "tar", group, depth, far)
        limb(studio, "shin" + side, knee, ankle, [2.4, 2.2, 1.8], "tar", group, depth, far)
        foot, deg = p.__dict__["foot" + side], p.__dict__["foot" + side + "_deg"]
        sole = [(-2.6, -0.6), (1.5, -0.8), (7.0, 1.4)]
        studio.tube("foot" + side, [V(*add(foot, turned(x, y, deg)), depth) for x, y in sole], [2.4, 2.6, 1.2], "boot", group + 1, far)
    # the long robe, wide at the hem, a brass cord round it
    torso(studio, "robe", p, [(2.0, 5.0, 6.0, 0), (6.0, 4.0, 5.0, 0.2), (12.0, 4.8, 5.8, 0.2), (18.0, 4.6, 6.4, -0.4), (21.5, 2.4, 3.6, 0)], "robe", 30)
    torso(studio, "skirt", p, [(-15.0, 7.6, 9.6, -1.0), (-8.0, 6.6, 9.2, -0.4), (0.0, 5.6, 8.4, -0.2), (3.0, 4.8, 6.4, 0)], "robe", 31)
    torso(studio, "cord", p, [(4.2, 4.7, 5.8, 0.1), (6.4, 4.4, 5.4, 0.2)], "brass", 32)
    chain_tube(studio, "tail", p.cloth["tail"], [5.4, 7.0, 7.8, 8.4, 6.0], "robe", 33, 2.0, 0.4)
    for side, depth, far, group in (("_f", 6.0, True, 40), ("_n", -7.2, False, 50)):
        shoulder, elbow = p.lines["upper" + side]
        hand = p.lines["lower" + side][1]
        joint(studio, "shoulder" + side, shoulder, 3.4, "robe", group, depth, far)
        limb(studio, "upper" + side, shoulder, elbow, [3.2, 2.8], "robe", group, depth, far)
        cx, cy = elbow[0] + (hand[0] - elbow[0]) * 0.70, elbow[1] + (hand[1] - elbow[1]) * 0.70
        limb(studio, "sleeve" + side, elbow, (cx, cy), [2.8, 4.4], "robe", group + 1, depth, far)
        limb(studio, "lower" + side, (cx, cy), hand, [1.7, 1.4], "drown", group + 2, depth, far)
        studio.ball("hand" + side, V(*hand, depth), (2.4, 2.0, 2.6), "drown", group + 3, far)
    # the pole with its lamp: brass cage round burning glass
    at = blade_frame(p)
    studio.tube("pole", [V(*at(-14.0, 0), -9.0), V(*at(28.0, 0), -9.0)], [1.3, 1.3], "brass", 60)
    glass = at(34.0, 0)
    studio.ball("glass", V(*glass, -9.0), (5.6, 5.6, 6.2), "lamp", 61)
    for i, x in enumerate((27.8, 40.6)):
        studio.tube("cap%d" % i, [V(*at(x - 1.4, 0), -9.0), V(*at(x + 1.4, 0), -9.0)], [4.6 if i == 0 else 3.6, 3.6 if i == 0 else 2.0], "brass", 62)
    for i, y in enumerate((-4.4, 0.0, 4.4)):
        studio.tube("rib%d" % i, [V(*at(29.0, y * 0.7), -14.4), V(*at(34.0, y * 1.25), -15.0), V(*at(39.4, y * 0.7), -14.4)], [0.6, 0.6, 0.6], "brass", 63)
    # the head in its hood
    centre = V(p.head[0], p.head[1], -1.6)
    tilt, turn = p.head_deg, -FACE_TURN
    studio.ball("face", centre, (5.4, 5.0, 6.2), "drown", 71, turn=turn, tilt=tilt, shape=lambda u: Vector((u.x, u.y * (1.0 - 0.3 * max(-u.z, 0.0)), u.z)))
    studio.ball("hood", centre + local(-0.8, 0.0, 0.8, turn, tilt), (7.6, 7.6, 8.4), "robe", 72, turn=turn, tilt=tilt, sides=26, rings=18,
                keep=lambda u: not (u.x > 0.28 and u.z < 0.52))
    peak = centre + local(-3.0, 0.0, 6.6, turn, tilt)
    studio.tube("peak", [peak, peak + local(-5.4, 0.0, 4.4, turn, tilt), peak + local(-10.4, 0.0, 3.0, turn, tilt)], [4.4, 2.6, 0.3], "robe", 72, sides=10)
    studio.tube("neck", [V(*p.trunk(0.0, -20.0), -1.0), V(p.head[0] - 0.4, p.head[1] + 3.0, -1.4)], [1.8, 1.6], "drown", 70)
    for name, yaw in (("eye_n", -30), ("eye_f", 26)):
        a = math.radians(yaw)
        spot = centre + local(math.cos(a) * 5.6, math.sin(a) * 5.2, 0.2, turn, tilt)
        stamps.append((name, spot, -local(math.cos(a), math.sin(a), 0.0, turn, tilt).y))


BUILD = {"hero": hero, "watch": watch, "lamp": lamp}


# ------------------------------------------------------------------------------------------------ from render to painting

def smooth(colour, ids):
    """SS by SS render px become one, with soft edges; which part and how deep is taken from the middle one."""
    h, w = colour.shape[0] // SS, colour.shape[1] // SS
    a = colour[..., 3:4].astype(np.float32) / 255.0
    pre = np.concatenate([colour[..., :3].astype(np.float32) * a, a * 255.0], -1)
    pre = pre.reshape(h, SS, w, SS, 4).mean((1, 3))
    alpha = pre[..., 3:4] / 255.0
    rgb_ = pre[..., :3] / np.maximum(alpha, 1e-4)
    img = np.concatenate([np.clip(rgb_, 0, 255), alpha * 255.0], -1)
    mid = ids[SS // 2::SS, SS // 2::SS]
    solid = alpha[..., 0] > 0.5
    group = np.where(solid, mid[..., 0], 0).astype(np.int16)
    depth = np.where(solid, mid[..., 1] / 255.0 * 100.0 - 50.0, 999.0)
    return img, group, depth


def shifted(a, dy, dx):
    out = np.zeros_like(a)
    h, w = a.shape[:2]
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = a[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


def lines(img, group, depth):
    """A thin dark line in the colour of the thing itself: between parts that lie over each other, and round the whole figure."""
    solid = group > 0
    darker = np.zeros_like(solid)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        g2 = shifted(group, dy, dx)
        d2 = np.where(g2 > 0, shifted(depth, dy, dx), 999.0)
        darker |= solid & (g2 > 0) & (g2 != group) & (depth - d2 > 2.0)
    img[..., :3] = np.where(darker[..., None], img[..., :3] * 0.55 + np.array(LINE) * 0.45, img[..., :3])
    alpha = img[..., 3] / 255.0
    pre = img[..., :3] * alpha[..., None]
    grown, total, weight = alpha.copy(), np.zeros_like(pre), np.zeros_like(alpha)
    for dy, dx, k in ((0, 1, 1.0), (0, -1, 1.0), (1, 0, 1.0), (-1, 0, 1.0), (1, 1, 0.6), (-1, -1, 0.6), (1, -1, 0.6), (-1, 1, 0.6), (0, 2, 0.3), (2, 0, 0.3), (0, -2, 0.3), (-2, 0, 0.3)):
        other = shifted(alpha, dy, dx)
        grown = np.maximum(grown, other * k)
        total += shifted(pre, dy, dx)
        weight += other
    line = total / np.maximum(weight, 1e-4)[..., None] * 0.14 + np.array(LINE) * 0.86
    under = np.clip(grown - alpha, 0, 1) * 0.92
    out_a = alpha + under * (1 - alpha)
    out_rgb = (pre + line * (under * (1 - alpha))[..., None]) / np.maximum(out_a, 1e-4)[..., None]
    return np.clip(np.concatenate([out_rgb, out_a[..., None] * 255.0], -1) + 0.5, 0, 255).astype(np.uint8)


def paint_face(img, group, stamps, left, top_, size, name):
    """Eyes, mouth and cheeks are painted by hand over the render, where the head looks our way and nothing lies over them."""
    face_ = group == 71
    for part, spot, facing in stamps:
        if facing < 0.10:
            continue
        cx, cy = spot.x * size - left, -spot.z * size - top_
        wide = max(min(facing * 1.25, 1.0), 0.45)
        u = size * 4.0                                     # painted four times as large, then made small
        box = int(8 * size) * 4
        layer = Image.new("RGBA", (box, box), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        m = box / 2.0

        def oval(x, y, rx, ry, fill):
            d.ellipse((m + (x - rx) * u * wide, m + (y - ry) * u, m + (x + rx) * u * wide, m + (y + ry) * u), fill=fill)

        def stroke(points, width, fill):
            d.line([(m + x * u * wide, m + y * u) for x, y in points], fill=fill, width=max(int(width * u), 1), joint="curve")

        if part.startswith("eye") and name == "hero":
            # Almond eyes: a dark upper lash, teal iris, two small catchlights, and a quiet lower lid.
            rx, ry = 1.55, 1.72
            oval(0, 0.12, rx, ry, (255, 250, 246, 255))
            oval(0.24, 0.30, rx * 0.76, ry * 0.88, (14, 90, 120, 255))
            oval(0.24, 0.78, rx * 0.62, ry * 0.57, (78, 212, 220, 255))
            oval(0.24, 1.18, rx * 0.40, ry * 0.25, (170, 250, 236, 255))
            oval(0.30, 0.30, rx * 0.30, ry * 0.50, (10, 30, 48, 255))
            oval(-0.12, -0.42, 0.40, 0.43, (255, 255, 255, 255))
            oval(0.68, 0.95, 0.19, 0.20, (255, 255, 255, 255))
            stroke([(-1.85, -0.35), (-1.25, -1.38), (-0.1, -1.78), (1.0, -1.52), (1.72, -0.85)], 0.48, (46, 10, 40, 255))
            stroke([(-1.85, -0.35), (-2.18, -0.12)], 0.32, (46, 10, 40, 255))
            stroke([(-1.15, 1.72), (0.25, 1.88), (1.25, 1.40)], 0.16, (150, 74, 84, 220))
            stroke([(-1.45, -2.85), (-0.15, -3.18), (1.25, -2.88)], 0.22, (126, 36, 88, 190))
        elif part.startswith("eye"):
            glow = (205, 255, 242, 255) if name == "watch" else (255, 222, 110, 255)
            oval(0, 0, 1.9, 1.9, glow[:3] + (80,))
            oval(0, 0, 1.15, 1.0, glow)
            oval(0.2, 0, 0.45, 0.45, (255, 255, 255, 255))
        elif part == "mouth":
            stroke([(-0.95, -0.10), (-0.35, 0.35), (0.35, 0.36), (0.95, -0.14)], 0.34, (150, 40, 66, 255))
        elif part.startswith("cheek"):
            for k, a in ((1.0, 55), (0.66, 75)):
                oval(0, 0, 1.9 * k, 1.1 * k, (255, 96, 118, a))
        small = np.asarray(layer.resize((box // 4, box // 4), Image.LANCZOS)).astype(np.float32)
        x0, y0 = int(round(cx - box / 8.0)), int(round(cy - box / 8.0))
        for yy in range(max(y0, 0), min(y0 + box // 4, img.shape[0])):
            for xx in range(max(x0, 0), min(x0 + box // 4, img.shape[1])):
                a = small[yy - y0, xx - x0, 3] / 255.0
                if a > 0 and face_[yy, xx]:
                    img[yy, xx, :3] = (small[yy - y0, xx - x0, :3] * a + img[yy, xx, :3] * (1 - a) + 0.5).astype(np.uint8)


def box_of(pose):
    """The px round all of a pose, with room for hair, hats and blades."""
    xs, ys = [], []
    for k in ("pelvis", "neck", "head", "hand_n", "hand_f", "foot_n", "foot_f", "tip"):
        xs.append(pose[k][0])
        ys.append(pose[k][1])
    for chain in pose["cloth"].values():
        for x, y in chain:
            xs.append(x)
            ys.append(y)
    reach = 16
    x0, x1 = math.floor(min(xs)) - reach, math.ceil(max(xs)) + reach
    y0, y1 = math.floor(min(ys)) - reach - 4, math.ceil(max(ys)) + 9
    return x0, y0, x1 - x0, y1 - y0


def render_one(studio, name, pose, bones, size):
    stamps = []
    BUILD[name](studio, Pose(pose, bones), stamps)
    studio.clear()
    x0, y0, w, h = box_of(pose)
    left, top = math.floor(x0 * size), math.floor(y0 * size)          # whole px, so that the feet lie on a px
    wide, high = math.ceil((x0 + w) * size) - left, math.ceil((y0 + h) * size) - top
    colour, ids = studio.shoot(left, top, wide, high, size)
    img, group, depth = smooth(colour, ids)
    img = lines(img, group, depth)
    paint_face(img, group, stamps, left, top, size, name)
    return img, -left, -top


# ------------------------------------------------------------------------------------------------ the sheet

def pack(images, width=4096):
    order = sorted(range(len(images)), key=lambda i: (-images[i].shape[0], i))
    spots, x, y, shelf = [None] * len(images), 1, 1, 0
    for i in order:
        h, w = images[i].shape[:2]
        if x + w + 1 > width:
            x, y, shelf = 1, y + shelf + 1, 0
        spots[i] = (x, y)
        x += w + 1
        shelf = max(shelf, h)
    sheet = np.zeros((y + shelf + 1, width, 4), np.uint8)
    for i, (px, py) in enumerate(spots):
        h, w = images[i].shape[:2]
        sheet[py:py + h, px:px + w] = images[i]
    return sheet, spots


def export(name):
    out = os.path.join(tempfile.mkdtemp(prefix="pose-"), name + ".json")
    godot = os.environ.get("GODOT", "godot")
    run = subprocess.run([godot, "--headless", "--path", ROOT, "-s", "tools/pose_export.gd", "--", "body=res://game/%s_body.gd" % name, "out=" + out],
                         capture_output=True, text=True)
    if not os.path.exists(out) or "SCRIPT ERROR" in run.stdout + run.stderr:
        sys.exit("Godot could not write the poses of %s:\n%s" % (name, run.stdout + run.stderr))
    with open(out) as f:
        return json.load(f)


def painter_mark():
    with open(os.path.abspath(__file__), "rb") as f:
        return hashlib.md5(f.read().replace(b"\r\n", b"\n")).hexdigest()[:12]


def bake(name, preview=""):
    data = export(name)
    studio = Studio()
    frames = data["frames"]
    size = float(data["size"]) * float(data["hd"])              # sheet px for one unit of the body
    if preview:
        wanted = [("idle", 0), ("idle", 4), ("run", 2), ("run", 9), ("sword_1", 3), ("sword_2", 3), ("sword_up", 4), ("shoot", 1),
                  ("hook", 6), ("slam", 8), ("projectile", 6), ("sword_3", 4)]
        picked = []
        for clip, n in wanted:
            of = [f for f in frames if f["clip"] == clip]
            if of:
                picked.append(of[min(n, len(of) - 1)])
        cells = []
        for f in picked[:8]:
            img, fx, fy = render_one(studio, name, f["pose"], data["bones"], size)
            cell = np.zeros((360, 420, 4), np.uint8)
            cell[..., :] = (31, 58, 90, 255)
            ox, oy = 184 - fx, 324 - fy
            h, w = img.shape[:2]
            x0, y0, x1, y1 = max(ox, 0), max(oy, 0), min(ox + w, 420), min(oy + h, 360)
            part = img[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
            a_ = part[..., 3:].astype(np.float32) / 255.0
            cell[y0:y1, x0:x1, :3] = (part[..., :3] * a_ + cell[y0:y1, x0:x1, :3] * (1 - a_)).astype(np.uint8)
            cell[324:326, :] = (90, 159, 148, 255)
            cells.append(cell)
        rows = [np.hstack(cells[i:i + 4] + [np.zeros_like(cells[0])] * (4 - len(cells[i:i + 4]))) for i in range(0, len(cells), 4)]
        board = Image.fromarray(np.vstack(rows))
        board.save(preview)
        print("preview", preview)
        return
    images, places, seen, order = [], [], {}, []
    for f in frames:
        img, fx, fy = render_one(studio, name, f["pose"], data["bones"], size)
        ys, xs = np.nonzero(img[..., 3])
        left, top, right, bottom = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        cut = img[top:bottom, left:right].copy()
        key = (cut.shape, cut.tobytes())
        if key not in seen:
            seen[key] = len(images)
            images.append(cut)
        order.append((f["clip"], f["phase"], seen[key], int(fx - left), int(fy - top)))
    sheet, spots = pack(images)
    meta = data["sheet"]
    meta["clips"] = {}
    for clip, phase, i, fx, fy in order:
        h, w = images[i].shape[:2]
        meta["clips"].setdefault(clip, {}).setdefault(phase, []).append([spots[i][0], spots[i][1], w, h, fx, fy])
    for clip, phases in meta["clips"].items():
        for phase, list_ in phases.items():
            assert len(list_) == len(meta["times"][clip][phase]), (clip, phase)
    assert sheet.shape[0] <= 4096, "the sheet of %s is %d px high, a phone takes 4096" % (name, sheet.shape[0])
    # what the kit wrote down in px of the body, now in px of the game
    size = float(data["size"])
    meta["height_px"] = round(meta["height_px"] * size)
    meta["strides"] = {clip: round(px * size, 2) for clip, px in meta["strides"].items()}
    for phases in meta["points"].values():
        for list_ in phases.values():
            for marks in list_:
                for point, (x, y) in marks.items():
                    marks[point] = [round(x * size, 1), round(y * size, 1)]
    for way in meta["ways"].values():
        for row in way:
            row[1:] = [round(v * size, 1) for v in row[1:]]
    meta["size"] = size
    meta["hd"] = data["hd"]
    meta["palette"] = []
    meta["painter"] = painter_mark()
    picture = Image.fromarray(sheet, "RGBA")
    # Indexed colour keeps the sheets small enough for GitHub and phone GPUs; alpha is retained.
    colours = 96 if name == "hero" else 256
    picture.quantize(colors=colours, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(
        os.path.join(ROOT, "art", name + ".png"), optimize=True)
    with open(os.path.join(ROOT, "art", name + ".json"), "w") as f:
        json.dump(meta, f, separators=(",", ":"), sort_keys=True)
    print("art/%s.png %dx%d, %d pictures (%d different)" % (name, sheet.shape[1], sheet.shape[0], len(order), len(images)))


if __name__ == "__main__":
    args = sys.argv[1:]
    preview = next((a[8:] for a in args if a.startswith("preview=")), "")
    for body in [a for a in args if "=" not in a] or ["hero", "watch", "lamp"]:
        bake(body, preview)
