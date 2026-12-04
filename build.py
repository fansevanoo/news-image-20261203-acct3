"""news-image-20261203 — acct 3 (@fansevanoo). Formula: "THURSDAY IN 24 HOURS",
an hour-by-hour UTC timeline of Thursday 3 December 2026. 32 verified stories,
13 drawn scenes, 19 in brief. Pillow, stdlib only, fully deterministic.
All text on the page is English.
"""
import os
from PIL import Image, ImageDraw, ImageFont

from land import POLYS

W, H = 1024, 1024
BASE = os.path.dirname(os.path.abspath(__file__))

# ---- palette (cream paper, navy masthead, crimson accent, 4 time-band colours) ----
CREAM = (247, 243, 232)
PAPER = (252, 250, 244)
NAVY = (27, 42, 74)
NAVY_D = (20, 32, 56)
CRIMSON = (168, 30, 44)
INK = (26, 26, 26)
BODY = (38, 38, 38)
MUTED = (80, 80, 80)
RULE = (180, 172, 150)
GOLD = (198, 134, 14)
GREEN = (31, 122, 74)
BAND = {  # time-of-day bands (UTC)
    "MORNING": (176, 124, 22),    # dawn amber
    "MIDDAY": (46, 111, 163),     # midday steel blue
    "AFTERNOON": (178, 84, 30),   # afternoon burnt orange
    "NIGHT": (59, 59, 109),       # night indigo
}
BAND_BG = {
    "MORNING": (243, 230, 196),
    "MIDDAY": (214, 230, 242),
    "AFTERNOON": (246, 224, 206),
    "NIGHT": (222, 222, 238),
}

LIB = "/usr/share/fonts/truetype/liberation/"
SERIF_B = LIB + "LiberationSerif-Bold.ttf"
SERIF = LIB + "LiberationSerif-Regular.ttf"
SANS = LIB + "LiberationSans-Regular.ttf"
SANS_B = LIB + "LiberationSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


f_title = F(SERIF_B, 37)
f_mast = F(SANS_B, 14)
f_mast_sm = F(SANS_B, 11)
f_sub = F(SANS_B, 11)
f_ruler = F(SANS_B, 11)
f_ruler_sm = F(SANS, 9)
f_num = F(SANS_B, 24)
f_num_lab = F(SANS_B, 10)
f_hero_h = F(SANS_B, 19)
f_hero_d = F(SANS, 12)
f_hero_why = F(SANS_B, 10)
f_card_h = F(SANS_B, 14)
f_card_d = F(SANS, 10)
f_chip = F(SANS_B, 11)
f_region = F(SANS_B, 10)
f_src = F(SANS_B, 10)
f_src_n = F(SANS, 10)
f_badge = F(SANS_B, 9)
f_map_t = F(SANS_B, 14)
f_also_t = F(SANS_B, 14)
f_also = F(SANS, 11)
f_also_n = F(SANS_B, 11)
f_excl = F(SANS_B, 11)
f_foot = F(SANS, 10)


def wrap(d, text, font, width):
    """Greedy word wrap to at most the given pixel width."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_text_lines(d, x, y, lines, font, fill, lh, max_lines=None):
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=font, fill=fill)
    return y + len(lines) * lh


def badge(d, x, y, text):
    """Status badge: green CONFIRMED, amber REPORTED, blue OFFICIAL."""
    col = {"CONFIRMED": GREEN, "REPORTED": (176, 124, 22),
           "OFFICIAL": (46, 111, 163)}[text]
    w = int(d.textlength(text, font=f_badge)) + 12
    d.rounded_rectangle([x, y, x + w, y + 13], radius=3, outline=col, width=1)
    d.text((x + 6, y + 2), text, font=f_badge, fill=col)
    return w


def tag(d, x, y, text, bg=(20, 20, 26)):
    """Small white-on-dark label pill inside a scene (keeps text legible)."""
    w = int(d.textlength(text, font=f_chip)) + 12
    d.rounded_rectangle([x, y, x + w, y + 16], radius=3, fill=bg)
    d.text((x + 6, y + 2), text, font=f_chip, fill=(255, 255, 255))
    return w


def time_chip(d, x, y, clock, band):
    """UTC clock chip coloured by time band."""
    col = BAND[band]
    w = int(d.textlength(clock, font=f_chip)) + 12
    d.rounded_rectangle([x, y, x + w, y + 16], radius=3, fill=col)
    d.text((x + 6, y + 2), clock, font=f_chip, fill=(255, 255, 255))
    return w


def band_of(clock):
    hh = int(clock.split(":")[0])
    if hh < 6:
        return "MORNING"
    if hh < 12:
        return "MIDDAY"
    if hh < 18:
        return "AFTERNOON"
    return "NIGHT"


# ---- story data (facts from RESEARCH.md; do not change) ----
HEROES = [
    dict(num=1, clock="06:47", region="E. EUROPE",
         head="Drone hits Kyiv mall, four killed",
         deck="A Russian drone hit the Oasis mall in Obolon after the "
              "all-clear. Four killed, 26 hurt.",
         why="Civilians now hit in daylight.",
         src="REUTERS · BBC", status="CONFIRMED", scene="kyiv"),
    dict(num=2, clock="06:55", region="GLOBAL",
         head="November tops 2°C for the first time",
         deck="November averaged 2.05°C above pre-industrial levels — the first "
              "month ever past 2°C.",
         why="The 1.5°C goal slips away.",
         src="AP · WMO", status="CONFIRMED", scene="climate"),
    dict(num=3, clock="10:00", region="E. ASIA",
         head="Kim wraps up first China state visit in 44 years",
         deck="Kim toured Tianjin port and a smart factory with Wang Huning, then "
              "boarded his train home.",
         why="First visit in 44 years.",
         src="KCNA · YONHAP", status="CONFIRMED", scene="kim"),
]

CARDS = [
    dict(num=4, clock="08:30", region="S. ASIA",
         head="Nepal lists 3,915 missing as dead",
         deck="3,915 missing from August floods declared dead; toll 5,366.",
         src="REUTERS", status="OFFICIAL", scene="nepal"),
    dict(num=5, clock="08:49", region="MIDDLE EAST",
         head="Winter storm floods 67 Gaza camps",
         deck="67 sites flooded; 4,902 families hit; a boy of five drowned.",
         src="AL JAZEERA · UN", status="CONFIRMED", scene="gaza"),
    dict(num=6, clock="09:16", region="S. ASIA",
         head="India votes to grow parliament to 850 seats",
         deck="Rajya Sabha passed it 177–65; Lok Sabha grows 543 → 850.",
         src="PTI · NEWS18", status="CONFIRMED", scene="india"),
    dict(num=7, clock="13:30", region="N. AMERICA",
         head="US jobless claims lowest since 1969",
         deck="Claims fell to 181,000, lowest since May 1969.",
         src="AP", status="OFFICIAL", scene="jobless"),
    dict(num=8, clock="14:00", region="W. EUROPE",
         head="Germany rushes IRIS-T missiles to Ukraine",
         deck="Berlin orders emergency deliveries after its embassy was hit.",
         src="KYIV INDEPENDENT", status="CONFIRMED", scene="iris"),
    dict(num=9, clock="15:00", region="N. AMERICA",
         head="Senate grills Nvidia chief on China chips",
         deck="Jensen Huang faced the Banking Committee over smuggled chips.",
         src="AL JAZEERA · BBC", status="CONFIRMED", scene="nvidia"),
    dict(num=10, clock="15:30", region="W. EUROPE",
         head="Denmark signs French nuclear pact",
         deck="Denmark joins France's nuclear-deterrence plan; ~12 allies in.",
         src="REUTERS", status="CONFIRMED", scene="pact"),
    dict(num=11, clock="16:00", region="MIDDLE EAST",
         head="Gaza force: 500 troops within 60 days",
         deck="500 troops could deploy to Israeli-held Gaza within 60 days.",
         src="AP · CNA", status="CONFIRMED", scene="isf"),
    dict(num=12, clock="16:45", region="SPORT",
         head="Chess Game 8 drawn, Sindarov leads 5–3",
         deck="Game 8 drawn in 41 moves; Sindarov leads 5–3, needs 2.5 more.",
         src="CHESS.COM", status="CONFIRMED", scene="chess"),
    dict(num=13, clock="20:14", region="SCIENCE",
         head="Clipper flies past Earth",
         deck="Earth flyby at 20:14 UTC calibrates nine instruments.",
         src="NASA", status="CONFIRMED", scene="clipper"),
]

NUMBERS = [
    ("4", "DEAD IN KYIV"),
    ("+2.05°C", "NOVEMBER HEAT"),
    ("550→850", "INDIA SEATS"),
    ("181,000", "US JOBLESS CLAIMS"),
    ("3,915", "NEPAL MISSING"),
    ("20:14", "CLIPPER FLYBY"),
]

ALSO_A = [
    ("01", "Cambodia seizes 3 North Korea ships"),
    ("02", "Prabowo: rare earth worth $200bn+"),
    ("03", "Houthi debris hits Riyadh tower, 4 hurt"),
    ("04", "Nvidia lawyer contradicted Huang"),
    ("05", "Big Tech warns on advanced encryption"),
    ("06", "Myanmar ruler courted as jets hit hospitals"),
    ("11", "Ressa wraps up testimony at Duterte ICC trial"),
    ("14", "Boat toll stands at 224 feared dead"),
    ("17", "US snubs IMF, World Bank chiefs from G20"),
    ("22", "Trump: Nobel ouster proves prize “politically controlled”"),
]
ALSO_B = [
    ("23", "Houthi strike kills Syria navy chief, 3 officers"),
    ("24", "Salvadoran troops secure power plant in Haiti"),
    ("25", "Hezbollah protests block Beirut roads"),
    ("26", "Iran tanker blasts; 163 ships turned back"),
    ("27", "Supreme Court leans against rifle bans"),
    ("28", "Trump team meets AI accord signers"),
    ("30", "Eisenkot gains ground on Netanyahu"),
    ("31", "Senate passes Epstein files bill"),
    ("32", "Bitcoin plunges ~14% in a day"),
]

EXCLUDED = ("Mexico M6.8 quake 30 Nov · Michael Caine died 1 Dec, aged 93 · "
            "Kim visit began 1 Dec · US–Azerbaijan charter signed 1 Dec")

# map pins: (story num, lon, lat)
PINS = [(1, 30.5, 50.4), (2, 10.0, 50.0), (3, 117.2, 39.1), (4, 84.1, 28.4),
        (5, 34.5, 31.5), (6, 77.2, 28.6), (7, -77.0, 38.9), (8, 13.4, 52.5),
        (9, -72.0, 42.0), (10, 2.35, 48.85), (11, 35.8, 32.6),
        (12, 6.14, 46.2), (13, -17.0, 15.0)]

# ---- scene painters: each draws inside box (x, y, w, h) ----
def sc_kyiv(d, x, y, w, h):
    # dusk sky + street
    d.rectangle([x, y, x + w, y + h], fill=(58, 64, 92))
    d.ellipse([x + w - 30, y + 6, x + w - 8, y + 28], fill=(250, 220, 140))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(38, 40, 48))
    for lx in range(0, w, 26):  # street lane dashes
        d.line([x + lx, y + h - 12, x + lx + 12, y + h - 12],
               fill=(200, 190, 120), width=2)
    # second building, left, darker and further away
    d.rectangle([x + 6, y + 52, x + 44, y + h - 26], fill=(120, 130, 160))
    for wy in (60, 72):
        for wx in (12, 24, 36):
            d.rectangle([x + wx, y + wy, x + wx + 6, y + wy + 6],
                        fill=(250, 220, 110))
    # mall block, pale blue-white with columns
    d.rectangle([x + 52, y + 34, x + w - 14, y + h - 26], fill=(214, 226, 238))
    d.rectangle([x + 52, y + 34, x + w - 14, y + 46], fill=(70, 110, 160))
    for i in range(4):
        cx = x + 66 + i * 56
        d.rectangle([cx, y + 46, cx + 12, y + h - 26], fill=(120, 150, 185))
    # lit + broken windows between columns
    for i in range(4):
        wx = x + 84 + i * 56
        col = (250, 210, 90) if i % 2 == 0 else (40, 44, 56)
        d.rectangle([wx, y + 52, wx + 22, y + 66], fill=col)
    d.text((x + 58, y + 36), "OASIS", font=f_chip, fill=(255, 255, 255))
    # fire glow + flames + smoke column on the roof
    d.ellipse([x + w - 92, y + 22, x + w - 40, y + 52], fill=(240, 120, 30))
    d.ellipse([x + w - 80, y + 28, x + w - 54, y + 48], fill=(250, 200, 60))
    for cx, cy, r in [(x + w - 66, y + 8, 12), (x + w - 84, y + 2, 9),
                      (x + w - 48, y + 4, 8)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(110, 110, 118))
    # drone silhouette, top-left
    d.ellipse([x + 60, y + 8, x + 72, y + 16], fill=(20, 20, 26))
    d.line([x + 54, y + 12, x + 78, y + 12], fill=(20, 20, 26), width=2)
    d.line([x + 66, y + 4, x + 66, y + 20], fill=(20, 20, 26), width=1)
    # red truck + ambulance with light bar, people silhouettes
    d.rectangle([x + 52, y + h - 20, x + 96, y + h - 8], fill=(168, 30, 44))
    d.rectangle([x + 104, y + h - 20, x + 146, y + h - 8],
                fill=(250, 250, 250))
    d.rectangle([x + 122, y + h - 17, x + 128, y + h - 11],
                fill=(168, 30, 44))
    d.rectangle([x + 104, y + h - 24, x + 146, y + h - 21],
                fill=(220, 60, 40))
    for px in (160, 172, 184):
        d.ellipse([x + px, y + h - 24, x + px + 5, y + h - 18],
                  fill=(20, 20, 26))
        d.rectangle([x + px, y + h - 18, x + px + 5, y + h - 8],
                    fill=(20, 20, 26))
    tag(d, x + 8, y + h - 22, "4 KILLED")


def sc_climate(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(122, 26, 32))
    # sun with rays, top-right
    d.ellipse([x + w - 52, y + 6, x + w - 26, y + 32], fill=(255, 200, 60))
    for k in range(8):
        import math as _m
        a = _m.pi * k / 4
        d.line([x + w - 39 + int(17 * _m.cos(a)), y + 19 + int(17 * _m.sin(a)),
                x + w - 39 + int(24 * _m.cos(a)), y + 19 + int(24 * _m.sin(a))],
               fill=(255, 200, 60), width=2)
    # globe with highlight arc
    d.ellipse([x + 12, y + 14, x + 78, y + 80], fill=(70, 130, 190))
    d.ellipse([x + 26, y + 26, x + 48, y + 44], fill=(90, 170, 110))
    d.ellipse([x + 44, y + 52, x + 68, y + 70], fill=(90, 170, 110))
    d.arc([x + 16, y + 18, x + 74, y + 76], 200, 320, fill=(180, 220, 240),
          width=2)
    # heat waves (relative to the scene box, not absolute coords)
    for xx in (86, 100, 114):
        d.line([x + xx, y + 18, x + xx + 8, y + 30, x + xx, y + 42,
                x + xx + 8, y + 54], fill=(255, 200, 90), width=3)
    # thermometer with scale ticks
    d.rounded_rectangle([x + w - 46, y + 12, x + w - 30, y + h - 26],
                        radius=8, fill=(250, 250, 250))
    for ty in (22, 34, 46):
        d.line([x + w - 46, y + ty, x + w - 40, y + ty], fill=(120, 120, 120),
               width=1)
    d.rectangle([x + w - 42, y + h - 44, x + w - 34, y + h - 30],
                fill=(220, 60, 40))
    d.ellipse([x + w - 50, y + h - 30, x + w - 26, y + h - 6],
              fill=(220, 60, 40))
    # rising bars with gridlines
    for gy in (y + h - 46, y + h - 66):
        d.line([x + 84, gy, x + w - 60, gy], fill=(200, 120, 110), width=1)
    bars = [(x + 84, 16), (x + 104, 26), (x + 124, 38), (x + 144, 50),
            (x + 164, 62)]
    for bx, bh in bars:
        d.rectangle([bx, y + h - 26 - bh, bx + 14, y + h - 26],
                    fill=(255, 140, 40))
    tag(d, x + 12, y + h - 22, "+2.05°C")


def sc_kim(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(176, 214, 168))
    # sun + clouds
    d.ellipse([x + 12, y + 6, x + 34, y + 28], fill=(255, 220, 110))
    for cx in (70, 190, 260):
        d.ellipse([x + cx, y + 10, x + cx + 34, y + 22], fill=(240, 246, 238))
    d.polygon([(x, y + h), (x + 70, y + 26), (x + 150, y + h)],
              fill=(96, 150, 96))
    d.polygon([(x + 130, y + h), (x + 220, y + 14), (x + w, y + h)],
              fill=(120, 168, 112))
    # port cranes + stacked containers, left
    d.line([x + 8, y + 30, x + 8, y + h - 34], fill=(60, 70, 80), width=3)
    d.line([x + 8, y + 30, x + 46, y + 30], fill=(60, 70, 80), width=3)
    d.line([x + 46, y + 30, x + 46, y + 44], fill=(60, 70, 80), width=2)
    d.rectangle([x + 40, y + 44, x + 56, y + 52], fill=(168, 30, 44))
    for cx, cy, c in [(x + 60, y + h - 50, (200, 120, 40)),
                      (x + 78, y + h - 50, (46, 111, 163)),
                      (x + 69, y + h - 58, (168, 30, 44))]:
        d.rectangle([cx, cy, cx + 16, cy + 7], fill=c)
    # track + ballast
    d.rectangle([x, y + h - 34, x + w, y + h - 22], fill=(120, 120, 120))
    for tx in range(0, w, 18):
        d.line([x + tx, y + h - 32, x + tx, y + h - 24], fill=(90, 90, 90),
               width=2)
    # silver train with green roof stripe, windows, headlight
    d.rectangle([x + 100, y + h - 62, x + w - 30, y + h - 34],
                fill=(232, 232, 228))
    d.rectangle([x + 100, y + h - 62, x + w - 30, y + h - 54],
                fill=(26, 110, 62))
    for i in range(4):
        d.rectangle([x + 112 + i * 40, y + h - 52, x + 136 + i * 40,
                     y + h - 40], fill=(30, 60, 90))
    d.ellipse([x + w - 28, y + h - 48, x + w - 20, y + h - 40],
              fill=(255, 220, 110))
    # red flag on a pole
    d.line([x + w - 40, y + 10, x + w - 40, y + 40], fill=(120, 30, 30),
           width=2)
    d.polygon([(x + w - 40, y + 10), (x + w - 16, y + 16), (x + w - 40, y + 22)],
              fill=(168, 30, 44))
    tag(d, x + 10, y + 6, "TIANJIN", bg=(26, 60, 30))


def sc_nepal(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(168, 196, 222))
    d.ellipse([x + 8, y + 6, x + 30, y + 18], fill=(255, 230, 140))
    for cx in (90, 140):
        d.ellipse([x + cx, y + 4, x + cx + 30, y + 14], fill=(235, 240, 245))
    d.polygon([(x, y + h), (x + 50, y + 8), (x + 110, y + h)], fill=(140, 150, 170))
    d.polygon([(x + 70, y + 14), (x + 84, y + 14), (x + 96, y + 2),
               (x + 108, y + 14), (x + 122, y + 14)], fill=(250, 250, 250))
    d.polygon([(x + 90, y + h), (x + 140, y + 22), (x + w, y + h)],
              fill=(120, 132, 152))
    # flood river + houses + rescue tent
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(110, 150, 190))
    d.line([x + 10, y + h - 8, x + w - 10, y + h - 8], fill=(200, 225, 245),
           width=1)
    d.rectangle([x + 14, y + h - 30, x + 44, y + h - 14], fill=(180, 80, 50))
    d.rectangle([x + 120, y + h - 34, x + 156, y + h - 14], fill=(150, 60, 40))
    d.polygon([(x + 66, y + h - 14), (x + 82, y + h - 30),
               (x + 98, y + h - 14)], fill=(240, 230, 180))
    tag(d, x + 8, y + 4, "3,915", bg=(26, 42, 74))


def sc_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 110, 130))
    for cx in [30, 90, 150]:
        d.ellipse([x + cx, y + 4, x + cx + 44, y + 22], fill=(200, 205, 210))
    for i in range(12):
        rx = x + 8 + i * 15
        d.line([rx, y + 22, rx - 4, y + 36], fill=(200, 220, 240), width=2)
    # flooded tents with poles + guy lines, puddle reflections
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(90, 120, 150))
    for tx in [16, 66, 116]:
        d.polygon([(x + tx, y + h - 14), (x + tx + 20, y + h - 36),
                   (x + tx + 40, y + h - 14)], fill=(220, 220, 210))
        d.line([x + tx + 20, y + h - 36, x + tx + 20, y + h - 40],
               fill=(200, 200, 190), width=1)
        d.line([x + tx + 20, y + h - 36, x + tx - 6, y + h - 14],
               fill=(180, 180, 170), width=1)
    for px in (30, 90, 150):
        d.ellipse([x + px, y + h - 6, x + px + 18, y + h - 2],
                  fill=(160, 190, 215))
    tag(d, x + 8, y + h - 20, "67 CAMPS")


def sc_india(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 228, 200))
    # Indian flag, top-left
    d.rectangle([x + 8, y + 4, x + 34, y + 8], fill=(255, 153, 51))
    d.rectangle([x + 8, y + 8, x + 34, y + 12], fill=(255, 255, 255))
    d.rectangle([x + 8, y + 12, x + 34, y + 16], fill=(19, 136, 8))
    d.ellipse([x + 19, y + 8, x + 23, y + 12], outline=(0, 0, 128))
    # parliament dome + columns + steps
    d.rectangle([x + 30, y + 30, x + w - 30, y + h - 8], fill=(250, 244, 224))
    d.pieslice([x + w // 2 - 34, y + 2, x + w // 2 + 34, y + 44], 180, 360,
               fill=(190, 150, 80))
    d.rectangle([x + w // 2 - 2, y + 0, x + w // 2 + 2, y + 8],
                fill=(190, 150, 80))
    for i in range(5):
        cx = x + 44 + i * 26
        d.rectangle([cx, y + 36, cx + 8, y + h - 8], fill=(200, 170, 110))
    d.rectangle([x + 30, y + h - 8, x + w - 30, y + h - 4],
                fill=(210, 190, 150))
    # seat semicircle, scaled to the box height
    for i in range(12):
        import math as _m
        a = _m.pi * (0.06 + 0.88 * i / 11)
        px = x + w // 2 + int(56 * _m.cos(a)) - 4
        py = y + h - 12 - int((h - 24) * _m.sin(a))
        d.ellipse([px, py, px + 8, py + 8],
                  fill=(46, 111, 163) if i < 8 else (168, 30, 44))
    tag(d, x + 40, y + 2, "550 → 850", bg=(120, 80, 20))


def sc_jobless(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 240, 232))
    # office block silhouette, right
    d.rectangle([x + w - 34, y + 8, x + w - 8, y + h - 12], fill=(150, 170, 180))
    for wy in (14, 24, 34):
        d.rectangle([x + w - 30, y + wy, x + w - 12, y + wy + 5],
                    fill=(250, 240, 140))
    # descending bars with axis + gridlines
    for gy in (y + h - 30, y + h - 42):
        d.line([x + 12, gy, x + w - 40, gy], fill=(190, 205, 190), width=1)
    vals = [30, 25, 20, 15, 10]
    for i, v in enumerate(vals):
        bx = x + 16 + i * 24
        d.rectangle([bx, y + h - 12 - v, bx + 16, y + h - 12],
                    fill=(31, 122, 74))
    d.line([x + 60, y + 6, x + w - 40, y + h - 28], fill=(168, 30, 44),
           width=3)
    d.polygon([(x + w - 50, y + h - 34), (x + w - 36, y + h - 30),
               (x + w - 50, y + h - 22)], fill=(168, 30, 44))
    tag(d, x + 8, y + 2, "181,000", bg=(26, 90, 50))


def sc_iris(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 90, 120))
    for cx in (20, 120):
        d.ellipse([x + cx, y + 6, x + cx + 36, y + 16], fill=(190, 200, 215))
    # radar dish, left
    d.pieslice([x + 6, y + 8, x + 34, y + 36], 270, 360, fill=(220, 220, 220))
    d.line([x + 20, y + 22, x + 14, y + h - 20], fill=(200, 200, 200),
           width=2)
    # missile with smoke trail + burst at the tip
    d.line([x + 44, y + h - 14, x + w - 66, y + 18], fill=(240, 240, 240),
           width=2)
    for t in (0.25, 0.5, 0.75):
        px = x + 44 + int((w - 110) * t)
        py = y + h - 14 - int((h - 32) * t)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(220, 220, 220))
    d.polygon([(x + w - 72, y + 12), (x + w - 50, y + 20),
               (x + w - 72, y + 28)], fill=(220, 220, 220))
    d.rectangle([x + w - 80, y + 16, x + w - 68, y + 24], fill=(168, 30, 44))
    for sx, sy in [(x + w - 44, y + 14), (x + w - 40, y + 24),
                   (x + w - 48, y + 26)]:
        d.line([sx, sy, sx + 6, sy - 4], fill=(255, 220, 100), width=2)
    # launcher truck + ground
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(60, 80, 60))
    d.rectangle([x + 12, y + h - 20, x + 66, y + h - 8], fill=(60, 70, 60))
    d.rectangle([x + 20, y + h - 30, x + 58, y + h - 20], fill=(80, 90, 80))
    d.ellipse([x + 20, y + h - 10, x + 28, y + h - 2], fill=(20, 20, 20))
    d.ellipse([x + 50, y + h - 10, x + 58, y + h - 2], fill=(20, 20, 20))
    tag(d, x + 8, y + 4, "IRIS-T")


def sc_nvidia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(60, 60, 90))
    # capitol dome silhouette, back-right
    d.pieslice([x + w - 66, y + 2, x + w - 10, y + 40], 180, 360,
               fill=(110, 110, 140))
    d.rectangle([x + w - 62, y + 20, x + w - 14, y + 40], fill=(110, 110, 140))
    # hearing desk + microphones + audience heads
    d.rectangle([x + 10, y + h - 26, x + w - 10, y + h - 10],
                fill=(120, 80, 50))
    for mx in [40, 96, 152]:
        d.line([x + mx, y + h - 40, x + mx, y + h - 26], fill=(220, 220, 220),
               width=2)
        d.ellipse([x + mx - 4, y + h - 46, x + mx + 4, y + h - 38],
                  fill=(220, 220, 220))
    for ax in (16, 52, 120, 168):
        d.ellipse([x + ax, y + h - 8, x + ax + 12, y + h + 2],
                  fill=(40, 40, 60))
    # chip with pins
    d.rectangle([x + w // 2 - 22, y + 8, x + w // 2 + 22, y + 52],
                fill=(31, 122, 74))
    for py in (16, 26, 36, 46):
        d.line([x + w // 2 - 28, y + py, x + w // 2 - 22, y + py],
               fill=(200, 200, 200), width=2)
        d.line([x + w // 2 + 22, y + py, x + w // 2 + 28, y + py],
               fill=(200, 200, 200), width=2)
    d.text((x + w // 2 - 16, y + 22), "NVDA", font=f_chip,
           fill=(255, 255, 255))
    tag(d, x + 8, y + h - 16, "SENATE")


def sc_pact(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 228, 214))
    # Eiffel tower mini silhouette, right
    d.polygon([(x + w - 30, y + h - 6), (x + w - 22, y + 6),
               (x + w - 14, y + h - 6)], fill=(90, 90, 100))
    d.line([x + w - 26, y + h - 18, x + w - 18, y + h - 18],
           fill=(90, 90, 100), width=2)
    # French + Danish flags
    for fx, cols in [(14, [(0, 85, 164), (255, 255, 255), (239, 65, 53)]),
                     (86, [(198, 12, 48), (255, 255, 255)])]:
        d.rectangle([x + fx, y + 10, x + fx + 54, y + 34], fill=(255, 255, 255))
        if len(cols) == 3:
            for i, c in enumerate(cols):
                d.rectangle([x + fx + i * 18, y + 10, x + fx + (i + 1) * 18,
                             y + 34], fill=c)
        else:
            d.rectangle([x + fx, y + 10, x + fx + 54, y + 34], fill=cols[0])
            d.rectangle([x + fx + 16, y + 10, x + fx + 24, y + 34],
                        fill=(255, 255, 255))
            d.rectangle([x + fx, y + 18, x + fx + 54, y + 26],
                        fill=(255, 255, 255))
    # document + red seal + ribbon
    d.rectangle([x + 52, y + h - 30, x + w - 52, y + h - 6],
                fill=(250, 250, 246))
    for ly in (y + h - 26, y + h - 20, y + h - 14):
        d.line([x + 58, ly, x + w - 76, ly], fill=(150, 150, 150), width=1)
    d.ellipse([x + w - 66, y + h - 28, x + w - 48, y + h - 10],
              fill=(168, 30, 44))
    d.polygon([(x + w - 62, y + h - 12), (x + w - 58, y + h - 4),
               (x + w - 54, y + h - 12)], fill=(168, 30, 44))
    tag(d, x + 8, y + h - 16, "PARIS", bg=(90, 70, 20))


def sc_isf(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 190, 160))
    d.ellipse([x + w - 26, y + 4, x + w - 8, y + 22], fill=(255, 220, 130))
    for mx in (20, 90, 150):
        d.polygon([(x + mx, y + h - 18), (x + mx + 18, y + h - 38),
                   (x + mx + 36, y + h - 18)], fill=(150, 145, 125))
    # tents + helmets row + flag poles
    for tx in [14, 66, 118]:
        d.polygon([(x + tx, y + h - 18), (x + tx + 22, y + h - 44),
                   (x + tx + 44, y + h - 18)], fill=(110, 120, 90))
        d.line([x + tx + 22, y + h - 44, x + tx + 22, y + h - 50],
               fill=(90, 90, 80), width=1)
        d.polygon([(x + tx + 22, y + h - 50), (x + tx + 32, y + h - 47),
                   (x + tx + 22, y + h - 44)], fill=(46, 111, 163))
    for hx in [30, 90, 150]:
        d.ellipse([x + hx, y + 8, x + hx + 24, y + 26], fill=(60, 80, 60))
        d.rectangle([x + hx - 2, y + 24, x + hx + 26, y + 28],
                    fill=(60, 80, 60))
    # convoy truck, bottom-right
    d.rectangle([x + w - 46, y + h - 16, x + w - 8, y + h - 6],
                fill=(90, 100, 90))
    d.ellipse([x + w - 40, y + h - 8, x + w - 34, y + h - 2],
              fill=(20, 20, 20))
    d.ellipse([x + w - 18, y + h - 8, x + w - 12, y + h - 2],
              fill=(20, 20, 20))
    tag(d, x + 8, y + h - 16, "500 TROOPS", bg=(40, 50, 40))


def sc_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 230, 200))
    # chess clock, top-right
    d.ellipse([x + w - 34, y + 4, x + w - 18, y + 20], fill=(250, 250, 250),
              outline=(60, 60, 60))
    d.ellipse([x + w - 16, y + 4, x + w, y + 20], fill=(250, 250, 250),
              outline=(60, 60, 60))
    d.line([x + w - 26, y + 12, x + w - 22, y + 8], fill=(168, 30, 44),
           width=1)
    d.line([x + w - 8, y + 12, x + w - 4, y + 16], fill=(168, 30, 44),
           width=1)
    n = 6
    cs = min(w, h) // n
    ox, oy = x + (w - cs * n) // 2, y + (h - cs * n) // 2
    d.rectangle([ox - 2, oy - 2, ox + cs * n + 2, oy + cs * n + 2],
                outline=(90, 70, 40), width=2)
    for r in range(n):
        for c in range(n):
            col = (250, 248, 240) if (r + c) % 2 == 0 else (60, 50, 40)
            d.rectangle([ox + c * cs, oy + r * cs, ox + (c + 1) * cs,
                         oy + (r + 1) * cs], fill=col)
    # pawns row + two kings + a queen
    for px, py, col in [(ox + 1 * cs, oy + 1 * cs, (240, 240, 240)),
                        (ox + 4 * cs, oy + 4 * cs, (30, 30, 30)),
                        (ox + 2 * cs, oy + 3 * cs, (240, 240, 240))]:
        d.ellipse([px + 2, py + 2, px + cs - 2, py + cs - 2], fill=col,
                  outline=(120, 120, 120))
    for pc in range(6):
        d.ellipse([ox + pc * cs + 3, oy + 5 * cs + 2,
                   ox + pc * cs + cs - 3, oy + 6 * cs - 2],
                  fill=(30, 30, 30) if pc % 2 else (240, 240, 240),
                  outline=(120, 120, 120))
    tag(d, x + 6, y + 2, "5–3")


def sc_clipper(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 20, 40))
    # sun glare, top-left + stars
    d.ellipse([x + 6, y + 4, x + 20, y + 18], fill=(255, 240, 180))
    for sx, sy in [(40, 10), (80, 26), (120, 8), (150, 34), (60, 44),
                   (100, 6), (170, 12)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3],
                  fill=(255, 255, 255))
    # Jupiter, banded, top-right
    d.ellipse([x + w - 40, y + 30, x + w - 12, y + 50], fill=(210, 170, 120))
    d.rectangle([x + w - 40, y + 37, x + w - 12, y + 40], fill=(170, 120, 80))
    d.rectangle([x + w - 40, y + 43, x + w - 12, y + 46], fill=(230, 200, 150))
    # orbit arc across the scene (strictly inside the box)
    d.arc([x + 10, y + 2, x + w - 6, y + h], 195, 345,
          fill=(200, 200, 220), width=2)
    # Earth: small arc rising from the bottom edge, strictly inside
    d.ellipse([x - 34, y + h - 16, x + 66, y + h], fill=(70, 130, 190))
    d.ellipse([x + 4, y + h - 8, x + 34, y + h], fill=(90, 170, 110))
    d.ellipse([x + 18, y + h - 12, x + 44, y + h - 4], fill=(200, 225, 240))
    # spacecraft + panels + dish, top-right, clear of the Earth arc
    d.rectangle([x + w - 66, y + 10, x + w - 42, y + 24], fill=(220, 220, 220))
    d.rectangle([x + w - 90, y + 13, x + w - 66, y + 21], fill=(40, 90, 180))
    d.rectangle([x + w - 42, y + 13, x + w - 18, y + 21], fill=(40, 90, 180))
    d.line([x + w - 54, y + 24, x + w - 48, y + 30], fill=(200, 200, 200),
           width=2)
    d.ellipse([x + w - 52, y + 28, x + w - 44, y + 34],
              outline=(200, 200, 200), width=1)


SCENES = {"kyiv": sc_kyiv, "climate": sc_climate, "kim": sc_kim,
          "nepal": sc_nepal, "gaza": sc_gaza, "india": sc_india,
          "jobless": sc_jobless, "iris": sc_iris, "nvidia": sc_nvidia,
          "pact": sc_pact, "isf": sc_isf, "chess": sc_chess,
          "clipper": sc_clipper}


# ---- layout ----
def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    X0, X1 = 14, 1010
    CW = X1 - X0  # 996

    # outer frame
    d.rectangle([6, 6, W - 7, H - 7], outline=NAVY, width=2)

    # ---- masthead ----
    d.rectangle([X0, 10, X1, 82], fill=NAVY)
    d.text((X0 + 14, 16), "THE WORLD IN 24 HOURS", font=f_mast,
           fill=(255, 200, 90))
    d.text((X0 + 14, 36), "THURSDAY, 3 DECEMBER 2026", font=f_title,
           fill=(255, 255, 255))
    rt = "32 STORIES · 13 SCENES"
    d.text((X1 - 14 - d.textlength(rt, font=f_mast_sm), 20), rt,
           font=f_mast_sm, fill=(200, 210, 230))

    # ---- subline ----
    sub = "32 SOURCED STORIES  ·  13 DRAWN SCENES  ·  19 IN BRIEF  ·  ALL TIMES UTC"
    d.text(((W - d.textlength(sub, font=f_sub)) / 2, 88), sub, font=f_sub,
           fill=NAVY)

    # ---- hour ruler: 4 time bands across 24h ----
    ry, rh = 106, 30
    segw = CW / 4
    for i, (name, span) in enumerate([("MORNING", "00–06"),
                                      ("MIDDAY", "06–12"),
                                      ("AFTERNOON", "12–18"),
                                      ("NIGHT", "18–24")]):
        sx = X0 + i * segw
        d.rectangle([sx, ry, sx + segw - 1, ry + rh], fill=BAND[name])
        lab = "%s  %s UTC" % (name, span)
        d.text((sx + (segw - d.textlength(lab, font=f_ruler)) / 2, ry + 8),
               lab, font=f_ruler, fill=(255, 255, 255))
    # hour ticks on the ruler's top edge
    for hh in range(0, 25, 3):
        tx = X0 + CW * hh / 24
        d.line([tx, ry, tx, ry + 5], fill=(255, 255, 255), width=1)
        d.text((tx - 6, ry + rh + 1), "", font=f_ruler_sm, fill=MUTED)

    # ---- numbers strip ----
    ny, nh = 140, 56
    d.rectangle([X0, ny, X1, ny + nh], fill=PAPER, outline=RULE, width=1)
    cellw = CW / 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = X0 + i * cellw
        if i:
            d.line([cx, ny + 8, cx, ny + nh - 8], fill=RULE, width=1)
        nw = d.textlength(num, font=f_num)
        d.text((cx + (cellw - nw) / 2, ny + 6), num, font=f_num, fill=NAVY)
        lw = d.textlength(lab, font=f_num_lab)
        d.text((cx + (cellw - lw) / 2, ny + 36), lab, font=f_num_lab,
               fill=MUTED)
    d.text((X0, ny - 1), "", font=f_num_lab, fill=MUTED)

    # ---- heroes ----
    hy, hh = 202, 248
    hw, gap = 326, 9
    for i, s in enumerate(HEROES):
        hx = X0 + i * (hw + gap)
        band = band_of(s["clock"])
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=PAPER, outline=RULE,
                    width=1)
        d.rectangle([hx, hy, hx + hw, hy + 3], fill=BAND[band])
        SCENES[s["scene"]](d, hx + 1, hy + 4, hw - 2, 104)
        # clock chip + region
        cy = hy + 114
        cw = time_chip(d, hx + 10, cy, s["clock"] + " UTC", band)
        d.text((hx + 14 + cw, cy + 2), "%02d · %s" % (s["num"], s["region"]),
               font=f_region, fill=NAVY)
        # headline (2 lines)
        hl = wrap(d, s["head"], f_hero_h, hw - 20)
        draw_text_lines(d, hx + 10, hy + 134, hl, f_hero_h, INK, 21,
                        max_lines=2)
        # deck (2 lines)
        dl = wrap(d, s["deck"], f_hero_d, hw - 20)
        draw_text_lines(d, hx + 10, hy + 180, dl, f_hero_d, BODY, 14,
                        max_lines=2)
        # WHY IT MATTERS box
        wy = hy + 212
        d.rectangle([hx + 10, wy, hx + hw - 10, wy + 17],
                    fill=BAND_BG[band])
        d.text((hx + 16, wy + 3), "WHY IT MATTERS  ", font=f_hero_why,
               fill=BAND[band])
        ww = d.textlength("WHY IT MATTERS  ", font=f_hero_why)
        why = s["why"]
        if d.textlength(why, font=f_hero_d) > hw - 20 - ww - 12:
            why = why[:60]
        d.text((hx + 16 + ww, wy + 3), why, font=f_hero_d, fill=INK)
        # source + badge
        sy = hy + 234
        d.text((hx + 10, sy), s["src"], font=f_src, fill=MUTED)
        bw = badge(d, hx + hw - 10 - 78, sy - 1, s["status"])
        _ = bw

    # ---- small cards, 2 rows x 5 ----
    sw, sgap = 192, 9
    for row in range(2):
        sy0 = 456 + row * 154
        for col in range(5):
            s = CARDS[row * 5 + col]
            sx = X0 + col * (sw + sgap)
            band = band_of(s["clock"])
            d.rectangle([sx, sy0, sx + sw, sy0 + 148], fill=PAPER,
                        outline=RULE, width=1)
            d.rectangle([sx, sy0, sx + sw, sy0 + 3], fill=BAND[band])
            SCENES[s["scene"]](d, sx + 1, sy0 + 4, sw - 2, 52)
            cy = sy0 + 59
            cw = time_chip(d, sx + 8, cy, s["clock"], band)
            d.text((sx + 11 + cw, cy + 2), "%02d · %s" % (s["num"], s["region"]),
                   font=f_region, fill=NAVY)
            hl = wrap(d, s["head"], f_card_h, sw - 16)
            draw_text_lines(d, sx + 8, sy0 + 76, hl, f_card_h, INK, 17,
                            max_lines=2)
            dl = wrap(d, s["deck"], f_card_d, sw - 16)
            draw_text_lines(d, sx + 8, sy0 + 111, dl, f_card_d, BODY,
                            12, max_lines=2)
            d.text((sx + 8, sy0 + 137), s["src"], font=f_src_n, fill=MUTED)
            badge(d, sx + sw - 8 - 62, sy0 + 136, s["status"])

    # ---- bottom: map + also-on ----
    by, bh = 764, 202
    # map (left)
    mx, mw = X0, 410
    d.rectangle([mx, by, mx + mw, by + bh], fill=PAPER, outline=RULE, width=1)
    d.text((mx + 10, by + 8), "THE DAY ON THE MAP", font=f_map_t, fill=NAVY)
    d.text((mx + 10, by + 26), "13 scenes pinned — numbers match the stories",
           font=f_src_n, fill=MUTED)
    mapx, mapy, mapw, maph = mx + 8, by + 44, mw - 16, bh - 66
    d.rectangle([mapx, mapy, mapx + mapw, mapy + maph], fill=(232, 238, 240))
    # land polygons, equirectangular lon -180..180, lat -60..84
    def proj(lon, lat):
        px = mapx + (lon + 180) / 360.0 * mapw
        py = mapy + (84 - lat) / 144.0 * maph
        return (px, py)
    for poly in POLYS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(214, 200, 160), outline=(160, 148, 120))
    # pins with de-collision
    placed = []
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        ox, oy = px, py
        for _ in range(4):
            if all((ox - qx) ** 2 + (oy - qy) ** 2 >= 22 ** 2
                   for qx, qy in placed):
                break
            ox += 15
            oy -= 11
        if (ox, oy) != (px, py):
            d.line([px, py, ox, oy], fill=CRIMSON, width=1)
        placed.append((ox, oy))
        d.ellipse([ox - 8, oy - 8, ox + 8, oy + 8], fill=CRIMSON,
                  outline=(255, 255, 255), width=1)
        t = str(num)
        d.text((ox - d.textlength(t, font=f_badge) / 2, oy - 5), t,
               font=f_badge, fill=(255, 255, 255))
    # also-on (right)
    ax, aw = mx + mw + 9, X1 - (mx + mw + 9)
    d.rectangle([ax, by, ax + aw, by + bh], fill=PAPER, outline=RULE, width=1)
    d.text((ax + 10, by + 8), "ALSO ON THURSDAY 3 DECEMBER", font=f_also_t,
           fill=NAVY)
    d.text((ax + aw - 10 - d.textlength("19 STORIES", font=f_src), by + 10),
           "19 STORIES", font=f_src, fill=MUTED)
    colw = (aw - 20 - 12) / 2
    for ci, col in enumerate([ALSO_A, ALSO_B]):
        cx = ax + 10 + ci * (colw + 12)
        yy = by + 32
        for num, txt in col:
            d.text((cx, yy), num, font=f_also_n, fill=CRIMSON)
            lines = wrap(d, txt, f_also, colw - 24)
            draw_text_lines(d, cx + 22, yy, lines, f_also, INK, 13,
                            max_lines=2)
            yy += len(lines[:2]) * 13 + 3
    # ---- excluded strip ----
    ey = 972
    d.rectangle([X0, ey, X1, ey + 22], fill=(246, 220, 225))
    d.text((X0 + 10, ey + 5), "DATE CHECK — EXCLUDED · NOT 3 DEC:  ",
           font=f_excl, fill=CRIMSON)
    pre = d.textlength("DATE CHECK — EXCLUDED · NOT 3 DEC:  ", font=f_excl)
    d.text((X0 + 10 + pre, ey + 5), EXCLUDED, font=f_src_n, fill=(60, 30, 30))
    # ---- footer ----
    foot = ("SOURCES: REUTERS · AP · AL JAZEERA · BBC · KCNA · NASA · WMO · "
            "COPERNICUS · PTI · CHESS.COM  —  32 STORIES · 13 DRAWN SCENES · "
            "THURSDAY 3 DECEMBER 2026")
    d.text(((W - d.textlength(foot, font=f_foot)) / 2, 1000), foot,
           font=f_foot, fill=MUTED)
    return img


if __name__ == "__main__":
    out = os.path.join(BASE, "entry.png")
    render().save(out, "PNG")
    print("wrote", out)
