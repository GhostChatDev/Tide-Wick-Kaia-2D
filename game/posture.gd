class_name GamePosture
extends RefCounted
## A foe's posture bar, as rules alone. Numbers: GameData.POSTURE and "posture" of its entry in GameData.FOES.

var most: float
var value: float = 0.0
var quiet: int = 0            # steps since the last thing that filled it
var broken: int = -1          # steps it is broken, -1: it stands


func _init(of_most: float) -> void:
	most = of_most


func part() -> float:
	return clampf(value / most, 0.0, 1.0)


func is_broken() -> bool:
	return broken >= 0


## Fills the bar. True when this breaks the posture.
func add(amount: float) -> bool:
	if is_broken() or amount <= 0.0:
		return false
	value = minf(value + amount, most)
	quiet = 0
	if value >= most:
		broken = 0
		return true
	return false


## One step. True when a broken one gets up again.
func step() -> bool:
	if is_broken():
		broken += 1
		if broken >= int(GameData.POSTURE.broken_steps):
			broken = -1
			value = 0.0
			return true
		return false
	quiet += 1
	if quiet > int(GameData.POSTURE.drain_wait):
		value = maxf(value - float(GameData.POSTURE.drain), 0.0)
	return false
