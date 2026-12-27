class_name GameHero
extends ActHero
## Kaia. Moves and fights by GameData (rules of the legs and the blade: kit/action), looks like the pixel art of art/pixel/kaia_play (tools/pixel/make_play.py).
## Her own rules are here: the revolver (gun.gd), the parry, the perfect dodge and Last Light. Everything one sees and hears of her is one line each:
## skin, feel, sound, music. They listen to what she tells (signal moved) and never change a rule.

signal dodged_perfectly(from: Node)        # a dodge that would have been a hit
signal deflected(from: Node, hit: Dictionary)        # a good parry
signal reloaded(on_glint: bool)

var there: bool = false                 # has won: nothing hurts any more
var gun := GameGun.new(GameData.GUN)
var broken_foe: GameFoe = null          # the one Last Light would end now
var _perfect: bool = false              # this dodge has been perfect already
var _shot_at: int = -1000               # step of the last shot
var _drew: bool = false                 # that shot came straight out of the holster

const SHOT_SHOWS: int = 12              # steps a shot is shown
const HOLSTER_STEPS: int = 20           # then, if she stands still, the revolver goes back. Only a picture: she may do anything meanwhile


func _init() -> void:
	super()
	set_feel(GameData.feel())
	buf[ActInput.AIM] = 0
	GameData.wear(self, SprSheet.open("res://art/pixel/kaia_play"), GameData.PIXEL_HD)
	FxFeel.wear(self, FxStyle.from(GameData.FEEL))         # light of the blade, sparks, dust, after-images, squash, camera
	SndLayers.listen(self)                                 # steps, jumps, blows, landings
	SndBand.listen(self)                                   # the music rises with the fight
	dashed.connect(func(_kind: String) -> void: _perfect = false)


## The kit's "hold to aim" is Last Light's button here.
func _aim_only() -> bool:
	return false


func can(action: String) -> bool:
	if st == "parry":            # out of a parry only when its window is over: whoever turns a blow may answer at once
		return t >= feel.parry and action in ["jump", "dash", "attack", "shoot"]
	return super(action)


func _try_actions() -> void:
	if st == "dead":
		return
	_last_light()
	_try_parry()
	super()


## Parry at almost any time: standing, running, in the air, in a dodge, and out of a cut that has had its hit (not in its hit itself).
func _try_parry() -> void:
	if buf[ActInput.SPECIAL] <= 0 or not feel.has("parry") or feel.parry <= 0:
		return
	var may := st in ["stand", "crouch", "air", "dash"] or (st == "attack" and (t < attack.startup or t >= attack.startup + attack.active))
	if not may:
		return
	press(ActInput.SPECIAL)
	if stick.x != 0:
		facing = stick.x
	go("parry")
	tell("wind", {"move": "parry", "weight": 1, "startup": 1})


## The parry holds her: on the floor she stands, in the air she falls slowly.
func _parry() -> void:
	if on_floor:
		vel = Vector2.ZERO
	else:
		vel.x = move_toward(vel.x, 0.0, 0.4)
		vel.y = minf(vel.y + feel.gravity(), float(GameData.PARRY.air_fall) * GameData.SIZE)
	move(vel)
	if t >= feel.parry + feel.parry_recovery - 1:
		go("stand" if on_floor else "air")


## Everything that hits her comes in here.
func take(hit: Dictionary) -> String:
	if st == "dead" or there or (st == "attack" and attack.name == "last_light"):
		return "miss"                  # nothing takes that moment away
	var from: Variant = hit.get("from")
	if st == "parry" and t < feel.parry and not hit.get("pierces_guard", false):
		return _turned(from if is_instance_valid(from) else null, hit)
	if st == "dash" and t >= feel.dash_safe.x and t < feel.dash_safe.y and hit.get("kind", "") != "spikes":
		if not _perfect:
			_perfect = true
			dodged_perfectly.emit(from if is_instance_valid(from) else null)
		return "miss"
	return super(hit)


## A good parry: she keeps the guard up with a new window (a volley can be turned one by one), the blow does nothing.
func _turned(from: Node, hit: Dictionary) -> String:
	t = 0
	if from != null and from is Node2D:
		facing = 1 if (from as Node2D).position.x >= position.x else -1
	deflected.emit(from, hit)
	parried.emit(from)
	tell("parry", {"at": hit.get("at", middle()), "push": Vector2(facing, 0)})
	return "parry"


## A broken foe in reach: the next blow is Last Light. Its own button (G, or LIGHT on a phone) does it too.
func _last_light() -> void:
	broken_foe = _broken_near()
	armed = "last_light" if broken_foe != null else ""
	if broken_foe == null:
		press(ActInput.AIM)
		return
	if buf[ActInput.AIM] > 0 or buf[ActInput.ATTACK] > 0:
		if st in ["stand", "crouch", "air", "dash", "parry"] or (st == "attack" and attack.name != "last_light" and attack.opens(t, connected)):
			press(ActInput.AIM)
			facing = 1 if broken_foe.position.x >= position.x else -1
			start_attack("last_light")
			stick = Vector2i.ZERO


func _broken_near() -> GameFoe:
	var best: GameFoe = null
	var near: float = float(GameData.LAST_LIGHT.reach) * GameData.SIZE
	for b: ActBox in ActBox.all:
		var f := b.body as GameFoe
		if f == null or not b.on or f.st != "broken":
			continue
		var way := f.position - position
		if absf(way.x) <= near and absf(way.y) <= float(GameData.LAST_LIGHT.high) * GameData.SIZE:
			near = absf(way.x)
			best = f
	return best


# ------------------------------------------------------------------------------------------- the revolver

func _try_shoot() -> void:
	var trigger := held & ActInput.SHOOT != 0
	var full_charge := gun.step(trigger)
	if gun.reloading() and buf[ActInput.SHOOT] > 0:
		press(ActInput.SHOOT)
		if gun.tap_reload():
			SndBox.play("catch", position)
			reloaded.emit(true)
		return
	if not _may_shoot():
		return
	if full_charge:
		shoot(true)
	elif buf[ActInput.SHOOT] > 0 and gun_wait <= 0:
		press(ActInput.SHOOT)
		shoot(false)


func _may_shoot() -> bool:
	if not feel.has("gun") or ActShots.current == null:
		return false
	return st in ["stand", "crouch", "air", "dash"] or (st == "parry" and t >= feel.parry) or (st == "attack" and attack.allows("shoot", t, connected))


func shoot(charged: bool) -> void:
	if not gun.spend():
		SndBox.play("block", position, 0.0)             # a dry click: the drum is open
		gun.start_reload()
		return
	var data := GameData.gun()
	if st == "attack" or st == "parry":          # the shot breaks into the cut and keeps the chain
		var keep := chain_i
		go("stand" if on_floor else "air")
		chain_i = keep
		chain_left = data.chain_keep
	if stick.x != 0:
		facing = stick.x
	aim = aim_way()
	var shot_data := {"speed": data.speed, "damage": data.damage, "size": data.size, "knock": data.knock, "stun": data.stun, "weight": "light", "clip": "bell", "colour": GameData.COLOURS.light}
	if charged:
		shot_data.merge(data.charged, true)
		shot_data.clip = "bell_charged"
	shot_data["owner"] = self
	var from := muzzle()
	ActShots.current.fire(ActBox.HERO, from, aim * float(shot_data.speed), shot_data)
	gun_wait = data.every
	shoot_t = SHOOT_POSE if charged else SHOT_SHOWS
	_drew = steps - _shot_at > SHOOT_POSE + HOLSTER_STEPS
	_shot_at = steps
	if not on_floor:
		vel.y = minf(vel.y, -float(data.air_rise) * (1.6 if charged else 1.0))
		_cut = false
		_fresh = false
	SndBox.play("shot", from)
	if charged:
		ActJuice.shake(0.35)
		SndBox.play("blast", from)
	ActJuice.push(-aim * (3.0 if charged else 1.0))
	ActJuice.burst(from + aim * 6.0, 10 if charged else 4, GameData.COLOURS.light)
	shot.emit(charged)
	tell("shot", {"at": from, "charged": charged})


## Where a shot goes: eight ways with the stick. Ahead, the barrel finds a foe that is a little above or below, and a marked one more easily.
func aim_way() -> Vector2:
	var way := super()
	if stick.y != 0:
		return way
	var side := -wall_side if st == "wall" else facing
	var from := position - Vector2(0, roundi(size.y * 0.6))
	var best := way
	var least := INF
	for b: ActBox in ActBox.all:
		var f := b.body as GameFoe
		if f == null or not b.on or f.st == "dead":
			continue
		var to := Vector2(b.rect().get_center()) - from
		if signf(to.x) != side or to.length() > 420.0 * GameData.SIZE:
			continue
		var off := rad_to_deg(absf(Vector2(side, 0).angle_to(to)))
		if off > float(GameData.WICK.aim_assist if f.marked() else GameData.GUN.aim_assist):
			continue
		var far := to.length() * (0.5 if f.marked() else 1.0)
		if far < least:
			least = far
			best = to.normalized()
	return best


func state() -> Dictionary:
	var s := super()
	if shoot_t > 0 and st in ["stand", "crouch", "air"]:
		var clip := "shoot_up" if aim.y < -0.35 else ("shoot_down" if aim.y > 0.35 else "shoot")
		if not on_floor:
			clip = "shoot_air" if absf(aim.y) <= 0.35 else clip
		elif _drew and clip == "shoot":
			clip = "shoot_first"
		if shows(clip):
			s.clip = clip
			s.phase = "active"
			s.t = clampf(1.0 - float(shoot_t) / SHOT_SHOWS, 0.0, 1.0)
	elif s.clip == "idle" and steps - _shot_at <= SHOOT_POSE + HOLSTER_STEPS and shows("holster"):
		s.merge({"clip": "holster", "phase": "active", "t": clampf(float(steps - _shot_at - SHOT_SHOWS) / HOLSTER_STEPS, 0.0, 1.0)}, true)
	s.charge = gun.charged_part()
	return s


func revive(at: Vector2) -> void:
	super(at)
	gun.fill()
