class_name GameFoe
extends ActFoe
## One of the Drowned. Numbers in GameData.FOES, rules of the legs and attacks in kit/action/act_foe.gd (st: sleep, move, warn, attack, recover, stun,
## fly, down, dead) and here: the posture bar (st "broken"), Wick's mark, and the order of its attacks. Looks like <body>_body.gd baked into art/<body>.

signal broke(foe: GameFoe)              # its posture is full: Last Light may come

static var _sheets: Dictionary = {}      # body -> its pictures, read once: a wave must not stop the game while it loads

var who: String = "watch"
var posture := GamePosture.new(100.0)
var mark_left: int = 0
var _next: int = 0
var _flinched: int = 0          # hits that have staggered it in this row
var _calm: int = 0              # steps without a hit


static func make_at(place_: Vector2, which: String = "watch") -> GameFoe:
	var numbers: Dictionary = GameData.FOES[which]
	var f := GameFoe.new()
	f.who = which
	f.setup(numbers.kind, KINDS[numbers.kind])
	f.scaled(GameData.feel().tall())                       # the kinds are written for small heroes: now for ours
	f.setup(f.kind, f.data.merged(numbers, true))          # and our own numbers in px of this picture
	f.data.pattern = numbers.moves[0]
	f.posture = GamePosture.new(numbers.posture)
	SprSkin.wear(f, sheet(numbers.body))
	SndLayers.listen(f, {"as": "foe"})
	f.position = place_
	f.died.connect(func(_foe: ActFoe) -> void:
		ActStep.freeze(10)
		ActJuice.shake(0.5))
	return f


static func sheet(body: String) -> SprSheet:
	if not _sheets.has(body):
		_sheets[body] = SprSheet.open("res://art/%s" % body)
	return _sheets[body]


func marked() -> bool:
	return mark_left > 0


## Wick's flame stays on it for a while: its posture fills faster.
func mark() -> void:
	if st != "dead":
		mark_left = GameData.WICK.mark_steps


## Fills the posture bar; a marked one fills faster.
func fill(amount: float) -> void:
	if st == "dead" or st == "broken":
		return
	if marked():
		amount *= float(GameData.WICK.posture_times)
	if posture.add(amount):
		_break_guard()


## Kaia turned its blow: it is thrown off its attack, the bar fills.
func parried_by() -> void:
	mark()
	fill(GameData.POSTURE.from.parry)
	if st == "attack" or st == "warn":
		go("recover")
		vel = Vector2(-facing * 2.0 * tall, 0.0)


func _break_guard() -> void:
	go("broken")
	vel.x = 0.0
	juggled = 0
	visible = true
	hurt.on = true
	hurt.safe = 0
	ActStep.freeze(8)
	ActJuice.shake(0.4)
	ActJuice.burst(middle(), 14, GameData.COLOURS.posture)
	SndBox.play("block", position, 0.0)
	broke.emit(self)


func _think() -> void:
	mark_left = maxi(mark_left - 1, 0)
	_calm += 1
	if _calm >= GameData.FLINCH_REST:
		_flinched = 0
	if st == "broken":
		vel.x = move_toward(vel.x, 0.0, 0.3 * tall)
		fall_and_move()
		if posture.step():                  # it gets up again
			rest_left = data.rest
			go("move")
		return
	posture.step()
	super()


## A broken one stays where it kneels; only Last Light or plain damage ends it. Else the kit answers and the bar fills.
func take(hit: Dictionary) -> String:
	if st == "dead":
		return "miss"
	var name_: String = hit.get("name", "")
	var reflected: bool = hit.get("kind", "") == "shot" and hit.get("from") == self
	if st == "broken":
		hp -= int(hit.get("damage", 1))
		_flash = 5
		was_hit.emit(int(hit.get("damage", 1)), "hit")
		var where := {"at": hit.get("at", middle()), "push": hit.get("push", ActBox.push_of(hit))}
		tell("hurt", where.merged({"weight": ActWeight.of(hit.get("weight", 2))}))
		if hp <= 0:
			_die(hit.get("dir", 1))
			tell("die", where)
		return "hit"
	_calm = 0
	var through: bool = ("reflect" if reflected else name_) in GameData.BREAKS_THROUGH
	var armoured := not through and on_floor and (st in ["warn", "attack"] or (_flinched >= int(data.flinch_most) and st != "fly"))
	if armoured:
		return _shrug(hit)
	_flinched += 1
	var result := super(hit)
	if result == "hit" and st != "dead":
		fill(GameData.POSTURE.from.get("reflect" if reflected else name_, 0.0))
		if name_ == "bell_charged":
			mark()
	return result


## It takes the damage and the bar fills, but it does not stop: a flinch too many and it turns to strike back.
func _shrug(hit: Dictionary) -> String:
	var name_: String = hit.get("name", "")
	var damage: int = hit.get("damage", 1)
	hp -= damage
	_flash = 3
	was_hit.emit(damage, "hit")
	var where := {"at": hit.get("at", middle()), "push": hit.get("push", ActBox.push_of(hit))}
	tell("hurt", where.merged({"weight": ActWeight.LIGHT}))
	if hp <= 0:
		_die(hit.get("dir", 1))
		tell("die", where)
		return "hit"
	if st == "stun" or st == "move" or st == "recover":
		face_target()
		rest_left = 0
		if st != "move":
			go("move")
	fill(GameData.POSTURE.from.get(name_, 0.0))
	return "hit"


## The Watchman goes through its three in turn (hook, red slam, quick hook), so they can be learned. The Lamplighter strikes whoever stands next to it, else it shoots.
func _choose() -> Dictionary:
	if data.has("near_move") and target() != null and absf(target_feet().x - position.x) <= data.near_move.box.end.x + px(12):
		return data.near_move
	var moves: Array = data.moves
	var out: Dictionary = moves[_next % moves.size()]
	_next += 1
	return out


func _ready_to_attack() -> bool:
	if rest_left > 0 or target() == null or not on_picture() or not on_floor:
		return false
	var way := target_feet() - position
	if absf(way.x) > float(data.reach) or absf(way.y) > (220.0 if data.has("near_move") else 70.0):
		return false
	return attacking() < GameData.ATTACKERS


## How many foes wind up or strike now.
static func attacking() -> int:
	var n := 0
	for b: ActBox in ActBox.all:
		var f := b.body as GameFoe
		if f != null and f.st in ["warn", "attack"]:
			n += 1
	return n


func state() -> Dictionary:
	var s := super()
	if st == "broken":
		s.clip = picture_of("dizzy")
		s.phase = "loop"
		s.t = fmod(float(t) / 40.0, 1.0)
	return s


## Over its head: the sign before a blow (white: a parry turns it; red: only a dodge), Wick's flame and the posture bar.
func _draw() -> void:
	var col := GameData.COLOURS
	var top := -float(size.y) - 14.0
	if st == "warn":
		var red: bool = pattern.get("pierces_guard", false)
		var left := int(pattern.get("warn", 24)) - t
		var now := left <= feel_window()
		var r := 7.0 if now else 3.0 + 3.0 * float(t) / int(pattern.get("warn", 24))
		var colour: Color = col.danger if red else Color.WHITE
		if not red and not now:
			colour = col.soft
		var at := Vector2(0, top - 10.0)
		_diamond(at, r + 2.0, col.line)
		_diamond(at, r, colour)
		if now:
			draw_rect(Rect2(at + Vector2(-r - 7.0, -1), Vector2(5, 2)), colour)
			draw_rect(Rect2(at + Vector2(r + 2.0, -1), Vector2(5, 2)), colour)
			draw_rect(Rect2(at + Vector2(-1, -r - 7.0), Vector2(2, 5)), colour)
	if st == "dead":
		return
	if posture.value > 0.0 or st == "broken":
		var wide := 40.0
		var at := Vector2(-wide * 0.5, top)
		draw_rect(Rect2(at - Vector2(1, 1), Vector2(wide + 2, 6)), col.line)
		var fill_: Color = col.posture
		if st == "broken":
			fill_ = Color.WHITE if t / 6 % 2 == 0 else col.gold
		draw_rect(Rect2(at, Vector2(roundf(wide * (1.0 if st == "broken" else posture.part())), 4)), fill_)
	if marked():
		var at := Vector2(16.0 * -facing, top + 8.0 + roundf(sin(steps * 0.15) * 2.0))
		_diamond(at, 5.0, Color(col.wick, 0.45))
		_diamond(at, 3.0, col.wick)
		_diamond(at, 1.0, Color.WHITE)


## The last steps of a warning: the time to press parry.
func feel_window() -> int:
	return 9


func _diamond(at: Vector2, r: float, colour: Color) -> void:
	draw_colored_polygon(PackedVector2Array([at + Vector2(0, -r), at + Vector2(r, 0), at + Vector2(0, r), at + Vector2(-r, 0)]), colour)
