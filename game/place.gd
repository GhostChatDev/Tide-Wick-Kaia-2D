extends RefCounted
## What lives in the clock hall: the light that falls on everybody, the lamps and weeds that hang and swing when somebody lands or strikes, and motes in
## the air. The painted hall itself (sunset, city, clock, windows) is tools/backdrop.py, shown by game/backdrop.gd.
## Bake it for the game, a second, then import. Again after a change here, of PICTURE or of ROOM in data.gd:
##   godot --headless -s kit/stage/tools/stage.gd -- place=res://game/place.gd out=res://art/place
##   godot --headless --import

const RAMPS: Dictionary = {
	"air": ["#3a3a5a", "#4a4a6a", "#5a5a7c", "#6a6a8c", "#7a7a9c", "#8a8abc", "#9aa0c2", "#c2c4d0", "#d8d4cc", "#f4e8c0"],      # painterly blue-grey stone
	"sun": ["#6a6ca8", "#8a8bc8", "#aab0cb", "#d8c8a0", "#ffeaa0", "#fff6d0"],                                                   # pale rainy light, and lamp light
	"cloth": ["#2a3a4a", "#3a4a5c", "#4a5a6e", "#5a6a7e", "#7a8a9c"]}                                                            # the weeds that hang
const TILE: int = GameData.TILE
const GROUND: int = 2 * TILE                 # so much of the picture lies under the feet

static var room := Vector2i(GameData.ROOM[0].length(), GameData.ROOM.size()) * TILE
static var floor_y: int = room.y - GameData.PICTURE.y          # y of the corner of the picture when the camera stands lowest


static func place() -> Dictionary:
	return {
		"size": [room.x, room.y], "picture": [GameData.PICTURE.x, GameData.PICTURE.y], "ramps": RAMPS,
		"light": {"pivot": [244, floor_y * 0.06 + 126 - 1600], "long": 1600.0, "turn": 3.0, "depth": 0.06, "rings": [900, 1400, 2000, 2600], "cell": [8, 4],
			"rays": [], "ray": [60, 300]},
		"layers": [
			{"name": "things", "depth": 1.0, "top": 6, "hang": _things()},
			{"name": "motes", "dust": 70, "to": room.y - GROUND},
			{"name": "heroes", "actors": true},
		]}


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
