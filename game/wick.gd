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
	_clock += 1
	queue_redraw()


func _draw() -> void:
	var hip: Vector2 = _hero.look_points().get("hip", _hero.position - Vector2(0, _hero.size.y * 0.45))
	var p := (hip + Vector2(_hero.facing * 3, -1)).round()
	var col := GameData.COLOURS
	var flicker := sin(_clock * 0.31) + sin(_clock * 0.53)
	draw_circle(p, (11.0 + flicker) * GameData.SIZE, Color(col.wick, 0.08))
	draw_circle(p, (6.0 + flicker * 0.5) * GameData.SIZE, Color(col.wick, 0.14))
