extends RefCounted
## What lives in the cave: the light that falls on everybody, the lamps and weeds that hang and swing when somebody lands or strikes, and motes in
## the air. The painted cave itself (sunset, drowned city, rocks, crystals) is tools/backdrop.py, shown by game/backdrop.gd.
## Bake it for the game, a second, then import. Again after a change here, of PICTURE or of ROOM in data.gd:
##   godot --headless -s kit/stage/tools/stage.gd -- place=res://game/place.gd out=res://art/place
##   godot --headless --import

const RAMPS: Dictionary = {
	"air": ["#0b0818", "#140e28", "#1e143a", "#2b1c4e", "#3a2662", "#4c3274", "#654284", "#8a5a90", "#c4849a", "#f4c4a8"],      # the rock of the walls; the light in the air
	"sun": ["#4a2440", "#8a3c44", "#cc6434", "#f89c3c", "#ffd05c", "#fff0b8"],                                                   # the sunset on everybody, and lamp light
	"cloth": ["#0a1c24", "#10333a", "#1a5254", "#2c7a6c", "#52a888"]}                                                            # the weeds that hang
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
