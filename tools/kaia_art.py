#!/usr/bin/env python3
"""Kaia's standing picture, made from our own hero painting (docs/indigo/art/hero.jpg).

python3 tools/kaia_art.py   writes her still picture, her head close up and the idle GIF into shots/
"""
import math
from collections import deque

from PIL import Image, ImageDraw

SOURCE = "docs/indigo/art/hero.jpg"
HEIGHT = 188  # sheet px from the top knot to the soles (94 px in the game, twice as fine)
FLOOR_Y = 0.955  # share of the painting below which only its floor shadow is left
PAPER_REACH = 26  # how far a colour may be from the paper and still be background


def cut_out(image):
    """The hero without the paper: flood from the edges, so light parts inside stay."""
    w, h = image.size
    px = image.load()
    paper = px[2, 2]
    seen = set()
    todo = deque([(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)])
    while todo:
        x, y = todo.popleft()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h):
            continue
        r, g, b = px[x, y][:3]
        # paper, or the grey-beige floor shadow under the shoes
        shadow = y > h * 0.9 and r > 150 and r >= g >= b and r - b < 60
        if max(abs(r - paper[0]), abs(g - paper[1]), abs(b - paper[2])) > PAPER_REACH and not shadow:
            continue
        seen.add((x, y))
        todo.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    out = image.convert("RGBA")
    pixels = out.load()
    for x, y in seen:
        pixels[x, y] = (0, 0, 0, 0)
    return out.crop(out.getbbox())


def to_grid(figure):
    """Down to the game's pixel grid, with hard edges like the painting's."""
    width = round(figure.width * HEIGHT / figure.height)
    small = figure.resize((width, HEIGHT), Image.NEAREST)
    small.putalpha(small.getchannel("A").point(lambda a: 255 if a > 127 else 0))
    return small


PAD = 26  # sheet px of room behind her for the tail
ROSE = ((78, 24, 58), (158, 50, 100), (222, 98, 138), (250, 160, 180), (255, 214, 208))
LASH, BROW = (58, 20, 38, 255), (150, 62, 96, 255)


def rose(light):
    """A hair colour of hers for a light of the painted black hair (0 to 110)."""
    at = min(max(light - 12, 0) / 70 * 4, 3.999)
    low, high = ROSE[int(at)], ROSE[int(at) + 1]
    return tuple(round(a + (b - a) * (at % 1)) for a, b in zip(low, high)) + (255,)


def clean_halo(figure):
    """Takes off the pale paper specks round the whole outline, and lone pixels."""
    px = figure.load()
    w, h = figure.size
    for _ in range(3):
        specks = []
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if not a:
                    continue
                near = [(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                bare = sum(not (0 <= i < w and 0 <= j < h) or px[i, j][3] == 0 for i, j in near)
                pale = min(r, g, b) > 85 and max(r, g, b) - min(r, g, b) < 75
                if bare >= 3 or (bare and pale):
                    specks.append((x, y))
        for spot in specks:
            px[spot] = (0, 0, 0, 0)


def her_head(figure):
    """Her own hair and face on the painted head. Numbers are sheet px of the figure."""
    px = figure.load()
    for y in range(40):
        for x in range(64):
            r, g, b, a = px[x, y]
            eye = 49 <= x <= 60 and 20 <= y <= 30
            dark = a and max(r, g, b) < 100 and r - g < 45
            if dark and not eye and not (y >= 34 and x < 46):
                px[x, y] = rose(0.3 * r + 0.6 * g + 0.1 * b)
    skin = px[50, 31]
    pen = ImageDraw.Draw(figure)
    pen.rectangle([50, 20, 58, 29], fill=skin)
    pen.line([(51, 20), (54, 19), (58, 20)], fill=BROW)
    pen.line([(51, 23), (53, 22), (56, 22), (58, 23)], fill=LASH)
    pen.point([(50, 22), (50, 24), (52, 23)], fill=LASH)
    pen.rectangle([52, 24, 53, 27], fill=(250, 246, 244, 255))
    pen.rectangle([54, 23, 56, 24], fill=(16, 66, 86, 255))
    pen.rectangle([54, 25, 56, 27], fill=(42, 186, 180, 255))
    pen.point((54, 24), fill=(255, 255, 255, 255))
    pen.line([(53, 28), (55, 28)], fill=(186, 104, 96, 255))
    pen.line([(51, 30), (52, 30)], fill=(240, 138, 130, 255))
    pen.line([(56, 34), (58, 34)], fill=(206, 76, 100, 255))


def holster(figure):
    """Bellwether in its holster on her near hip, with shells on the belt."""
    pen = ImageDraw.Draw(figure)

    def solid(points, colour, line=(34, 14, 18)):
        pen.polygon(points, fill=colour + (255,), outline=line + (255,))

    def dots(points, colour):
        pen.point(points, fill=colour + (255,))

    leather, lit, shade = (112, 62, 46), (160, 98, 66), (76, 38, 34)
    brass, glint = (214, 160, 70), (255, 226, 148)
    steel, edge = (86, 92, 112), (190, 200, 220)
    for x in (33, 36, 39):  # shells in their loops
        pen.line([(x, 81), (x, 85)], fill=brass + (255,))
        dots([(x, 80)], glint)
    # the grip: dark wood, brass cap, rising over the belt
    solid([(41, 89), (38, 79), (36, 74), (40, 72), (45, 75), (47, 82), (50, 89)], (122, 58, 40))
    pen.line([(40, 75), (43, 79), (46, 87)], fill=(182, 104, 62, 255))
    solid([(35, 73), (39, 70), (42, 72), (37, 76)], brass)
    dots([(39, 72), (43, 82)], glint)
    solid([(47, 84), (51, 82), (52, 85), (50, 88)], steel)  # hammer
    # cylinder and trigger guard above the mouth of the holster
    solid([(41, 88), (52, 87), (53, 95), (42, 96)], steel)
    pen.line([(42, 90), (51, 89)], fill=edge + (255,))
    pen.line([(43, 93), (52, 92)], fill=(52, 54, 74, 255))
    pen.arc([48, 92, 56, 99], 270, 120, fill=brass + (255,))
    # the pouch, down and a little back along the thigh
    solid([(39, 94), (54, 93), (52, 106), (47, 120), (39, 123), (37, 116), (38, 104)], leather)
    solid([(39, 94), (54, 93), (53, 98), (39, 100)], lit)  # folded top
    solid([(38, 104), (42, 101), (41, 116), (39, 121), (37, 116)], shade, shade)
    pen.line([(51, 100), (49, 108), (45, 118), (41, 120)], fill=(212, 168, 116, 255))
    for x, y in ((51, 101), (49, 107), (47, 113), (44, 118)):
        dots([(x, y)], shade)
    solid([(37, 108), (51, 106), (50, 110), (37, 112)], shade)  # thigh strap
    solid([(44, 106), (48, 106), (48, 111), (44, 111)], brass)
    dots([(46, 108), (46, 109)], (34, 14, 18))
    solid([(37, 117), (47, 116), (46, 121), (39, 124)], brass)  # tip
    dots([(40, 119), (41, 119), (42, 119)], glint)
    pen.ellipse([44, 96, 47, 99], fill=brass + (255,), outline=(34, 14, 18, 255))  # stud
    dots([(45, 97)], glint)


def with_tail(figure, sway=0.0):
    """A long high tail behind her and the red ribbon that ties it."""
    out = Image.new("RGBA", (figure.width + PAD, figure.height), (0, 0, 0, 0))
    pen = ImageDraw.Draw(out)

    def shape(points, colour, line=None):
        # the further from the tie, the more it swings
        pen.polygon([(x + PAD + 16 + round(sway * max(12 - x, 0) / 30), y) for x, y in points], fill=colour + (255,), outline=line and line + (255,))

    shape([(13, 7), (4, 6), (-6, 12), (-12, 22), (-13, 34), (-17, 46), (-25, 55), (-14, 54), (-5, 46),
           (-2, 36), (-1, 26), (3, 18), (8, 13), (14, 11)], ROSE[1], ROSE[0])
    shape([(9, 8), (0, 9), (-7, 17), (-9, 28), (-9, 36), (-13, 46), (-6, 40), (-4, 30), (-2, 21), (4, 14)], ROSE[2])
    shape([(5, 9), (-2, 13), (-6, 21), (-6, 27), (-3, 19), (2, 13)], ROSE[3])
    out.alpha_composite(figure, (PAD, 0))
    red, deep = (214, 44, 62), (118, 18, 44)
    shape([(12, 9), (3, 11), (-3, 18), (0, 18), (-1, 22), (7, 16), (13, 13)], red, deep)
    shape([(10, 7), (15, 7), (17, 13), (12, 15), (9, 11)], red, deep)
    pen.line([(PAD + 28, 9), (PAD + 30, 9)], fill=(255, 128, 120, 255))
    return out


def blink(figure):
    """The same head with her eyes shut."""
    shut = figure.copy()
    pen = ImageDraw.Draw(shut)
    pen.rectangle([50, 22, 58, 27], fill=shut.getpixel((50, 31)))
    pen.line([(50, 25), (52, 26), (55, 26), (58, 25)], fill=LASH)
    return shut


def idle(figure, count=16):
    """A breath, the tail a little behind it, and one blink. Her feet never move."""
    frames = []
    for n in range(count):
        turn = math.tau * n / count
        body = blink(figure) if n == 11 else figure
        dressed = with_tail(body, sway=4 * math.sin(turn - 1.2))
        rise = round(1.2 * (1 - math.cos(turn)) / 2 * 1.6)  # 0 to 2 px down on the out breath
        frame = Image.new("RGBA", dressed.size, (20, 27, 54, 255))
        frame.alpha_composite(dressed.crop((0, 80, dressed.width, dressed.height)), (0, 80))
        frame.alpha_composite(dressed.crop((0, 0, dressed.width, 82)), (0, rise))
        frames.append(frame.resize((frame.width * 4, frame.height * 4), Image.NEAREST).convert("RGB"))
    return frames


def main():
    figure = to_grid(cut_out(Image.open(SOURCE).convert("RGB")))
    clean_halo(figure)
    her_head(figure)
    holster(figure)
    frames = idle(figure)
    frames[0].save("shots/kaia-still-big.png")
    frames[0].save("shots/kaia-idle-v2.gif", save_all=True, append_images=frames[1:], duration=110, loop=0)
    figure = with_tail(figure)
    figure.save("shots/kaia-still.png")
    head = figure.crop((16, 0, 96, 56))
    head.resize((head.width * 12, head.height * 12), Image.NEAREST).save("shots/kaia-still-head.png")
    print("figure", figure.size)


if __name__ == "__main__":
    main()
