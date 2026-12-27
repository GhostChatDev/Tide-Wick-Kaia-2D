# Kaia: The Night Tide (was Tidewick)

A Godot 4.7 game seen from the side: Kaia Harrow with katana and revolver, parry and dodge, against the Drowned. Milestone 1 is one room, four tides of foes.

## Looks: 3D models in Blender, rendered as painted cartoon sprites
The models, colours, light and faces are in `tools/render3d.py`. Bones, cloth and moves are in `game/hero_body.gd`, `watch_body.gd`, `lamp_body.gd`
(their flat parts are no longer painted; never bake with `kit/draw/tools/draw.gd`, that would bring the old look back).
1. See: `python3 tools/render3d.py hero preview=shots/look.png`, LOOK, change, again.
2. Bake: `python3 tools/render3d.py hero watch lamp` (a minute), then `godot --headless --import`. Before that `check` is red.
Blender comes as a module of Python 3.13: in the studio `node tools/setup.mjs blender`, or set BLENDER_PATH.

## Commands (in this folder; on Windows Godot's `_console.exe`)
| | |
|---|---|
| Play | `godot` |
| Godot tools | `godot` in your app; in a shell `node tools/godot/cli.mjs list`. After each change `script check` |
| Test all | `godot --headless -s tools/studio.gd -- check` (`check rules`: only those) |
| Film a move | `node tools/godot/cli.mjs look move combo` (also `parry`, `shoot`, `shoot_air`), LOOK at `look_film/combo/film.png`, `faults` in `facts.json`. `look moves`: all names |
| Tune | `godot --headless -s kit/sound/tools/make_sounds.gd -- res://game/tune.txt`, import |
| Apps | `node tools/apps/games.mjs android`, also `mac windows linux web ios` or `all`: into `build/apps`. What the engine in `tools/web` lacks, `check` says |

"Could not find base class": import once. Any SCRIPT ERROR is red, also with exit code 0.

## What to change where
| Wish | Place |
|---|---|
| Every number: run, blows, gun, parry, dodge view, posture, Last Light, foes, tides, style, room, buttons | `game/data.gd` |
| Kaia's own rules: revolver, parry, perfect dodge, Last Light | `game/hero.gd`, `game/gun.gd` |
| Foes: posture bar, Wick's mark, attack signs | `game/foe.gd`, `game/posture.gd` |
| The tides of the fight; style rank | `game/fight.gd`; `game/style.gd` |
| 3D view of the dodge, drips, Wick's glow | `game/dodge_view.gd`, `game/drips.gd`, `game/wick.gd` |
| The painted clock hall (soft, `GameData.HD` times as fine): sunset, city, clock, windows | `tools/backdrop.py`, then import; shown by `game/backdrop.gd`, mirrored by `game/water.gd` |
| Light on everybody, hanging lamps and weeds | `game/place.gd`; see and bake: its first lines |
| Ledges and walls, what the fight feels like | `game/room.gd` |
| Title, health, drum, menus, thumbs | `game/hud.gd`, `game/main.gd` |
| Free bodies, moves, shaders, add-ons | `godot --headless -s tools/studio.gd -- shelf`, then `-- add <name>`. Never change `addons/` |

New blow: a line in `MOVES`, its name in `chain`, `air_chain` or `specials`; `clip` is a move of `kit/draw/drw_moves.gd` or one of `own_moves` in the body.
New room: draw `ROOM` (`f`: where foes rise), then bake the place. `tests/test_play.gd`: a bot must still win the fight.

## Next jobs: read only these sections
In the studio (repository GhostChatDev/remi-2d-and-3d-studio): `grep "^36" CONTENTS.md` gives the lines of 36.
| Job | Sections |
|---|---|
| Moving, hitting | 04 §1-3, 36 §1-3 |
| Foes, a boss | 36 §4-5, 34 §4-5 |
| Rooms, camera | 11 §1-6, 38 §1-4 |
| Art, animation, sound | 24 §1-5, 40 |
| Saves, shipping | 08 §9, 12 §1-7, 09 §1-5 |

## Rules
- Never change `kit/`: `check` turns red. Your rules live in `game/`.
- Film after each changed number. Tests first, never weaken one. One step, one pull request, 400 lines.
- Own names, looks, music. A game the person names is a feeling, no template.
- Say what you did not check.

## Tidewick: how we build it
Read `PRODUCT.md`, `DESIGN.md`, `ROADMAP.md` and `TIDEWICK.md`. Work on the current milestone only.
- Commit to `main` in small steps. The owner said to push to the default branch, with no pull request.
- A move is done only when: its numbers are named data, a test without a screen proves the rule, `check` is green, you filmed it and looked (`facts.json` has no faults), it works with touch and gamepad at 60 fps, and you said what you did not check.
- Never change `kit/`. Never weaken a test. Kaia's look, moves and rules live in `game/`.
- Own names, art, music and moves. Never copy another game. No paid assets or services without asking the owner.
- Stories 3 to 8 are written in `TIDEWICK.md` and show as locked "Coming soon".
- After milestone 1, stop until the owner has played it.

## Finish rules (after every job)
1. Run the game and LOOK: film each move you touched (`node tools/godot/cli.mjs look move <name>`), read `facts.json` faults, play one tide.
2. Score each out of 10: works, feel of moves, animation and motion, art and readability, sound, phone play. Score honestly: a 10 needs a picture or a number that shows it.
3. Fix what is broken or clearly wrong right away, also if the job did not ask. First what any player notices (stiff or floating motion, sliding feet, wrong timing, overlaps, text hard to read), then what they cannot spot (frame timing, hitboxes, errors in the log).
4. Film again and rescore. Go on until every score is 10, the budget runs out, or two rounds add nothing. Say what is still weak.
5. Keep `QUALITY.md`: scores, what you fixed, what is still weak. Read it at the start of each job.
6. Bigger ideas (new moves, a new art style, changed play, later milestones): list up to 3 and ask first.
