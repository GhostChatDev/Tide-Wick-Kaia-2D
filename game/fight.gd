class_name GameFight
extends Node
## The fight of the room: the waves of GameData.WAVES, one after the other. When the last foe of the last one is gone, the fight is won.

signal wave_began(number: int)        # from 1
signal won

var on: bool = false                  # somebody plays (not the title, not a film)
var wave: int = 0                     # how many have begun
var done: bool = false
var wait: int = 40
var _room: GameRoom


func _init(room: GameRoom) -> void:
	_room = room
	process_physics_priority = 8


func _physics_process(_delta: float) -> void:
	var alive := _room.foes_left()
	ActWeight.crowd = alive >= 2                   # one foe: a duel, long freeze; more: short, or the fight stands still
	if not on or done or not ActStep.running():
		return
	if alive > 0:
		wait = GameData.WAVE_WAIT
		return
	if wave >= GameData.WAVES.size():
		done = true
		won.emit()
		return
	wait -= 1
	if wait <= 0:
		_begin()


## The foes of the next wave rise at the places of ROOM farthest from Kaia.
func _begin() -> void:
	var places: Array = _room.map.spawns.get("f", []).duplicate()
	var from := _room.hero.position
	places.sort_custom(func(a: Vector2, b: Vector2) -> bool: return absf(a.x - from.x) > absf(b.x - from.x))
	var list: Array = GameData.WAVES[wave]
	if wave > 0:
		_room.hero.heal(GameData.WAVE_HEAL)
	wave += 1
	wait = GameData.WAVE_WAIT
	for i in list.size():
		var f := _room.add_foe(places[i % places.size()] + Vector2((i / places.size()) * 40, 0), list[i])
		f.rest_left = 40 + i * 36               # they do not all strike at once
		ActJuice.burst(f.position - Vector2(0, 8), 16, GameData.COLOURS.wick)
		ActJuice.dust(f.position, -1.0)
		ActJuice.dust(f.position, 1.0)
	SndBox.play("warn", from)
	wave_began.emit(wave)
