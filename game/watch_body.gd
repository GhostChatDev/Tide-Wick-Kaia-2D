extends RefCounted
## THE DROWNED WATCHMAN: a harbour watchman the black tide gave back. Wet ochre oilskin, a slouched tar hat, sea-green skin, cold eyes, a dead
## memory lamp on his belt, and a boathook. He asks: can you parry? His red blow is another picture ("slam"): that one you dodge.
## HOW IT IS PAINTED: not from the flat parts below. tools/render3d.py builds a 3D model in Blender on the joints of every picture and turns it
## into pixels. This file says how the body is made (bones, cloth) and how it moves (own_moves). After a change here or there:
##   python3 tools/render3d.py watch            a minute (needs Blender: in the studio node tools/setup.mjs blender)
##   godot --headless --import
## A look at a few pictures first: python3 tools/render3d.py watch preview=shots/look.png

const BODY: Dictionary = {
	"moves": DrwFoeMoves.ALL, "poses": DrwFoeMoves.POSES,
	"bones": {
		"thigh": 13.0, "shin": 12.5, "ankle": 3.0,
		"upper": 12.0, "lower": 11.5,
		"neck": [2.0, -23.0], "head": 5.0, "head_size": 1.05,
		"grip": 9.0,
		"reach": 36.0},                                  # of the boathook: give the box of its blow in game/data.gd the same
	"ramps": {
		"oil": ["#1e0f0a", "#46291a", "#76481f", "#ad7428", "#f0c060"],      # the oilskin: warm, far from Kaia's blue
		"dark": ["#090c10", "#161e26", "#26323c", "#3e505a", "#7a929a"],     # hat, trousers
		"skin": ["#0c2228", "#1f4a48", "#3f7c6c", "#74b298", "#cdf2d6"],
		"wood": ["#1a100a", "#382214", "#5e3c22", "#8c6236", "#c29a62"],
		"iron": ["#10121c", "#2a3244", "#52627a", "#8d9cb0", "#dce6f0"],
		"weed": ["#06140e", "#10301e", "#1f5232", "#38794a", "#76b276"],
		"glow": ["#0a3a3a", "#178078", "#3fd6c4", "#aafff0", "#ffffff"]},
	"order": ["upper_f", "lower_f", "hand_f", "thigh_f", "shin_f", "foot_f", "tail", "thigh_n", "shin_n", "foot_n", "trunk", "lampdead", "weed", "head", "weapon", "upper_n", "lower_n", "hand_n"],
	"cloth": {"tail": {"on": "trunk", "at": [-5.0, -2.0], "long": 18.0, "pieces": 3, "weight": 1.3, "out": [-0.4, 1.0], "stiff": 0.14}},
	"groups": {
		"tail": {"on": "tail", "parts": [{"ramp": "oil", "ribbon": [7.0, 8.4, 9.0, 7.0], "round": 4.0, "lift": -0.2}]},
		"upper": {"on": "upper", "parts": [{"ramp": "oil", "limb": [4.6, 3.8, 0.5], "round": 3.6}]},
		"lower": {"on": "lower", "parts": [
			{"ramp": "skin", "limb": [3.0, 2.6, 0.2], "round": 2.6},
			{"ramp": "oil", "round": 3.4, "shape": [[-1.0, -4.0], [6.0, -3.8], [6.6, 3.8], [-1.0, 4.0]]}]},
		"hand": {"on": "hand", "parts": [{"ramp": "skin", "shape": [[-2.6, -2.8], [2.6, -3.0], [3.4, 1.8], [-2.6, 2.8]], "round": 2.6}]},
		"thigh": {"on": "thigh", "parts": [{"ramp": "dark", "limb": [4.8, 4.2, 0.6], "round": 3.8}]},
		"shin": {"on": "shin", "parts": [{"ramp": "dark", "limb": [3.8, 4.4, 0.2], "round": 3.4}]},
		"foot": {"on": "foot", "parts": [{"ramp": "wood", "round": 2.6, "shape": [[-4.4, -3.2], [2.6, -3.2], [7.2, -0.8], [7.6, 3.0], [-4.6, 3.0]]}]},
		"trunk": {"on": "trunk", "parts": [
			{"ramp": "oil", "round": 7.0, "folds": [[[[-3.0, -20], [-6.0, -4]], 0.6, -0.45], [[[4.0, -18], [6.4, -3]], 0.55, -0.45]],
				"shape": [[-8.6, -21.0], [-2.0, -25.0], [6.4, -23.4], [9.4, -16.0], [8.4, -7.0], [8.8, 3.0], [-0.6, 4.2], [-8.4, 3.0], [-8.0, -6.0], [-10.4, -14.0]]},
			{"ramp": "dark", "round": 2.0, "shape": [[-8.4, -5.4], [8.8, -6.4], [8.9, -2.8], [-8.2, -1.8]]},
			{"ramp": "iron", "round": 1.6, "shapes": [{"circle": [5.6, -4.4, 1.8]}]}]},
		"lampdead": {"on": "trunk", "parts": [
			{"ramp": "iron", "round": 1.6, "shape": [[-4.4, -3.4], [0.4, -3.6], [0.8, -1.8], [-4.6, -1.6]]},
			{"ramp": "dark", "round": 3.0, "lift": 0.15, "shapes": [{"circle": [-2.0, 1.4, 3.0, 1.2]}]},
			{"stamp": ["g"], "at": [-2.2, 1.6], "colours": {"g": "#2f7c74"}}]},
		"weed": {"on": "trunk", "parts": [{"ramp": "weed", "round": 2.0, "lift": -0.1, "shape": [[-8.0, -22.0], [-4.0, -23.4], [-5.0, -17.0], [-3.4, -12.0], [-6.4, -15.0], [-8.4, -9.0], [-9.4, -16.0]]}]},
		"head": {"on": "head", "parts": [
			{"ramp": "skin", "round": 4.0, "shape": [[-4.6, -3.6], [4.0, -4.6], [6.0, -1.0], [7.6, 1.4], [5.6, 2.4], [6.0, 4.4], [3.4, 7.0], [-1.0, 7.4], [-5.0, 3.0]]},
			{"ramp": "weed", "round": 1.6, "shape": [[0.6, 4.4], [5.6, 4.4], [4.4, 9.4], [2.6, 7.2], [1.0, 11.0], [-0.6, 6.4]]},
			{"stamp": ["gg", "gg"], "at": [2.4, -1.2], "colours": {"g": "#c8fff4"}},
			{"ramp": "dark", "round": 4.0, "lift": 0.1, "shape": [[-6.4, -3.4], [-5.0, -9.6], [-0.4, -11.4], [4.6, -9.0], [6.4, -3.6], [1.0, -4.0]]},
			{"ramp": "dark", "round": 1.8, "lift": 0.2, "shape": [[-10.4, -0.8], [-6.0, -4.6], [6.0, -5.0], [11.4, -2.4], [6.0, -2.4], [-5.4, -2.2]]}]},
		"weapon": {"on": "weapon", "parts": [
			{"ramp": "wood", "round": 1.8, "shape": [[-13, -1.6], [31, -1.6], [31, 1.6], [-13, 1.6]]},
			{"ramp": "iron", "round": 2.4, "shape": [[27.4, -2.6], [34.0, -2.4], [44.0, -1.0], [34.0, 1.6], [27.4, 2.6]]},
			{"ramp": "iron", "round": 2.0, "shape": [[30.0, 1.0], [33.6, 1.0], [34.6, 8.0], [31.0, 11.4], [25.6, 9.0], [27.6, 6.6], [30.2, 8.0], [31.4, 6.4]]}]}},
	"own_moves": {
		# The red one: down low and far back, and then all the way round. Not to be turned.
		"slam": {"phases": {"startup": 34, "active": 6, "recovery": 40}, "keys": [
			[-1, "stand"],
			[10, {"from": "stand", "hip": [-0.26, -0.62], "lean": 26, "curl": 18, "twist": -1, "neck": -14, "hand_n": [-0.66, 0.34], "hand_f": [-0.1, 0.6], "grip": 1, "blade": 172, "foot_n": [-0.70, 0, 0], "foot_f": [0.50, 0, 0]}, "out"],
			[30, {"from": "stand", "hip": [-0.34, -0.56], "lean": 20, "curl": 22, "twist": -1, "neck": -10, "hand_n": [-0.86, 0.12], "hand_f": [-0.3, 0.4], "grip": 1, "blade": 184, "foot_n": [-0.74, 0, 0], "foot_f": [0.54, 0, 0]}, "both"],
			[34, {"from": "stand", "hip": [0.20, -0.56], "lean": 42, "curl": 10, "twist": 1, "neck": -24, "hand_n": [0.98, 0.16], "hand_f": [0.8, 0.2], "grip": 1, "blade": 4, "foot_n": [-0.70, 0, 30], "foot_f": [0.84, 0, 0]}, "linear"],
			[46, {"from": "stand", "hip": [0.20, -0.58], "lean": 40, "twist": 0.8, "neck": -20, "hand_n": [0.66, 0.5], "grip": 1, "blade": 40, "foot_n": [-0.70, 0, 30], "foot_f": [0.84, 0, 0]}, "out"],
			[79, "stand", "both"]]},
	}}
