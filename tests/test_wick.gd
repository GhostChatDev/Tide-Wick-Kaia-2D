extends TestKit
## Wick is picture only: its glow follows game time and remains still in less motion.


func run() -> void:
	ActStep.reset()
	ActJuice.calm = false
	var hero := GameHero.new()
	var wick := GameWick.new(hero)
	wick._physics_process(1.0 / 60.0)
	check(wick._clock == 1, "Wick's glow advances with the fight")
	ActJuice.calm = true
	wick._physics_process(1.0 / 60.0)
	check(wick._clock == 1, "less motion stops Wick's flicker")
	ActJuice.calm = false
	ActStep.freeze(3)
	await physics_frame
	wick._physics_process(1.0 / 60.0)
	check(wick._clock == 1, "hit stop holds Wick's glow")
	ActStep.reset()
	wick._physics_process(1.0 / 60.0)
	check(wick._clock == 2, "Wick resumes after hit stop")
	wick.free()
	hero.free()
