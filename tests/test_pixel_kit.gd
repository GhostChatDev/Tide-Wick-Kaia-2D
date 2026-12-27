extends TestKit
## The pixel art kit (tools/pixel/make_kit.py): Godot opens it, every move is there and plays, no picture is empty or cut off, loops loop.

const MOVES: Array[String] = ["idle", "walk", "run", "jump", "fall", "land", "slash_1", "slash_2", "slash_3", "dash", "parry", "shoot", "hurt", "defeat",
	"hip_shots", "kick", "gun_strike", "cut_and_shoot"]
const LOOPS: Array[String] = ["idle", "walk", "run", "fall"]


func run() -> void:
	var kit: SpriteFrames = load("res://art/pixel/kaia_frames.tres")
	check(kit != null, "the kit opens as SpriteFrames")
	if kit == null:
		return
	var sheet: Image = (load("res://art/pixel/kaia.png") as Texture2D).get_image()
	for move in MOVES:
		check(kit.has_animation(move), "%s is in the kit" % move)
		if not kit.has_animation(move):
			continue
		check(kit.get_animation_loop(move) == (move in LOOPS), "%s loops only when it should" % move)
		var faults: Array[String] = []
		for i in kit.get_frame_count(move):
			var cell := Rect2i((kit.get_frame_texture(move, i) as AtlasTexture).region)
			var used := sheet.get_region(cell).get_used_rect()
			if used.size.y < 30:
				faults.append("%d is empty" % i)
			elif used.position.x == 0 or used.position.y == 0 or used.end.x == cell.size.x or used.end.y == cell.size.y:
				faults.append("%d is cut off" % i)
		check(faults.is_empty() and kit.get_frame_count(move) >= 5, "%s: whole pictures %s" % [move, faults])
	await _plays(kit)


## In a scene the run goes on from picture to picture.
func _plays(kit: SpriteFrames) -> void:
	var kaia := AnimatedSprite2D.new()
	kaia.sprite_frames = kit
	root.add_child(kaia)
	kaia.play("run")
	var seen: Dictionary = {}
	for i in 90:
		await frames(1)
		seen[kaia.frame] = true
	check(seen.size() == kit.get_frame_count("run"), "every picture of the run is shown (%d)" % seen.size())
	kaia.queue_free()
