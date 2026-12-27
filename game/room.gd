class_name GameRoom
extends Node2D
## The room from GameData.ROOM: walls, Kaia, the fight (fight.gd) and what a fight feels like: style, slow motion, the dodge view. Behind it stands
## the place (place.gd, baked into art/place): one light that also falls on Kaia, foes and walls, and lamps, cloth, rain and water that answer blows.

var place := StgRoom.open(GameData.PLACE)
var map: ActMap
var hero: GameHero
var camera: ActCamera
var foes: Array[GameFoe] = []
var fight: GameFight
var style := GameStyle.new()
var view3d: GameDodgeView
var backdrop: GameBackdrop
var front := Node2D.new()             # before the walls
var clock: int = 0
var teaches: bool = false             # shows the buttons of HINTS: while somebody plays
var _learned: Dictionary = {}          # letters of HINTS that she has done
var _shown: String = ""                # the one over her head
var _shot_parts: Array[String] = []


func _init() -> void:
	map = ActMap.make(GameData.ROOM, GameData.TILE)
	map.colours.merge({"wood": place.colour(8), "spike": place.colour(7)}, true)
	map.painter = _tile
	hero = _who()
	camera = ActCamera.new()
	backdrop = GameBackdrop.new(camera)
	add_child(backdrop)
	add_child(place)
	add_child(map)
	add_child(front)
	var juice := ActJuice.new()
	juice.numbers = false
	for n: Node in [hero, ActShots.new(), juice, camera]:
		add_child(n)
	add_child(GameWick.new(hero))
	fight = GameFight.new(self)
	add_child(fight)
	var floor_line := float(map.rows * GameData.TILE - 2 * GameData.TILE)
	add_child(GameDrips.new(camera, floor_line))
	add_child(GameWater.new(camera, floor_line))
	add_child(GameRain.new(camera))
	view3d = GameDodgeView.new(camera, backdrop)
	add_child(view3d)


func _ready() -> void:
	ActStep.reset()
	hero.place(map.spawn("P"))
	camera.follow(hero)
	for who: String in GameData.FOES:
		GameFoe.sheet(GameData.FOES[who].body)
	for who: Node2D in [hero] + map.get_children().filter(func(n: Node) -> bool: return not n is StaticBody2D):      # of the map what is seen
		place.light_on(who)
	FxFeel.of(hero).lit.connect(place.answer)              # a great blow: light runs over the stones
	hero.moved.connect(_felt)
	hero.dashed.connect(func(_kind: String) -> void: view3d.start(hero.dash_dir, hero.dash_len))
	hero.dodged_perfectly.connect(_perfect_dodge)
	hero.deflected.connect(_deflect)
	hero.connected_hit.connect(_scored)
	hero.was_hurt.connect(func(_damage: int) -> void: style.hurt())


## Another kind of game may bring a hero with rules of her own.
func _who() -> GameHero:
	return GameHero.new()


## A foe in the room, behind Kaia, in the light of the place.
func add_foe(at: Vector2, which: String = "watch") -> GameFoe:
	var f := GameFoe.make_at(at, which)
	add_child(f)
	move_child(f, hero.get_index())
	f.place(at)
	f.st = "move"
	place.light_on(f)
	foes.append(f)
	return f


## What the corner of the picture says about the fight.
func tells() -> String:
	return "TIDE %d/%d" % [fight.wave, GameData.WAVES.size()] if fight.wave > 0 else ""        # not "WAVE": the kit's W looks like an H


func foes_left() -> int:
	return foes.filter(func(f: Variant) -> bool: return is_instance_valid(f) and f.st != "dead").size()


func _physics_process(_delta: float) -> void:
	clock += 1
	if ActStep.running():
		style.step()
	_teach()


## Every other blow and every landing: lamps and cloth swing, dust flies, a ring on the wet ground.
func _felt(what: String, how: Dictionary) -> void:
	if what == "hit" or (what == "land" and how.weight >= 2) or what == "shot":
		place.answer(how.get("at", hero.position), 0.45 if what == "hit" else 0.3)


## A good parry: a blow fills its posture at once; a bullet goes back and does it there.
func _deflect(from: Node, hit: Dictionary) -> void:
	style.score("parry" if hit.get("kind", "") != "shot" else "reflect", not hero.on_floor)
	if from is GameFoe and hit.get("kind", "") != "shot":
		(from as GameFoe).parried_by()
	ActJuice.burst(hit.get("at", hero.middle()), 12, Color.WHITE)


## A dodge that would have been a hit: time slows, Wick marks who struck.
func _perfect_dodge(from: Node) -> void:
	ActStep.slow(GameData.DODGE.slow_steps, GameData.DODGE.slow_speed)
	style.score("dodge")
	if from is GameFoe:
		(from as GameFoe).mark()
	ActJuice.burst(hero.middle(), 10, GameData.COLOURS.wick)
	SndBox.play("catch", hero.position, 0.0)


## A blow or shot that hit: the style meter. Last Light: slow motion and a look at it.
func _scored(move: String, result: String) -> void:
	if result != "hit":
		return
	style.score(move, not hero.on_floor)
	if move == "last_light":
		ActStep.slow(GameData.LAST_LIGHT.slow_steps, GameData.LAST_LIGHT.slow_speed)
		ActJuice.flash(0.45, GameData.COLOURS.light)
		camera.compose(hero.middle() + Vector2(hero.facing * 40, 0), Vector2(0.5, 0.56), 8)
		get_tree().create_timer(0.9, false, true).timeout.connect(func() -> void: camera.let_go(24))


## The buttons of GameData.HINTS over her head, those of the nearest letter that she has not done yet.
func _teach() -> void:
	var now := [hero.st, hero.state().clip, hero.attack.name if hero.attack != null else ""]
	var nearest := GameData.TILE * 7.0
	var next := ""
	for letter: String in GameData.HINTS:
		_learned[letter] = _learned.get(letter, false) or GameData.HINTS[letter].until in now
		var far := hero.position.distance_to(map.spawn(letter))
		if teaches and not _learned[letter] and far < nearest:
			nearest = far
			next = letter
	if next != _shown:
		_shown = next
		if next != "":
			ActHint.over(hero, GameData.HINTS[next].press, func() -> bool: return _shown != next, GameData.HINTS[next].get("wait", 0))


## A ledge is a stone balcony: a pale lip, a moulding under it, and a brass bracket at each end.
func _plank(canvas: Node2D, m: ActMap, cell: Vector2i, at: Vector2) -> void:
	var t := float(m.tile)
	canvas.draw_rect(Rect2(at, Vector2(t, 12)), place.colour(0))
	canvas.draw_rect(Rect2(at, Vector2(t, 4)), place.colour(5))
	canvas.draw_rect(Rect2(at, Vector2(t, 1)), place.colour(8))
	canvas.draw_rect(Rect2(at + Vector2(0, 5), Vector2(t, 4)), place.colour(3))
	canvas.draw_rect(Rect2(at + Vector2(0, 5), Vector2(t, 1)), place.colour(4))
	for i in 3:                                             # little teeth under the moulding
		canvas.draw_rect(Rect2(at + Vector2(2 + i * 8, 10), Vector2(4, 2)), place.colour(3))
	for side: int in [-1, 1]:
		if m.kind(cell.x + side, cell.y) != ActMap.ONE_WAY:
			var x := at.x + (3.0 if side < 0 else t - 6.0)
			canvas.draw_rect(Rect2(x, at.y + 12, 3, 11), Color("#7c4e1a"))
			canvas.draw_rect(Rect2(x, at.y + 12, 1, 11), Color("#e0ac3c"))
			canvas.draw_line(Vector2(x + 1.0, at.y + 22), Vector2(x + 1.0 - side * 12.0, at.y + 12), Color("#b07c26"), 2.0)
			canvas.draw_rect(Rect2(x - 1.0, at.y + 22, 5, 3), Color("#e0ac3c"))


## A wall is cut stone in courses with a lit edge; ActMap draws all other signs itself.
func _tile(canvas: Node2D, m: ActMap, cell: Vector2i, kind: int, at: Vector2) -> bool:
	if kind == ActMap.ONE_WAY:
		_plank(canvas, m, cell, at)
		return true
	if kind != ActMap.SOLID:
		return false
	var t := float(m.tile)
	var free := func(dx: int, dy: int) -> bool: return cell.y + dy in range(m.rows) and cell.x + dx in range(m.cols) and m.kind(cell.x + dx, cell.y + dy) != ActMap.SOLID
	canvas.draw_rect(Rect2(at, Vector2(t, t)), place.colour(1))
	for course in 2:                                        # two courses of blocks in a tile
		var y := at.y + course * 12.0
		var shift := 12.0 if (cell.y * 2 + course) % 2 == 0 else 0.0
		canvas.draw_rect(Rect2(at.x, y + 1.0, t, 10), place.colour(2 if (cell.x + cell.y + course) % 3 == 0 else 1))
		canvas.draw_rect(Rect2(at.x, y, t, 1), place.colour(0))
		canvas.draw_rect(Rect2(at.x + shift, y, 1, 12), place.colour(0))
		canvas.draw_rect(Rect2(at.x, y + 1.0, t, 1), place.colour(3))
	for side: int in [-1, 1]:
		if free.call(side, 0):
			var x := at.x + (0.0 if side < 0 else t - 2.0)
			canvas.draw_rect(Rect2(x, at.y, 2, t), Color("#d06a30"))
			canvas.draw_rect(Rect2(x - side * 2.0, at.y, 2, t), place.colour(3))
	if free.call(0, -1):
		canvas.draw_rect(Rect2(at, Vector2(t, 4)), place.colour(5))
		canvas.draw_rect(Rect2(at, Vector2(t, 1)), place.colour(8))
	return true
