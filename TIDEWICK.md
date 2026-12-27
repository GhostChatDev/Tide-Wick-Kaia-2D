# Tidewick

**What kind of game:** a fast 2D hack-and-slash action adventure with a story, in painted 3D. Sword and gun together, parry and break your enemy's guard, long air combos. 8 stories of about 1 hour each. Stories 1 and 2 are playable; 3 to 8 show as "Coming soon".

**Feel (references only, never copied):** Sekiro's parry and posture, Devil May Cry's sword and gun style, Dust: An Elysian Tail's smooth animation and warm world, Dead Cells' speed.

## The world
Ossen is a harbor city that sinks a little every night into a black tide. Every person has a memory lamp. When a lamp goes out, they forget who they are and rise again as the Drowned.

## The hero: Kaia Harrow, 26
- A swordswoman and gunslinger. Attractive, sharp and sure of herself, with a dry wit.
- Painted 3D cartoon, after the owner's references: rose-pink hair in a high tail tied with a red ribbon, big teal eyes.
- Pixel art: the indigo robe of our own hero painting (docs/indigo/art/hero.jpg), wide sleeves, dark sash, brown shoes, the revolver in a leather holster on her hip. (The owner's choice; it replaces the jacket and trousers.)
- **Katana "Low Tide"** at her hip. **Revolver "Bellwether"**, six lamp-glass rounds.
- **Wick**, a tiny blue flame in a brass cage on her belt. Wick lights dark places and marks foes.

## The action
- **Katana:** three cuts that climb in weight, a launcher that lifts the foe, three cuts in the air, a drop cut that bounces off.
- **Gun:** shoot in any of 8 directions, shots between sword hits, shots in the air keep her up, hold for a charged shot that cracks a guard. Press reload on the glint for an instant reload.
- **Parry:** a short window. A good parry rings, freezes the screen for a moment and fills the foe's **posture bar**. Cuts can also slice bullets out of the air.
- **Last Light:** when posture is full, one press gives a finisher.
- **Dodge:** safe for a moment, with a "3D view": the camera zooms and tilts, layers slide, after-images trail her. A perfect dodge slows time.
- **Tidespin** (from story 2): a spin that pulls marked foes in and bursts them.
- **Style rank** D C B A S for mixing moves; the same move again is worth less.

## The look
A painted 3D cartoon look (it replaces the pixel art planned first): 3D models made in Blender, soft cel shading, a thin dark line, big painted eyes. Ponytail and jacket ribbons move like cloth. Places painted in layers with lamp light: night blue, warm gold, and red only for danger.

---

# The story

## Story 1: The Night Tide (playable)
Kaia comes home after three years. Her little brother Teo's lamp is flickering out.

| Minutes | Place | What happens |
|---|---|---|
| 0-5 | Rooftops in the rain | Cold open. Move, jump, first cuts. |
| 5-15 | Lamp Quarter streets | First Drowned. Combos and the launcher. |
| 15-22 | Rooftop chase | Parry lesson against the Lamplighter's hook. |
| 22-30 | The pawnshop | Old friend Bram gives back her father's revolver. Sword and gun together. |
| 30-42 | Flooded cellars | Wick lights the way. Ambush rooms, two new foes. |
| 42-50 | The Porter (mini-boss) | A giant carrying a door as a shield: break his guard. |
| 50-60 | **The Bellman** (boss) | A drowned watchman with a bell on a chain, 3 phases. Shoot the bell to stun him. |

**Ends:** Teo's lamp is gone. It was taken to the Salt Market.

## Story 2: Salt Market (playable)
A market on boats and canals, where memories are bought and sold.

| Minutes | Place | What happens |
|---|---|---|
| 0-5 | Bram's noodle boat | Shop: upgrades for blade and gun. |
| 5-17 | The canals | Jump between moving boats. Net throwers. |
| 17-28 | Gunners' walk | Cut bullets back at shooters. New: air shots, Tidespin. |
| 28-38 | Lamp vaults | Puzzle of bells and lamps, shot from range. |
| 38-46 | The Gutter Twins (mini-boss) | Two duelists: parry one, shoot the other. |
| 46-52 | Auction hall | A crowd fight on falling chandeliers. |
| 52-60 | **The Auctioneer** (boss) | Throws memory jars that replay your own moves. |

**Ends:** Kaia finds Teo. He is alive, wears the Harbormaster's coat, and does not know her.

## Stories 3 to 8 (written now, built later)
3. **Rust Yards:** shipyards and cranes. New: hook shot. Boss: Iron Maren, a shipwright in a diving suit.
4. **The Glass Abbey:** the city's memory library. New: a perfect parry slows the world. Boss: the Abbess of Echoes. Kaia learns the Harbormaster once saved Ossen.
5. **The Deep Canals:** Boss: **Teo**. Kaia refuses to kill him and gives him back one memory.
6. **Lighthouse Road:** a storm on the sea wall. New: second air dash. Boss: the Stormwright.
7. **Under Ossen:** the first city, long drowned. Wick turns out to be a spark of her mother's lamp. Boss: the Ferryman.
8. **The Harbormaster's Tower:** Boss: the Harbormaster, who keeps the city sinking so his own daughter's lamp never goes out. Then the Tide Heart. The city stops sinking, and Kaia stays to keep the lamps.

---

# The full game prompt
Give this to the builder, with the game's repository, the studio `remi-2d-and-3d-studio` and `ghost-game-skills`:

```
Build Tidewick from TIDEWICK.md and ROADMAP.md in this repository.

The starting game is already here (the studio's "side-action" game with the combo
kit). Read AGENTS.md, PRODUCT.md and DESIGN.md first. Godot 4.7. Never change kit/.
Your rules go in game/.

Base the hero on ActFeel.preset("pixel480"): 480 x 270, 72 px, sword cuts that cut
bullets, launcher, air cuts, drop cut. Add the revolver, a 9-step parry, the posture
bar and Last Light, the dodge "3D view", Wick's marks and Tidespin, and style ranks.
Read only the studio sections you need: 36, 37 part B, 40 sections 1-4 and 7-9,
18 recipe 3 (combos, spin), 04, 07 step 14 (phones), kit/touch.

Art: try the 3D-to-pixel bake (kit/sprite, rig) and drawn pixels (kit/draw) for Kaia,
show both as pictures, recommend one.

Work milestone by milestone as in ROADMAP.md. Gray boxes first. Every move: a test
without a screen, film it, look at the pictures, then fix. `check` must be green.
Small pull requests. Show me pictures at each step and say what you did not check.
After milestone 1, stop and wait until I have played it.

Phone first: big touch buttons (Attack, Shoot, Jump, Dodge, Parry; Special only when
full), gamepad and keyboard too, 60 fps. Export Android first, then Windows, Mac, web.
Stories 3 to 8 show as locked "Coming soon".

Everything is our own: names, art, music, moves. Never copy anything from another game.
No paid assets or paid services without asking me.
```
