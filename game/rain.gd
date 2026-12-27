class_name GameRain
extends Node2D
## Heavy diagonal rain over the whole view, like the painterly reference. Only picture; no rule. Calm mode keeps it still.
## Each drop cycles from just above the view to just below it; the leftward drift matches the diagonal line, so drops slide rather than jump.

const COUNT: int = 90
const SPEED: float = 7.5       # px a step, falling and slanting left
const SLANT: float = 0.34

var _camera: ActCamera
var _clock: int = 0
var _drops: Array = []         # each: [offset, speed factor, length, thickness, alpha]

func _init(camera: ActCamera) -> void:
	_camera = camera
	z_index = 48
	process_physics_priority = 108
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261226
	for i in COUNT:
		_drops.append([rng.randf_range(0.0, 1.0), rng.randf_range(0.8, 1.25), rng.randf_range(8.0, 18.0), rng.randi_range(1, 2), rng.randf_range(0.18, 0.45)])

func _physics_process(_delta: float) -> void:
	if ActStep.running():
		_clock += 1
		queue_redraw()

func _draw() -> void:
	if ActJuice.calm:
		return
	var view := Vector2(_camera.size)
	var corner := Vector2(_camera.corner)
	for drop in _drops:
		var cycle := view.y + 48.0
		var fall := fposmod(drop[0] * cycle + float(_clock) * drop[1] * SPEED, cycle)
		var x := corner.x + fposmod(drop[0] * view.x - fall * SLANT, view.x + 80.0) - 40.0
		var y := corner.y - 24.0 + fall
		var length: float = drop[2]
		draw_line(Vector2(x, y), Vector2(x - SLANT * length, y + length), Color(0.78, 0.85, 1.0, drop[4]), float(drop[3]))
