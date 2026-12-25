extends RefCounted
## KAIA HARROW, all of her look: colours, proportions, parts. High black ponytail with a red ribbon, white shirt with sleeves rolled to the elbow,
## charcoal waistcoat, her father's captain tie pulled loose, loose trousers in tall boots, long navy coat with tails, the katana "Low Tide",
## the revolver "Bellwether" (it shows while she shoots) and Wick's brass cage on her belt.
## See her at once, no screen needed:
##   godot --headless -s kit/draw/tools/draw.gd -- body=res://game/hero_body.gd look=shots/look.png clips=idle,run,sword_1
## Bake her for the game, about a minute, then import:
##   godot --headless -s kit/draw/tools/draw.gd -- body=res://game/hero_body.gd out=res://art/hero
##   godot --headless --import
## Points are px on their bone, [x, y], the body looks right, y goes down. All words: kit/draw/drw_body.gd. All moves: kit/draw/drw_moves.gd.

const BODY: Dictionary = {
	"bones": {
		"thigh": 18.5, "shin": 18.0,        # long legs
		"upper": 10.5, "lower": 10.5,
		"neck": [0.4, -17.5],
		"head": 5.8, "head_size": 0.98,
		"reach": 46.0},                     # of the blade, from the fist
	# Five colours each, dark to light: line, shadow, body, light, edge. Kaia is brighter than the walls of the night.
	"ramps": {
		"coat": ["#140f33", "#27307a", "#3a52b0", "#5f85dc", "#b4d8ff"],
		"lining": ["#10201e", "#1d4a45", "#2f7468", "#4ea58c", "#a5e8cd"],
		"shirt": ["#3b355c", "#8a86ac", "#cfd0e0", "#f6f2ea", "#ffffff"],
		"vest": ["#0f0d17", "#25222f", "#3d394e", "#5c586f", "#9490a8"],
		"legs": ["#140f1e", "#2e2838", "#484055", "#665c74", "#a59ab3"],
		"boot": ["#150c10", "#35201f", "#5a3830", "#855a42", "#d09a66"],
		"hair": ["#05040c", "#110e22", "#1f1b38", "#37345e", "#8fa4dc"],
		"ribbon": ["#4a0a1c", "#8f1230", "#d4203c", "#ff4f5e", "#ffa3a0"],
		"skin": ["#4a1e34", "#94524a", "#d28e68", "#f4bd92", "#ffe6c8"],
		"gold": ["#3a220e", "#714c1a", "#b5842c", "#ecc155", "#fff3b4"],
		"gun": ["#12121e", "#2b2e44", "#4f566e", "#8c95ab", "#e4ebf5"],
		"steel": ["#1d2a5e", "#3f6fb8", "#8ec8ee", "#e2f7ff", "#ffffff"]},
	"order": ["tail", "bow", "coattail_far", "upper_f", "lower_f", "hand_f", "gun_f", "thigh_f", "foot_f", "shin_f", "thigh_n", "foot_n", "shin_n",
		"trunk", "vest", "tie", "belt", "coattail_near", "coatback", "head", "upper_n", "collar", "weapon", "lower_n", "hand_n"],
	"cloth": {
		"tail": {"on": "head", "at": [-5.4, -8.0], "long": 25.0, "pieces": 4, "weight": 1.2, "out": [-1.0, 0.25], "stiff": 0.20},
		"bow": {"on": "head", "at": [-6.0, -8.0], "long": 11.0, "pieces": 2, "weight": 1.0, "out": [-1.0, 0.7], "stiff": 0.12},
		"coattail_far": {"on": "trunk", "at": [-2.0, -2.0], "long": 27.0, "pieces": 4, "weight": 1.3, "out": [-0.7, 1.0], "stiff": 0.14},
		"coattail_near": {"on": "trunk", "at": [-4.6, -3.0], "long": 29.0, "pieces": 4, "weight": 1.4, "out": [-0.55, 1.0], "stiff": 0.16, "lining": 1.8}},
	"groups": {
		# Hair: the long tail and the two ends of the red ribbon.
		"tail": {"on": "tail", "parts": [{"ramp": "hair", "ribbon": [4.4, 6.0, 5.4, 3.8, 1.2], "round": 3.4, "lift": 0.05, "folds": [[0.55, -0.45]]}]},
		"bow": {"on": "bow", "parts": [{"ramp": "ribbon", "ribbon": [2.0, 2.4, 1.4], "round": 1.6, "lift": 0.1}]},
		# The coat behind: two long tails with a gold hem and a sea-green lining.
		"coattail_far": {"on": "coattail_far", "parts": [{"ramp": "coat", "ribbon": [4.0, 4.8, 5.0, 4.6, 2.6], "round": 2.8, "lift": -0.35}]},
		"coattail_near": {"on": "coattail_near", "parts": [
			{"ramp": "lining", "ribbon": [3.0, 4.4, 4.8, 4.4, 2.0], "round": 2.0, "under": 1.0, "lift": -0.1},
			{"ramp": "coat", "ribbon": [4.6, 5.4, 5.8, 5.2, 2.4], "round": 3.0, "folds": [[0.45, -0.45]]},
			{"ramp": "gold", "end": true, "round": 1.0, "shape": [[-1.4, -1.6], [0.4, -1.4], [0.4, 1.4], [-1.4, 1.6]]}]},
		# Arms: coat to the elbow, the white rolled cuff, a bare forearm.
		"upper": {"on": "upper", "parts": [{"ramp": "coat", "limb": [3.2, 2.7, 0.3], "round": 2.8}]},
		"lower": {"on": "lower", "parts": [
			{"ramp": "skin", "limb": [2.2, 1.7, 0.2], "round": 1.9},
			{"ramp": "shirt", "round": 2.2, "shape": [[-1.0, -3.0], [3.4, -2.8], [3.4, 2.8], [-1.0, 3.0]]}]},
		"hand": {"on": "hand", "parts": [{"ramp": "skin", "shape": [[-1.8, -1.9], [2.0, -1.7], [2.4, 1.5], [-1.8, 1.9]], "round": 1.8, "lift": 0.1}]},
		# Bellwether, only while she shoots (the shoot poses are "loose" a little).
		"gun_f": {"on": "hand", "parts": [
			{"ramp": "gun", "only_loose": true, "dim": 0.0, "round": 2.0, "shape": [[0.4, -3.4], [12.6, -3.2], [12.6, -0.8], [5.6, -0.6], [4.6, 1.2], [1.6, 1.2], [0.6, 4.6], [-1.8, 4.4], [-1.2, 0.0]]},
			{"ramp": "gold", "only_loose": true, "dim": 0.0, "round": 1.6, "shapes": [{"circle": [3.4, -1.8, 2.1]}]}]},
		# Legs: loose trousers into tall boots.
		"thigh": {"on": "thigh", "parts": [{"ramp": "legs", "limb": [4.4, 4.6, 0.6], "round": 3.6}]},
		"foot": {"on": "foot", "parts": [{"ramp": "boot", "round": 2.4, "lift": 0.05,
			"shape": [[-3.4, -3.0], [1.6, -3.0], [4.8, -1.2], [8.0, 0.4], [8.4, 2.9], [-3.2, 2.9], [-3.8, 0.4]]}]},
		"shin": {"on": "shin", "parts": [
			{"ramp": "legs", "round": 3.4, "shape": [[-2.2, -4.4], [3.4, -5.0], [6.6, -3.8], [6.6, 3.8], [3.0, 4.4], [-2.2, 4.0]]},
			{"ramp": "boot", "round": 2.6, "shape": [[5.6, -3.6], [9.0, -3.7], [1, 1, -2.4], [1, 1, 2.4], [9.0, 3.2], [5.6, 3.4]]},
			{"ramp": "gold", "round": 1.2, "shape": [[5.2, -3.9], [6.8, -3.9], [6.8, 3.7], [5.2, 3.6]]}]},
		# The body: white shirt, fitted waistcoat, loose tie, belt with Wick's cage and the holster.
		"trunk": {"on": "trunk", "parts": [
			{"ramp": "legs", "round": 4.0, "shape": [[-4.4, -5.0], [4.0, -5.4], [5.2, -0.6], [5.0, 3.6], [0.8, 4.6], [-4.6, 3.2]]},
			{"ramp": "shirt", "round": 4.6, "folds": [[[[3.6, -12], [2.4, -7]], 0.5, -0.4]],
				"shape": [[-4.6, -15.4], [-0.6, -17.2], [3.6, -16.0], [5.6, -11.8], [4.6, -8.0], [3.2, -3.6], [-3.2, -3.6], [-4.2, -9.0]]}]},
		"vest": {"on": "trunk", "parts": [{"ramp": "vest", "round": 3.6, "folds": [[[[0.6, -9], [0.4, -3]], 0.6, -0.4]],
			"shape": [[-4.6, -13.4], [-1.0, -11.4], [1.8, -8.6], [5.0, -12.2], [5.4, -9.6], [3.8, -6.0], [3.6, -2.4], [1.8, -1.0], [-3.6, -2.0], [-3.8, -7.0]]},
			{"ramp": "gold", "round": 1.0, "flat": 0.2, "shapes": [{"circle": [2.2, -6.4, 0.8]}, {"circle": [2.4, -3.6, 0.8]}]}]},
		"tie": {"on": "trunk", "parts": [{"ramp": "gold", "round": 1.8, "lift": 0.05, "shape": [[2.2, -15.6], [4.6, -15.0], [4.0, -12.8], [5.0, -8.4], [3.2, -7.4], [2.4, -12.6]]}]},
		"belt": {"on": "trunk", "parts": [
			{"ramp": "boot", "round": 2.0, "shape": [[-4.6, -4.2], [3.8, -4.4], [4.0, -1.6], [-4.8, -1.4]]},
			{"ramp": "boot", "round": 2.6, "shape": [[-5.8, -2.6], [-2.0, -2.8], [-2.6, 3.2], [-5.0, 4.2]]},
			{"ramp": "gold", "round": 1.6, "shapes": [{"circle": [3.0, 1.0, 2.5]}]},
			{"stamp": ["cc", "cc"], "at": [2.2, 0.2], "colours": {"c": "#8fe0ff"}}]},
		# The coat on her back and shoulders, open in front.
		"coatback": {"on": "trunk", "parts": [{"ramp": "coat", "round": 4.6, "folds": [[[[-3.4, -13], [-4.0, -3]], 0.6, -0.45]],
			"shape": [[-4.6, -17.6], [-0.6, -17.6], [-1.6, -13.0], [-1.2, -6.0], [-0.6, -1.0], [-2.0, 1.6], [-6.4, 0.6], [-5.6, -6.0], [-6.2, -12.6]]}]},
		"collar": {"on": "trunk", "parts": [
			{"ramp": "coat", "round": 2.4, "lift": 0.15, "shape": [[-4.6, -18.6], [-0.4, -17.2], [-1.8, -14.6], [-5.6, -15.8], [-7.0, -19.2]]},
			{"ramp": "shirt", "round": 1.4, "lift": 0.1, "shape": [[0.0, -18.2], [2.8, -16.8], [4.6, -18.4], [3.4, -15.0], [0.6, -15.8]]}]},
		# Head: face in profile, dark fringe, the hair drawn up high and bound in red.
		"head": {"on": "head", "parts": [
			{"ramp": "skin", "round": 3.4, "lift": 0.1, "steps": [-0.3, 0.05, 0.5, 0.95],
				"shape": [[-2.8, -6.0], [3.8, -6.4], [5.8, -3.4], [5.8, -0.8], [7.2, 1.0], [5.8, 1.8], [5.8, 3.4], [4.4, 5.8], [1.2, 6.4], [-2.6, 3.6]]},
			{"ramp": "hair", "round": 4.0, "lift": 0.08, "folds": [[[[2.0, -8.0], [-3.0, -7.4], [-5.4, -7.8]], 0.5, -0.5]],
				"shape": [[5.8, -3.2], [6.8, -6.2], [4.0, -8.8], [-0.4, -9.4], [-5.0, -8.4], [-7.0, -4.4], [-6.0, 0.6], [-3.6, 3.6], [-2.6, -0.2], [-1.4, 1.8], [-0.6, -3.0], [1.6, -4.6], [3.2, -2.6], [3.4, -5.0]]},
			{"ramp": "ribbon", "round": 1.8, "lift": 0.15, "shape": [[-7.0, -10.0], [-3.8, -9.4], [-4.4, -6.4], [-7.6, -7.2]]},
			{"stamp": ["dd", "we", ".d"], "at": [2.8, -1.8], "colours": {"d": "#1a0c22", "w": "#ffffff", "e": "#2a3a78"}},
			{"stamp": ["rr"], "at": [3.8, 3.4], "colours": {"r": "#a63a4a"}}]},
		# Low Tide: a long grip bound dark, a small gold guard, a slightly curved blade.
		"weapon": {"on": "weapon", "parts": [
			{"ramp": "vest", "round": 1.6, "shape": [[-8.0, -1.3], [2.6, -1.3], [2.6, 1.3], [-8.0, 1.3]]},
			{"ramp": "gold", "round": 1.4, "shapes": [{"circle": [-8.2, 0, 1.7]}]},
			{"ramp": "steel", "round": 2.2, "lift": 0.2, "shape": [[3, -1.4], [14, -1.8], [26, -2.8], [36, -4.4], [46, -7.0], [43, -3.0], [34, -0.4], [22, 1.0], [12, 1.4], [3, 1.4]]},
			{"ramp": "steel", "round": 1.6, "seam": false, "flat": 0.0, "shape": [[3, 0.2], [14, 0.0], [26, -1.0], [36, -2.8], [45, -5.6], [42, -2.4], [34, -0.2], [22, 1.1], [12, 1.5], [3, 1.5]]},
			{"ramp": "gold", "round": 1.6, "shape": [[1.4, -3.4], [3.6, -3.4], [3.6, 3.4], [1.4, 3.4]]}]}},
	# Her own poses and moves beside the library: the guard of the parry and the shots.
	"own_poses": {
		"guard": {"from": "ready", "hip": [-0.14, -0.86], "lean": -8, "curl": -4, "twist": 0.6, "neck": 8, "look": 0, "hand_n": [0.62, -0.02], "bend_n": 1, "hand_f": [0.5, -0.4], "grip": 1,
			"blade": -72, "foot_n": [-0.46, 0, 0], "foot_f": [0.36, 0, 0], "wind": [-4, -1]},
		"aim": {"from": "ready", "hip": [-0.06, -0.90], "lean": -2, "twist": -0.9, "neck": 0, "look": 0, "hand_n": [-0.42, 0.74], "bend_n": 1, "hand_f": [0.98, -0.02], "bend_f": 1, "blade": 148,
			"foot_n": [-0.34, 0, 0], "foot_f": [0.34, 0, 0], "wind": [-2, 0], "loose": 0.12},
		"aim_air": {"from": "floating", "lean": -4, "twist": -0.9, "hand_n": [-0.82, 0.30], "hand_f": [0.98, 0.0], "bend_f": 1, "blade": 160, "wind": [-3, -8], "loose": 0.12},
	},
	"own_moves": {
		"block_high": {"phases": {"loop": 24}, "pictures": 4, "keys": [[0.0, "guard"]], "tracks": {"hip": [[0.0, [-0.14, -0.86]], [0.5, [-0.14, -0.87]]]}},
		"shoot": {"phases": {"active": 12}, "keys": [[-1, "aim"], [0, {"from": "aim", "hand_f": [0.80, -0.34], "lean": -10, "hip": [-0.10, -0.89]}], [3, {"from": "aim", "hand_f": [0.90, -0.14]}, "out"], [8, "aim", "both"], [11, "aim"]]},
		"shoot_up": {"phases": {"active": 12}, "keys": [[-1, "aim"], [0, {"from": "aim", "hand_f": [-0.06, -0.86], "lean": -12, "look": -30}], [8, {"from": "aim", "hand_f": [0.14, -0.98], "bend_f": -1, "lean": -6, "look": -30}, "out"], [11, {"from": "aim", "hand_f": [0.14, -0.98], "bend_f": -1, "lean": -6, "look": -30}]]},
		"shoot_down": {"phases": {"active": 12}, "keys": [[-1, "aim_air"], [0, {"from": "aim_air", "hand_f": [0.62, 0.50], "lean": 12, "look": 22}], [8, {"from": "aim_air", "hand_f": [0.60, 0.80], "lean": 6, "look": 24}, "out"], [11, {"from": "aim_air", "hand_f": [0.60, 0.80], "lean": 6, "look": 24}]]},
		"shoot_air": {"phases": {"active": 12}, "keys": [[-1, "aim_air"], [0, {"from": "aim_air", "hand_f": [0.80, -0.36], "lean": -14}], [8, "aim_air", "out"], [11, "aim_air"]]},
	}}
