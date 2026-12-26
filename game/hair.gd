extends RefCounted
## KAIA'S LONG TAIL OF HAIR and the ends of its ribbon, in every picture of her. Used by tools/pose_export.gd when she is painted, not in the game itself.
## The cloth of kit/draw streams straight up in a fall and whips over her face; here the hair has its own rules:
##   it leaves the head backwards, it bends in a soft S, wind from below lifts it only a little, it never comes before her face, and a move ends
##   with the hair where the next move begins (so nothing jumps when the clips change).
## Every number is for a body of 72 px and one step of 1/60 s, or a plain part of 1.

const GRAVITY: float = 0.62        # px for each step and step: how soon it falls again
const DRAG: float = 0.13           # how much the wind takes it along
const KEEP: float = 0.90           # of its speed, each step: less is calmer
const LIFT: float = 0.38           # of a wind from below
const MOST_WIND: float = 13.0      # px a step
const BACK: float = 0.34           # a wind from below also blows it back, so it never stands up like a flame
const WAVE: float = 0.40           # the S that runs down it while the wind blows
const ROOT: float = 0.50           # how firmly the first piece leaves the head backwards
const BEND: float = 0.10           # how much each piece wants to go on in the way of the one before
const MOST_BEND: float = 30.0      # degrees between two pieces: a soft S, no hook
const MOST_UP: float = 32.0        # degrees a piece may rise over straight back
const TIP_UP: float = -26.0        # the same for the tip: it always hangs lower than the root, so the tail bows and never makes a straight cone
const FACE: float = -4.2           # px on the head: no hair lies further forward than this
const ROUNDS: int = 8              # of a loop before it is written down
const JOIN: float = 0.55           # the last part of a move, in which the hair goes to where the next one begins
const NAMES: Array[String] = ["tail", "bow"]
## The clip before and after a move; "" = nobody knows, so it hangs free. All that are not named here and end standing go to "idle".
const AFTER: Dictionary = {"jump": "apex", "apex": "fall", "start": "run", "dash": "dash_end", "hurt": "", "ko": ""}
const BEFORE: Dictionary = {"land": "fall", "land_hard": "fall", "dash_end": "dash", "start": "idle", "sword_1": "idle", "skid": "run", "turn": "run"}
const FIRST: Array[String] = ["idle", "run", "fall", "dash"]
const STANDS: float = 9.0          # px: a move whose last head is this near to that of the stand ends standing


## Hangs the hair of all moves: takes = clip -> DrwTake. Changes the "cloth" of their stances.
static func hang(body: DrwBody, takes: Dictionary) -> void:
	var order: Array = FIRST.filter(func(c: String) -> bool: return takes.has(c))
	order.append_array(takes.keys().filter(func(c: String) -> bool: return c not in FIRST))
	for name in NAMES:
		if not body.data.get("cloth", {}).has(name):
			continue
		var c: Dictionary = body.data.cloth[name]
		for clip: String in order:
			var before: String = BEFORE.get(clip, "")
			_swing(body, name, c, takes[clip], _angles_of(takes[before].stances[-1 if not takes[before].move.round_ else 0], name) if takes.has(before) else PackedFloat32Array())
		for clip: String in order:
			var take: DrwTake = takes[clip]
			var next: String = AFTER.get(clip, "idle" if takes.has("idle") and take.stances[-1].head.distance_to(takes.idle.stances[0].head) < STANDS else "")
			if not take.move.round_ and takes.has(next):
				_join(body, name, c, take, _angles_of(takes[next].stances[0], name))


## The wind as the hair feels it.
static func felt(wind: Vector2) -> Vector2:
	var w := wind
	if w.y < 0.0:
		w = Vector2(w.x + w.y * BACK, w.y * LIFT)
	if w.x > 0.0:                                  # it does not blow into her face
		w.x *= 0.25
	return w.limit_length(MOST_WIND)


static func _swing(body: DrwBody, name: String, c: Dictionary, take: DrwTake, begin: PackedFloat32Array) -> void:
	var stances := take.stances
	var size := body.tall() / 72.0
	var n: int = c.pieces
	var piece: float = float(c.long) / n
	var travel := Vector2(-take.move.stride * body.leg_px() / take.move.length, 0)
	var loop: bool = take.move.round_
	var root := DrwCloth.root(body, c, stances[0])
	var at := PackedVector2Array([root])
	for i in n:
		at.append(at[i] + (Vector2.from_angle(begin[i]) if not begin.is_empty() else Vector2(-0.5, 1).normalized()) * piece)
	var old := at.duplicate()
	var wave := TAU * maxi(roundi(stances.size() / 22.0), 1) / stances.size() if loop else TAU / 22.0
	var warm := stances.size() * (ROUNDS - 1) if loop else (0 if not begin.is_empty() else 90)
	for k in range(-warm, stances.size()):
		var s: Dictionary = stances[posmod(k, stances.size())] if loop else stances[maxi(k, 0)]
		var blown: Vector2 = take.move.blown if k < 0 and not loop else s.wind
		var wind := felt(blown * size + travel)
		var force := minf(wind.length() / MOST_WIND, 1.0)
		at[0] = DrwCloth.root(body, c, s)
		for i in range(1, n + 1):
			var speed := at[i] - old[i]
			var pull := Vector2(0, GRAVITY * size) + (wind - speed) * DRAG
			pull += wind.normalized().orthogonal() * WAVE * force * size * sin(wave * k - i * 1.25)
			old[i] = at[i]
			at[i] += (speed * KEEP + pull).limit_length(piece * 1.6)
		_hold(body, c, s, at, piece)
		if k >= 0:
			s.cloth[name] = at.duplicate()


## Every piece keeps its length, bends softly, and stays behind the face and over the floor.
static func _hold(body: DrwBody, c: Dictionary, s: Dictionary, at: PackedVector2Array, piece: float) -> void:
	var turn := deg_to_rad(s.head_deg)
	var out := Vector2(c.out[0], c.out[1]).normalized().rotated(turn)
	var ahead := Vector2.RIGHT.rotated(turn)
	var line := ahead.dot(body.on_bone(c.on, s, [FACE, 0.0]))
	var way := out
	for i in range(1, at.size()):
		var want := (at[i] - at[i - 1]).normalized()
		want = want.slerp(way, ROOT if i == 1 else BEND) if want.dot(way) > -0.98 else way
		var most := deg_to_rad(MOST_BEND * (1.4 if i == 1 else 1.0))
		want = way.rotated(clampf(way.angle_to(want), -most, most))
		var up := wrapf(want.angle() - PI, -PI, PI)    # over straight back, in the picture: it never stands up like a flame
		var high := deg_to_rad(lerpf(MOST_UP, TIP_UP, float(i - 1) / maxi(at.size() - 2, 1)))
		if up > high:
			want = Vector2.from_angle(PI + high)
		var spot := at[i - 1] + want * piece
		var over := ahead.dot(spot) - line
		if over > 0.0:                                 # beside the face: it slides back along the head
			spot -= ahead * over
			spot = at[i - 1] + (spot - at[i - 1]).normalized() * piece
		if not s.air and spot.y > -2.0:
			spot.y = -2.0
			spot = at[i - 1] + (spot - at[i - 1]).normalized() * piece
		way = (spot - at[i - 1]).normalized()
		at[i] = spot


static func _angles_of(s: Dictionary, name: String) -> PackedFloat32Array:
	var line: PackedVector2Array = s.cloth[name]
	var out := PackedFloat32Array()
	for i in range(1, line.size()):
		out.append((line[i] - line[i - 1]).angle())
	return out


## Lets the end of a move come to rest in the hair of the next one. All turning goes over her back, never over the face.
static func _join(body: DrwBody, name: String, c: Dictionary, take: DrwTake, goal: PackedFloat32Array) -> void:
	var last := take.stances.size() - 1
	var piece: float = float(c.long) / int(c.pieces)
	for k in range(last + 1):
		var share := smoothstep(1.0 - JOIN, 1.0, float(k + 1) / (last + 1))
		if share <= 0.0:
			continue
		var s := take.stances[k]
		var now := _angles_of(s, name)
		var at := PackedVector2Array([DrwCloth.root(body, c, s)])
		for i in now.size():
			var a := wrapf(now[i] - PI, -PI, PI)       # measured from straight back
			var b := wrapf(goal[i] - PI, -PI, PI)
			at.append(at[i] + Vector2.from_angle(PI + lerpf(a, b, share)) * piece)
		s.cloth[name] = at
