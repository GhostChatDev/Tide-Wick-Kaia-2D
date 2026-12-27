extends TestKit
## Kaia as the player sees her (art/pixel/kaia_play, made by tools/pixel/make_play.py): the game wears that sheet, it is painted from today's code,
## every blow and shot has whole pictures, and she stands on the floor.

const PLAY: String = "res://art/pixel/kaia_play"
const PARTS: Array[String] = ["body.py", "figure.py", "moves.py", "play_moves.py", "make_play.py"]


func run() -> void:
	var raw: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PLAY + ".json"))
	_fresh(raw)
	_pictures(raw)
	_worn()


## Whoever changes the painter must paint again.
func _fresh(raw: Dictionary) -> void:
	var text := ""
	for part in PARTS:
		text += FileAccess.get_file_as_string("res://tools/pixel/" + part).replace("\r\n", "\n")
	check(text.md5_text().left(12) == raw.painter, "the sheet is painted from today's code (else: python3 tools/pixel/make_play.py, then import)")


func _pictures(raw: Dictionary) -> void:
	var sheet: Image = (load(PLAY + ".png") as Texture2D).get_image()
	check(maxi(sheet.get_width(), sheet.get_height()) <= 4096, "a phone can hold the sheet: %s" % sheet.get_size())
	var whole := Rect2i(Vector2i.ZERO, sheet.get_size())
	var faults: Array[String] = []
	for clip: String in raw.clips:
		for phase: String in raw.clips[clip]:
			for n: Array in raw.clips[clip][phase]:
				var box := Rect2i(int(n[0]), int(n[1]), int(n[2]), int(n[3]))
				if not whole.encloses(box) or sheet.get_region(box).get_used_rect().size != box.size:
					faults.append("%s %s" % [clip, phase])
	check(faults.is_empty(), "every picture is whole and in the sheet %s" % [faults])
	for clip: String in ["shoot", "shoot_up", "shoot_down", "shoot_air"]:
		check(raw.clips.has(clip) and raw.clips[clip].active.size() >= 3, "%s: flash, recoil and back" % clip)


func _worn() -> void:
	var hero := GameHero.new()
	root.add_child(hero)
	var skin := hero.skin as SprSkin
	check(skin != null and skin.sheet.texture.resource_path == PLAY + ".png", "the player wears the pixel art")
	check(is_equal_approx(skin.body.scale.x, 1.5), "one pixel of the art is 1.5 px of the game: %s" % skin.body.scale)
	var body := float(hero.size.y)
	var tall: float = -hero.look_points().head.y + hero.position.y
	check(tall > body * 0.6 and tall < body * 1.2, "her head is where the hit box ends: %.0f of %.0f px" % [tall, body])
	hero.queue_free()
