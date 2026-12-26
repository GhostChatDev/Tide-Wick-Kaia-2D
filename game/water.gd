class_name GameWater
extends Node2D
## The flooded floor: everything above the floor line stands in it upside down, broken into ripples and darker the deeper one looks.
## Only picture; Kaia and the foes walk on the rock just under its surface.

const SHADER: Shader = preload("res://game/water.gdshader")

var _camera: ActCamera
var _floor: float
var _clock: int = 0


func _init(camera: ActCamera, floor_y: float) -> void:
	_camera = camera
	_floor = floor_y
	z_index = 30
	process_physics_priority = 106
	material = ShaderMaterial.new()
	(material as ShaderMaterial).shader = SHADER


func _physics_process(_delta: float) -> void:
	_clock += int(ActStep.running())
	var m := material as ShaderMaterial
	m.set_shader_parameter("floor_line", _floor - _camera.corner.y)
	m.set_shader_parameter("hd", float(get_viewport().size.x) / float(GameData.PICTURE.x))
	m.set_shader_parameter("camera_x", float(_camera.corner.x))
	m.set_shader_parameter("clock", 0.0 if ActJuice.calm else float(_clock))
	queue_redraw()


func _draw() -> void:
	var deep := float(_camera.corner.y + _camera.size.y) - _floor
	if deep > 0.0:
		draw_rect(Rect2(_camera.corner.x - 32, _floor, _camera.size.x + 64, deep + 24.0), Color.WHITE)
