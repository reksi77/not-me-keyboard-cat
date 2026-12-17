#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Deny Everything: The Cat on the Keyboard.

Draws a flat-cartoon scene of a tuxedo cat caught red-pawed: one front
paw is still pressing a giant ENTER key, the monitor behind it reads
"EMAIL SENT TO: ALL STAFF" over a line of keyboard gibberish, and the
cat turns to the viewer with a side-eye whistle of pure innocence.
Its tail, meanwhile, is draped over the UNDO key.

Output: a deterministic 1024x1024 PNG. Written to /output/entry.png
when that directory exists and is writable (the make.fun harness),
and to ./entry.png in the working directory for local runs.
"""

import os

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
S = 2  # supersampling factor for smooth edges

# Palette: high-contrast flat cartoon.
INK = (18, 22, 32)
WALL_TOP = (22, 34, 63)
WALL_BOT = (43, 74, 107)
SCREEN = (255, 246, 224)
RED = (214, 40, 40)
DARK_TEXT = (28, 34, 48)
TEAL = (0, 105, 110)
DESK = (138, 90, 51)
DESK_LINE = (112, 70, 38)
KB_BODY = (38, 46, 64)
KB_TOP = (58, 70, 96)
KEY = (216, 222, 235)
KEY_ALT = (172, 184, 208)
ENTER_FILL = (232, 62, 48)
UNDO_FILL = (250, 197, 66)
CAT_BLACK = (30, 32, 40)
CAT_WHITE = (250, 250, 248)
PINK = (244, 140, 160)
NOSE = (232, 96, 120)

FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_CANDIDATES_MONO = [
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
]


def load_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size * S)
    return ImageFont.load_default()


def sc(box):
    return tuple(v * S for v in box)


def ellipse(d, box, **kw):
    d.ellipse(sc(box), **kw)


def rrect(d, box, radius, **kw):
    d.rounded_rectangle(sc(box), radius=radius * S, **kw)


def poly(d, points, **kw):
    d.polygon([(x * S, y * S) for x, y in points], **kw)


def line(d, points, fill, width):
    d.line([(x * S, y * S) for x, y in points], fill=fill,
           width=width * S, joint="curve")


def text_centered(d, cx, cy, s, font, fill):
    d.text((cx * S, cy * S), s, font=font, fill=fill, anchor="mm")


def draw_background(img, d):
    # Vertical wall gradient, drawn on the small canvas then upscaled.
    small = Image.new("RGB", (1, SIZE))
    for y in range(SIZE):
        t = y / (SIZE - 1)
        small.putpixel((0, y), tuple(
            round(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
            for i in range(3)))
    img.paste(small.resize((SIZE * S, SIZE * S)), (0, 0))
    # Soft halo behind the monitor.
    ellipse(d, (112, -160, 912, 560), fill=(52, 86, 122))
    ellipse(d, (192, -80, 832, 480), fill=(63, 100, 140))


def draw_monitor(d):
    # Stand first so the bezel overlaps it.
    rrect(d, (470, 460, 554, 548), 10, fill=INK)
    ellipse(d, (392, 528, 632, 572), fill=INK)
    # Bezel and glowing screen.
    rrect(d, (56, 44, 968, 482), 34, fill=INK)
    rrect(d, (88, 76, 936, 450), 20, fill=SCREEN)
    # The incriminating message, huge enough for a thumbnail.
    text_centered(d, 562, 132, "EMAIL SENT TO:",
                  load_font(FONT_CANDIDATES_BOLD, 62), DARK_TEXT)
    text_centered(d, 562, 234, "ALL STAFF",
                  load_font(FONT_CANDIDATES_BOLD, 122), RED)
    line(d, [(330, 304), (884, 304)], TEAL, 6)
    text_centered(d, 628, 350, "asdfghjkl;;;;",
                  load_font(FONT_CANDIDATES_MONO, 62), TEAL)
    # Power dot on the bezel.
    ellipse(d, (500, 450, 524, 474), fill=(90, 220, 140))


def draw_desk(d):
    d.rectangle(sc((0, 712, SIZE, SIZE)), fill=DESK)
    for y in (792, 872, 952):
        line(d, [(0, y), (SIZE, y)], DESK_LINE, 5)


def draw_keyboard_base(d):
    # Trapezoid keyboard filling the foreground.
    poly(d, [(36, 796), (988, 796), (1024, 1024), (0, 1024)], fill=KB_BODY)
    poly(d, [(52, 806), (972, 806), (1002, 1006), (22, 1006)], fill=KB_TOP)
    # Rows of blank keys (only ENTER and UNDO get labels, drawn later).
    rows = [(822, 56), (886, 60), (952, 62)]
    for row_y, key_h in rows:
        x = 66
        i = 0
        while x < 920:
            w = 62 if i % 5 else 78
            fill = KEY_ALT if i % 4 == 3 else KEY
            rrect(d, (x, row_y, x + w, row_y + key_h), 10, fill=fill)
            x += w + 14
            i += 1


def draw_special_keys(d):
    # UNDO, bottom-left, about to be covered by the tail.
    rrect(d, (110, 830, 315, 922), 16, fill=UNDO_FILL,
          outline=INK, width=6 * S)
    text_centered(d, 205, 876, "UNDO",
                  load_font(FONT_CANDIDATES_BOLD, 52), DARK_TEXT)
    # The giant ENTER key, pressed down under the paw.
    rrect(d, (636, 852, 916, 982), 20, fill=(150, 30, 24))
    rrect(d, (636, 838, 916, 968), 20, fill=ENTER_FILL,
          outline=INK, width=6 * S)
    text_centered(d, 812, 940, "ENTER",
                  load_font(FONT_CANDIDATES_BOLD, 56), CAT_WHITE)
    # Impact ticks around the pressed key.
    for x1, y1, x2, y2 in [(928, 820, 958, 788), (884, 806, 900, 768),
                           (952, 884, 986, 868)]:
        line(d, [(x1, y1), (x2, y2)], UNDO_FILL, 10)


def draw_cat_body(d):
    # Sitting sideways on the keyboard: big haunch, white chest.
    ellipse(d, (128, 612, 648, 952), fill=CAT_BLACK)
    ellipse(d, (296, 648, 548, 938), fill=CAT_WHITE)
    ellipse(d, (128, 612, 648, 952), outline=INK, width=7 * S)
    # Hind paw planted on the keys, front-left.
    ellipse(d, (232, 944, 402, 1014), fill=CAT_WHITE,
            outline=INK, width=6 * S)
    for x in (288, 326, 362):
        line(d, [(x, 958), (x, 990)], INK, 5)
    # Near front leg resting straight down on the keys.
    line(d, [(458, 692), (470, 918)], INK, 92)
    line(d, [(458, 692), (470, 918)], CAT_BLACK, 78)
    ellipse(d, (404, 900, 544, 968), fill=CAT_WHITE,
            outline=INK, width=6 * S)
    for x in (452, 492):
        line(d, [(x, 920), (x, 948)], INK, 5)
    # Far front leg stretched out to the ENTER key.
    line(d, [(520, 716), (660, 812), (742, 862)], CAT_BLACK, 86)
    line(d, [(520, 716), (660, 812), (742, 862)], INK, 96)
    line(d, [(520, 716), (660, 812), (742, 862)], CAT_BLACK, 82)


def draw_pressing_paw(d):
    # White paw flat on ENTER, toes spread, unmistakably pressing it.
    ellipse(d, (676, 810, 852, 908), fill=CAT_WHITE,
            outline=INK, width=7 * S)
    for x in (726, 768, 810):
        line(d, [(x, 874), (x - 4, 902)], INK, 6)


def draw_tail_over_undo(d):
    # Tail curls from the haunch across the UNDO key, white tip on top
    # of the label: the escape route, conveniently blocked.
    points = [(262, 902), (172, 936), (104, 956), (182, 984),
              (276, 966)]
    line(d, points, INK, 56)
    line(d, points, CAT_BLACK, 44)
    ellipse(d, (258, 898, 336, 962), fill=CAT_WHITE,
            outline=INK, width=6 * S)


def draw_head(d):
    cx, cy = 384, 562
    # Left ear upright; right ear flopped sideways in denial.
    poly(d, [(240, 478), (226, 308), (362, 390)], fill=CAT_BLACK,
         outline=INK, width=7 * S)
    poly(d, [(262, 442), (256, 352), (330, 400)], fill=PINK)
    poly(d, [(452, 408), (616, 388), (548, 522)], fill=CAT_BLACK,
         outline=INK, width=7 * S)
    poly(d, [(484, 428), (574, 412), (540, 488)], fill=PINK)
    # Head: 440px wide, over 40% of the frame.
    ellipse(d, (cx - 202, cy - 182, cx + 202, cy + 182), fill=CAT_BLACK,
            outline=INK, width=8 * S)
    # White blaze and muzzle.
    poly(d, [(cx - 44, cy - 60), (cx + 44, cy - 60), (cx, cy + 92)],
         fill=CAT_WHITE)
    ellipse(d, (cx - 142, cy + 44, cx + 142, cy + 192), fill=CAT_WHITE)
    # Raised innocent brows.
    line(d, [(cx - 142, cy - 102), (cx - 58, cy - 124)], CAT_WHITE, 10)
    line(d, [(cx + 58, cy - 124), (cx + 142, cy - 102)], CAT_WHITE, 10)
    # Side-eye: pupils slid hard toward the ENTER key, lids half down.
    for ex in (cx - 102, cx + 102):
        ellipse(d, (ex - 56, cy - 78, ex + 56, cy + 46), fill=CAT_WHITE,
                outline=INK, width=6 * S)
        ellipse(d, (ex + 8, cy - 40, ex + 52, cy + 18), fill=INK)
        ellipse(d, (ex + 30, cy - 32, ex + 46, cy - 16), fill=CAT_WHITE)
        poly(d, [(ex - 58, cy - 82), (ex + 58, cy - 82),
                 (ex + 58, cy - 52), (ex - 58, cy - 40)], fill=CAT_BLACK)
    # Pink nose and a small whistling mouth, off to one side.
    poly(d, [(cx - 26, cy + 78), (cx + 26, cy + 78), (cx, cy + 108)],
         fill=NOSE, outline=INK, width=4 * S)
    ellipse(d, (cx + 38, cy + 116, cx + 82, cy + 160), fill=CAT_WHITE,
            outline=INK, width=7 * S)
    line(d, [(cx, cy + 108), (cx + 6, cy + 132), (cx + 40, cy + 136)],
         INK, 6)
    # Whiskers.
    for dy, tilt in [(84, -14), (112, 0), (140, 14)]:
        line(d, [(cx - 120, cy + dy), (cx - 252, cy + dy + tilt)],
             CAT_WHITE, 6)
        line(d, [(cx + 120, cy + dy), (cx + 252, cy + dy + tilt)],
             CAT_WHITE, 6)
    # One nervous sweat drop by the flopped ear.
    poly(d, [(624, 452), (654, 506), (594, 506)], fill=(110, 190, 240))
    ellipse(d, (594, 482, 654, 542), fill=(110, 190, 240),
            outline=INK, width=5 * S)


def render():
    img = Image.new("RGB", (SIZE * S, SIZE * S), WALL_TOP)
    d = ImageDraw.Draw(img)
    draw_background(img, d)
    draw_monitor(d)
    draw_desk(d)
    draw_keyboard_base(d)
    draw_cat_body(d)
    draw_special_keys(d)
    draw_pressing_paw(d)
    draw_tail_over_undo(d)
    draw_head(d)
    return img.resize((SIZE, SIZE), Image.LANCZOS)


def main():
    img = render()
    targets = []
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        targets.append("/output/entry.png")
    targets.append(os.path.join(os.getcwd(), "entry.png"))
    written = []
    for path in targets:
        try:
            img.save(path, format="PNG", optimize=True)
            written.append(path)
        except OSError:
            continue
    if not written:
        raise SystemExit("could not write entry.png to any target")
    for path in written:
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
