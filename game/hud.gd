class_name GameHud
extends Node2D
## Words, health, the drum, the style rank and menus. Only reads the game (main.gd).

const LINE: int = 20                   # px from one line of a menu to the next
## The letters of the title, drawn for it: the small font of the kit can not tell its W from an H when it is large.
const LOGO: Dictionary = {
	"T": ["#######", "#######", "..###..", "..###..", "..###..", "..###..", "..###..", "..###..", "..###.."],
	"I": ["#####", "#####", ".###.", ".###.", ".###.", ".###.", ".###.", "#####", "#####"],
	"D": ["#####..", "######.", "##..###", "##...##", "##...##", "##...##", "##..###", "######.", "#####.."],
	"E": ["#######", "#######", "##.....", "##.....", "#####..", "##.....", "##.....", "#######", "#######"],
	"W": ["##...##", "##...##", "##...##", "##.#.##", "##.#.##", "##.#.##", "#######", "###.###", "##...##"],
	"C": [".#####.", "#######", "##...##", "##.....", "##.....", "##.....", "##...##", "#######", ".#####."],
	"K": ["##...##", "##..##.", "##.##..", "####...", "###....", "####...", "##.##..", "##..##.", "##...##"],
}

var game: GameMain


func _draw() -> void:
	var col := GameData.COLOURS
	var picture := get_viewport_rect().size
	var middle := (picture * 0.5).floor()
	match game.mode:
		GameMain.Mode.TITLE:
			draw_rect(Rect2(0, 36, picture.x, 96), Color(col.line, 0.72))
			_logo(Vector2(middle.x, 42), GameData.WORDS.name, 3, col)
			ActText.write(self, Vector2(middle.x, 80), GameData.WORDS.story, col.soft, true)
			_big(Vector2(middle.x, 94), game.word("begin"), 2.0, col.gold if game.clock / 30 % 2 == 0 else col.ink)
			ActText.write(self, Vector2(middle.x, 120), game.word("keys"), col.soft, true)
			return
		GameMain.Mode.WON:
			var t := "%d.%d S   STYLE %s" % [game.clock / 60, game.clock % 60 / 6, GameStyle.letter(game.room.style.best)]
			_words(GameData.WORDS.won, "%s   %s" % [t, game.word("again")], col.gold)
		GameMain.Mode.LOST: _words(GameData.WORDS.lost, (game.room.tells() + "    " + game.word("again")).strip_edges(), col.danger)
		GameMain.Mode.PAUSE:
			draw_rect(menu_box(), Color(col.line, 0.92))
			for i in game.menu.size():
				var word := game.menu_word(i)
				_big(Vector2(middle.x, menu_box().position.y + 14 + i * LINE), "> %s <" % word if i == game.menu_at else word, 2.0, col.gold if i == game.menu_at else col.ink)
	_health(col)
	_drum(col, game.room.hero.gun)
	var wave := game.room.tells()
	if wave != "":
		draw_rect(Rect2(middle.x - ActText.width(wave) * 0.5 - 4.0, 5, ActText.width(wave) + 8.0, 13), Color(col.line, 0.75))
		_big(Vector2(middle.x, 8), wave, 1.0, col.ink)
	_rank(col, picture)
	if game.mode == GameMain.Mode.PLAY and game.room.hero.broken_foe != null:
		_big(Vector2(middle.x, 48), GameData.WORDS.last_light, 3.0, Color.WHITE if game.clock / 6 % 2 == 0 else col.gold)


## The name in big letters: a dark edge, white above and gold below, like lamp light on it.
func _logo(at: Vector2, text: String, k: int, col: Dictionary) -> void:
	var wide := 0
	for letter in text:
		wide += LOGO[letter][0].length() + 1
	for turn in 2:
		var x := at.x - (wide - 1) * k * 0.5
		for letter in text:
			var rows: Array = LOGO[letter]
			for y in rows.size():
				for i in rows[y].length():
					if rows[y][i] != "#":
						continue
					var p := Rect2(x + i * k, at.y + y * k, k, k).abs()
					if turn == 0:
						draw_rect(p.grow(2.0), col.line)
					else:
						draw_rect(p, col.ink if y < 4 else (col.light if y < 6 else col.gold))
			x += (rows[0].length() + 1) * k


## A rounded, gold-trimmed panel in the painterly reference style.
func _panel(at: Vector2, size: Vector2, fill: Color, trim: Color) -> void:
	var r := 5.0
	draw_rect(Rect2(at + Vector2(1, 1), size), fill)
	draw_circle(at + Vector2(r, r), r, fill)
	draw_circle(at + Vector2(size.x - r, r), r, fill)
	draw_circle(at + Vector2(r, size.y - r), r, fill)
	draw_circle(at + Vector2(size.x - r, size.y - r), r, fill)
	draw_rect(Rect2(at.x + r, at.y, size.x - 2.0 * r, 2.0), trim)
	draw_rect(Rect2(at.x + r, at.y + size.y - 2.0, size.x - 2.0 * r, 2.0), trim)
	draw_rect(Rect2(at.x, at.y + r, 2.0, size.y - 2.0 * r), trim)
	draw_rect(Rect2(at.x + size.x - 2.0, at.y + r, 2.0, size.y - 2.0 * r), trim)


func _health(col: Dictionary) -> void:
	var hero := game.room.hero
	var wide := hero.feel.max_hp * 8 + 2
	_panel(Vector2(6, 6), Vector2(wide + 4, 18), Color(0.10, 0.11, 0.22, 0.82), col.gold)
	draw_rect(Rect2(10, 10, wide, 9), col.line)
	draw_rect(Rect2(10, 10, hero.hp * 8, 7), col.health if hero.hp > 3 or game.clock / 8 % 2 == 0 else col.danger)
	for i in range(1, hero.feel.max_hp):
		draw_rect(Rect2(10 + i * 8 - 1, 10, 1, 7), col.line)
	_big(Vector2(12 + wide * 0.5, 13), str(hero.hp), 1.0, Color.WHITE)


## Six lamp-glass rounds; while the drum is open a bar with the glint on it.
func _drum(col: Dictionary, gun: GameGun) -> void:
	_panel(Vector2(6, 26), Vector2(int(gun.data.rounds) * 9 + 10, 12), Color(0.10, 0.11, 0.22, 0.82), col.gold)
	for i in int(gun.data.rounds):
		var at := Vector2(12 + i * 9, 27)
		draw_circle(at, 4.0, col.line)
		draw_circle(at, 3.0, col.gold if i < gun.rounds else Color(col.soft, 0.25))
		if i < gun.rounds:
			draw_rect(Rect2(at - Vector2(1, 2), Vector2(1, 1)), Color.WHITE)
	if gun.reloading():
		var wide := 52.0
		var n := float(gun.data.reload_steps)
		draw_rect(Rect2(9, 34, wide + 2, 6), col.line)
		draw_rect(Rect2(10 + wide * float(gun.data.glint_from) / n, 35, wide * float(int(gun.data.glint_to) - int(gun.data.glint_from)) / n, 4),
			Color.WHITE if gun.glint() and game.clock / 3 % 2 == 0 else Color(col.gold, 0.35 if gun.missed else 0.8))
		draw_rect(Rect2(10 + roundf(wide * gun.progress()) - 1.0, 34, 2, 6), col.ink)


func _rank(col: Dictionary, picture: Vector2) -> void:
	var style := game.room.style
	if style.points < float(GameData.STYLE.ranks.C) * 0.3 and game.room.hero.combo_left <= 0:
		return
	var rank := style.rank()
	var colour: Color = col.gold if rank in ["A", "S"] else col.ink
	draw_rect(Rect2(picture.x - 48, 32, 48, 52), Color(col.line, 0.72))        # the sunset behind is bright
	_big(Vector2(picture.x - 24, 36), rank, 4.0 if rank == "S" else 3.0, colour)
	draw_rect(Rect2(picture.x - 44, 64, 40, 3), col.line)
	draw_rect(Rect2(picture.x - 44, 64, 40.0 * clampf(style.points / float(GameData.STYLE.most), 0.0, 1.0), 2), colour)
	if game.room.hero.combo_left > 0 and game.room.hero.combo > 1:
		_big(Vector2(picture.x - 24, 72), "%d HITS" % game.room.hero.combo, 1.0, col.soft)


func menu_box() -> Rect2:
	var size := Vector2(240, 24 + LINE * game.menu.size())
	return Rect2(((get_viewport_rect().size - size) * 0.5).floor(), size)


func _words(big: String, small: String, colour: Color) -> void:
	var picture := get_viewport_rect().size
	draw_rect(Rect2(0, 36, picture.x, 76), Color(GameData.COLOURS.line, 0.75))
	_big(Vector2(picture.x * 0.5, 46), big, 4.0, colour)
	_big(Vector2(picture.x * 0.5, 88), small, 2.0, GameData.COLOURS.ink)


func _big(at: Vector2, text: String, k: float, colour: Color) -> void:
	k = minf(k, maxf(floorf((get_viewport_rect().size.x - 20.0) / maxf(ActText.width(text), 1.0)), 1.0))
	draw_set_transform(at, 0.0, Vector2(k, k))
	ActText.write(self, Vector2.ZERO, text, colour, true)
	draw_set_transform(Vector2.ZERO)
