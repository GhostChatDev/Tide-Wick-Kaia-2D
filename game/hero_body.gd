extends RefCounted
## KAIA HARROW after the owner's target picture (docs/indigo/art/kaia_target.jpg): rose-pink hair in a waist-long high tail tied red, teal eyes, one long
## indigo robe open at the front, wide sleeves with dark cuffs, dark leggings, brown shoes; the katana "Low Tide", the revolver "Bellwether" in a
## holster with gold on her hip and Wick's brass cage on her belt. Our own character. The robe swings with the cloth "sash_near".
## HOW SHE IS PAINTED: not from the flat parts below. tools/render3d.py builds a 3D model in Blender on the joints of every picture and turns it
## into pixels. This file says how the body is made (bones, cloth) and how it moves (own_moves). After a change here or there:
##   python3 tools/render3d.py hero            a minute (needs Blender: in the studio node tools/setup.mjs blender)
##   godot --headless --import
## A look at a few pictures first: python3 tools/render3d.py hero preview=shots/look.png
## Points are px on their bone, [x, y], the body looks right, y goes down. All words: kit/draw/drw_body.gd. All moves: kit/draw/drw_moves.gd.

const HAIR_AND_FACE: Dictionary = {"K": "#4a1238", "h": "#7e2458", "H": "#b4447c", "P": "#e26c9e", "L": "#ffaac6", "s": "#c0705e", "S": "#e89c80",
	"F": "#ffd2b4", "l": "#2e0c28", "w": "#ffffff", "e": "#0e5a78", "i": "#4ed4dc", "m": "#c2506a", "b": "#ff9e98"}

const BODY: Dictionary = {
	"bones": {
		"thigh": 20.5, "shin": 20.5,        # long legs: she is about 6 heads high
		"upper": 10.0, "lower": 10.0,
		"neck": [0.6, -18.0],
		"shoulder_n": [-2.8, -15.0], "shoulder_f": [2.2, -15.2],
		"head": 8.4, "head_size": 1.0,
		"reach": 46.0},                     # of the blade, from the fist
	# Five colours each, dark to light: line, shadow, body, light, edge.
	"ramps": {
		"top": ["#3a0c2e", "#741a54", "#b23078", "#e4548e", "#ffa8c2"],
		"dark": ["#100d1e", "#27243c", "#403d5c", "#625e82", "#b0aacc"],
		"legs": ["#100f1f", "#25263f", "#3b3d5e", "#595d84", "#a0a8d2"],
		"boot": ["#0e0a16", "#211b2e", "#352d48", "#514668", "#a690b4"],
		"skin": ["#6a2a34", "#c0705e", "#e89c80", "#ffd2b4", "#ffece0"],
		"hair": ["#4a1238", "#7e2458", "#b4447c", "#e26c9e", "#ffaac6"],
		"ribbon": ["#4a0a1c", "#8f1230", "#d4203c", "#ff4f5e", "#ffa3a0"],
		"gold": ["#3a220e", "#714c1a", "#b5842c", "#ecc155", "#fff3b4"],
		"gun": ["#12121e", "#2b2e44", "#4f566e", "#8c95ab", "#e4ebf5"],
		"steel": ["#1d2a5e", "#3f6fb8", "#8ec8ee", "#e2f7ff", "#ffffff"]},
	"order": ["tail", "bow", "sash_far", "upper_f", "lower_f", "hand_f", "gun_f", "thigh_f", "foot_f", "shin_f", "thigh_n", "foot_n", "shin_n",
		"waist", "top", "belt", "sash_near", "head", "upper_n", "weapon", "lower_n", "hand_n"],
	"cloth": {
		"tail": {"on": "head", "at": [-5.0, -7.2], "long": 39.0, "pieces": 6, "weight": 1.7, "out": [-1.0, 0.0], "stiff": 0.20},
		"bow": {"on": "head", "at": [-5.6, -7.4], "long": 10.0, "pieces": 2, "weight": 1.0, "out": [-1.0, 0.5], "stiff": 0.20},
		"sash_far": {"on": "trunk", "at": [-1.6, -3.0], "long": 17.0, "pieces": 3, "weight": 1.1, "out": [-0.8, 1.0], "stiff": 0.12},
		"sash_near": {"on": "trunk", "at": [-3.6, -3.6], "long": 21.0, "pieces": 3, "weight": 1.2, "out": [-0.7, 1.0], "stiff": 0.12}},
	"groups": {
		# The long tail of hair and the two ends of the red ribbon.
		"tail": {"on": "tail", "parts": [{"ramp": "hair", "ribbon": [4.4, 6.0, 5.2, 3.2, 0.6], "round": 3.2, "lift": 0.05, "folds": [[0.5, -0.45], [-0.3, 0.35]]}]},
		"bow": {"on": "bow", "parts": [{"ramp": "ribbon", "ribbon": [2.2, 2.6, 1.4], "round": 1.6, "lift": 0.1}]},
		# Two ribbons of her jacket behind: they fly when she runs and cuts.
		"sash_far": {"on": "sash_far", "parts": [{"ramp": "top", "ribbon": [1.8, 2.2, 2.0, 0.6], "round": 1.6, "lift": -0.35}]},
		"sash_near": {"on": "sash_near", "parts": [{"ramp": "top", "ribbon": [2.0, 2.6, 2.4, 0.6], "round": 2.0, "folds": [[0.4, -0.4]]}]},
		# Slim arms: dark fitted sleeves, a wine cuff, bare hands.
		"upper": {"on": "upper", "parts": [{"ramp": "dark", "limb": [2.4, 1.9, 0.3], "round": 2.0},
			{"ramp": "top", "round": 2.6, "shape": [[-1.8, -2.9], [0.55, 0, -2.6], [0.55, 0, 2.6], [-1.8, 2.9]]}]},
		"lower": {"on": "lower", "parts": [
			{"ramp": "dark", "limb": [2.1, 1.8, 0.2], "round": 1.8},
			{"ramp": "top", "round": 2.2, "shape": [[3.4, -2.8], [8.6, -2.5], [8.6, 2.5], [3.4, 2.8]]}]},
		"hand": {"on": "hand", "parts": [{"ramp": "skin", "shape": [[-1.6, -1.7], [2.0, -1.5], [2.3, 1.3], [-1.6, 1.7]], "round": 1.6, "lift": 0.1}]},
		"gun_f": {"on": "hand", "parts": [
			{"ramp": "gun", "only_loose": true, "dim": 0.0, "round": 2.0, "shape": [[0.4, -3.4], [12.6, -3.2], [12.6, -0.8], [5.6, -0.6], [4.6, 1.2], [1.6, 1.2], [0.6, 4.6], [-1.8, 4.4], [-1.2, 0.0]]},
			{"ramp": "gold", "only_loose": true, "dim": 0.0, "round": 1.6, "shapes": [{"circle": [3.4, -1.8, 2.1]}]}]},
		# Fitted trousers with a strap round each thigh, tall boots with a wine cuff and a heel.
		"thigh": {"on": "thigh", "parts": [
			{"ramp": "legs", "limb": [4.6, 3.4, 0.8], "round": 3.4},
			{"ramp": "top", "round": 2.0, "shape": [[0.42, 0, -3.9], [0.42, 3.0, -3.7], [0.42, 3.0, 3.7], [0.42, 0, 3.9]]}]},
		"foot": {"on": "foot", "parts": [{"ramp": "boot", "round": 2.2, "lift": 0.05,
			"shape": [[-2.8, -3.0], [1.4, -3.0], [4.4, -1.0], [7.8, 0.6], [8.0, 2.8], [0.8, 2.8], [-0.4, 1.6], [-1.2, 3.0], [-3.2, 3.0], [-3.2, 0.2]]}]},
		"shin": {"on": "shin", "parts": [
			{"ramp": "legs", "limb": [3.5, 2.9, 0.4], "round": 2.8},
			{"ramp": "boot", "round": 2.6, "shape": [[3.6, -3.4], [8.0, -3.5], [1, 1, -2.0], [1, 1, 2.0], [8.0, 2.8], [3.6, 3.0]]},
			{"ramp": "top", "round": 1.4, "shape": [[3.0, -3.7], [5.2, -3.7], [5.2, 3.4], [3.0, 3.2]]}]},
		# A narrow bare waist and the hips.
		"waist": {"on": "trunk", "parts": [
			{"ramp": "skin", "round": 3.2, "lift": 0.12, "shape": [[-3.0, -11.6], [3.8, -11.6], [2.6, -7.2], [3.6, -3.0], [-3.4, -3.0], [-2.4, -7.2]]},
			{"ramp": "legs", "round": 3.6, "shape": [[-3.8, -3.8], [3.6, -3.8], [4.6, 0.4], [3.6, 3.4], [0.4, 4.2], [-4.4, 2.8], [-4.8, -0.6]]}]},
		# The cropped jacket, open at the throat, with a high dark collar.
		"top": {"on": "trunk", "parts": [
			{"ramp": "top", "round": 4.2, "folds": [[[[2.6, -13], [0.4, -10]], 0.55, -0.4]],
				"shape": [[-4.0, -17.2], [-0.4, -18.4], [3.4, -16.8], [6.2, -13.6], [4.6, -11.2], [1.0, -10.8], [-3.0, -11.2], [-4.4, -13.8]]},
			{"ramp": "dark", "round": 1.8, "shape": [[-3.2, -18.4], [-0.6, -19.0], [2.4, -17.0], [1.6, -14.8], [-1.0, -16.0], [-3.8, -15.8]]},
			{"ramp": "skin", "round": 1.2, "lift": 0.1, "shape": [[0.6, -17.6], [2.2, -17.0], [1.8, -14.6]]},
			{"ramp": "gold", "round": 1.0, "flat": 0.2, "shapes": [{"circle": [2.4, -12.8, 0.9]}]}]},
		"belt": {"on": "trunk", "parts": [
			{"ramp": "dark", "round": 1.8, "shape": [[-4.2, -4.6], [3.8, -4.4], [4.0, -2.2], [-4.6, -2.0]]},
			{"ramp": "gold", "round": 1.2, "shapes": [{"circle": [2.0, -3.3, 1.2]}]},
			{"ramp": "gold", "round": 1.6, "shapes": [{"circle": [-3.4, 0.6, 2.4]}]},
			{"stamp": ["cc", "cc"], "at": [-4.2, -0.2], "colours": {"c": "#8fe0ff"}}]},
		# Head: drawn by hand, px by px.
		"head": {"on": "head", "parts": [
# head-begin
			{"stamp": ["........hHHHHHh......."], "at": [-11, -12], "colours": HAIR_AND_FACE},
			{"stamp": [".....hHHPPPPPPPHh....."], "at": [-11, -11], "colours": HAIR_AND_FACE},
			{"stamp": ["....HPPLLLLPPPPPPHh..."], "at": [-11, -10], "colours": HAIR_AND_FACE},
			{"stamp": ["...HPLLPPPPPLLPPPPHh.."], "at": [-11, -9], "colours": HAIR_AND_FACE},
			{"stamp": ["..hPPPPPPPPPPPPPPPPH.."], "at": [-11, -8], "colours": HAIR_AND_FACE},
			{"stamp": ["..HPPPPHPPPPPHPPPPPPh."], "at": [-11, -7], "colours": HAIR_AND_FACE},
			{"stamp": [".hPPPPHHPPPPHHPPPPPPH."], "at": [-11, -6], "colours": HAIR_AND_FACE},
			{"stamp": [".HPPPHHHPPPHHFHPPHPPH."], "at": [-11, -5], "colours": HAIR_AND_FACE},
			{"stamp": [".HPPHKHPPPHFFFHPHFHPHh"], "at": [-11, -4], "colours": HAIR_AND_FACE},
			{"stamp": ["hPPHKhHPPHFFFFHHFFFHPH"], "at": [-11, -3], "colours": HAIR_AND_FACE},
			{"stamp": ["HPPHKhHPHsFllllFFllhPH"], "at": [-11, -2], "colours": HAIR_AND_FACE},
			{"stamp": ["HPHKhhHHhsFweiwFFewFHh"], "at": [-11, -1], "colours": HAIR_AND_FACE},
			{"stamp": ["HPHKhhHHhsFweiwFFewF.."], "at": [-11, 0], "colours": HAIR_AND_FACE},
			{"stamp": ["hPHKKhHHhsFFeeFFFeFF.."], "at": [-11, 1], "colours": HAIR_AND_FACE},
			{"stamp": ["hHPHKhHPhsbbFFFFFFbF.."], "at": [-11, 2], "colours": HAIR_AND_FACE},
			{"stamp": [".hHPHKHPhsFFFFFFFFF..."], "at": [-11, 3], "colours": HAIR_AND_FACE},
			{"stamp": ["..hHPHhHPhsFFFFmmF...."], "at": [-11, 4], "colours": HAIR_AND_FACE},
			{"stamp": ["...hHPh.HPhsFFFFFs...."], "at": [-11, 5], "colours": HAIR_AND_FACE},
			{"stamp": ["....hHh.hPH.sSSSs....."], "at": [-11, 6], "colours": HAIR_AND_FACE},
			{"stamp": [".....h...HPh.sSs......"], "at": [-11, 7], "colours": HAIR_AND_FACE},
			{"stamp": [".........hH..sSs......"], "at": [-11, 8], "colours": HAIR_AND_FACE},
			{"stamp": ["..........h..........."], "at": [-11, 9], "colours": HAIR_AND_FACE}
# head-end
			]},
		# Low Tide: a long grip bound dark, a small gold guard, a slightly curved blade.
		"weapon": {"on": "weapon", "parts": [
			{"ramp": "dark", "round": 1.6, "shape": [[-8.0, -1.3], [2.6, -1.3], [2.6, 1.3], [-8.0, 1.3]]},
			{"ramp": "gold", "round": 1.4, "shapes": [{"circle": [-8.2, 0, 1.7]}]},
			{"ramp": "steel", "round": 2.2, "lift": 0.2, "shape": [[3, -1.4], [14, -1.8], [26, -2.8], [36, -4.4], [46, -7.0], [43, -3.0], [34, -0.4], [22, 1.0], [12, 1.4], [3, 1.4]]},
			{"ramp": "steel", "round": 1.6, "seam": false, "flat": 0.0, "shape": [[3, 0.2], [14, 0.0], [26, -1.0], [36, -2.8], [45, -5.6], [42, -2.4], [34, -0.2], [22, 1.1], [12, 1.5], [3, 1.5]]},
			{"ramp": "gold", "round": 1.6, "shape": [[1.4, -3.4], [3.6, -3.4], [3.6, 3.4], [1.4, 3.4]]}]}},
	# Her own poses and moves beside the library: the guard of the parry and the shots.
	"own_poses": {
		# The stand: the blade held out and low, so the arm does not lie over her.
		"ready": {"hip": [-0.05, -0.95], "lean": 2, "curl": -2, "twist": 0.5, "stretch": 1.0, "neck": -2, "look": 0, "hand_n": [0.86, 0.46], "bend_n": 1, "hand_f": [-0.46, 0.66], "bend_f": 1, "grip": 0,
			"blade": 28, "reach": 1.0, "foot_n": [-0.25, 0, 0], "foot_f": [0.22, 0, 0], "wind": [-1, 0], "spin": 0, "air": 0},
		"guard": {"from": "ready", "hip": [-0.14, -0.86], "lean": -8, "curl": -4, "twist": 0.6, "neck": 8, "look": 0, "hand_n": [0.62, -0.02], "bend_n": 1, "hand_f": [0.5, -0.4], "grip": 1,
			"blade": -72, "foot_n": [-0.46, 0, 0], "foot_f": [0.36, 0, 0], "wind": [-4, -1]},
		"aim": {"from": "ready", "hip": [-0.06, -0.90], "lean": -2, "twist": -0.9, "neck": 0, "look": 0, "hand_n": [-0.42, 0.74], "bend_n": 1, "hand_f": [0.98, -0.02], "bend_f": 1, "blade": 148,
			"foot_n": [-0.34, 0, 0], "foot_f": [0.34, 0, 0], "wind": [-2, 0], "loose": 0.12},
		"aim_air": {"from": "floating", "lean": -4, "twist": -0.9, "hand_n": [-0.82, 0.30], "hand_f": [0.98, 0.0], "bend_f": 1, "blade": 160, "wind": [-3, -8], "loose": 0.12},
	},
	"own_moves": {
	# The jump and its top as in the library, with a picture for every step, so that she never hops from pose to pose.
		"jump": {"phases": {"active": 21}, "pictures": 21, "whole": true, "blown": [-3, 0], "keys": [[-1, "ready"], [0, "push_off"], [2, {"from": "push_off", "stretch": 1.12}],
			[9, "rising", "both"], [20, "floating", "both"]]},
		"apex": {"phases": {"active": 10}, "pictures": 10, "whole": true, "blown": [-4, 3], "keys": [[-1, {"from": "floating", "hand_n": [-0.84, 0.22], "blade": 158, "look": -2}],
			[4, "floating", "both"], [9, "fall@0", "both"]]},
	# The dodge as in the library, with one picture more on the way down.
		"dash": {"phases": {"active": 18}, "blown": [-12, -6], "keys": [
			[-1, {"from": "ready", "hip": [0.02, -0.80], "lean": 30, "blade": 100, "hand_n": [0.0, 0.9]}],
			[0.4, {"hip": [0.02, -0.75], "lean": 46, "curl": -6, "twist": -0.5, "stretch": 1.04, "neck": -26, "look": -10, "hand_n": [-0.45, 0.6], "hand_f": [0.5, 0.45], "bend_f": 1, "blade": 137, "foot_n": [-0.62, -0.1, 45], "foot_f": [0.45, -0.07, 2], "wind": [-9, -5]}, "linear"],
			[1, {"hip": [0.02, -0.70], "lean": 62, "curl": -14, "twist": -0.8, "stretch": 1.12, "neck": -44, "look": -18, "hand_n": [-0.90, 0.24], "hand_f": [0.90, 0.20], "bend_f": 1, "blade": 174,
				"foot_n": [-1.24, -0.26, 84], "foot_f": [0.60, -0.14, 4], "wind": [-18, -10], "air": 1}, {"ease": "out"}],
			[4, {"hip": [0.02, -0.64], "lean": 60, "curl": -10, "twist": -0.8, "stretch": 1.04, "neck": -40, "look": -16, "hand_n": [-0.90, 0.20], "hand_f": [0.74, 0.44], "blade": 176,
				"foot_n": [-1.20, -0.28, 88], "foot_f": [0.68, -0.08, -4], "wind": [-18, -10], "air": 1}, {"ease": "both", "hold": 10, "drift": 0.3}],
			[17, {"hip": [0.04, -0.76], "lean": 44, "curl": 2, "neck": -24, "stretch": 1.0, "hand_n": [-0.86, 0.3], "hand_f": [0.6, 0.5], "blade": 174, "foot_n": [-0.94, -0.20, 74], "foot_f": [0.60, -0.06, -12], "wind": [-12, -5], "air": 1}, "both"]]},
	# The finisher as in the library, with one picture more before the blade lands.
		"sword_final": {"phases": {"startup": 12, "active": 6, "recovery": 28}, "pictures": {"startup": [0, 1, 2, 4, 6, 7, 8, 9, 10, 11], "active": [0, 1, 2, 3, 5], "recovery": [0, 1, 2, 4, 6, 8, 10, 12, 14, 17, 19, 22, 24, 27]}, "keys": [
			[-1, "ready"], [3.6, {"hip": [-0.16, -0.60], "lean": 34, "curl": 18, "twist": -1, "stretch": 0.95, "neck": -14, "look": -16, "hand_n": [-0.80, 0.36], "hand_f": [-0.4, 0.5], "bend_f": 1, "grip": 1, "blade": -186, "foot_n": [-0.56, 0, 6], "foot_f": [0.34, 0, 0], "wind": [-1, 0]}, {"ease": "out", "hold": 2.6, "drift": 0.10}],
			[9.6, {"hip": [-0.14, -1.06], "lean": -10, "curl": -26, "twist": -0.8, "stretch": 1.10, "neck": 20, "look": 6, "hand_n": [-0.42, -0.86], "hand_f": [-0.3, -0.8], "bend_f": -1, "grip": 1, "blade": -156, "foot_n": [-0.66, -0.16, 60], "foot_f": [0.36, -0.48, 10], "wind": [-2, 14], "air": 1}, "both"],
			[11.3, {"hip": [-0.02, -1.14], "lean": 14, "curl": -10, "twist": 0.2, "stretch": 1.08, "neck": 6, "look": 4, "hand_n": [0.5, -0.66], "hand_f": [0.4, -0.6], "bend_f": -1, "grip": 1, "blade": -66, "foot_n": [-0.9, -0.46, 66], "foot_f": [0.28, -0.6, 28], "wind": [-9, 0], "air": 1}, "linear"],
			[12, {"hip": [0.10, -1.17], "lean": 38, "curl": 8, "twist": 1, "stretch": 1.06, "neck": -4, "look": 2, "hand_n": [0.94, 0.32], "hand_f": [0.8, 0.3], "bend_f": 1, "grip": 1, "blade": 13, "foot_n": [-1.06, -0.56, 62], "foot_f": [0.20, -0.44, 40], "wind": [-14, -12], "air": 1}, {"ease": "linear", "hold": 5}], [17.6, {"air": 0}],
			[20, {"hip": [0.20, -0.80], "lean": 48, "curl": 14, "twist": 0.6, "neck": -14, "hand_n": [0.44, 0.88], "grip": 0.4, "blade": 96, "foot_n": [-0.74, -0.10, 50], "foot_f": [0.70, 0, 0], "wind": [2, -14]}, "in"],
			[22.4, {"hip": [0.22, -0.62], "lean": 46, "curl": 12, "twist": -0.8, "stretch": 1.0, "neck": -22, "look": -10, "hand_n": [-0.70, 0.62], "hand_f": [0.66, 0.70], "grip": 0, "blade": 178, "foot_n": [-0.66, 0, 40], "foot_f": [0.70, 0, 0], "wind": [4, -10]}, {"ease": "out", "hold": 10, "drift": 0.10}],
			[39, {"from": "crouched", "hip": [0.06, -0.82], "lean": 20, "hand_n": [0.10, 0.92], "hand_f": [-0.1, 0.76], "blade": 86, "foot_n": [-0.40, 0, 14], "foot_f": [0.50, 0, 0]}, "both"], [45, "ready", "out"]]},
		"idle": {"phases": {"loop": 96}, "pictures": 16, "keys": [[0.0, "ready"]], "tracks": {
			"hip": [[0.0, [-0.06, -0.94]], [0.30, [-0.05, -0.965]], [0.55, [0.0, -0.955]], [0.80, [-0.03, -0.93]]],
			"lean": [[0.0, 3.0], [0.32, 1.0], [0.75, 4.0]],
			"stretch": [[0.0, 0.99], [0.32, 1.03], [0.78, 0.99]],
			"hand_n": [[0.0, [0.86, 0.47]], [0.36, [0.88, 0.41]], [0.82, [0.84, 0.50]]],
			"hand_f": [[0.0, [-0.46, 0.66]], [0.40, [-0.50, 0.60]], [0.86, [-0.44, 0.68]]],
			"blade": [[0.0, 29.0], [0.42, 25.0], [0.90, 32.0]],
			"wind": [[0.0, [-0.8, 0]], [0.45, [-2.6, -0.4]], [0.80, [-0.6, 0]]]}},
		"block_high": {"phases": {"loop": 24}, "pictures": 4, "keys": [[0.0, "guard"]], "tracks": {"hip": [[0.0, [-0.14, -0.86]], [0.5, [-0.14, -0.87]]]}},
		"shoot": {"phases": {"active": 12}, "keys": [[-1, "aim"], [0, {"from": "aim", "hand_f": [0.80, -0.34], "lean": -10, "hip": [-0.10, -0.89]}], [3, {"from": "aim", "hand_f": [0.90, -0.14]}, "out"], [8, "aim", "both"], [11, "aim"]]},
		"shoot_up": {"phases": {"active": 12}, "keys": [[-1, "aim"], [0, {"from": "aim", "hand_f": [-0.06, -0.86], "lean": -12, "look": -30}], [8, {"from": "aim", "hand_f": [0.14, -0.98], "bend_f": -1, "lean": -6, "look": -30}, "out"], [11, {"from": "aim", "hand_f": [0.14, -0.98], "bend_f": -1, "lean": -6, "look": -30}]]},
		"shoot_down": {"phases": {"active": 12}, "keys": [[-1, "aim_air"], [0, {"from": "aim_air", "hand_f": [0.62, 0.50], "lean": 12, "look": 22}], [8, {"from": "aim_air", "hand_f": [0.60, 0.80], "lean": 6, "look": 24}, "out"], [11, {"from": "aim_air", "hand_f": [0.60, 0.80], "lean": 6, "look": 24}]]},
		"shoot_air": {"phases": {"active": 12}, "keys": [[-1, "aim_air"], [0, {"from": "aim_air", "hand_f": [0.80, -0.36], "lean": -14}], [8, "aim_air", "out"], [11, "aim_air"]]},
	}}
