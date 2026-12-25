class_name GameBot
extends RefCounted
## Plays the fight with the buttons of a player, and plays it plainly: walks to the nearest foe, cuts, shoots whoever is far, parries the white sign,
## dodges the red one and ends a broken one with Last Light.
##   bot = GameBot.new(room)              keep it in a variable of the script: the hero only borrows it
##   room.hero.control = bot.think

var room: GameRoom
var seen: Dictionary = {}              # states and moves of Kaia so far -> the first step
var steps: int = 0


func _init(of: GameRoom) -> void:
	room = of


func think() -> int:
	var hero := room.hero
	steps += 1
	for what: String in [hero.st, hero.attack.name if hero.attack != null else hero.st]:
		if not seen.has(what):
			seen[what] = steps
	if hero.broken_foe != null:
		return ActInput.ATTACK if steps % 4 < 2 else 0
	var foe := _nearest()
	if foe == null:
		return 0
	var dx := foe.position.x - hero.position.x
	var k := GameData.SIZE                            # distances are written for a fighter of size 1
	var side := ActInput.RIGHT if dx > 0.0 else ActInput.LEFT
	for f: Variant in room.foes:                       # the sign of anyone near comes first
		if is_instance_valid(f) and f.st == "warn" and f.pattern.type == "strike" and absf(f.position.x - hero.position.x) < 120.0 * k:
			var left: int = int(f.pattern.warn) - f.t
			if f.pattern.get("pierces_guard", false) and left <= 4:
				return ActInput.DASH | (ActInput.LEFT if f.position.x > hero.position.x else ActInput.RIGHT)
			if not f.pattern.get("pierces_guard", false) and left <= 4:
				return ActInput.SPECIAL | (ActInput.RIGHT if f.position.x > hero.position.x else ActInput.LEFT)
			if left <= 8:
				return 0
	if ActShots.current != null:                       # glass that comes: turn it
		for s: Dictionary in ActShots.current.list:
			if s.team == ActBox.FOE and Vector2(s.at).distance_to(hero.middle()) < 46.0 * k:
				return ActInput.SPECIAL
	if absf(dx) > 220.0 * k and hero.gun.rounds > 0 and steps % 30 < 2:
		return side | ActInput.SHOOT
	if absf(dx) > 74.0 * k and hero.st != "attack":
		return side
	if hero.facing * dx < 0.0 and hero.st == "stand":
		return side
	return ActInput.ATTACK if steps % 6 < 2 else 0


func _nearest() -> GameFoe:
	var best: GameFoe = null
	for f: Variant in room.foes:
		if is_instance_valid(f) and f.st != "dead" and (best == null or f.position.distance_to(room.hero.position) < best.position.distance_to(room.hero.position)):
			best = f
	return best
