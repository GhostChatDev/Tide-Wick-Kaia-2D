class_name GameDrips
extends Node2D
## Water that drips from the roof of the cave: a few bright drops that fall, and a ring where each one meets the floor. Only picture, no rule.

const DROPS: int = 9
const FALL: float = 6.0          # px a step
const WAIT: int = 70             # steps at least between two drops of one place

var _camera: ActCamera
var _floor: float
var _clock: int = 0


func _init(camera: ActCamera, floor_y: float) -> void:
	_camera = camera
	_floor = floor_y
	z_index = 45


func _physics_process(_delta: float) -> void:
	if ActStep.running():
		_clock += 1
		queue_redraw()


func _draw() -> void:
	var view := Vector2(_camera.size)
	var corner := Vector2(_camera.corner)
	for i in DROPS:
		var round_ := WAIT + (i * 37) % 90
		var t := (_clock + i * 53) % round_
		var x := roundf(fposmod(i * 173.0 + floorf(float(_clock + i * 53) / round_) * 67.0 - corner.x, view.x) + corner.x)
		var y := corner.y - 8.0 + t * FALL
		if y < _floor:
			draw_rect(Rect2(x, y, 1, 4), Color(0.62, 0.86, 1.0, 0.55))
			draw_rect(Rect2(x, y + 3, 1, 1), Color(0.92, 1.0, 1.0, 0.85))
		else:
			var since := int((y - _floor) / FALL)
			if since < 14:
				var r := 2.0 + since * 0.8
				var colour := Color(1.0, 0.86, 0.68, 0.7 * (1.0 - since / 14.0))
				draw_rect(Rect2(x - r, _floor + 1.0, 3, 1), colour)
				draw_rect(Rect2(x + r - 2.0, _floor + 1.0, 3, 1), colour)
