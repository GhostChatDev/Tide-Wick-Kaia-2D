extends TestKit
## A bot plays the fight with the buttons of a player, from the title to the last foe. Red after a change of numbers: the fight can not be won with a
## plain game any more. The line "the bot:" says how it went.

const NEEDS: Array[String] = ["attack", "parry", "dash", "last_light"]      # what winning must ask for (states or moves of Kaia)

var game: GameMain
var bot: GameBot


func run() -> void:
	GameMain.settings_file = "user://test_play.cfg"
	DirAccess.remove_absolute(GameMain.settings_file)
	game = load("res://game/main.tscn").instantiate()
	root.add_child(game)
	await frames(30)
	check(game.mode == GameMain.Mode.TITLE and game.room.hero.position == game.room.map.spawn("P"), "the title waits, Kaia behind it too")
	await tap("act_jump")
	check(game.mode == GameMain.Mode.PLAY and game.room.hero.on_floor, "jump starts the game, and only that")
	await frames(20)
	check(game.room.foes.is_empty() and game.mode == GameMain.Mode.PLAY, "the first wave waits a moment")

	SndBox.forget_counts()
	bot = GameBot.new(game.room)
	game.room.hero.control = bot.think
	for i in 60 * 120:
		await physics_frame
		if game.mode != GameMain.Mode.PLAY:
			break
	print("the bot: %.1f s, health %d of %d, wave %d, style %s, did %s" % [bot.steps / 60.0, game.room.hero.hp, game.room.hero.feel.max_hp, game.room.fight.wave, GameStyle.letter(game.room.style.best), bot.seen.keys()])
	check(game.room.hero.hp > 0, "the bot lives (if not: the foes are too strong for a plain player)")
	check(game.mode == GameMain.Mode.WON and bot.steps > 60 * 10, "it wins within two minutes, and not at once")
	for what in NEEDS:
		check(bot.seen.has(what), "winning used '%s'" % what)
	for sound: String in ["step", "swing", "hit", "die", "warn", "level_up"]:
		check(SndBox.count(sound) > 0, "heard: %s" % sound)

	await frames(30)
	await tap("act_jump")
	check(game.mode == GameMain.Mode.PLAY and game.room.hero.position.distance_to(game.room.map.spawn("P")) < 4.0 and game.room.foes.is_empty(), "jump starts it again from the beginning")
	DirAccess.remove_absolute(GameMain.settings_file)
