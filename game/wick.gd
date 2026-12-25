class_name GameWick
extends Node2D
## Wick, a small blue flame in a brass cage: floats behind Kaia's shoulder and flickers. (What it marks, foe.gd draws over that foe.)

var _hero: ActBody
var _at := Vector2.INF
var _clock: int = 0


func _init(hero: ActBody) -> void:
	_hero = hero
	z_index = 5


func _physics_process(_delta: float) -> void:
	_clock += 1
	var goal := _hero.position + Vector2(-_hero.facing * 24, -_hero.size.y - 2 + sin(_clock * 0.06) * 3.0)
	_at = goal if _at == Vector2.INF or _at.distance_to(goal) > 200.0 else _at.lerp(goal, 0.12)
	queue_redraw()


func _draw() -> void:
	var p := _at.round()
	var col := GameData.COLOURS
	draw_circle(p, 9.0 + sin(_clock * 0.2), Color(col.wick, 0.12))
	draw_circle(p, 6.0, Color(col.wick, 0.18))
	var lick := roundf(sin(_clock * 0.45) * 1.0)
	draw_rect(Rect2(p + Vector2(-2, -2), Vector2(4, 4)), col.wick)
	draw_rect(Rect2(p + Vector2(-1 + lick, -5), Vector2(2, 3)), col.wick)
	draw_rect(Rect2(p + Vector2(-1, -1), Vector2(2, 2)), Color.WHITE)
	# the brass cage
	var brass := Color("#c99a4a")
	draw_rect(Rect2(p + Vector2(-4, 3), Vector2(8, 1)), brass)
	draw_rect(Rect2(p + Vector2(-3, -7), Vector2(6, 1)), brass)
	draw_rect(Rect2(p + Vector2(-4, -6), Vector2(1, 9)), brass)
	draw_rect(Rect2(p + Vector2(3, -6), Vector2(1, 9)), brass)
	draw_rect(Rect2(p + Vector2(0, -9), Vector2(1, 2)), brass)
