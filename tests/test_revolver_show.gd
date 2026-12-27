extends TestKit
## What one sees of the revolver in the running game: out of the holster, the shot, the kick, back into the holster. And that showing it costs no time.

var game: GameMain
var hero: GameHero
var held: int = 0


func run() -> void:
	GameMain.settings_file = "user://test_revolver.cfg"
	DirAccess.remove_absolute(GameMain.settings_file)
	game = load("res://game/main.tscn").instantiate()
	root.add_child(game)
	await _again()
	await _press(ActInput.SHOOT)
	check(ActShots.current.list.size() == 1, "the bullet leaves at once, drawing does not delay it")
	var seen := await _seen(50)
	check(seen == ["shoot_first", "holster", "idle"], "drawn, fired, put away, guard: %s" % [seen])
	await _again()
	await _press(ActInput.SHOOT)
	await frames(14)
	await _press(ActInput.SHOOT)
	check(hero.state().clip == "shoot", "a second shot does not draw again: %s" % hero.state().clip)
	await frames(16)
	check(hero.state().clip == "holster", "she is putting it away: %s" % hero.state().clip)
	await _press(ActInput.ATTACK)
	check(hero.st == "attack" and hero.state().clip == "sword_1", "and a cut breaks into that at once: %s" % hero.state().clip)
	DirAccess.remove_absolute(GameMain.settings_file)


## A new room without waves; the buttons in `held`.
func _again() -> void:
	held = 0
	game.start()
	game.room.fight.on = false
	hero = game.room.hero
	hero.control = func() -> int: return held
	await frames(5)


func _press(bits: int) -> void:
	held = bits
	await frames(2)
	held = 0


## The clips she shows in the next n steps, each once in a row.
func _seen(n: int) -> Array[String]:
	var out: Array[String] = []
	for i in n:
		var clip: String = hero.state().clip
		if out.is_empty() or out[-1] != clip:
			out.append(clip)
		await physics_frame
	return out
