# Build plan: Indigo Unfading inside Tidewick, with Kaia as the hero

The owner's request: take the story, areas, enemies, bosses, moves, animations and art of
Indigo Unfading (the files in this folder) and build it in this game. The hero is **Kaia**,
wearing the Indigo hero's design.

## The story, with Kaia
The Painted Lands are a painting, and know it. The Blanch is erasing them and leaves pencil lines
where people stood. Kaia was found as a child at the dye works, with no memory before that day, and
was raised by the old dyer Hanae. The Blanch took Hanae and the village in one night. All Kaia has
left of her is an unfinished portrait. Her robe was dyed in the last indigo vat of the village: the
one colour the Blanch cannot wash out. She walks toward the place the white comes from.

In the data and PDF, read "Sorai" as Kaia and "he" as she ("Sorai's Reflection" is "Kaia's Reflection").

## Her look (art/hero.jpg is the reference)
Black top knot, blue robe (#3F5F8A) with wide sleeves, dark sash, brown boots, brush-blade.
Kaia keeps her own face. She is the most saturated thing on screen.

## Order of work
One step at a time, each checked before the next.

**Now**
1. Kaia in the new design.

**M0, playable: the Paper Terraces in plain shapes**
2. Run and jump with the numbers of data/feel.json, with a test.
3. Light cuts 1 to 3 with the frames of data/moves.json, and a training dummy.
4. Hit feel: freeze, shake, knockback.
5. Heavy, charged heavy, launcher, air cuts, slam.
6. Dash, dash cut, roll, parry.
7. Meter, the two specials, health bar.
8. Husk. Then Smudge Hound. Then Ink Leech.
9. A fight room, then The Blank Ox.

**M1: area 1 finished**
10. Painted backgrounds, sound, music, shop, 3 weapons, hub, saving.

**Later:** areas 2 to 7, the other enemies and bosses, skill tree, both endings.

## Numbers
The pack counts on a 1920 x 1080 screen (hero 128 px). Tidewick counts on 480 x 270. Times stay
the same; distances are converted when each step is built, and written in game/data.gd.

## Open questions for the owner
- Kaia's revolver: the pack has no gun. Until you say otherwise it stays in the game as it is now.
- The old story (Ossen, Teo, the Drowned): this plan replaces it. The old fight stays playable until
  the new one can take its place.
- The premium PDF is in this folder. If this repository is public, do not push it.
