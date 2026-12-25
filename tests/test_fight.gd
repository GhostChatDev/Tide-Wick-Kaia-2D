extends TestKit
## The fight, each rule without a screen: the posture bar, Last Light, Wick's marks, how many attack at once, a foe that shrugs off mashing, style.

var game: GameMain
var room: GameRoom
var hero: GameHero
var held: int = 0


func run() -> void:
	GameMain.settings_file = "user://test_fight.cfg"
	DirAccess.remove_absolute(GameMain.settings_file)
	_bar()
	_ranks()
	game = load("res://game/main.tscn").instantiate()
	root.add_child(game)
	await _last_light()
	await _mashing()
	await _crowd()
	DirAccess.remove_absolute(GameMain.settings_file)


func _again() -> void:
	held = 0
	game.start()
	room = game.room
	room.fight.on = false
	hero = room.hero
	hero.control = func() -> int: return held
	await frames(5)


func _bar() -> void:
	var p := GamePosture.new(100.0)
	check(not p.add(40.0) and p.value == 40.0, "the bar fills")
	for i in int(GameData.POSTURE.drain_wait):
		p.step()
	check(p.value == 40.0, "it waits 3 seconds")
	for i in 30:
		p.step()
	check(p.value < 40.0, "then it drains")
	check(p.add(100.0) and p.is_broken() and not p.add(10.0), "full: broken")
	var up := false
	for i in int(GameData.POSTURE.broken_steps):
		up = p.step() or up
	check(up and not p.is_broken() and p.value == 0.0, "it gets up again with an empty bar")


func _ranks() -> void:
	var mash := GameStyle.new()
	for i in 60:
		mash.score(["cut_1", "cut_2", "cut_3"][i % 3])
		for j in 12:
			mash.step()
	check(GameStyle.letter(mash.best) in ["D", "C"], "one button over and over ranks low: %s (%.0f)" % [GameStyle.letter(mash.best), mash.best])
	var mix := GameStyle.new()
	for move: String in ["cut_1", "cut_2", "bell", "cut_3", "lift", "air_1", "air_2", "bell", "air_3", "parry", "bell_charged", "drop", "dodge", "final", "reflect"]:
		mix.score(move, move.begins_with("air"))
		for j in 12:
			mix.step()
	check(GameStyle.letter(mix.best) in ["A", "S"], "mixing blade, revolver and air ranks high: %s (%.0f)" % [GameStyle.letter(mix.best), mix.best])
	var before := mix.points
	mix.hurt()
	check(mix.points < before, "being hurt costs")


func _last_light() -> void:
	await _again()
	var foe := room.add_foe(hero.position + Vector2(90, 0), "watch")
	foe.rest_left = 100000
	await frames(3)
	check(hero.broken_foe == null and hero.armed == "", "no Last Light while it stands")
	foe.mark()
	foe.fill(40.0)
	near(foe.posture.value, 40.0 * float(GameData.WICK.posture_times), 0.01, "a marked one fills faster")
	foe.fill(1000.0)
	check(foe.st == "broken", "a full bar breaks it")
	await frames(20)
	check(hero.broken_foe == foe and hero.armed == "last_light", "now one press is Last Light")
	foe.take({"damage": 1, "dir": 1, "name": "cut_1", "launch": 9.0, "knock": 5.0})
	check(foe.st == "broken", "cuts do not move a broken one")
	held = ActInput.ATTACK
	await frames(3)
	held = 0
	check(hero.attack != null and hero.attack.name == "last_light", "CUT does it")
	check(hero.take({"damage": 9, "dir": -1, "kind": "blow"}) == "miss" and hero.hp == hero.feel.max_hp, "nothing takes the moment from her")
	for i in 120:
		await physics_frame
		if not is_instance_valid(foe) or foe.st == "dead":
			break
	check(not is_instance_valid(foe) or foe.st == "dead", "and it ends the foe")
	await _again()
	foe = room.add_foe(hero.position + Vector2(90, 0), "watch")
	foe.rest_left = 100000
	foe.fill(1000.0)
	await frames(20)
	held = ActInput.AIM
	await frames(3)
	held = 0
	check(hero.attack != null and hero.attack.name == "last_light", "its own button (LIGHT) does it too")


## CUT pressed again and again against a Watchman that is free to attack: she gets hit.
func _mashing() -> void:
	await _again()
	var foe := room.add_foe(hero.position + Vector2(80, 0), "watch")
	foe.rest_left = 20
	var hp := hero.hp
	for i in 60 * 6:
		held = ActInput.ATTACK if i % 8 < 2 else 0
		await physics_frame
		if hero.hp < hp:
			break
	check(hero.hp < hp, "mashing CUT alone gets her hit")


func _crowd() -> void:
	await _again()
	for i in 4:
		var f := room.add_foe(hero.position + Vector2(70 + i * 12, 0), "watch")
		f.rest_left = 0
	hero.god = true
	var most := 0
	for i in 60 * 8:
		await physics_frame
		most = maxi(most, GameFoe.attacking())
	check(most >= 1 and most <= GameData.ATTACKERS, "at most %d wind up or strike at once: %d" % [GameData.ATTACKERS, most])
	hero.god = false
