class_name GameData
extends RefCounted
## Every number, colour, word and the room itself. Change it here, run `check`, play.
## Lengths in px of the picture, times in steps (60 a second), speeds in px a step. Kaia is 72 px tall, a tile of the room 24.

## How much of the world one sees. The window (project.godot) is a whole multiple of it. ROOM must be at least as large.
const PICTURE: Vector2i = Vector2i(480, 270)        # after a change bake the place again: the first lines of place.gd

## Of the words and marks. Those of Kaia, the foes and the place stand in hero_body.gd, watch_body.gd, lamp_body.gd and place.gd.
## Red means danger and nothing else.
const COLOURS: Dictionary = {
	"light": Color("#fff2c4"), "gold": Color("#d8b860"), "line": Color("#22223a"), "ink": Color("#f4f0e0"), "soft": Color("#aab0cb"), "health": Color("#7ac86a"),
	"danger": Color("#ff4f64"), "wick": Color("#4ac8c8"), "posture": Color("#e8d84a"),
}

# --------------------------------------------------------------------------------------------- Kaia

## How big the fighters are: every px of Kaia and the foes (speed, jump, reach, hit areas and the art) grows by this. Steps, health and damage stay.
## The px below are written for 1.0 (Kaia 72 px). After a change: python3 tools/render3d.py hero watch lamp, then godot --headless --import.
const SIZE: float = 1.3
## How many px of the drawn picture one px of the game is: the characters and the painted hall are made this much finer. Rules do not change.
const HD: int = 2
## Kaia has more animation frames; this keeps her entire sheet within a phone's 4096 px texture limit.
const HERO_HD: float = 1.8
## Kaia as the player sees her is drawn in monoline (tools/pixel/make_play.py): two px of the art for one px of the game, like the hall.
const PIXEL_HD: float = 2.0

## The hero: all numbers of this preset (kit/action/act_feel.gd shows them), and here those that you want different. Every name of ActFeel may stand here.
## chain: X, X, X. air_chain: the same in the air. specials: "up" (up + X), "crouch" (down + X), "dash" (X in a dodge), "air_up", "air_down".
const PRESET: String = "pixel480"
const HERO: Dictionary = {
	"max_hp": 12,
	# Run and jump: docs/indigo/data/feel.json. Times as there, distances by her height (its hero is 128 px, she is 72 before SIZE).
	"run_speed": 5.4, "run_steps": 6, "stop_steps": 5,
	"jump_height": 126.0, "rise_steps": 22, "fall_ratio": 1.7, "fall_max": 14.06, "apex_part": 1.0, "jump_cut": 0.5,
	"air_jumps": 1, "air_jump_height": 90.0, "coyote": 6, "buffer": 7, "attack_buffer": 9,
	"dash_speed": 10.0, "dash_steps": 18, "air_dash_steps": 14, "dash_rest": 4,
	"parry": 9, "parry_recovery": 14, "eight_ways": true,
	"chain": ["cut_1", "cut_2", "cut_3"], "air_chain": ["air_1", "air_2", "air_3"],
	"specials": {"up": "lift", "air_down": "drop", "crouch": "final", "air_up": "final"},
}

## Katana "Low Tide". Blows of your own, or one of the preset written anew.
## clip: its picture (kit/draw/drw_moves.gd, or own_moves in hero_body.gd). startup: winds up, active: hits, recovery: open. box: from the feet, facing right.
## weight: "light", "mid", "heavy" or "finisher": how long the world stops, shake, sparks and sound follow from it. cancel: from which step on what may
## start; cancel_hit: the same, only after a hit. "shoot" lets the revolver go off between two cuts. cuts_shots: a blade cuts bullets out of the air.
const MOVES: Array[Dictionary] = [
	# Light cuts 1 to 3: frames and cancels of docs/indigo/data/moves.json (its frame 8 is step 7 here). "shoot" and "crouch" are Kaia's own.
	{"name": "cut_1", "clip": "sword_1", "startup": 4, "active": 3, "recovery": 9, "box": Rect2i(4, -66, 88, 52), "weight": "light", "damage": 2, "knock": 2.5, "lunge": 4.7, "lunge_in": 3, "cuts_shots": true,
		"cancel": {"next": 7, "shoot": 9}, "cancel_hit": {"up": 6, "dash": 4, "jump": 4, "shoot": 6}},
	{"name": "cut_2", "clip": "sword_2", "startup": 4, "active": 3, "recovery": 10, "box": Rect2i(0, -62, 94, 52), "weight": "mid", "damage": 2, "knock": 3.0, "lunge": 5.7, "lunge_in": 3, "cuts_shots": true,
		"cancel": {"next": 7, "shoot": 9}, "cancel_hit": {"up": 4, "shoot": 6}},
	{"name": "cut_3", "clip": "sword_3", "startup": 6, "active": 4, "recovery": 14, "box": Rect2i(-14, -92, 118, 96), "weight": "heavy", "damage": 4, "knock": 4.0, "stun": 24, "lunge": 9.0, "lunge_in": 3, "cuts_shots": true,
		"cancel": {"shoot": 14}, "cancel_hit": {"up": 6, "crouch": 9, "dash": 6, "shoot": 9}},
	{"name": "lift", "clip": "sword_up", "startup": 4, "active": 7, "recovery": 14, "box": Rect2i(-8, -130, 88, 126), "weight": "heavy", "damage": 3, "knock": 0.3, "launch": 12.0, "stun": 30, "follow": 118.0, "lunge": 8.0, "lunge_in": 3, "cuts_shots": true,
		"cancel_hit": {"jump": 7, "dash": 8, "shoot": 8}},
	{"name": "air_1", "clip": "sword_air", "startup": 3, "active": 4, "recovery": 9, "box": Rect2i(-14, -84, 104, 92), "weight": "light", "damage": 2, "knock": 0.3, "launch": 5.5, "stun": 26, "hold": 10, "hang": true, "cuts_shots": true,
		"cancel": {"next": 10, "dash": 8, "shoot": 9}, "cancel_hit": {"next": 8, "air_down": 7, "dash": 6, "jump": 6, "shoot": 6}},
	{"name": "air_2", "clip": "sword_air_2", "startup": 3, "active": 4, "recovery": 9, "box": Rect2i(-14, -96, 104, 100), "weight": "mid", "damage": 2, "knock": 0.3, "launch": 5.5, "stun": 26, "hold": 12, "hang": true, "cuts_shots": true,
		"cancel": {"next": 10, "dash": 8, "shoot": 9}, "cancel_hit": {"next": 8, "air_down": 7, "dash": 6, "jump": 6, "shoot": 6}},
	{"name": "air_3", "clip": "sword_air_3", "startup": 6, "active": 4, "recovery": 13, "box": Rect2i(-28, -100, 128, 112), "weight": "heavy", "damage": 4, "knock": 0.3, "launch": 7.5, "stun": 30, "hold": 14, "hang": true, "cuts_shots": true,
		"cancel": {"dash": 12, "shoot": 12}, "cancel_hit": {"air_down": 9, "air_up": 9, "dash": 9, "jump": 9, "shoot": 9}},
	{"name": "drop", "clip": "sword_down", "startup": 8, "active": 60, "recovery": 12, "box": Rect2i(-32, -46, 76, 62), "weight": "finisher", "damage": 4, "knock": 1.0, "launch": -20.0, "slam": 20.0, "lunge": 9.0, "bounce": 9.0, "cuts_shots": true,
		"land_box": Rect2i(-84, -40, 168, 44), "shake": 0.1, "cancel_hit": {}},
	{"name": "final", "clip": "sword_final", "startup": 14, "active": 6, "recovery": 28, "box": Rect2i(-40, -120, 180, 156), "weight": "finisher", "damage": 8, "knock": 9.0, "launch": 11.0,
		"freeze": 12, "shake": 0.24, "still": true, "cuts_shots": true, "cancel": {"dash": 34}, "cancel_hit": {"dash": 24, "jump": 24}},
	# Last Light: only when a foe's posture is broken (see LAST_LIGHT). It ends whom it hits.
	{"name": "last_light", "clip": "sword_final", "startup": 14, "active": 6, "recovery": 22, "box": Rect2i(-48, -128, 200, 168), "weight": "finisher", "damage": 999, "knock": 10.0, "launch": 10.0,
		"freeze": 20, "shake": 0.4, "still": true, "stage": Vector2(70, 36), "cuts_shots": true, "pierces_guard": true, "cancel_hit": {"dash": 24, "jump": 24}},
]

## Revolver "Bellwether": rounds in the drum, steps between shots, the shot itself, the charged one (hold), reload and its glint.
## A shot may come out of a stand, a run, a jump, a dodge, or out of a cut from its "shoot" step on. In the air a shot lifts Kaia a little.
## chain_keep: steps after such a shot in which the next cut still goes on in the chain.
const GUN: Dictionary = {
	"rounds": 6, "every": 10, "speed": 14.0, "damage": 1, "size": 6, "knock": 1.0, "stun": 8, "charge": 36, "chain_keep": 24,
	"charged": {"damage": 5, "weight": "heavy", "size": 16, "speed": 16.0, "pierce": true, "knock": 6.0, "stun": 26, "freeze": 6},
	"reload_steps": 66, "glint_from": 28, "glint_to": 42, "idle_reload": 120,
	"air_rise": 2.6, "aim_assist": 24.0,           # air_rise: speed upward after a shot in the air. aim_assist: degrees the barrel finds a foe
}

## The parry: the window is HERO.parry steps, the whiff HERO.parry_recovery more. A good one refreshes the window (a volley can be turned),
## freezes (ActWeight.PARRIED = 8) and fills the foe's posture (POSTURE.from.parry).
const PARRY: Dictionary = {"air_fall": 1.2}      # fastest fall while she parries in the air

## The dodge (the dash) with the "3D view": the picture comes closer and tilts, the layers slide apart. A dodge that would have been a hit
## is a perfect one: time slows. LESS MOTION in the menu turns the view off.
const DODGE: Dictionary = {
	"zoom": 1.12, "tilt": 3.0, "in": 8, "out": 14, "slide": 12.0,      # degrees of tilt; px a layer slides for each 1.0 of depth
	"slow_steps": 30, "slow_speed": 0.35,                               # half a second of slow motion after a perfect dodge
}

## Last Light: how near a broken foe has to be (px: far, up and down).
const LAST_LIGHT: Dictionary = {"reach": 150.0, "high": 96.0, "slow_steps": 50, "slow_speed": 0.3}

## The posture bar of a foe. `from`: what each blow adds (the name of a move, "bell" shots, "parry" a turned blow, "reflect" a bullet sent back).
## After drain_wait steps without one the bar empties by drain a step. Full: broken for broken_steps, then it starts again at 0.
const POSTURE: Dictionary = {
	"drain_wait": 180, "drain": 0.6, "broken_steps": 210,
	"from": {"cut_1": 6.0, "cut_2": 8.0, "cut_3": 18.0, "lift": 12.0, "air_1": 6.0, "air_2": 8.0, "air_3": 18.0, "drop": 22.0, "final": 40.0,
		"bell": 5.0, "bell_charged": 48.0, "parry": 36.0, "reflect": 34.0},
}

## Wick marks a foe after a parry, a perfect dodge or a charged shot: its posture fills faster and the revolver seeks it.
const WICK: Dictionary = {"mark_steps": 300, "posture_times": 1.5, "aim_assist": 45.0}

## The style rank. A blow is worth `points` (by its name, else "other"); the same one again within `memory` blows only `repeat` of it.
## In the air +air. The meter empties by `fade` a step after `wait` steps; being hurt halves it. `ranks`: from how many points which letter.
const STYLE: Dictionary = {
	"points": {"cut_1": 8, "cut_2": 8, "cut_3": 14, "lift": 18, "air_1": 12, "air_2": 12, "air_3": 18, "drop": 20, "final": 22, "last_light": 60,
		"bell": 7, "bell_charged": 24, "parry": 30, "dodge": 30, "reflect": 24, "other": 8},
	"repeat": [1.0, 0.5, 0.25, 0.1, 0.05], "memory": 9, "air": 4, "wait": 100, "fade": 0.6,
	"ranks": {"D": 0, "C": 60, "B": 140, "A": 230, "S": 380}, "most": 450,
}

## The light that a blade, a hit and a dodge leave: FxStyle (kit/feel/fx_style.gd). Five colours each, dark to light. signature: the blow that gets all.
const FEEL: Dictionary = {
	"blade": ["5a6a8a", "8aa0bc", "c8d8e8", "f0f8ff", "ffffff"], "ghost": ["8aa0bc", "6a7a9c", "4a5a7c"], "signature": ["last_light", "final"],
}

# --------------------------------------------------------------------------------------------- Foes and the fight

## The foes: any number of ActFoe.REST (kit/action/act_foe.gd). warn: steps between the sign and the blow. reach: px from which it strikes.
## While a foe winds up or strikes, plain hits do not stop it (damage and posture count): only BREAKS_THROUGH does. flinch_most: so many hits in a
## row stagger it, then it shrugs off the rest and answers. So mashing CUT gets you hit.
## Each asks one question. The Watchman: can you parry? (and its red slam, which a parry does not stop: can you dodge?)
## The Lamplighter: can you close in, or send its glass back?
const FOES: Dictionary = {
	"watch": {
		"kind": "walker", "size": Vector2i(34, 66), "hp": 64, "damage": 2, "touch": false, "speed": 1.7, "sight": 900, "sight_y": 300, "near": 62, "reach": 92, "rest": 46,
		"juggle": 10, "bounce": 0.5, "material": "cloth", "posture": 210.0, "body": "watch", "flinch_most": 3,
		"moves": [
			{"type": "strike", "warn": 30, "active": 5, "lunge": 3.6, "recover": 30, "box": Rect2i(0, -62, 76, 62)},
			{"type": "strike", "warn": 34, "active": 6, "lunge": 5.0, "recover": 40, "box": Rect2i(-10, -54, 100, 54), "pierces_guard": true, "damage": 3, "weight": "heavy", "clip": "slam"},
			{"type": "strike", "warn": 24, "active": 5, "lunge": 4.0, "recover": 34, "box": Rect2i(0, -62, 76, 62)},
		],
	},
	"lamp": {
		"kind": "shooter", "size": Vector2i(28, 66), "hp": 32, "damage": 2, "touch": false, "speed": 0.0, "sight": 900, "sight_y": 300, "reach": 430, "rest": 80,
		"juggle": 10, "bounce": 0.5, "material": "glass", "posture": 70.0, "body": "lamp", "flinch_most": 8,
		"moves": [
			{"type": "aimed", "warn": 34, "shots": 3, "every": 16, "recover": 36, "shot": {"speed": 4.2, "size": 10, "damage": 2, "weight": "mid"}},
		],
		"near_move": {"type": "strike", "warn": 24, "active": 5, "lunge": 2.0, "recover": 36, "box": Rect2i(0, -52, 60, 52)},   # whoever stands next to it
	},
}
const BREAKS_THROUGH: Array[String] = ["lift", "drop", "final", "bell_charged", "reflect"]
const FLINCH_REST: int = 90         # steps without a hit after which a foe can be staggered again
const ATTACKERS: int = 2            # at most so many foes wind up or strike at once

## The fight in the room: waves of foes, one after the other. They rise at the f of ROOM that are farthest from Kaia.
const WAVES: Array = [["watch"], ["watch", "lamp"], ["watch", "watch"], ["watch", "watch", "lamp"]]
const WAVE_WAIT: int = 70           # steps between the last foe of a wave and the next one
const WAVE_HEAL: int = 3            # health she gets back when a wave is down

## One sign is one tile. # wall, - platform to jump through, P Kaia, f a place where foes rise, l lamp, w cloth, hanging from the wall above.
## More signs: kit/action/act_map.gd. The pictures of the place are baked from place.gd.
const PLACE: String = "res://art/place"
const TILE: int = 24
const ROOM: Array[String] = [
	"########################################",
	"#......................................#",
	"#......................................#",
	"#......................................#",
	"#......................................#",
	"#......................................#",
	"#......................................#",
	"#......................................#",
	"#.....-------..............-------.....#",
	"#........l....................l........#",
	"#......................................#",
	"#......................................#",
	"#.................------...............#",
	"#....................w.................#",
	"#......................................#",
	"#......................................#",
	"#..f..........f.......P.....f.......f..#",
	"########################################",
	"########################################",
]

## Buttons shown as pictures over Kaia's head while she is near that letter in ROOM. until: what she then does (a state, a clip or a move), after which
## the picture is gone. wait: steps, so that whoever finds it herself never sees it.
const HINTS: Dictionary = {
	"P": {"press": ["act_attack"], "until": "attack", "wait": 120},
}

## The words on the title and at the end. keys: which button does what, in small letters below the name; "" for none.
## _touch: the same for whoever plays with thumbs.
const WORDS: Dictionary = {
	"name": "KAIA", "story": "THE NIGHT TIDE",             # together the name of the game, as config/name in project.godot
	"begin": "PRESS JUMP  (SPACE OR A)",
	"keys": "X CUT   V SHOOT   SPACE JUMP   C DODGE   F PARRY   G LAST LIGHT",
	"won": "THE LAMP HOLDS", "lost": "THE TIDE TAKES YOU", "again": "JUMP: AGAIN",
	"begin_touch": "TAP TO PLAY", "keys_touch": "PARRY THE BRIGHT GLINT. DODGE THE RED ONE.", "again_touch": "TAP: AGAIN",
	"last_light": "LAST LIGHT",
}

## The buttons on a phone, each one of a controller with the word that stands on it (kit/touch/tch_layout.gd): the way to walk and pause come by themselves.
## THUMBS_FULL: when a foe's posture is broken, one button more.
const THUMBS: Array[Array] = [["A", "JUMP"], ["X", "CUT"], ["B", "DODGE"], ["Y", "SHOOT"], ["LB", "PARRY"]]        # main.gd gives PARRY the big place
const THUMBS_FULL: Array[Array] = [["A", "JUMP"], ["X", "CUT"], ["B", "DODGE"], ["Y", "SHOOT"], ["LB", "PARRY"], ["RB", "LIGHT"]]

const MUSIC: String = "res://game/tune.res"          # made from game/tune.txt, see there. "" for none


## Dresses an actor in a painted sheet: its pictures have HD px for one px of the game, so they are shown that much smaller.
static func wear(who: Node2D, art: SprSheet, density: float = HD) -> void:
	var skin := SprSkin.wear(who, art)
	skin.body.scale = Vector2.ONE / density
	skin.over.scale = Vector2.ONE / density


static func room() -> GameRoom:
	return GameRoom.new()


static func feel() -> ActFeel:
	var f := ActFeel.preset(PRESET)
	f.add(MOVES)
	for key: String in HERO:
		if not key in f:
			push_error("GameData.HERO: ActFeel knows no '%s'" % key)
		elif HERO[key] is Array:
			f.get(key).assign(HERO[key])
		else:
			f.set(key, HERO[key])
	return f.scaled(SIZE)


## A foe of FOES with every px of it at SIZE.
static func foe(which: String) -> Dictionary:
	var out: Dictionary = FOES[which].duplicate(true)
	ActAttack.grow(out, ["size", "speed", "sight", "sight_y", "near", "reach"], SIZE)
	for move: Dictionary in out.moves + ([out.near_move] if out.has("near_move") else []):
		ActAttack.grow(move, ["box", "lunge"], SIZE)
		ActAttack.grow(move.get("shot", {}), ["speed", "size"], SIZE)
	return out


## The revolver of GUN with every px of it at SIZE.
static func gun() -> Dictionary:
	var out: Dictionary = GUN.duplicate(true)
	ActAttack.grow(out, ["speed", "size", "knock", "air_rise"], SIZE)
	ActAttack.grow(out.charged, ["speed", "size", "knock"], SIZE)
	return out
