class_name GameDodgeView
extends Node
## The "3D view" of a dodge: for a moment the picture comes closer and tilts towards her way, and the painted layers slide apart. Only the picture of
## the world changes, never a rule; the words of the HUD stand still. Numbers: GameData.DODGE. LESS MOTION turns it off.

var amount: float = 0.0          # 0..1, how much of the view there is now
var way: int = 1                 # of the dodge
var _hold: int = 0
var _camera: ActCamera
var _place: StgRoom


func _init(camera: ActCamera, place: StgRoom) -> void:
	_camera = camera
	_place = place
	process_physics_priority = 110          # after the camera
	process_priority = 110


func start(dir: int, steps: int) -> void:
	way = dir
	_hold = steps


func _physics_process(_delta: float) -> void:
	if not ActStep.running():
		return
	if _hold > 0 and not ActJuice.calm:
		_hold -= 1
		amount = minf(amount + 1.0 / int(GameData.DODGE["in"]), 1.0)
	else:
		_hold = 0
		amount = maxf(amount - 1.0 / int(GameData.DODGE["out"]), 0.0)
	apply()


func _process(_delta: float) -> void:
	apply()


## The canvas of the small picture: the camera's view, then zoomed and tilted round its middle.
func apply() -> void:
	if not is_inside_tree() or not _camera.is_inside_tree():
		return
	var view := _camera.get_viewport()
	var base := Transform2D(0.0, -_camera.position.floor())
	if amount <= 0.0:
		if view.canvas_transform != base:
			view.canvas_transform = base
		return
	var k := smoothstep(0.0, 1.0, amount)
	var middle := Vector2(_camera.size) * 0.5
	var zoom := 1.0 + (float(GameData.DODGE.zoom) - 1.0) * k
	var tilt := deg_to_rad(float(GameData.DODGE.tilt)) * k * way
	view.canvas_transform = Transform2D(0.0, middle) * Transform2D(tilt, Vector2(zoom, zoom), 0.0, Vector2.ZERO) * Transform2D(0.0, -middle) * base
	_slide(k)


## Far layers go with her, near ones against her: the yard opens up.
func _slide(k: float) -> void:
	for l: Dictionary in _place.layers:
		if not l.has("node") or not l.node.material is ShaderMaterial:
			continue
		var by := (1.0 - float(l.depth)) * float(GameData.DODGE.slide) * k * -way
		(l.node.material as ShaderMaterial).set_shader_parameter("shift", Vector2(l.shift) + Vector2(roundf(by), 0))
