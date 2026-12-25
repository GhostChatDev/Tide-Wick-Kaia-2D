class_name GameRain
extends Node2D
## Rain over the picture: thin slanted lines that fall, and small rings where it hits the floor. Only picture, no rule; drawn in picture px.

const DROPS: int = 70
const FALL: float = 9.0          # px a step
const SLANT: float = 0.28        # sideways for each px down
const LONG: float = 11.0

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
	draw_rect(Rect2(corner.x, _floor, view.x, 1), Color(0.55, 0.68, 0.92, 0.55))          # the wet edge of the floor
	for i in DROPS:
		var seed_ := float(i) * 127.1
		var x := fposmod(seed_ * 3.7 - corner.x * 1.1 - _clock * FALL * SLANT, view.x + 80.0) - 40.0
		var y := fposmod(seed_ * 1.9 - corner.y + _clock * FALL * (0.85 + 0.3 * fposmod(seed_, 1.0)), view.y + 30.0) - 15.0
		var at := corner + Vector2(x, y)
		if at.y > _floor:
			continue
		draw_line(at, at + Vector2(SLANT * LONG, -LONG), Color(0.66, 0.76, 0.95, 0.20), 1.0)
	for i in 14:                              # rings on the wet floor
		var t := (_clock + i * 7) % 28
		var x := corner.x + fposmod(float(i) * 97.3 + floorf(float(_clock + i * 7) / 28.0) * 61.0 - corner.x, view.x)
		if t < 10:
			var r := 1.0 + t * 0.6
			draw_line(Vector2(x - r, _floor - 1.0), Vector2(x - r + 2.0, _floor - 1.0), Color(0.7, 0.82, 1.0, 0.35 * (1.0 - t / 10.0)), 1.0)
			draw_line(Vector2(x + r - 2.0, _floor - 1.0), Vector2(x + r, _floor - 1.0), Color(0.7, 0.82, 1.0, 0.35 * (1.0 - t / 10.0)), 1.0)
