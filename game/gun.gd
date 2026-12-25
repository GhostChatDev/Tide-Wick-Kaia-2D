class_name GameGun
extends RefCounted
## The drum of Bellwether, as rules alone: rounds, reload, the glint and the charge. Numbers: GameData.GUN. No picture, no sound: a test can run it.

var data: Dictionary
var rounds: int = 0
var reload_t: int = -1          # -1: not reloading
var missed: bool = false        # pressed beside the glint: no second try in this reload
var charge: int = 0             # steps the trigger is held
var idle: int = 0               # steps since the last shot


func _init(with: Dictionary) -> void:
	data = with
	rounds = data.rounds


func reloading() -> bool:
	return reload_t >= 0


## The short moment of a reload in which a press fills the drum at once.
func glint() -> bool:
	return reloading() and not missed and reload_t >= int(data.glint_from) and reload_t < int(data.glint_to)


## 0..1, how far the reload is.
func progress() -> float:
	return clampf(float(reload_t) / int(data.reload_steps), 0.0, 1.0) if reloading() else 0.0


## 0..1, how far the charge is.
func charged_part() -> float:
	return clampf(float(charge) / int(data.charge), 0.0, 1.0)


## One step: the trigger is held or not. True: it was let go after a full charge, so the big shot goes now.
func step(trigger: bool) -> bool:
	idle += 1
	if reloading():
		reload_t += 1
		if reload_t >= int(data.reload_steps):
			fill()
	elif rounds < int(data.rounds) and idle >= int(data.idle_reload):
		start_reload()
	var full := charge >= int(data.charge)
	charge = charge + 1 if trigger else 0
	return full and not trigger


## A press while reloading. True: it was on the glint and the drum is full.
func tap_reload() -> bool:
	if not reloading():
		return false
	if glint():
		fill()
		return true
	missed = true
	return false


## Takes a round. False: none left, or the drum is open.
func spend() -> bool:
	if reloading() or rounds <= 0:
		return false
	rounds -= 1
	idle = 0
	if rounds == 0:
		start_reload()
	return true


func start_reload() -> void:
	if reloading() or rounds >= int(data.rounds):
		return
	reload_t = 0
	missed = false


func fill() -> void:
	rounds = data.rounds
	reload_t = -1
	idle = 0
