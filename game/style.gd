class_name GameStyle
extends RefCounted
## The style rank D C B A S, as rules alone. Mixing sword, gun and air scores high; the same move again is worth less. Numbers: GameData.STYLE.

var points: float = 0.0
var recent: Array[String] = []       # the last moves that scored
var quiet: int = 0
var best: float = 0.0                # the highest the meter has been in this fight


func score(move: String, in_air: bool = false) -> void:
	var table: Dictionary = GameData.STYLE
	var worth := float(table.points.get(move, table.points.other))
	var same := recent.count(move)
	var parts: Array = table.repeat
	worth *= float(parts[mini(same, parts.size() - 1)])
	if in_air:
		worth += float(table.air) * float(parts[mini(same, parts.size() - 1)])
	recent.append(move)
	if recent.size() > int(table.memory):
		recent.pop_front()
	points = minf(points + worth, float(table.most))
	best = maxf(best, points)
	quiet = 0


func hurt() -> void:
	points *= 0.5
	recent.clear()


func step() -> void:
	quiet += 1
	if quiet > int(GameData.STYLE.wait):
		points = maxf(points - float(GameData.STYLE.fade), 0.0)


static func letter(of: float) -> String:
	var out := "D"
	for name: String in GameData.STYLE.ranks:
		if of >= float(GameData.STYLE.ranks[name]):
			out = name
	return out


func rank() -> String:
	return letter(points)
