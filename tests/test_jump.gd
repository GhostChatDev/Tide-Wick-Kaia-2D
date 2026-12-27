extends TestKit
## Run and jump are what docs/indigo/data/feel.json asks for: measured by playing them, then held against the pack's numbers.

const PACK_HERO: float = 128.0         # px, the height the pack counts its distances for

var game: GameMain
var hero: GameHero
var held: int = 0
var pack: Dictionary = {}              # id -> value


func run() -> void:
	GameMain.settings_file = "user://test_jump.cfg"
	DirAccess.remove_absolute(GameMain.settings_file)
	for row: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://docs/indigo/data/feel.json")).feel:
		pack[row.id] = float(row.value)
	game = load("res://game/main.tscn").instantiate()
	root.add_child(game)
	await _run_and_stop()
	await _jumps()
	await _grace()
	DirAccess.remove_absolute(GameMain.settings_file)


## A new room without waves; Kaia where no platform is above her.
func _again() -> void:
	held = 0
	game.start()
	game.room.fight.on = false
	hero = game.room.hero
	hero.control = func() -> int: return held
	await frames(5)
	hero.place(hero.position - Vector2(230, 0))
	await frames(10)


## A distance of the pack as px for Kaia.
func _px(id: String) -> float:
	return pack[id] / PACK_HERO * hero.size.y


func _run_and_stop() -> void:
	await _again()
	var top: float = _px("run_speed") / 60.0
	held = ActInput.RIGHT
	var up := 0
	while up < 60 and hero.vel.x < top - 0.05:
		await frames(1)
		up += 1
	print("run %.2f px a step after %d steps (pack %.2f)" % [hero.vel.x, up, top])
	near(hero.vel.x, top, 0.05, "run speed, px a step")
	near(up / 60.0, pack.run_accel_time, 0.035, "seconds to run speed")
	held = 0
	var down := 0
	while down < 60 and absf(hero.vel.x) > 0.001:
		await frames(1)
		down += 1
	print("stops in %d steps" % down)
	near(down / 60.0, pack.run_stop_time, 0.035, "seconds to stop")


## Holds jump for `hold` steps; gives the height, the steps up and the steps down.
func _leap(hold: int) -> Dictionary:
	await _again()
	var from := hero.position.y
	var top := from
	var up := 0
	var down := 0
	held = ActInput.JUMP
	for i in 150:
		await frames(1)
		if i + 1 == hold:
			held = 0
		if hero.position.y < top:
			top = hero.position.y
			up = i + 1
		if i > 5 and hero.on_floor:
			down = i + 1 - up
			break
	held = 0
	return {"height": from - top, "up": up, "down": down}


func _jumps() -> void:
	var full := await _leap(150)
	print("jump %.1f px (pack %.1f), %d steps up, %d down" % [full.height, _px("jump_height"), full.up, full.down])
	near(full.height, _px("jump_height"), 3.0, "jump height, px")
	near(full.up / 60.0, pack.jump_apex_time, 0.035, "seconds to the top")
	check(full.down > 0 and full.down < full.up, "she falls faster than she rises")
	var tap_jump := await _leap(2)
	print("a tap: %.1f px" % tap_jump.height)
	check(tap_jump.height < full.height * 0.6, "a tap hops lower than a hold")
	await _again()
	var from := hero.position.y
	held = ActInput.JUMP
	await frames(24)
	held = 0
	await frames(1)
	var second := hero.position.y
	held = ActInput.JUMP
	var top := second
	for i in 60:
		await frames(1)
		top = minf(top, hero.position.y)
	held = 0
	print("double jump %.1f px (pack %.1f), %.1f in all" % [second - top, _px("double_jump_height"), from - top])
	near(second - top, _px("double_jump_height"), 4.0, "double jump, px")
	check(from - top > full.height * 1.4, "two jumps go well higher than one")


## Coyote time (a few steps on each side of it) and the jump buffer.
func _grace() -> void:
	for wait: int in [4, 10]:
		await _again()
		hero.position.y -= 150.0
		await frames(wait)
		held = ActInput.JUMP
		await frames(2)
		var first := hero.air_jumps == 1
		check(hero.vel.y < 0.0 and first == (wait == 4), "%d steps off the floor: first jump %s" % [wait, first])
	await _again()
	var floor_y := hero.position.y
	hero.position.y -= 150.0
	await frames(1)
	hero.air_jumps = 0
	for i in 60:
		if hero.position.y > floor_y - 60.0:
			break
		await frames(1)
	check(not hero.on_floor, "still in the air when jump is pressed")
	held = ActInput.JUMP
	var again := false
	for i in 14:
		await frames(1)
		again = again or hero.vel.y < 0.0
	check(again, "a jump pressed just before landing still jumps")
