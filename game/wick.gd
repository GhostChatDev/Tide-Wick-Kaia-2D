class_name GameWick
extends Node2D
## The glow of Wick, the small blue flame in the brass cage on Kaia's belt (the cage is part of her picture, hero_body.gd). The glow flickers and
## lights a little round her. (What Wick marks, foe.gd draws over that foe.)

var _hero: ActBody
var _clock: int = 0


func _init(hero: ActBody) -> void:
	_hero = hero
	z_index = 5


func _physics_process(_delta: float) -> void:
	if ActStep.running() and not ActJuice.calm:
		_clock += 1
	# Keep following Kaia even when the flame itself is still.
	queue_redraw()


func _draw() -> void:
	var hip: Vector2 = _hero.look_points().get("hip", _hero.position - Vector2(0, _hero.size.y * 0.45))
	var p := hip + Vector2(_hero.facing * 3, -1)
	var col: Color = GameData.COLOURS.wick
	# Slow, gentle breathing; a static glow for the less-motion setting.
	var breath := 0.0 if ActJuice.calm else sin(_clock * 0.035) * 0.7 + sin(_clock * 0.057) * 0.3
	for i in 6:
		var radius := (15.0 - i * 2.0 + breath * 0.5) * GameData.SIZE
		draw_circle(p, radius, Color(col, 0.018 + i * 0.007))
	draw_circle(p, (2.0 + breath * 0.15) * GameData.SIZE, Color(0.75, 0.96, 1.0, 0.32))
