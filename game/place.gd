extends RefCounted
## THE PLACE behind the walls: the roofs of Ossen's Lamp Quarter in the rain, by night. Night blue, warm gold in the windows, never red (red is
## danger). Made to be changed: colours, light, what stands and what hangs there.
## See it moving (a screen; on Linux without one: xvfb-run -a in front). x and y: the corner of the picture in the room, 186 is the ground floor:
##   godot --rendering-driver opengl3 --audio-driver Dummy --fixed-fps 60 -s kit/stage/tools/film.gd -- place=res://game/place.gd out=shots/place x=0:480 y=186 steps=90 every=30
## Bake it for the game, a second, then import. Again after a change here, of PICTURE or of ROOM in data.gd:
##   godot --headless -s kit/stage/tools/stage.gd -- place=res://game/place.gd out=res://art/place
##   godot --headless --import
## Strokes are px as seen from the ground floor at its left end: x to the right, y 0 is the ground, what stands on it has a y below 0. A tone is a step of a
## ramp, 0 is the darkest. All words: kit/stage/stg_bake.gd, stg_strokes.gd, stg_hang.gd, stg_light.gd.

const RAMPS: Dictionary = {
	"air": ["#070917", "#0c1026", "#121937", "#19234a", "#22305f", "#2d4174", "#3d5689", "#58749f", "#8a9fc0", "#c9d6ea"],      # night; the walls of the room too
	"sun": ["#3b2430", "#7a4a2a", "#c07a2c", "#f4ac44", "#ffd880", "#fff4cc"],                                                   # lamp light and the moon
	"cloth": ["#0b1820", "#122b33", "#1c4248", "#2b5d5e", "#47807a"]}                                                            # what hangs
const TILE: int = GameData.TILE
const GROUND: int = 2 * TILE                 # so much of the picture lies under the feet

static var room := Vector2i(GameData.ROOM[0].length(), GameData.ROOM.size()) * TILE
static var floor_y: int = room.y - GameData.PICTURE.y          # y of the corner of the picture when the camera stands lowest


static func place() -> Dictionary:
	return {
		"size": [room.x, room.y], "picture": [GameData.PICTURE.x, GameData.PICTURE.y], "ramps": RAMPS,
		"light": {"pivot": [360, floor_y * 0.12 + GameData.PICTURE.y - 1750], "long": 1600.0, "turn": 4.0, "depth": 0.12, "rings": [900, 1400, 2000, 2600], "cell": [8, 4],
			"rays": [], "ray": [60, 300]},
		# From far to near. depth: 0 stands still, 1 goes with the hero.
		"layers": [
			_layer("sky", 0.06, _sky(), {"low": -1, "takes": []}),
			{"name": "moon", "depth": 0.1, "takes": [], "light": [-20, -20, 40, 40], "strokes": [{"ball": [0, 0, 17, 17], "tone": "air 8"}, {"ball": [-1, -1, 14, 14], "tone": "air 9"}, {"ball": [6, -4, 9, 9], "tone": "air 8"}]},
			_layer("city", 0.2, _city(), {"takes": []}),
			_layer("roofs", 0.45, _roofs(), {"takes": []}),
			{"name": "things", "depth": 1.0, "top": 6, "hang": _things()},
			{"name": "motes", "dust": 60, "to": room.y - GROUND},
			{"name": "heroes", "actors": true},
			{"name": "wet", "water": [room.y - GROUND, 14], "squeeze": 2.6},
		]}


## Puts strokes where they are seen from the ground floor, however deep the layer lies.
static func _layer(name: String, depth: float, strokes: Array, more: Dictionary = {}) -> Dictionary:
	return {"name": name, "depth": depth, "strokes": [{"do": strokes, "at": [0, roundi(floor_y * depth) + GameData.PICTURE.y - GROUND]}]}.merged(more)


static func _sky() -> Array:
	var clouds: Array = [[40, -170, 90, 6], [190, -210, 120, 5], [330, -150, 100, 7], [450, -196, 90, 4], [120, -120, 70, 4]].map(func(c: Array) -> Dictionary:
		return {"shape": [[c[0] - c[2], c[1]], [c[0] - c[2] * 0.3, c[1] - c[3]], [c[0] + c[2] * 0.4, c[1] - c[3] * 0.6], [c[0] + c[2], c[1]], [c[0] + c[2] * 0.2, c[1] + c[3] * 0.5]], "soft": true, "tone": 2})
	return [
		{"rect": [0, -1200, room.x, 1400], "tone": 1}, {"rect": [0, -190, room.x, 300], "tone": 2}, {"rect": [0, -112, room.x, 200], "tone": 3}, {"rect": [0, -64, room.x, 200], "tone": 4},
		{"do": clouds, "at": [0, 0], "times": room.x / 500 + 1, "by": [500, 0]}]


## The far city: gables, two towers and the lighthouse, with a few windows that are still lit.
static func _city() -> Array:
	var block: Array = [
		{"shape": [[-4, 200], [-4, -64], [18, -82], [40, -64], [40, -54], [66, -54], [66, -92], [88, -92], [88, -54], [104, -58], [126, -76], [150, -58], [150, 200]], "tone": 3},
		{"rect": [186, -132, 22, 140], "tone": 3}, {"shape": [[182, -132], [197, -158], [212, -132]], "tone": 3},
		{"shape": [[150, 200], [150, -46], [186, -46], [208, -46], [232, -68], [258, -50], [300, -50], [300, -80], [326, -96], [352, -80], [352, -42], [400, -42], [400, 200]], "tone": 3},
		{"shape": [[400, 200], [408, -140], [424, -140], [432, 200]], "tone": 3}, {"rect": [405, -150, 22, 10], "tone": 3}, {"rect": [411, -148, 10, 6], "tone": "sun 4"},
		{"shape": [[432, 200], [432, -54], [462, -74], [492, -54], [510, -54], [510, 200]], "tone": 3},
	]
	for w: Array in [[12, -56], [26, -44], [74, -78], [116, -48], [130, -36], [194, -118], [196, -96], [240, -40], [316, -70], [330, -58], [372, -30], [448, -50], [470, -36]]:
		block.append({"rect": [w[0], w[1], 3, 4], "tone": "sun 2"})
	return [{"do": block, "at": [0, 0], "times": room.x / 500 + 1, "by": [500, 0]}]


## The roofs across the canal: slates, chimneys, lit windows with their crosses, masts and ropes.
static func _roofs() -> Array:
	var house: Array = [
		{"shape": [[0, 200], [0, -46], [34, -74], [96, -74], [130, -46], [130, 200]], "tone": 2},
		{"line": [[0, -46], [34, -74], [96, -74], [130, -46]], "wide": [2.0, 2.0, 2.0, 2.0], "tones": [4]},
		{"rect": [44, -96, 12, 24], "tone": 2}, {"rect": [42, -98, 16, 4], "tone": 3},
		{"rect": [156, -40, 84, 240], "tone": 1}, {"rect": [152, -44, 92, 5], "tone": 3},
		{"rect": [200, -62, 9, 18], "tone": 1}, {"rect": [198, -64, 13, 3], "tone": 3},
		{"line": [[272, 40], [272, -110]], "wide": [2.0, 1.0], "tones": [1]}, {"line": [[258, -88], [288, -88]], "wide": [1.0, 1.0], "tones": [1]},
		{"line": [[272, -110], [318, -30]], "wide": [0.6, 0.6], "tones": [1]}, {"line": [[272, -108], [246, -40]], "wide": [0.6, 0.6], "tones": [1]},
		{"shape": [[300, 200], [300, -30], [330, -58], [360, -30], [360, 200]], "tone": 2},
		{"line": [[300, -30], [330, -58], [360, -30]], "wide": [2.0, 2.0, 2.0], "tones": [4]},
	]
	for w: Array in [[18, -34], [58, -34], [98, -34], [170, -26], [206, -26], [324, -34]]:
		house.append({"rect": [w[0], w[1], 12, 16], "tone": "sun 1"})
		house.append({"rect": [w[0] + 2, w[1] + 2, 8, 12], "tone": "sun 2"})
		house.append({"rect": [w[0] + 5, w[1], 2, 16], "tone": 1})
		house.append({"rect": [w[0], w[1] + 7, 12, 2], "tone": 1})
	return [{"do": house, "at": [0, 0], "times": room.x / 400 + 1, "by": [400, 0]},
		{"rect": [0, -10, room.x, 220], "tone": 1}, {"rect": [0, -10, room.x, 1], "tone": 4}]


## Under every l of ROOM a lamp, under every w a wet cloth. They swing when somebody lands or strikes near them.
static func _things() -> Array:
	var out: Array = []
	var map := ActMap.make(GameData.ROOM, TILE)
	for letter: String in ["l", "w"]:
		for at: Vector2 in map.spawns.get(letter, []):
			var plank := map.kind(int(at.x) / TILE, int(at.y) / TILE - 2) == ActMap.ONE_WAY
			out.append({"at": [at.x, at.y - TILE * (2 if plank else 1) + (4 if plank else 0)]}.merged({"kind": "lamp", "long": 46} if letter == "l"
				else {"kind": "cloth", "long": 60, "tones": ["cloth 2", "cloth 1", "cloth 3", "cloth 2", "cloth 1", "cloth 3", "cloth 2"]}))
	map.free()
	return out
