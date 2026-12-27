extends TestKit
## Kaia's three light cuts keep the frames and cancels of docs/indigo/data/moves.json.
## The pack counts frames from 1, the game counts steps from 0: "from frame 8" is step 7.

const PAIRS: Dictionary = {"cut_1": "light_1", "cut_2": "light_2", "cut_3": "light_3"}

var held: int = 0


func run() -> void:
	GameMain.settings_file = "user://test_cuts.cfg"
	DirAccess.remove_absolute(GameMain.settings_file)
	var game: GameMain = load("res://game/main.tscn").instantiate()
	root.add_child(game)
	game.start()
	game.room.fight.on = false
	var hero: GameHero = game.room.hero
	hero.control = func() -> int: return held
	await frames(5)

	var pack: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://docs/indigo/data/moves.json"))
	for cut: String in PAIRS:
		var a: ActAttack = hero.feel.attacks[cut]
		for move: Dictionary in pack.moves:
			if move.id == PAIRS[cut]:
				var want := [int(move.startup), int(move.active), int(move.recovery)]
				var got := [a.startup, a.active, a.recovery]
				check(got == want, "%s: startup, active, recovery %s (pack %s)" % [cut, got, want])

	var one: ActAttack = hero.feel.attacks["cut_1"]
	var two: ActAttack = hero.feel.attacks["cut_2"]
	var three: ActAttack = hero.feel.attacks["cut_3"]
	for a: ActAttack in [one, two]:
		check(not a.allows("next", 6, false) and a.allows("next", 7, false), "%s: the next cut from frame 8" % a.name)
	for a: ActAttack in [one, two, three]:
		check(not a.allows("dash", a.length() - 1, false) and not a.allows("jump", a.length() - 1, false), "%s: no dash or jump out of a miss" % a.name)
	check(one.allows("dash", 4, true) and one.allows("jump", 4, true), "cut_1: dash or jump on a hit")
	check(two.allows("up", 4, true), "cut_2: the launcher on a hit")
	check(three.allows("up", 6, true) and three.allows("dash", 6, true), "cut_3: launcher or dash on a hit")

	# played: X pressed again and again, at nothing
	var started: Array = []
	hero.attacked.connect(func(n: String) -> void: started.append([n, Engine.get_physics_frames()]))
	for i in 60:
		held = ActInput.ATTACK if i % 4 < 2 else 0
		await physics_frame
		if started.size() == 3:
			break
	held = 0
	var names: Array = started.map(func(s: Array) -> String: return s[0])
	check(names == ["cut_1", "cut_2", "cut_3"], "three presses give three cuts: %s" % [names])
	if started.size() == 3:
		var gaps := [started[1][1] - started[0][1], started[2][1] - started[1][1]]
		check(gaps == [7, 7], "each next cut starts 7 steps after the one before: %s" % [gaps])
	DirAccess.remove_absolute(GameMain.settings_file)
