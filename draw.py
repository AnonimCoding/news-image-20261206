#!/usr/bin/env python3
"""Render the front page for news-image-20261206: 'The World Today —
Sunday 6 December 2026'.

Draws the whole 1024x1024 image with Pillow (no network): a zoomed
hand-drawn map of the Gulf as the hero (where three of the day's seven
stories happened), a lead story, and a 2x2 story grid. The design is
deliberately different from the 27 November edition (dot-matrix world
map): this one zooms into one region instead of showing the whole world.

Run: python3 draw.py
Writes entry.png next to this file.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (246, 241, 231)
INK = (20, 20, 20)
RED = (200, 16, 46)
GRAY = (107, 101, 90)
LIGHT_LINE = (180, 172, 155)
LAND = (226, 214, 190)
SEA = (208, 222, 232)
SEA_LABEL = (90, 110, 130)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def tracked(draw, xy, text, fnt, fill, spacing=0):
    """Draw text with extra letter spacing; returns the width used."""
    x, y = xy
    total = 0
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        w = draw.textlength(ch, font=fnt) + spacing
        x += w
        total += w
    return total - spacing if text else 0


def rotated_text(img, xy, text, fnt, fill, angle):
    """Draw text rotated clockwise by angle degrees, top-left at xy."""
    probe = ImageDraw.Draw(img)
    tw = int(probe.textlength(text, font=fnt)) + 8
    fh = fnt.size + 8
    tmp = Image.new("RGBA", (tw, fh), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.text((4, 4), text, font=fnt, fill=fill + (255,))
    rot = tmp.rotate(-angle, expand=True, resample=Image.BICUBIC)
    img.paste(rot, (int(xy[0]), int(xy[1])), rot)


# --- Gulf map -------------------------------------------------------------
# Region: longitude 33..62 E, latitude 13..41 N. Simplified coastlines,
# drawn from the shape of the peninsula, Iran and the Red Sea's African
# shore; checked by rendering and looking at the picture.
LON0, LON1, LAT0, LAT1 = 33.0, 62.0, 13.0, 41.0
MAP_X0, MAP_Y0 = 104, 184
SCALE = 11.29


def geo(lon, lat):
    return (MAP_X0 + (lon - LON0) * SCALE, MAP_Y0 + (LAT1 - lat) * SCALE)


ARABIA = [
    (43.3, 12.7), (42.8, 15.0), (41.5, 18.5), (39.0, 21.5), (37.5, 24.0),
    (35.5, 28.5), (34.8, 29.3), (38.0, 31.0), (41.0, 31.8), (44.0, 31.0),
    (47.0, 30.0), (48.5, 29.5), (50.0, 28.8), (50.8, 26.8), (51.6, 25.8),
    (51.5, 24.6), (54.0, 24.0), (56.5, 26.2), (58.0, 24.5), (59.5, 22.8),
    (58.0, 20.0), (56.0, 17.5), (54.0, 16.5), (51.0, 15.0), (48.0, 14.0),
    (45.0, 12.8),
]
IRAN = [
    (44.0, 41.0), (62.0, 41.0), (62.0, 30.0), (60.5, 27.5), (58.0, 27.3),
    (56.2, 27.0), (54.0, 27.8), (52.0, 28.5), (50.0, 29.3), (48.5, 30.0),
    (47.0, 30.5), (45.0, 31.0), (43.5, 33.5), (43.5, 36.5),
]
# Northern shore of the map (Turkey / Levant), so the map's top edge is
# land rather than open blue where the Mediterranean ends.
TURKEY = [
    (33.0, 41.0), (33.0, 36.5), (35.0, 36.3), (38.0, 36.0), (40.0, 36.8),
    (42.0, 37.5), (44.0, 38.5), (44.0, 41.0),
]
AFRICA = [
    (33.0, 41.0), (33.8, 38.0), (34.5, 34.0), (34.8, 30.0), (35.5, 26.0),
    (36.5, 22.0), (37.5, 19.0), (38.8, 16.0), (40.0, 13.5), (33.0, 13.5),
]

# Story pins on the map: (number, longitude, latitude).
PINS = [
    (1, 56.3, 26.6),   # Strait of Hormuz — F-16 down
    (2, 42.3, 16.7),   # Farasan — Houthi missile hits the port
    (3, 51.5, 25.3),   # Doha — Iran and Saudi ministers meet
]


def draw_gulf_map(img, d, x0, y0, w, h):
    """Zoomed Gulf map: blue sea, tan land, three numbered red pins."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=SEA)
    for poly in (AFRICA, TURKEY, IRAN, ARABIA):
        d.polygon([geo(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=INK, width=2)
    # Country labels.
    f_land = font(SANS_B, 11)
    for text, lon, lat in (("SAUDI ARABIA", 46.5, 21.5),
                           ("IRAN", 53.0, 33.5),
                           ("YEMEN", 45.3, 14.6)):
        cx, cy = geo(lon, lat)
        tw = d.textlength(text, font=f_land)
        d.text((cx - tw / 2, cy - 6), text, font=f_land, fill=GRAY)
    # Sea labels. RED SEA runs from Suez (top-left) to Bab el-Mandeb
    # (bottom-right), so its label runs the same way down (negative
    # angle: Pillow's rotate(-x) here reads bottom-left to top-right).
    f_sea = font(SANS_B, 10)
    rotated_text(img, (158, 396), "RED SEA", f_sea, SEA_LABEL, -60)
    # PERSIAN GULF is a narrow diagonal sea; its label follows the
    # band's axis (about 19 degrees down, left to right) so it stays
    # inside the blue instead of crossing the coasts. The label is
    # centred on geo (52, 27.2); the rotated image is about 77x41 px.
    f_gulf = font(SANS_B, 9)
    rotated_text(img, (282, 318), "PERSIAN GULF", f_gulf, SEA_LABEL, -19)
    # Numbered pins.
    f_pin = font(SANS_B, 14)
    for num, lon, lat in PINS:
        px, py = geo(lon, lat)
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)
        d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=RED,
                  outline=(255, 255, 255), width=2)
        label = str(num)
        tw = d.textlength(label, font=f_pin)
        d.text((px - tw / 2, py - 10), label, font=f_pin,
               fill=(255, 255, 255))
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=INK, width=2)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    L, R = 36, 988  # text margins

    # Outer frame.
    d.rectangle([12, 12, 1011, 1011], outline=INK, width=3)

    # --- Masthead -------------------------------------------------------
    f_mast = font(SERIF_B, 64)
    mast = "THE WORLD TODAY"
    mw = d.textlength(mast, font=f_mast)
    d.text(((W - mw) / 2, 26), mast, font=f_mast, fill=INK)
    d.rectangle([L, 110, R, 113], fill=RED)

    # Dateline row.
    f_date = font(SANS_B, 19)
    d.text((L, 122), "SUNDAY, 6 DECEMBER 2026", font=f_date, fill=RED)
    f_right = font(SANS, 15)
    right = "SEVEN STORIES  ·  ONE DAY"
    d.text((R - d.textlength(right, font=f_right), 125), right,
           font=f_right, fill=INK)
    d.line([L, 150, R, 150], fill=INK, width=1)

    # --- Hero: Gulf map + Gulf index ------------------------------------
    f_kick = font(SANS_B, 14)
    tracked(d, (L, 160), "WHERE THE DAY'S WAR IS — THE GULF AT A GLANCE",
            f_kick, RED, spacing=3)
    draw_gulf_map(img, d, L, 184, 464, 316)

    # Right panel: the three Gulf stories.
    px = 516
    d.text((px, 190), "IN THE GULF", font=font(SANS_B, 16), fill=RED)
    d.line([px, 216, R, 216], fill=INK, width=1)
    f_num = font(SANS_B, 13)
    f_item_kick = font(SANS_B, 12)
    f_item_head = font(SERIF_B, 20)
    f_item_deck = font(SANS, 14)
    gulf_items = [
        (1, "STRAIT OF HORMUZ", "F-16 down; pilot rescued",
         "A U.S. jet goes down near Hormuz on Friday. An uncrewed boat "
         "picks up the pilot — the second such rescue of the war."),
        (2, "FARASAN · RED SEA", "Houthi missile hits the port pier",
         "A ballistic missile strikes Farasan Port; the power-plant "
         "attack is intercepted. The coalition bombs Sanaa in reply."),
        (3, "DOHA", "Iran and Saudi ministers meet",
         "At the Doha Forum, Araghchi says a Gulf dialogue has begun."),
    ]
    iy = 228
    for num, kick, head, deck in gulf_items:
        d.ellipse([px, iy, px + 22, iy + 22], fill=RED)
        lab = str(num)
        tw = d.textlength(lab, font=f_num)
        d.text((px + 11 - tw / 2, iy + 3), lab, font=f_num,
               fill=(255, 255, 255))
        d.text((px + 30, iy + 3), kick, font=f_item_kick, fill=RED)
        yy = iy + 26
        for line in wrap(d, head, f_item_head, R - px):
            d.text((px, yy), line, font=f_item_head, fill=INK)
            yy += 24
        yy += 2
        for line in wrap(d, deck, f_item_deck, R - px):
            d.text((px, yy), line, font=f_item_deck, fill=INK)
            yy += 16
        iy = yy + 8

    # --- Lead story -----------------------------------------------------
    d.rectangle([L, 512, R, 514], fill=INK)
    d.text((L, 524), "LEAD  ·  UNITED STATES / IRAN", font=f_kick, fill=RED)
    f_head = font(SERIF_B, 34)
    lead_head = "F-16 down in the Strait; drone boat saves the pilot"
    d.text((L, 546), lead_head, font=f_head, fill=INK)
    f_deck = font(SANS, 17)
    lead_deck = ("A U.S. jet goes down near Hormuz on Friday and its pilot "
                 "is picked up by an uncrewed boat — the second such rescue "
                 "of the war. Washington investigates a possible "
                 "friendly-fire hit; Iran says it seized the boat.")
    y = 592
    for line in wrap(d, lead_deck, f_deck, R - L):
        d.text((L, y), line, font=f_deck, fill=INK)
        y += 22

    # --- Story grid -----------------------------------------------------
    f_card_kick = font(SANS_B, 12)
    f_card_head = font(SERIF_B, 19)
    f_card_deck = font(SANS, 13)
    cards = [
        (4, "UNITED STATES", "Firing squad ends 17-year case",
         "Fort Hood gunman Nidal Hasan is executed — the first U.S. "
         "military execution in 65 years, and the first by firing squad "
         "since 1945."),
        (5, "PAKISTAN", "Eight hostages executed at mine",
         "Militants storm Barrick's Reko Diq copper-gold site; 950+ "
         "people are evacuated and all seven attackers are killed."),
        (6, "NIGERIA", "62 killed as villages burn",
         "Coordinated attacks in Plateau State raze more than 1,000 "
         "homes; Amnesty International urges the government to act."),
        (7, "RUSSIA · UKRAINE", "Strike hits missile-fuel plant",
         "Ukrainian missiles and drones hit the Redkino chemical plant "
         "in Tver overnight; at least 10 blasts are reported."),
    ]
    col_w = (R - L - 24) // 2
    xs = [L, L + col_w + 24]
    ys = [656, 800]
    for i, (num, kick, head, deck) in enumerate(cards):
        x = xs[i % 2]
        y = ys[i // 2]
        d.ellipse([x, y, x + 22, y + 22], fill=RED)
        lab = str(num)
        tw = d.textlength(lab, font=f_num)
        d.text((x + 11 - tw / 2, y + 3), lab, font=f_num,
               fill=(255, 255, 255))
        d.text((x + 30, y + 3), kick, font=f_card_kick, fill=RED)
        yy = y + 28
        for line in wrap(d, head, f_card_head, col_w):
            d.text((x, yy), line, font=f_card_head, fill=INK)
            yy += 23
        yy += 2
        for line in wrap(d, deck, f_card_deck, col_w):
            d.text((x, yy), line, font=f_card_deck, fill=INK)
            yy += 17

    # --- Also today -----------------------------------------------------
    f_also = font(SANS, 13)
    d.text((L, 944), "ALSO TODAY", font=f_card_kick, fill=RED)
    also1 = ("China tunnel fire kills 26 in Fujian.   ·   Lagarde to lead "
             "the World Economic Forum.")
    d.text((L + 96, 944), also1, font=f_also, fill=INK)
    also2 = "Gaza braces for a new storm after earlier ones hit 220,000 people."
    d.text((L + 96, 962), also2, font=f_also, fill=INK)

    # --- Footer ---------------------------------------------------------
    d.line([L, 982, R, 982], fill=INK, width=1)
    f_foot = font(SANS, 11)
    foot = ("Sources: CNN  ·  AP  ·  Reuters  ·  WSJ  ·  Saudi Press Agency  ·  "
            "Kyiv Independent  ·  CCTV  ·  WEF")
    d.text((L, 990), foot, font=f_foot, fill=GRAY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
