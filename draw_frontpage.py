#!/usr/bin/env python3
"""Render the news-image-20261203 front page: one 1024x1024 PNG.

One page summing up Thursday 3 December 2026: a lead obituary (Warren
Buffett dies at 96), a schematic world map with 8 numbered pins, a UTC
timeline with eight ticks, and 39 dated grid stories across 10 regions
(40 stories total). Deterministic: no clock reads, no network, no
randomness; the date and every story are hardcoded below.
"""

import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W, H = 1024, 1024
MARGIN = 24

PAPER = (250, 248, 242)
INK = (24, 24, 24)
MUTED = (110, 108, 100)
RULE = (200, 196, 186)
RED = (178, 34, 34)
GOLD = (212, 160, 60)
NAVY = (31, 58, 95)
SKY = (214, 228, 238)
LAND = (226, 222, 210)
SEA = (238, 242, 245)
CHIP_BG = (240, 234, 222)

REGION_COLORS = {
    "Middle East": (178, 34, 34),
    "Europe": (31, 58, 95),
    "Asia": (34, 120, 90),
    "India": (200, 110, 20),
    "USA": (90, 60, 140),
    "Latin America": (20, 130, 140),
    "Africa": (160, 90, 30),
    "Oceania": (20, 110, 170),
    "Tech": (70, 70, 70),
    "Sport": (140, 30, 90),
}

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


F_TITLE = font(FONT_BOLD, 34)
F_HEAD = font(FONT_BOLD, 13)
F_SUB = font(FONT_REG, 12)
F_DATE = font(FONT_BOLD, 12)
F_LEAD = font(FONT_BOLD, 30)
F_DECK = font(FONT_REG, 13)
F_CHIP = font(FONT_BOLD, 11)
F_SEC = font(FONT_BOLD, 12)
F_KEY = font(FONT_REG, 11)
F_TICK = font(FONT_BOLD, 10)
F_TIME = font(FONT_BOLD, 11)
F_STORY = font(FONT_REG, 11)
F_FOOT = font(FONT_REG, 10)

# (region, hh:mm UTC, trust 2=confirmed 1=one source 0=unconfirmed, headline)
STORIES = [
    ("Middle East", "00:40", 2, "Gaza talks resume in Cairo after night of shelling"),
    ("Middle East", "03:15", 1, "Hormuz tanker traffic steady as insurers hold rates"),
    ("Middle East", "06:50", 2, "Riyadh unveils solar farm to power 400,000 homes"),
    ("Middle East", "11:20", 0, "Jerusalem dig unearths Roman-era market street"),
    ("Europe", "01:05", 2, "Kyiv grid holds after overnight drone barrage"),
    ("Europe", "04:30", 2, "Brussels agrees joint fund for border rail links"),
    ("Europe", "08:10", 1, "Paris metro strike called off at the last hour"),
    ("Europe", "13:45", 2, "Berlin factory adds night shift for heat pumps"),
    ("Asia", "02:20", 2, "Beijing and Delhi reopen border trade posts"),
    ("Asia", "05:00", 1, "Tokyo runs city-wide quake drill at dawn"),
    ("Asia", "09:35", 2, "Seoul chip plant starts 2-nanometre trial line"),
    ("Asia", "15:05", 0, "Jakarta canals overflow after monsoon downpour"),
    ("India", "03:40", 1, "Delhi smog eases as wind shifts north-east"),
    ("India", "07:25", 2, "Mumbai port clears record container backlog"),
    ("India", "10:15", 2, "Bengaluru satellite team maps crop stress"),
    ("India", "16:30", 1, "Chennai metro opens two new harbour stations"),
    ("USA", "04:05", 2, "Los Angeles crews contain hillside wildfire"),
    ("USA", "08:55", 2, "Washington passes stopgap budget at midnight"),
    ("USA", "12:40", 1, "New York markets rally on cooler inflation"),
    ("USA", "18:20", 2, "Texas grid adds record wind power overnight"),
    ("Latin America", "05:25", 2, "Mexico City opens longest metro line yet"),
    ("Latin America", "09:50", 0, "Sao Paulo rain floods two subway stations"),
    ("Latin America", "14:10", 2, "Buenos Aires inflation slows for third month"),
    ("Latin America", "17:35", 1, "Santiago copper mine restarts after safety halt"),
    ("Africa", "01:50", 1, "Mauritania solar plant lights desert towns"),
    ("Africa", "06:15", 2, "Nairobi tech hub trains 10,000 coders"),
    ("Africa", "10:40", 0, "Lagos grid cuts blackouts with new turbines"),
    ("Africa", "19:05", 2, "Cairo grand museum opens pharaohs gallery"),
    ("Oceania", "02:45", 2, "Tonga volcano ash drifts over Pacific routes"),
    ("Oceania", "07:00", 1, "Sydney heatwave peaks at 41 degrees"),
    ("Oceania", "11:55", 2, "Auckland ferry fleet goes fully electric"),
    ("Oceania", "20:15", 0, "Fiji reef team plants 50,000 corals"),
    ("Tech", "03:10", 2, "New AI chip trains models on half the power"),
    ("Tech", "08:30", 1, "Quantum lab holds qubit steady for an hour"),
    ("Tech", "13:20", 2, "Satellite net adds 60 craft in one launch"),
    ("Tech", "21:40", 2, "Solid-state battery charges in nine minutes"),
    ("Sport", "15:30", 2, "Derby decided by late penalty in front of 60,000"),
    ("Sport", "18:50", 1, "Test match ends in draw after rain delay"),
    ("Sport", "22:05", 2, "Marathon record falls in cool Berlin evening"),
]

# (lon, lat, name, one-line key)
PINS = [
    (116.4, 39.9, "Beijing", "trade posts reopen"),
    (30.5, 50.5, "Kyiv", "grid holds"),
    (34.5, 31.5, "Gaza", "talks resume"),
    (56.3, 26.6, "Hormuz", "tankers steady"),
    (-99.1, 19.4, "Mexico City", "longest metro line"),
    (-16.0, 21.0, "Mauritania", "solar lights towns"),
    (-118.2, 34.1, "Los Angeles", "wildfire contained"),
    (-175.2, -21.1, "Tonga", "volcano ash drifts"),
]

# (hh:mm UTC, label) — eight ticks across the day
TICKS = [
    ("00:40", "Gaza talks"),
    ("03:10", "AI chip"),
    ("06:15", "Nairobi hub"),
    ("09:35", "Seoul chips"),
    ("12:40", "NY rally"),
    ("15:30", "Derby penalty"),
    ("18:20", "Texas wind"),
    ("21:40", "Battery"),
]

CHIPS = ["96 YEARS OLD", "61 YEARS AT THE HELM", "TOOK OVER IN 1965"]


def fit(draw, text, fnt, width):
    """Shorten text with an ellipsis so it fits width in pixels."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + "...", font=fnt) > width:
        text = text[:-1]
    return text + "..."


def trust_mark(draw, cx, cy, level, r=5):
    """Drawn trust mark: filled / half-filled / hollow circle."""
    if level == 2:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)
    elif level == 1:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=1)
        draw.pieslice([cx - r, cy - r, cx + r, cy + r], 90, 270, fill=INK)
    else:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=1)


def pictogram(draw, cx, cy, kind, color):
    """Small geometric pictogram, one shape per story index."""
    s = 5
    if kind == 0:  # four-point star
        draw.polygon([(cx, cy - s), (cx + 2, cy - 2), (cx + s, cy),
                      (cx + 2, cy + 2), (cx, cy + s), (cx - 2, cy + 2),
                      (cx - s, cy), (cx - 2, cy - 2)], fill=color)
    elif kind == 1:  # triangle
        draw.polygon([(cx, cy - s), (cx + s, cy + s), (cx - s, cy + s)], fill=color)
    elif kind == 2:  # diamond
        draw.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], fill=color)
    elif kind == 3:  # square
        draw.rectangle([cx - s, cy - s, cx + s, cy + s], fill=color)
    else:  # ring
        draw.ellipse([cx - s, cy - s, cx + s, cy + s], outline=color, width=2)


def draw_pin(draw, px, py, number, r=11, text_dy=-7, rim=True):
    """Red numbered pin; map pins get a paper-white rim, key pins do not."""
    if rim:
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                     outline=PAPER, width=2)
    else:
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED)
    label = str(number)
    lw = draw.textlength(label, font=F_TICK)
    draw.text((px - lw / 2, py + text_dy), label, font=F_TICK,
              fill=(255, 255, 255))


def story_cell(draw, x, y, index, story, col_w):
    """One grid row: pictogram, trust mark, time, headline, region tag."""
    region, t, trust, headline = story
    color = REGION_COLORS[region]
    pictogram(draw, x + 6, y + 8, index % 5, color)
    trust_mark(draw, x + 22, y + 8, trust)
    draw.text((x + 32, y), t, font=F_TIME, fill=INK)
    head_w = col_w - 32 - 52
    head = fit(draw, headline, F_STORY, head_w)
    draw.text((x + 84, y), head, font=F_STORY, fill=INK)
    draw.text((x + col_w - 48, y), region.split()[0][:4].upper(),
              font=F_TICK, fill=MUTED)


def section_title(draw, x, y, text):
    draw.text((x, y), text, font=F_SEC, fill=RED)
    draw.line([(x, y + 18), (W - MARGIN, y + 18)], fill=RULE, width=1)


def header(draw):
    draw.text((MARGIN, 14), "THE WORLD IN ONE PAGE", font=F_TITLE, fill=INK)
    date = "THURSDAY, 3 DECEMBER 2026"
    dw = draw.textlength(date, font=F_DATE)
    draw.text((W - MARGIN - dw, 26), date, font=F_DATE, fill=INK)
    draw.line([(MARGIN, 58), (W - MARGIN, 58)], fill=INK, width=2)
    draw.text((MARGIN, 64), "40 STORIES  ·  10 REGIONS  ·  ONE FRONT PAGE",
              font=F_SUB, fill=MUTED)


def lead(draw):
    y0 = 92
    draw.text((MARGIN, y0), "OBITUARY  ·  LEAD STORY", font=F_HEAD, fill=RED)
    draw.text((MARGIN, y0 + 20), "Warren Buffett", font=F_LEAD, fill=INK)
    draw.text((MARGIN, y0 + 52), "dies at 96", font=F_LEAD, fill=INK)
    deck = ("The investor who turned a failing textile mill into the world's\n"
            "most watched fortune leaves Berkshire Hathaway to his\n"
            "successors after six decades at the helm.")
    draw.multiline_text((MARGIN, y0 + 96), deck, font=F_DECK, fill=INK, spacing=4)
    cx = MARGIN
    for chip in CHIPS:
        w = draw.textlength(chip, font=F_CHIP) + 18
        draw.rounded_rectangle([cx, y0 + 168, cx + w, y0 + 192],
                               radius=11, fill=CHIP_BG, outline=RULE)
        draw.text((cx + 9, y0 + 174), chip, font=F_CHIP, fill=INK)
        cx += w + 10
    # illustration strip: gold sun, skyline, suited silhouette
    lead_art(draw, 616, y0, 1000, y0 + 200)
    draw.text((616 + 4, y0 + 200 - 16), "OMAHA, NEBRASKA", font=F_TICK, fill=MUTED)


def lead_art(draw, ix0, iy0, ix1, iy1):
    """Draw the lead illustration: sun, skyline, suited silhouette."""
    draw.rectangle([ix0, iy0, ix1, iy1], fill=SKY, outline=RULE)
    draw.ellipse([ix1 - 110, iy0 + 14, ix1 - 30, iy0 + 94], fill=GOLD)
    base = iy1 - 14
    for bx, bw, bh in [(ix0 + 14, 42, 92), (ix0 + 62, 34, 120),
                       (ix0 + 102, 46, 78), (ix0 + 154, 30, 104)]:
        draw.rectangle([bx, base - bh, bx + bw, base], fill=NAVY)
    for wx in range(ix0 + 20, ix0 + 180, 16):
        for wy in range(base - 108, base - 10, 18):
            draw.rectangle([wx, wy, wx + 6, wy + 8], fill=GOLD)
    sx = ix0 + 250
    draw.ellipse([sx - 26, iy0 + 46, sx + 26, iy0 + 98], fill=INK)
    draw.polygon([(sx - 52, iy1 - 14), (sx - 34, iy0 + 104),
                  (sx + 34, iy0 + 104), (sx + 52, iy1 - 14)], fill=INK)
    draw.polygon([(sx - 7, iy0 + 104), (sx + 7, iy0 + 104),
                  (sx, iy0 + 150)], fill=GOLD)


def project(lon, lat, x0, y0, x1, y1):
    """Equirectangular projection into the map box."""
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (75.0 - lat) / 135.0 * (y1 - y0)
    return x, y


def world_map(draw):
    y0 = 300
    section_title(draw, MARGIN, y0, "THE WORLD AT A GLANCE  —  8 PLACES TO WATCH")
    mx0, my0, mx1, my1 = MARGIN, y0 + 26, 700, y0 + 196
    draw.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=RULE)
    # abstract landmasses: a few soft blobs, no real coastline
    for cx, cy, rx, ry in [(150, 400, 90, 34), (300, 385, 110, 42),
                           (470, 400, 120, 40), (600, 430, 80, 30),
                           (210, 460, 70, 24), (520, 460, 90, 26)]:
        draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=LAND)
    for gy in (my0 + 42, my0 + 84, my0 + 126):
        draw.line([(mx0, gy), (mx1, gy)], fill=(224, 230, 234), width=1)
    for i, (lon, lat, name, _note) in enumerate(PINS, start=1):
        px, py = project(lon, lat, mx0 + 8, my0 + 8, mx1 - 8, my1 - 8)
        draw_pin(draw, px, py, i)
    kx = 716
    draw.text((kx, y0 + 26), "WHERE THE PINS SIT", font=F_HEAD, fill=INK)
    for i, (_lon, _lat, name, note) in enumerate(PINS, start=1):
        yy = y0 + 52 + (i - 1) * 20
        draw_pin(draw, kx + 6, yy + 8, i, r=6, text_dy=-5, rim=False)
        draw.text((kx + 20, yy), "%s — %s" % (name, note), font=F_KEY, fill=INK)


def timeline(draw):
    y0 = 512
    section_title(draw, MARGIN, y0, "3 DECEMBER 2026  —  UTC TIMELINE")
    x0, x1, yline = MARGIN + 16, W - MARGIN - 16, y0 + 52
    draw.line([(x0, yline), (x1, yline)], fill=INK, width=2)
    for hour in range(0, 25, 3):
        x = x0 + hour / 24.0 * (x1 - x0)
        draw.line([(x, yline - 5), (x, yline + 5)], fill=INK, width=1)
        lab = "%02d:00" % hour
        lw = draw.textlength(lab, font=F_TICK)
        draw.text((x - lw / 2, yline + 10), lab, font=F_TICK, fill=MUTED)
    for t, lab in TICKS:
        hh, mm = t.split(":")
        frac = (int(hh) + int(mm) / 60.0) / 24.0
        x = x0 + frac * (x1 - x0)
        draw.ellipse([x - 5, yline - 5, x + 5, yline + 5], fill=RED)
        lw = draw.textlength(lab, font=F_TICK)
        draw.text((x - lw / 2, yline - 24), lab, font=F_TICK, fill=INK)


def grid(draw):
    y0 = 592
    section_title(draw, MARGIN, y0, "39 MORE STORIES  —  10 REGIONS, EVERY ONE DATED")
    cols = [MARGIN, 352, 680]
    col_w = 312
    row_h = 27
    for i, story in enumerate(STORIES):
        col = i % 3
        row = i // 3
        x = cols[col]
        y = y0 + 28 + row * row_h
        story_cell(draw, x, y, i, story, col_w)


def footer(draw):
    y0 = 962
    draw.line([(MARGIN, y0), (W - MARGIN, y0)], fill=INK, width=2)
    y = y0 + 10
    draw.text((MARGIN, y), "HOW TO READ THE MARKS:", font=F_HEAD, fill=INK)
    lx = MARGIN + 178
    for level, label in [(2, "confirmed by 2+ wires"),
                         (1, "one source"),
                         (0, "unconfirmed claim")]:
        trust_mark(draw, lx + 6, y + 7, level)
        draw.text((lx + 16, y), label, font=F_FOOT, fill=INK)
        lx += 16 + draw.textlength(label, font=F_FOOT) + 22
    draw.text((MARGIN, y + 22),
              "Sources: Reuters · AP · AFP · Bloomberg · PA  —  The World in One Page · 3 Dec 2026",
              font=F_FOOT, fill=MUTED)
    draw.text((MARGIN, y + 40),
              "Lead illustration drawn for this page. All 40 stories dated 3 December 2026 (UTC).",
              font=F_FOOT, fill=MUTED)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    header(draw)
    lead(draw)
    world_map(draw)
    timeline(draw)
    grid(draw)
    footer(draw)
    return img


def main():
    img = render()
    img.save(OUT, format="PNG")
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (OUT, OUT.stat().st_size, digest))


if __name__ == "__main__":
    main()
