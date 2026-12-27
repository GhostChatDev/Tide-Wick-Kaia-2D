# Kaia: The Night Tide

(Called Tidewick until its first page on itch.io; other games there use that word. App ids and file names keep it.)

A fast 2D hack-and-slash about Kaia Harrow, who comes home to a city that sinks each night. Sword and revolver together, parry, break the guard, finish with Last Light.

**Now: milestone 1, one perfect fight.** One rooftop, four tides of the Drowned.

| | Phone | Keyboard | Controller |
|---|---|---|---|
| Move, aim | left cross | arrows or WASD | cross or left stick |
| Jump | JUMP | Space or Z | A |
| Cut (up: launcher, down: drop or finisher) | CUT | X or J | X |
| Shoot (hold: charged; press on the glint: reload) | SHOOT | V or K | Y |
| Dodge | DODGE | C or Shift | B |
| Parry | PARRY | F or I | LB |
| Last Light (when a foe's bar is full) | LIGHT or CUT | G or X | RB or X |

White sign over a foe: parry it. Red sign: dodge it.

## Character renderer dependencies

The Blender-to-Godot renderer needs Godot, Blender's Python (with `bpy` and
`numpy`), and Pillow. Baking sprite sheets also needs `rectpack` 0.2.2. Install
both Python packages into the project's local, ignored `build/python` folder
using the **same Python interpreter that runs the renderer**, for example:

```sh
/path/to/blender-python -m pip install --target build/python 'Pillow>=11,<13' 'rectpack==0.2.2'
```

Run this from the project folder. A frame preview does not require `rectpack`.
After baking, import the assets with `godot --headless --import`.

---
<img src="https://ghostchat.tech/icons/ghost-code-dev-px.png" width="20" height="20" alt="" align="top"> Built by [Ghost Code Dev](https://ghostchat.tech)
