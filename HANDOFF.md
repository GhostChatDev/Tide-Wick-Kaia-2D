# Handoff

State of Tidewick for whoever builds next (the owner continues in Ghost Code). Read `AGENTS.md`, then this.

## What is here
- **Milestone 1, one perfect fight:** one room, four tides of foes. Katana (three cuts, launcher, air cuts, drop cut, finisher), revolver (6 rounds,
  8 ways, charged shot, reload glint), 9-step parry, posture bar and Last Light, dodge with the 3D view, Wick's marks, style rank, two foes.
- **Look:** painted 3D cartoon. Kaia and both foes are 3D models made in Blender (`tools/render3d.py`) on the joints of every animation frame.
- **Theme:** a flooded clock hall with windows on a sunset (`tools/backdrop.py`).
- **Size:** `GameData.SIZE` 1.3 (fighters), `GameData.HD` 2 (the picture is drawn twice as fine). Rules count in a 480 x 270 picture.

## Run
| | |
|---|---|
| Play | `godot` (Godot 4.7) |
| Test all | `godot --headless -s tools/studio.gd -- check` (88 tests pass) |
| Render the characters | `python3 tools/render3d.py hero watch lamp`, then `godot --headless --import` |
| Paint the hall | `python3 tools/backdrop.py`, then `godot --headless --import` |
| Android app | `node tools/apps/games.mjs android` into `build/apps` (64-bit phones, test key: for trying, not for a store) |

Rendering needs Blender as a Python module (Python 3.13): in the studio `node tools/setup.mjs blender`, or set `BLENDER_PATH`. numpy and Pillow too.

## What the owner asked for, in order
1. Fast hack and slash: parry, sword and gun, smooth animation. Feel references only; everything our own.
2. A pink-haired heroine with a cropped jacket and fitted trousers; then characters built with Blender and Python; then bigger.
3. The hall theme: a clock tower with arched windows and a sunset.
4. Last: a soft painted 3D cartoon look with big eyes. References were other people's art: style only, never copy their characters or pictures.

## Not done or not checked
- Never played on a real phone: speed, memory (the character sheets are up to 4096 x 4014), touch comfort.
- Sound and music are the studio's starting ones; nobody has judged them.
- Fight difficulty is tuned with a test bot only.
- The motion checker flags two landing frames (`drop`, `shoot_air`) as a slightly big step.
- No story scenes, menus for stories, or saves beyond settings (later milestones in `ROADMAP.md`).
- `game/*_body.gd` still hold the old flat parts; only bones, cloth and moves are used. Do not bake with `kit/draw/tools/draw.gd`.
