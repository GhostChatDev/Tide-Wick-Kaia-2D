# Task notes

Written by Ghost Code from the task's records after each save.

## Goal
Hair, robe, face, body and holster each score 9 or more against the target, or 6 rounds are used and the gaps are named; the hero sheet is within 4096 x 4096; the full check says CHECK: PASS with no red text; stand, run, jump, land, one cut and shooting were looked at with nothing cut off, flickerin

## Done
- (nothing was ticked off yet when this was saved)

## Left
- Set up Blender and Godot, study the target picture, save a 'before' preview and the check result (in progress: its work so far is in this save, not checked yet)
- tools/render3d.py and game/hero_body.gd: slim body, long pink ponytail with red ribbon, smaller grown-up face
- tools/render3d.py: one long open robe, wide sleeves, sash, belt, leggings, shoes, holster with gold
- Preview next to the target, score 5 parts, fix the weakest, repeat (at most 6 rounds)
- Paint hero, watch and lamp, import, run the full check, film and look at the 6 moves
- Save scores in QUALITY.md, make the side by side picture, open the pull request without merging

## Decisions
- If the long hair makes the sheet too big, I pack it tighter first and only then lower Kaia's picture sharpness a little
- She gets about 6 heads high mostly from a smaller head and slimmer body, so her joints, reach and hit boxes stay the same
- Watch and lamp are painted again because the check needs it, but their design does not change
- Your message wins over AGENTS.md: I open a pull request and don't push to main

## Files touched
- art/hero.json
- art/hero.png
- art/lamp.json
- art/lamp.png
- art/watch.json
- art/watch.png
- design/MEDIA_PROMPTS.md
- design/reference.jpg
- game/hero_body.gd
- ghost-scratch/make_hero_gif.py
- ghost-scratch/side.py
- tools/kaia3d.py
- tools/kaia_head3d.py
- tools/render3d.py
