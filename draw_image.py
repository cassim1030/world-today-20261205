#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news front page (1024x1024 PNG).

Fresh code written for news-image-20261205. Everything is drawn with
Pillow primitives and system fonts; no external images, no network.
Deterministic: no randomness, no timestamps, fixed layout.

Layout (1024 x 1024):
  masthead band        y   0..100   navy, paper name + date
  headline section     y 114..~480  F-16 over the Strait + sea art
  2 x 2 panel grid     y 498..822   Fort Hood / Reko Diq / Russia / Nvidia
  ALSO TODAY           y 830..~978  six short items, two columns
  footer               y 986..1012  sources line
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231, 255)
INK = (24, 24, 22, 255)
MUTED = (92, 88, 80, 255)
NAVY = (20, 33, 61, 255)
NAVY_LT = (34, 52, 88, 255)
GOLD = (198, 154, 60, 255)
RED = (178, 34, 34, 255)
CARD = (255, 255, 255, 255)
RULE = (196, 188, 172, 255)
SKY_TOP = (250, 214, 160, 255)
SKY_MID = (244, 178, 120, 255)
SKY_LOW = (214, 138, 96, 255)
SEA_DEEP = (16, 52, 86, 255)
SEA = (24, 84, 128, 255)
SEA_LT = (52, 122, 168, 255)
FOAM = (235, 244, 248, 255)
JET = (30, 32, 38, 255)
SMOKE = (120, 118, 112, 255)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- text utils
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


def draw_wrapped(draw, x, y, text, fnt, max_w, fill, leading=None, max_lines=None):
    """Draw wrapped text; returns the y just below the last line."""
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    lh = leading if leading is not None else int(fnt.size * 1.28)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def centered(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + int(fnt.size * 1.3)


# ---------------------------------------------------------------- sea art
def draw_sea_scene(draw, x0, y0, x1, y1):
    """Dusk sky, sun, sea, a jet with a smoke trail and a drone boat."""
    # sky: stacked horizontal bands, warm dusk gradient
    bands = 26
    for i in range(bands):
        t = i / (bands - 1)
        r = int(SKY_TOP[0] + (SKY_LOW[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_LOW[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_LOW[2] - SKY_TOP[2]) * t)
        yy0 = y0 + int((y1 - y0) * 0.42 * i / bands)
        yy1 = y0 + int((y1 - y0) * 0.42 * (i + 1) / bands) + 1
        draw.rectangle([x0, yy0, x1, yy1], fill=(r, g, b, 255))
    # low sun
    sun_cx, sun_cy, sun_r = x0 + int((x1 - x0) * 0.78), y0 + int((y1 - y0) * 0.30), 22
    draw.ellipse([sun_cx - sun_r, sun_cy - sun_r, sun_cx + sun_r, sun_cy + sun_r],
                 fill=(255, 236, 190, 255), outline=(232, 180, 110, 255), width=2)
    # sun path on the water
    for k in range(5):
        wdt = 150 - k * 22
        draw.line([sun_cx - wdt // 2, y0 + int((y1 - y0) * 0.55) + k * 9,
                   sun_cx + wdt // 2, y0 + int((y1 - y0) * 0.55) + k * 9],
                  fill=(255, 214, 150, 255), width=3)
    # sea: deep bands
    horizon = y0 + int((y1 - y0) * 0.42)
    for i in range(10):
        t = i / 9
        r = int(SEA_DEEP[0] + (SEA_LT[0] - SEA_DEEP[0]) * t)
        g = int(SEA_DEEP[1] + (SEA_LT[1] - SEA_DEEP[1]) * t)
        b = int(SEA_DEEP[2] + (SEA_LT[2] - SEA_DEEP[2]) * t)
        yy0 = horizon + int((y1 - horizon) * i / 10)
        yy1 = horizon + int((y1 - horizon) * (i + 1) / 10) + 1
        draw.rectangle([x0, yy0, x1, yy1], fill=(r, g, b, 255))
    # wave crests: staggered arcs, deterministic
    for row in range(4):
        wy = horizon + 12 + row * 15
        off = 12 if row % 2 else 0
        for wx in range(x0 + off, x1 - 8, 52):
            draw.arc([wx, wy, wx + 36, wy + 12], start=200, end=340,
                     fill=FOAM, width=2)
    # smoke trail: fading puffs streaming from the jet's tail
    jet_x, jet_y = x0 + int((x1 - x0) * 0.36), y0 + int((y1 - y0) * 0.24)
    for k in range(10):
        t = k / 9
        px = jet_x - 58 - k * 14
        py = jet_y + 2 + int(7 * t)
        rad = 3 + int(6 * t)
        alpha = int(180 - 130 * t)
        draw.ellipse([px - rad, py - rad, px + rad, py + rad],
                     fill=(SMOKE[0], SMOKE[1], SMOKE[2], alpha))
    # jet silhouette, side view, nose right: fuselage + canopy + swept
    # wing below + tail fin above + rear stabiliser. Local coords, nose +x.
    body = [(-58, 2), (-30, -3), (10, -5), (48, -2), (62, 1),
            (48, 4), (10, 6), (-30, 7), (-58, 6)]
    draw.polygon([(jet_x + px, jet_y + py) for px, py in body], fill=JET)
    canopy = [(8, -5), (16, -11), (26, -11), (30, -5)]
    draw.polygon([(jet_x + px, jet_y + py) for px, py in canopy], fill=JET)
    wing = [(6, 4), (-18, 26), (-2, 5)]
    draw.polygon([(jet_x + px, jet_y + py) for px, py in wing], fill=JET)
    fin = [(-44, -3), (-54, -20), (-38, -3)]
    draw.polygon([(jet_x + px, jet_y + py) for px, py in fin], fill=JET)
    stab = [(-48, 5), (-62, 13), (-42, 7)]
    draw.polygon([(jet_x + px, jet_y + py) for px, py in stab], fill=JET)
    # drone boat: low hull, mast, wake
    boat_x, boat_y = x0 + int((x1 - x0) * 0.66), y1 - 26
    draw.polygon([(boat_x - 34, boat_y), (boat_x + 34, boat_y),
                  (boat_x + 24, boat_y + 10), (boat_x - 24, boat_y + 10)],
                 fill=(18, 20, 26, 255))
    draw.rectangle([boat_x - 3, boat_y - 16, boat_x + 3, boat_y], fill=(18, 20, 26, 255))
    draw.ellipse([boat_x - 5, boat_y - 21, boat_x + 5, boat_y - 11],
                 fill=(200, 60, 50, 255))
    for k in range(3):
        draw.line([boat_x - 40 - k * 12, boat_y + 4 + k * 5,
                   boat_x - 58 - k * 12, boat_y + 4 + k * 5],
                  fill=FOAM, width=2)
    draw.rectangle([x0, y0, x1, y1], outline=(120, 110, 96, 255), width=2)


# ---------------------------------------------------------------- panels
def draw_panel(draw, x0, y0, w, h, kicker, kicker_fill, title, facts, source):
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=CARD,
                   outline=(206, 198, 182, 255), width=1)
    draw.rectangle([x0, y0, x0 + w, y0 + 6], fill=kicker_fill)
    pad = 14
    y = y0 + 12
    draw.text((x0 + pad, y), kicker, font=font(SANS_B, 13),
              fill=kicker_fill)
    y += 20
    y = draw_wrapped(draw, x0 + pad, y, title, font(SANS_B, 21),
                     w - 2 * pad, INK, leading=25, max_lines=1)
    y += 5
    for fact in facts:
        y = draw_wrapped(draw, x0 + pad, y, fact, font(SANS, 15),
                         w - 2 * pad, (52, 50, 46, 255), leading=19,
                         max_lines=2)
        y += 3
    sw = draw.textlength(source, font=font(SANS, 12))
    draw.text((x0 + w - pad - sw, y0 + h - 19), source,
              font=font(SANS, 12), fill=MUTED)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER[:3])
    d = ImageDraw.Draw(img, "RGBA")

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 100], fill=NAVY)
    centered(d, W // 2, 12, "THE WORLD TODAY", font(SERIF_B, 46), (255, 255, 255, 255))
    d.rectangle([40, 72, W - 40, 74], fill=GOLD)
    d.text((40, 80), "SATURDAY, 5 DECEMBER 2026",
           font=font(SANS_B, 15), fill=(255, 255, 255, 255))
    tag = "THE DAY IN ONE IMAGE"
    tw = d.textlength(tag, font=font(SANS_B, 15))
    d.text((W - 40 - tw, 80), tag, font=font(SANS_B, 15), fill=GOLD)

    # ---- headline ------------------------------------------------------
    y = 114
    d.text((40, y), "HORMUZ  ·  WAR IN THE GULF",
           font=font(SANS_B, 15), fill=RED)
    y += 24
    d.text((40, y), "F-16 DOWN OVER THE STRAIT",
           font=font(SERIF_B, 48), fill=INK)
    y += 60
    d.text((40, y), "Pilot rescued by drone boat as Iran claims a second jet fell",
           font=font(SERIF_I, 24), fill=(74, 70, 64, 255))
    y += 36
    draw_sea_scene(d, 40, y, W - 40, y + 88)
    y += 88 + 10
    y = draw_wrapped(d, 40, y,
                     "A US Air Force F-16 went down near the Strait of Hormuz; the "
                     "pilot ejected and an unmanned Navy boat pulled him from the "
                     "sea — CENTCOM says he is in good condition.",
                     font(SANS, 17), W - 80, (38, 36, 33, 255), leading=21,
                     max_lines=2)
    y += 3
    y = draw_wrapped(d, 40, y,
                     "Cause still under investigation; US officials say early signs "
                     "point to a surface-to-air missile. Trump: the pilot is in "
                     "\u201cgreat shape.\u201d",
                     font(SANS, 17), W - 80, (38, 36, 33, 255), leading=21,
                     max_lines=2)
    y += 3
    y = draw_wrapped(d, 40, y,
                     "Iran claims a second F-16 was shot down and says it seized a "
                     "US unmanned vessel — neither claim confirmed.",
                     font(SANS, 17), W - 80, (38, 36, 33, 255), leading=21,
                     max_lines=2)
    src = "Sources: AP · CENTCOM · Reuters"
    sw = d.textlength(src, font=font(SANS, 12))
    d.text((W - 40 - sw, y + 2), src, font=font(SANS, 12), fill=MUTED)
    assert y < 480, f"headline overflow at y={y}"

    # ---- divider -------------------------------------------------------
    d.rectangle([40, 486, W - 40, 488], fill=RULE)

    # ---- 2 x 2 panels --------------------------------------------------
    panels = [
        dict(kicker="FORT HOOD  ·  USA", kf=(178, 34, 34, 255),
             title="FIRING SQUAD EXECUTES HASAN",
             facts=["Ex-Army Maj. Nidal Hasan was executed by firing squad "
                    "at Fort Hood, Texas.",
                    "He killed 13 people in the 2009 massacre; the Supreme "
                    "Court refused to stop it."],
             source="Source: AP"),
        dict(kicker="BALOCHISTAN  ·  PAKISTAN", kf=(176, 118, 20, 255),
             title="SIEGE AT THE REKO DIQ MINE",
             facts=["Separatists seized about 30 miners, incl. 2 "
                    "Australians, at the copper-gold mine.",
                    "8 hostages killed; all 7 gunmen dead; about 950 "
                    "people rescued."],
             source="Source: AP"),
        dict(kicker="UKRAINE  ·  DOHA FORUM", kf=(24, 84, 128, 255),
             title="600,000 RUSSIAN TROOPS KILLED",
             facts=["UK spy chief: more than 600,000 Russian troops killed "
                    "since the 2022 invasion.",
                    "Total Russian casualties top 1.6 million; Moscow "
                    "gained ~0.3% of Ukraine this year."],
             source="Source: AP"),
        dict(kicker="TECH  ·  WASHINGTON", kf=(34, 120, 74, 255),
             title="NVIDIA MISSES ITS SEC FILING",
             facts=["Nvidia delays its quarterly report over \u201cmaterial "
                    "weaknesses\u201d in its controls.",
                    "CEO Jensen Huang said \u201cI don\u2019t recall\u201d 200+ "
                    "times in Congress testimony."],
             source="Source: AP"),
    ]
    px, py = 40, 498
    pw, ph, gap = 464, 156, 16
    for i, p in enumerate(panels):
        x = px + (i % 2) * (pw + gap)
        yy = py + (i // 2) * (ph + gap)
        draw_panel(d, x, yy, pw, ph, p["kicker"], p["kf"], p["title"],
                   p["facts"], p["source"])

    # ---- ALSO TODAY ----------------------------------------------------
    ay = 830
    d.text((40, ay), "ALSO TODAY", font=font(SANS_B, 18), fill=NAVY)
    d.rectangle([40, ay + 26, W - 40, ay + 28], fill=NAVY)
    items = [
        ("CHINA", (178, 34, 34, 255),
         "26 killed in a Fujian tunnel truck fire; most were on a bus "
         "trapped behind the lorry."),
        ("GAMBIA", (24, 84, 128, 255),
         "Voters pick a president; Barrow seeks a third term, casting "
         "marbles, not ballots."),
        ("YEMEN", (176, 118, 20, 255),
         "Saudi Arabia blames Houthis for a port attack and steps up "
         "its military response."),
        ("LEBANON", (34, 120, 74, 255),
         "Hezbollah's chief vows more street protests."),
        ("SPACE", (90, 60, 140, 255),
         "China's Tianwen-2 grabs first samples from asteroid "
         "Kamo'oalewa."),
        ("WASHINGTON", (178, 34, 34, 255),
         "Trump names Mike Waltz, ex-UN envoy, as White House press "
         "secretary."),
    ]
    col_w = 464
    for i, (lead, color, text) in enumerate(items):
        x = 40 + (i % 2) * (col_w + gap)
        yy = ay + 38 + (i // 2) * 40
        d.ellipse([x, yy + 4, x + 9, yy + 13], fill=color)
        lead_w = d.textlength(lead + " — ", font=font(SANS_B, 15))
        d.text((x + 16, yy), lead + " — ", font=font(SANS_B, 15), fill=color)
        draw_wrapped(d, x + 16 + lead_w, yy, text, font(SANS, 15),
                     col_w - 16 - lead_w, INK, leading=19, max_lines=2)

    # ---- footer --------------------------------------------------------
    d.rectangle([40, 986, W - 40, 987], fill=RULE)
    centered(d, W // 2, 996,
             "All items first reported 5 December 2026  ·  Sources: AP · Reuters · "
             "CENTCOM · CNSA · CCTV · Xinhua",
             font(SANS, 14), MUTED)

    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    sys.exit(main())
