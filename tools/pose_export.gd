extends SceneTree
## Writes down the pose of every picture of a body, for the 3D painter (tools/render3d.py, which runs this itself):
##   godot --headless -s tools/pose_export.gd -- body=res://game/hero_body.gd out=/some/file.json
## "sheet" is what the sheet of the game needs beside its pictures (times, points, ways, steps, strides, the mark of the body), exactly as the kit
## writes it for a drawn body. "frames" are the poses in the same order: places of the joints in px from the feet, y down, the body looks right.


func _initialize() -> void:
	var o := {}
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	var body := DrwBody.open(o.body)
	var moves := body.moves()
	var poses := body.poses()
	var sheet: Dictionary = DrwBake.bake(body, {"paint": false}).json
	for key: String in ["clips", "palette", "image"]:
		sheet.erase(key)
	var frames := []
	var takes := {}
	for clip: String in moves.keys():
		takes[clip] = DrwTake.of(body, DrwMove.make(moves[clip], poses, moves))
	if o.body.get_file() == "hero_body.gd":
		load("res://game/hair.gd").hang(body, takes)
	for clip: String in moves.keys():
		var take: DrwTake = takes[clip]
		var spans := take.spans()
		for phase: String in spans:
			var from: int = spans[phase][0]
			for step in take.shown:
				if step >= from and step < from + int(spans[phase][1]):
					frames.append({"clip": clip, "phase": phase, "pose": _plain(take.stances[step])})
	var bones := {}
	for name: String in body.bones:
		bones[name] = _plain(body.bones[name])
	var file := FileAccess.open(o.out, FileAccess.WRITE)
	var density: float = GameData.HERO_HD if o.body.get_file() == "hero_body.gd" else GameData.HD
	file.store_string(JSON.stringify({"sheet": sheet, "bones": bones, "frames": frames, "size": GameData.SIZE, "hd": density}))
	quit()


## Vectors and packed arrays as lists, so that JSON can hold them.
func _plain(value: Variant) -> Variant:
	if value is Vector2:
		return [snappedf(value.x, 0.01), snappedf(value.y, 0.01)]
	if value is PackedVector2Array or value is Array:
		return Array(value).map(func(v: Variant) -> Variant: return _plain(v))
	if value is Dictionary:
		var out := {}
		for key: Variant in value:
			out[key] = _plain(value[key])
		return out
	if value is float:
		return snappedf(value, 0.001)
	return value
