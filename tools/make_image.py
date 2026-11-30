#!/usr/bin/env python3
"""Draw the Sunday Globe front page for 29 November 2026.

Renders a classic newspaper front page as a 1024x1024 PNG.
All artwork and text are drawn in code with Pillow; no external
images are used. Output is deterministic: same input, same bytes.

Usage:
    python3 tools/make_image.py [output_path]
Default output is entry.png next to this script's parent directory.
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
MARGIN = 36
INK = (26, 26, 26)
PAPER = (247, 243, 232)
RED = (163, 29, 29)
GREY = (110, 105, 95)
RULE = (26, 26, 26)
SPANISH_RED = (170, 21, 27)
SPANISH_YELLOW = (241, 191, 0)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF = "DejaVuSerif.ttf"
SERIF_BOLD = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_BOLD = "DejaVuSans-Bold.ttf"


def wrap(draw, text, fnt, max_width):
    """Split text into lines that fit max_width, word by word."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_width, fill, leading):
    """Draw wrapped text starting at (x, y); return y below the last line."""
    for line in wrap(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hrule(draw, y, x0, x1, width=2):
    draw.line([(x0, y), (x1, y)], fill=RULE, width=width)


def double_rule(draw, y, x0, x1):
    draw.line([(x0, y), (x1, y)], fill=RULE, width=3)
    draw.line([(x0, y + 5), (x1, y + 5)], fill=RULE, width=1)


def kicker(draw, x, y, text, size=21):
    fnt = font(SANS_BOLD, size)
    draw.text((x, y), text, font=fnt, fill=RED)
    return y + size + 8


def headline(draw, x, y, text, max_width, size=30, leading=37):
    fnt = font(SERIF_BOLD, size)
    return draw_wrapped(draw, x, y, text, fnt, max_width, INK, leading)


def body(draw, x, y, text, max_width, size=20, leading=26):
    fnt = font(SERIF, size)
    return draw_wrapped(draw, x, y, text, fnt, max_width, INK, leading)


def draw_ballot_box(draw, x, y, w, h):
    """A small ballot box with a Spanish-flag ballot going in.

    Everything stays inside the (x, y, w, h) band: label at the top,
    ballot paper half-inserted, box below it.
    """
    box_w, box_h = 118, 54
    bx = x + 12
    by = y + 52
    draw.text((x + 8, y + 2), "THE BALLOT", font=font(SANS_BOLD, 17),
              fill=GREY)
    # ballot paper sticking out of the slot
    draw.rectangle([bx + 34, by - 22, bx + 84, by + 2],
                   fill=(255, 255, 255), outline=INK)
    draw.line([(bx + 38, by - 15), (bx + 80, by - 15)],
              fill=SPANISH_RED, width=4)
    draw.line([(bx + 38, by - 8), (bx + 80, by - 8)],
              fill=SPANISH_YELLOW, width=4)
    draw.line([(bx + 38, by - 1), (bx + 80, by - 1)],
              fill=SPANISH_RED, width=4)
    # the box
    draw.rectangle([bx, by, bx + box_w, by + box_h],
                   fill=(52, 52, 52), outline=INK, width=2)
    draw.rectangle([bx + 34, by - 2, bx + 84, by + 3],
                   fill=(255, 255, 255), outline=INK)
    # flag stripes across the box front
    draw.rectangle([bx, by + 12, bx + box_w, by + 22], fill=SPANISH_RED)
    draw.rectangle([bx, by + 22, bx + box_w, by + 42], fill=SPANISH_YELLOW)
    draw.rectangle([bx, by + 42, bx + box_w, by + 52], fill=SPANISH_RED)


def draw_seat_chart(draw, x, y, w, h):
    """Horizontal bars: PP, Vox, combined, with a 176-seat majority line.

    Seat numbers sit inside the bars in white so nothing collides with
    the dashed majority line. The '176 to win' tag rides on the title
    line, not below the chart, so the band never overflows.
    """
    title = font(SANS_BOLD, 19)
    draw.text((x, y), "SEATS PROJECTED", font=title, fill=INK)
    tag = "176 TO WIN"
    tag_w = draw.textlength(tag, font=title)
    draw.text((x + w - tag_w, y), tag, font=title, fill=RED)
    rows = [
        ("People's Party", 131, 136, (52, 52, 52)),
        ("Vox", 44, 48, SPANISH_RED),
        ("PP + Vox combined", 175, 184, (26, 90, 60)),
    ]
    top = y + 28
    label_w = 188
    bar_area = w - label_w
    scale = bar_area / 200.0  # 200 seats fill the bar area
    majority_x = x + label_w + int(176 * scale)
    row_h = 22
    gap = 5
    num_fnt = font(SANS_BOLD, 18)
    chart_bottom = top + len(rows) * (row_h + gap)
    # Dashed majority line first, so the bars cover it where they pass
    # 176 seats; it stays visible in the gaps and past shorter bars.
    # Stop it above the combined row so it never lines up with that
    # row's white seat number.
    line_bottom = top + 2 * (row_h + gap) - 4
    for yy in range(top - 4, line_bottom, 8):
        draw.line([(majority_x, yy), (majority_x, yy + 5)],
                  fill=RED, width=2)
    for i, (label, lo, hi, colour) in enumerate(rows):
        ry = top + i * (row_h + gap)
        draw.text((x, ry + 1), label, font=font(SANS, 19), fill=INK)
        bx = x + label_w
        bar_w = int(hi * scale)
        draw.rectangle([bx, ry, bx + bar_w, ry + row_h], fill=colour)
        num = "%d-%d" % (lo, hi)
        nw = draw.textlength(num, font=num_fnt)
        draw.text((bx + bar_w - nw - 8, ry + 1), num, font=num_fnt,
                  fill=(255, 255, 255))


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (SIZE, SIZE), PAPER)
    draw = ImageDraw.Draw(img)
    left = MARGIN
    right = SIZE - MARGIN
    width = right - left

    # ---- Masthead ----
    mast = font(SERIF_BOLD, 84)
    title = "The Sunday Globe"
    tw = draw.textlength(title, font=mast)
    draw.text(((SIZE - tw) / 2, 22), title, font=mast, fill=INK)
    double_rule(draw, 128, left, right)

    # ---- Date line ----
    date_fnt = font(SANS_BOLD, 22)
    draw.text((left, 142), "Sunday, 29 November 2026",
              font=date_fnt, fill=INK)
    issue = "No. 334  ·  WORLD EDITION"
    iw = draw.textlength(issue, font=date_fnt)
    draw.text((right - iw, 142), issue, font=date_fnt, fill=INK)
    hrule(draw, 176, left, right, 2)

    # ---- Lead story: Spain ----
    y = kicker(draw, left, 192, "SPAIN DECIDES  ·  SNAP ELECTION", 22)
    y = headline(draw, left, y, "Spain's Right on Course for Majority in Snap Vote",
                 width, size=54, leading=62)
    y = body(draw, left, y + 6,
             "Exit poll puts the conservative People's Party and the far-right "
             "Vox on 175-184 seats - enough to end eight years of Pedro "
             "Sanchez's Socialist rule. Official results due tonight.",
             width, size=24, leading=31)
    hrule(draw, 470, left, right, 1)

    # ---- Illustration band: ballot box + seat chart ----
    draw_ballot_box(draw, left, 482, 190, 108)
    draw_seat_chart(draw, left + 210, 482, width - 210, 108)
    hrule(draw, 606, left, right, 2)

    # ---- Second row: two stories ----
    col_w = (width - 28) // 2
    y2 = 622
    yy = kicker(draw, left, y2, "THE GULF  ·  ECONOMY", 20)
    yy = headline(draw, left, yy, "Tankers Hit Mines in Hormuz as Rial Crashes",
                  col_w, size=29, leading=36)
    body(draw, left, yy + 4,
         "Iran says two oil tankers struck naval mines in the Strait of "
         "Hormuz. The rial slid past 3 million to the dollar for the first "
         "time as inflation nears 90%.",
         col_w, size=20, leading=26)

    x2 = left + col_w + 28
    yy = kicker(draw, x2, y2, "UKRAINE  ·  WAR", 20)
    yy = headline(draw, x2, yy, "Russia Fires 140 Drones; Kyiv Braces for Grid Attack",
                  col_w, size=29, leading=36)
    body(draw, x2, yy + 4,
         "Overnight strikes killed at least three. President Zelenskyy "
         "warned a major attack on Ukraine's power grid is imminent.",
         col_w, size=20, leading=26)
    draw.line([(left + col_w + 14, 622), (left + col_w + 14, 812)],
              fill=GREY, width=1)
    hrule(draw, 824, left, right, 2)

    # ---- Third row: three stories ----
    col3 = (width - 56) // 3
    y3 = 840
    thirds = [
        ("TECHNOLOGY",
         "OpenAI Countersues Apple",
         "OpenAI accuses Apple of stealing AI hardware secrets and "
         "squeezing suppliers."),
        ("SPORT  ·  RUGBY",
         "France Win First Nations Crown",
         "France beat world champions South Africa 40-34 at Twickenham "
         "to take the title."),
        ("SCIENCE  ·  SPACE",
         "Shenzhou-23 Heads for Home",
         "China's craft left its space station with three astronauts "
         "aboard, including Pakistan's first."),
    ]
    for i, (kick, head, text) in enumerate(thirds):
        x = left + i * (col3 + 28)
        yy = kicker(draw, x, y3, kick, 18)
        yy = headline(draw, x, yy, head, col3, size=24, leading=29)
        body(draw, x, yy + 4, text, col3, size=17, leading=22)
        if i < 2:
            draw.line([(x + col3 + 14, y3), (x + col3 + 14, 988)],
                      fill=GREY, width=1)

    # ---- Footer ----
    hrule(draw, 996, left, right, 1)
    foot = font(SANS, 15)
    note = ("All the news of Sunday, 29 November 2026  ·  Sources: Reuters, "
            "AP, CNN, Al Jazeera")
    fw = draw.textlength(note, font=foot)
    draw.text(((SIZE - fw) / 2, 1004), note, font=foot, fill=GREY)

    img.save(out_path, "PNG", optimize=True)


if __name__ == "__main__":
    main()
