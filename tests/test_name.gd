extends TestKit
## The name of the game: the same on the title and on the app, and every big letter of it is drawn.


func run() -> void:
	for letter: String in GameData.WORDS.name:
		check(GameHud.LOGO.has(letter), "the title can draw '%s'" % letter)
	var title := "%s: %s" % [GameData.WORDS.name, GameData.WORDS.story]
	var app: String = ProjectSettings.get_setting("application/config/name")
	check(app.to_upper() == title, "the app is called as the title says: %s, %s" % [app, title])
