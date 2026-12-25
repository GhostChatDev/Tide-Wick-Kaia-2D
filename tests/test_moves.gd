extends TestKit
## Kaia's moves, each by its rule, without a screen: the blade, the revolver, the parry and the dodge.

var game: GameMain
var room: GameRoom
var hero: GameHero
var held: int = 0


func run() -> void:
	GameMain.settings_file = "user://test_moves.cfg"
	DirAccess.remove_absolute(GameMain.settings_file)
	game = load("res://game/main.tscn").instantiate()
	root.add_child(game)
	await _blade()
	await _drum_rules()
	await _gun()
	await _parry()
	await _dodge()
	DirAccess.remove_absolute(GameMain.settings_file)


## A new room without waves; Kaia in the middle of it, the buttons in `held`.
func _again() -> void:
	held = 0
	game.start()
	room = game.room
	room.fight.on = false
	hero = room.hero
	hero.control = func() -> int: return held
	await frames(5)


## A foe that only stands there, so many px in front of her.
func _straw(far: float, which: String = "watch") -> GameFoe:
	var f := room.add_foe(hero.position + Vector2(far * hero.facing, 0), which)
	f.rest_left = 100000
	f.data.speed = 0.0
	f.data.sight = 0
	await frames(3)
	return f


func _press(bits: int, steps: int = 2) -> void:
	held = bits
	await frames(steps)
	held = 0


func _until(what: Callable, most: int = 200) -> bool:
	for i in most:
		if what.call():
			return true
		await physics_frame
	return false


func _blade() -> void:
	await _again()
	var feel := hero.feel
	var weights: Array = feel.chain.map(func(n: String) -> int: return feel.attacks[n].weight)
	check(weights == [1, 2, 3], "three cuts that climb in weight: %s" % [weights])
	check(feel.chain.size() == 3 and feel.air_chain.size() == 3, "three on the ground, three in the air")
	check((feel.chain + feel.air_chain + ["lift", "drop", "final"]).all(func(n: String) -> bool: return feel.attacks[n].cuts_shots), "every cut slices bullets")
	# a bullet in the way of a cut is gone, and does nothing
	var hp := hero.hp
	ActShots.current.fire(ActBox.FOE, hero.position + Vector2(100, -40), Vector2(-4, 0), {"damage": 2})
	await frames(8)
	await _press(ActInput.ATTACK)
	await frames(30)
	check(ActShots.current.list.is_empty() and hero.hp == hp, "a cut slices a bullet out of the air")
	await _again()
	var foe: GameFoe = await _straw(70.0)
	await _press(ActInput.UP | ActInput.ATTACK)
	check(await _until(func() -> bool: return foe.st == "fly"), "up and cut lifts the foe off its feet")
	held = ActInput.JUMP
	check(await _until(func() -> bool: return not hero.on_floor, 40), "holding jump goes up behind it")
	held = 0
	var airs: Array[String] = []
	hero.attacked.connect(func(n: String) -> void: airs.append(n))
	for i in 90:
		held = ActInput.ATTACK if i % 8 < 2 else 0
		await physics_frame
		if hero.on_floor:
			break
	held = 0
	check("air_1" in airs and "air_2" in airs, "cuts follow in the air: %s" % [airs])
	await _again()
	held = ActInput.JUMP
	await frames(16)
	held = ActInput.DOWN | ActInput.ATTACK | ActInput.JUMP
	await frames(3)
	check(hero.attack != null and hero.attack.name == "drop", "down and cut in the air drops")
	held = 0
	await frames(60)
	await _press(ActInput.DOWN | ActInput.ATTACK, 3)
	check(hero.attack != null and hero.attack.name == "final", "down and cut on the floor is the finisher")


func _drum_rules() -> void:
	var gun := GameGun.new(GameData.GUN)
	check(gun.rounds == 6, "six rounds")
	for i in 6:
		gun.spend()
	check(gun.rounds == 0 and gun.reloading() and not gun.spend(), "empty: the drum opens, no shot")
	for i in int(GameData.GUN.glint_from) - 1:
		gun.step(false)
	check(not gun.glint() and not gun.tap_reload() and gun.missed, "a press before the glint does not count")
	for i in 2:
		gun.step(false)
	check(not gun.glint(), "and there is no second try in this reload")
	for i in 60:
		gun.step(false)
	check(gun.rounds == 6 and not gun.reloading(), "the reload ends by itself")
	gun.spend()
	gun.start_reload()
	for i in int(GameData.GUN.glint_from) + 2:
		gun.step(false)
	check(gun.glint() and gun.tap_reload() and gun.rounds == 6, "a press on the glint fills the drum at once")
	for i in int(GameData.GUN.charge) + 1:
		gun.step(true)
	check(gun.step(false), "held and let go: the charged shot")
	check(not gun.step(false), "only once")


func _gun() -> void:
	await _again()
	await _press(ActInput.SHOOT)
	check(hero.gun.rounds == 5 and ActShots.current.list.size() == 1, "one press, one round, one shot")
	await frames(20)
	await _press(ActInput.UP | ActInput.SHOOT)
	check(ActShots.current.list.any(func(s: Dictionary) -> bool: return s.v.y < 0.0 and absf(s.v.x) < 0.1), "up and shoot goes straight up")
	await frames(20)
	await _press(ActInput.UP | ActInput.RIGHT | ActInput.SHOOT)
	check(ActShots.current.list.any(func(s: Dictionary) -> bool: return s.v.y < -5.0 and s.v.x > 5.0), "and on the slant: eight ways")
	await _again()
	# a shot between two cuts: the chain goes on
	var began: Array[String] = []
	hero.attacked.connect(func(n: String) -> void: began.append(n))
	await _press(ActInput.ATTACK)
	await frames(8)
	await _press(ActInput.SHOOT)
	check(hero.gun.rounds == 5 and hero.st == "stand", "a shot breaks into the cut")
	await frames(6)
	await _press(ActInput.ATTACK)
	await frames(4)
	check(began == ["cut_1", "cut_2"], "and the next cut is the second one: %s" % [began])
	await _again()
	hero.place(hero.position - Vector2(230, 0))          # no platform above her there
	held = ActInput.JUMP
	await frames(20)
	held = 0
	await frames(4)
	check(not hero.on_floor and hero.vel.y > 0.0, "she falls")
	await _press(ActInput.SHOOT)
	check(hero.vel.y < 0.0, "a shot in the air keeps her up")
	await _again()
	var foe: GameFoe = await _straw(160.0)
	held = ActInput.SHOOT
	await frames(int(GameData.GUN.charge) + 4)
	held = 0
	check(await _until(func() -> bool: return foe.posture.value >= float(GameData.POSTURE.from.bell_charged), 60), "a charged shot fills much of the posture bar: %.0f" % foe.posture.value)
	check(foe.marked(), "and marks the foe")


func _parry() -> void:
	await _again()
	var foe: GameFoe = await _straw(80.0)
	var blow := {"damage": 2, "dir": -1, "from": foe, "kind": "blow"}
	await _press(ActInput.SPECIAL, 1)
	await frames(int(hero.feel.parry) - 3)
	var hp := hero.hp
	check(hero.st == "parry" and hero.take(blow) == "parry" and hero.hp == hp, "a blow inside the window is turned")
	check(foe.posture.value >= float(GameData.POSTURE.from.parry) and foe.marked(), "the foe's bar fills and Wick marks it: %.0f" % foe.posture.value)
	check(hero.take(blow) == "parry", "a good parry has a new window: the next one is turned too")
	await _again()
	foe = await _straw(80.0)
	blow.from = foe
	await _press(ActInput.SPECIAL, 1)
	await frames(int(hero.feel.parry) + 1)
	hp = hero.hp
	check(hero.take(blow) == "hit" and hero.hp == hp - 2, "after %d steps the window is shut" % hero.feel.parry)
	await _again()
	await _press(ActInput.SPECIAL, 1)
	hp = hero.hp
	check(hero.take({"damage": 3, "dir": -1, "kind": "blow", "pierces_guard": true}) == "hit" and hero.hp == hp - 3, "the red blow goes through a parry")
	await _again()
	await _press(ActInput.SPECIAL, 1)
	await frames(int(hero.feel.parry) + 2)
	await _press(ActInput.SPECIAL, 1)
	check(hero.st == "parry" and hero.t > hero.feel.parry, "a missed parry can not be pressed again before it is over")
	await _again()
	held = ActInput.JUMP
	await frames(20)
	held = 0
	await _press(ActInput.SPECIAL, 1)
	check(hero.st == "parry" and not hero.on_floor, "she parries in the air too")
	await _again()
	foe = await _straw(150.0, "lamp")
	hp = hero.hp
	ActShots.current.fire(ActBox.FOE, hero.position + Vector2(90, -40), Vector2(-4.2, 0), {"damage": 2, "owner": foe})
	await frames(14)
	await _press(ActInput.SPECIAL, 1)
	await frames(6)
	check(hero.hp == hp and ActShots.current.list.any(func(s: Dictionary) -> bool: return s.team == ActBox.HERO and s.v.x > 0.0), "a parried bullet flies back")
	check(await _until(func() -> bool: return foe.posture.value > 0.0 or foe.st == "broken", 60), "and fills the bar of who fired it")


func _dodge() -> void:
	await _again()
	var foe: GameFoe = await _straw(90.0)
	var perfect: Array = []
	hero.dodged_perfectly.connect(func(from: Node) -> void: perfect.append(from))
	var canvas := room.camera.get_viewport().canvas_transform
	await _press(ActInput.DASH, 3)
	check(hero.st == "dash", "dodge")
	var hp := hero.hp
	check(hero.take({"damage": 2, "dir": -1, "from": foe, "kind": "blow", "pierces_guard": true}) == "miss" and hero.hp == hp, "safe for a moment, also from the red blow")
	check(perfect == [foe] and foe.marked(), "that was a perfect dodge: Wick marks who struck")
	hero.take({"damage": 2, "dir": -1, "from": foe, "kind": "blow"})
	check(perfect.size() == 1, "counted once")
	await frames(2)
	check(room.view3d.amount > 0.0, "the 3D view comes")
	await frames(int(GameData.DODGE["in"]))
	var now := room.camera.get_viewport().canvas_transform
	check(now.get_scale().x > 1.05 and absf(rad_to_deg(now.get_rotation())) > 1.5, "closer and tilted: zoom %.2f, %.1f degrees" % [now.get_scale().x, rad_to_deg(now.get_rotation())])
	await frames(90)
	check(room.view3d.amount == 0.0 and absf(room.camera.get_viewport().canvas_transform.get_rotation()) < 0.001, "and goes again")
	check(canvas.get_scale().is_equal_approx(Vector2.ONE), "before it the picture was plain")
	await _again()
	ActJuice.calm = true
	await _press(ActInput.DASH, 3)
	await frames(10)
	check(room.view3d.amount == 0.0, "with less motion there is no 3D view")
	ActJuice.calm = false
