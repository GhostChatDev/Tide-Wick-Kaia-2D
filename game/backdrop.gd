class_name GameBackdrop
extends Node2D
## The painted clock hall behind everything: three pictures from tools/backdrop.py, each going slower than the fighters, so it has depth. Only picture.
## The numbers are those of the painter: depth (0 stands still, 1 goes with the camera), and the margin left and right.

const DEPTH: Dictionary = {"sky": 0.06, "far": 0.2, "mid": 0.45}
const EDGE: int = 16
const PAN_Y: int = 186           # how far up the camera can go in this room

var slide: float = 0.0           # the dodge view moves the layers apart: px for each 1.0 of depth
var _camera: ActCamera
var _layers: Array[Sprite2D] = []


func _init(camera: ActCamera) -> void:
	_camera = camera
	process_physics_priority = 105          # after the camera
	for name_: String in DEPTH:
		var s := Sprite2D.new()
		s.texture = load("res://art/back/%s.png" % name_)
		s.centered = false
		s.scale = Vector2.ONE / GameData.HD
		s.set_meta("depth", DEPTH[name_])
		add_child(s)
		_layers.append(s)


func _ready() -> void:
	_place()


func _physics_process(_delta: float) -> void:
	_place()


func _place() -> void:
	var corner := Vector2(_camera.corner)
	for s in _layers:
		var d: float = s.get_meta("depth")
		var shift := Vector2(roundf(corner.x * d + (1.0 - d) * slide), roundf(corner.y * d))
		s.position = corner - shift - Vector2(EDGE, ceilf(PAN_Y * d) - roundf(PAN_Y * d))
