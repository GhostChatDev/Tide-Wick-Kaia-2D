# Look and feel
References for feel only, never copied: Sekiro's parry, Devil May Cry's sword and gun style, Dust: An Elysian Tail's smooth animation, Dead Cells' speed.

## Look
Pixel art (the owner's latest choice). Kaia is made from our own hero painting (docs/indigo/art/hero.jpg) by tools/kaia_art.py. Foes, and the sprite sheets now in the game, are still 3D models made in Blender and rendered to sprites. Game rules count in a 480 x 270 picture; it is drawn twice as fine. Kaia is about 94 px tall in it. Ponytail and jacket ribbons move like cloth. Painted parallax layers: a flooded clock hall, tall arched windows on a sunset, a great amber clock, brass, moon (the owner's reference for the theme). Red only for danger. Kaia is clearly brighter than the walls.

## Moves (start from ActFeel.preset("pixel480"); every number lives in data with a name)
- Run and jump follow docs/indigo/data/feel.json, with a double jump (run 5.4 px a step, jump 126 px, then 90 px, before SIZE), dash 10 px a step for 18 steps with safe steps.
- Katana: three cuts that climb in weight, launcher (up + attack), three air cuts, drop cut (down + attack), finisher. Cuts slice bullets.
- Revolver: 6 rounds, 8 directions, shots between cuts, shots in the air keep her up, hold for a charged shot that cracks guards; press reload on the glint.
- Parry: 9-step window; a good one freezes 8 steps, rings, sends bullets back and fills the foe's posture bar.
- Posture: full bar = stagger, then Last Light finisher. It drains after 3 s without a hit.
- Dodge: the "3D view": camera zoom 1.12 and a 3 degree tilt over 8 steps, layers slide apart, 4 after-images; perfect dodge gives 0.5 s slow motion. A calm setting turns it off.
- Wick marks foes; from story 2, Tidespin pulls marked foes in and bursts them.

## Impact
Every blow names its weight. Freeze steps light/mid/heavy/finisher: crowds 2/4/6/8, duels 8/10/12/16. Contact pose while time stops. Screen pushed along the blow. Sparks, pieces, white flash, sound, knockback.

## Foes and bosses
Each foe asks one question and warns before it strikes (20 to 34 steps). At most 3 attack at once. Bosses are data with phases; the last blow plays in slow motion.

## Style rank
D C B A S for mixing moves; the same move again is worth less.

## Phone
Left: move. Right: Attack, Shoot, Jump, Dodge, Parry; Special only when the meter is full. Thumbs never hide Kaia. 60 fps. The game saves when it is paused or a call comes in.
