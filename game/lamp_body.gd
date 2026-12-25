extends RefCounted
## THE DROWNED LAMPLIGHTER: tall and thin in a long plum robe, a hood over a sea-green face, and a lamp pole whose glass still burns. It throws
## lamp glass from afar (move "projectile") and shoves whoever stands next to it ("hook"). It asks: can you close in, or send its glass back?
## HOW IT IS PAINTED: not from the flat parts below. tools/render3d.py builds a 3D model in Blender on the joints of every picture and turns it
## into pixels. This file says how the body is made (bones, cloth) and how it moves (own_moves). After a change here or there:
##   python3 tools/render3d.py lamp            a minute (needs Blender: in the studio node tools/setup.mjs blender)
##   godot --headless --import
## A look at a few pictures first: python3 tools/render3d.py lamp preview=shots/look.png

const BODY: Dictionary = {
	"moves": DrwFoeMoves.ALL, "poses": DrwFoeMoves.POSES,
	"bones": {
		"thigh": 14.5, "shin": 14.0, "ankle": 3.0,
		"upper": 11.0, "lower": 11.0,
		"neck": [2.4, -20.0], "head": 5.0, "head_size": 1.0,
		"grip": 8.0,
		"reach": 34.0},
	"ramps": {
		"robe": ["#1a0a22", "#3a1a48", "#60286a", "#90408c", "#e08ac8"],
		"dark": ["#0a0814", "#181430", "#2a2448", "#443c66", "#7c74a4"],
		"skin": ["#0c2228", "#1f4a48", "#3f7c6c", "#74b298", "#cdf2d6"],
		"brass": ["#2a1a08", "#5a3a12", "#94661e", "#d09c34", "#ffe390"],
		"flame": ["#5a3a10", "#c07a18", "#ffc23c", "#fff0a0", "#ffffff"]},
	"order": ["upper_f", "lower_f", "hand_f", "thigh_f", "shin_f", "foot_f", "tail", "thigh_n", "shin_n", "foot_n", "trunk", "head", "weapon", "upper_n", "lower_n", "hand_n"],
	"cloth": {"tail": {"on": "trunk", "at": [-3.0, -1.0], "long": 24.0, "pieces": 4, "weight": 1.2, "out": [-0.3, 1.0], "stiff": 0.14}},
	"groups": {
		"tail": {"on": "tail", "parts": [{"ramp": "robe", "ribbon": [6.0, 7.6, 8.4, 9.0, 7.0], "round": 3.6, "lift": -0.25, "folds": [[0.4, -0.4]]}]},
		"upper": {"on": "upper", "parts": [{"ramp": "robe", "limb": [3.2, 3.0, 0.3], "round": 2.8}]},
		"lower": {"on": "lower", "parts": [
			{"ramp": "skin", "limb": [2.2, 1.8, 0.2], "round": 2.0},
			{"ramp": "robe", "round": 3.0, "shape": [[-1.0, -3.0], [6.0, -3.6], [7.4, 4.4], [-1.0, 3.0]]}]},
		"hand": {"on": "hand", "parts": [{"ramp": "skin", "shape": [[-2.0, -2.2], [2.4, -2.4], [3.6, 1.0], [-2.0, 2.2]], "round": 2.0}]},
		"thigh": {"on": "thigh", "parts": [{"ramp": "dark", "limb": [4.0, 3.4, 0.4], "round": 3.2}]},
		"shin": {"on": "shin", "parts": [{"ramp": "dark", "limb": [3.0, 2.4, 0.2], "round": 2.4}]},
		"foot": {"on": "foot", "parts": [{"ramp": "dark", "round": 2.0, "shape": [[-3.0, -2.6], [2.0, -2.6], [6.6, 0.6], [7.0, 3.0], [-3.2, 3.0]]}]},
		"trunk": {"on": "trunk", "parts": [
			{"ramp": "robe", "round": 5.0, "folds": [[[[0.0, -15], [-1.6, 2]], 0.6, -0.45], [[[3.6, -14], [4.6, 2]], 0.55, -0.4]],
				"shape": [[-5.4, -18.0], [0.4, -21.0], [6.4, -19.0], [6.6, -11.0], [5.0, -5.0], [7.0, 6.0], [0.0, 7.0], [-6.0, 5.6], [-4.2, -5.0], [-7.0, -12.0]]},
			{"ramp": "brass", "round": 1.4, "shape": [[-4.6, -6.2], [5.4, -7.0], [5.2, -4.6], [-4.4, -3.8]]}]},
		"head": {"on": "head", "parts": [
			{"ramp": "skin", "round": 3.4, "shape": [[-2.6, -5.0], [4.4, -5.0], [6.4, -1.0], [7.8, 2.0], [5.4, 3.0], [4.6, 6.4], [0.0, 7.0], [-3.0, 2.0]]},
			{"stamp": ["ff", "ff"], "at": [2.8, -1.4], "colours": {"f": "#ffd060"}},
			{"ramp": "robe", "round": 4.6, "lift": 0.1, "shape": [[6.6, -3.6], [4.6, -8.0], [-1.0, -10.4], [-6.4, -8.0], [-10.0, -12.4], [-8.4, -2.6], [-7.0, 4.0], [-2.0, 8.4], [-1.0, 2.0], [0.6, -4.4], [3.6, -5.0]]}]},
		# The pole with its lamp: brass frame, burning glass.
		"weapon": {"on": "weapon", "parts": [
			{"ramp": "brass", "round": 1.6, "shape": [[-14, -1.4], [27, -1.4], [27, 1.4], [-14, 1.4]]},
			{"ramp": "flame", "round": 5.0, "lift": 0.35, "shape": [[28.0, -5.0], [33.0, -7.6], [40.0, -5.0], [40.6, 4.0], [34.0, 7.0], [28.0, 4.0]]},
			{"ramp": "brass", "round": 1.6, "shape": [[26.0, -5.6], [29.0, -5.8], [29.0, 5.6], [26.0, 5.4]]},
			{"ramp": "brass", "round": 1.6, "shape": [[39.4, -5.8], [42.4, -3.0], [42.4, 2.6], [39.4, 5.4]]},
			{"stamp": ["ww", "ww"], "at": [33.0, -1.6], "colours": {"w": "#ffffff"}}]}},
	"own_poses": {
		"aloft": {"from": "stand", "hip": [-0.10, -0.90], "lean": -12, "curl": -6, "twist": -0.5, "neck": 8, "look": -10, "hand_n": [-0.1, -0.86], "hand_f": [0.4, -0.2], "blade": -100},
		"point": {"from": "stand", "hip": [0.12, -0.84], "lean": 16, "curl": 8, "twist": 0.6, "neck": -12, "look": 0, "hand_n": [0.94, -0.14], "hand_f": [0.2, 0.6], "blade": -6, "foot_n": [-0.5, 0, 14], "foot_f": [0.6, 0, 0]},
	},
	"own_moves": {
		# The lamp goes up and waits (the sign), comes down level, and spits three times.
		"projectile": {"phases": {"startup": 34, "active": 21, "recovery": 24}, "keys": [
			[-1, "stand"], [12, "aloft", {"ease": "both", "hold": 14}], [34, "point", "linear"], [37, {"from": "point", "hand_n": [0.72, -0.14], "lean": 8}, "out"], [40, "point", "in"],
			[50, "point", "linear"], [53, {"from": "point", "hand_n": [0.72, -0.14], "lean": 8}, "out"], [56, "point", "in"], [62, "point", "linear"], [78, "stand", "both"]]},
	}}
