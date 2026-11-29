"""Paint the 28 November 2026 front page: one day's world news, one image.

Fresh implementation for news-image-20261128. Draws a dark-navy newspaper
front page (1024x1024) with a painted Los Angeles earthquake scene as the
hero, ten news cards in a 2x5 grid, and a two-line market ticker (Friday
27 November close -- markets were shut on Saturday 28 November).

Deterministic: fixed RNG seed, no timestamps, no network. Two runs must
produce byte-identical PNG output.
"""

import os
import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---- palette ----
NAVY = (10, 17, 40)
PANEL = (14, 24, 54)
CARD = (17, 28, 61)
CARD_EDGE = (34, 48, 92)
INK = (242, 245, 255)
MUTED = (154, 168, 199)
FAINT = (120, 134, 168)
AMBER = (245, 165, 36)
RED = (229, 72, 77)
TEAL = (45, 212, 191)
VIOLET = (124, 140, 255)
GREEN = (74, 222, 128)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]


def _font(name, size):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise FileNotFoundError("no usable TTF font found for %s" % name)


def fonts():
    return {
        "serif_b": lambda s: _font("DejaVuSerif-Bold.ttf", s),
        "sans_b": lambda s: _font("DejaVuSans-Bold.ttf", s),
        "sans": lambda s: _font("DejaVuSans.ttf", s),
        "mono": lambda s: _font("DejaVuSansMono.ttf", s),
    }


def wrap(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, font, width):
    """Shorten text with an ellipsis until it fits `width`."""
    if draw.textlength(text, font=font) <= width:
        return text
    while text and draw.textlength(text + "...", font=font) > width:
        text = text[:-1]
    return text + "..."


# ---------------------------------------------------------------- hero scene
def paint_quake_scene():
    """Dusk over a shaking Los Angeles skyline: leaning towers, cracked
    ground, the Manhattan Beach pier reaching into the water."""
    rng = random.Random(20261128)
    scene = Image.new("RGB", (600, 272), (24, 16, 48))
    d = ImageDraw.Draw(scene)

    # dusk sky: horizontal bands, violet dusk down to ember orange
    top = (43, 30, 74)
    mid = (150, 66, 52)
    low = (232, 131, 58)
    for y in range(190):
        t = y / 189.0
        if t < 0.55:
            k = t / 0.55
            c = tuple(int(top[i] + (mid[i] - top[i]) * k) for i in range(3))
        else:
            k = (t - 0.55) / 0.45
            c = tuple(int(mid[i] + (low[i] - mid[i]) * k) for i in range(3))
        d.line([(0, y), (600, y)], fill=c)

    # low sun and its glow
    d.ellipse([408, 118, 480, 190], fill=(255, 217, 160))
    d.ellipse([416, 126, 472, 182], fill=(255, 236, 196))
    # birds
    for bx, by, s in [(90, 42, 9), (130, 30, 7), (520, 55, 8)]:
        d.arc([bx - s, by - s // 2, bx, by + s // 2], 200, 340, fill=(30, 20, 55), width=2)
        d.arc([bx, by - s // 2, bx + s, by + s // 2], 200, 340, fill=(30, 20, 55), width=2)

    # far skyline, hazy purple
    far = [(0, 150, 46, 190), (52, 132, 96, 190), (104, 158, 150, 190),
           (300, 140, 348, 190), (356, 160, 400, 190), (470, 146, 520, 190),
           (528, 162, 600, 190)]
    for x0, y0, x1, y1 in far:
        d.rectangle([x0, y0, x1, y1], fill=(52, 36, 84))

    # near towers, dark silhouettes; one leans, one is cracked
    towers = [
        (16, 96, 78, 224, 0), (86, 64, 142, 224, 0), (150, 112, 196, 224, 0),
        (204, 44, 262, 224, 7), (272, 88, 322, 224, 0), (330, 118, 372, 224, 0),
        (380, 70, 436, 224, -5), (444, 108, 500, 224, 0), (508, 84, 566, 224, 0),
    ]
    for x0, y0, x1, y1, lean in towers:
        d.polygon([(x0, y1), (x0, y0), (x1 + lean, y0), (x1 + lean, y1)],
                  fill=(16, 12, 38))
        # lit windows, seeded
        for wy in range(y0 + 12, y1 - 8, 16):
            for wx in range(x0 + 7, x1 - 6, 13):
                if rng.random() < 0.34:
                    d.rectangle([wx, wy, wx + 5, wy + 7], fill=(255, 196, 107))
    # crack down the tallest leaning tower
    crack = [(238, 48), (232, 84), (242, 118), (230, 152), (240, 186), (234, 222)]
    d.line(crack, fill=(255, 107, 74), width=2, joint="curve")

    # ground + water
    d.rectangle([0, 224, 600, 272], fill=(11, 11, 24))
    d.rectangle([0, 224, 600, 236], fill=(27, 42, 82))
    for i in range(14):
        y = 228 + rng.randint(0, 6)
        x = rng.randint(0, 560)
        d.line([(x, y), (x + 34, y)], fill=(64, 96, 150), width=1)

    # Manhattan Beach pier: planks reaching out from the left
    d.rectangle([0, 238, 210, 246], fill=(8, 8, 18))
    for px in range(6, 210, 16):
        d.line([(px, 246), (px, 254)], fill=(8, 8, 18), width=3)
    d.line([(196, 238), (196, 254)], fill=(8, 8, 18), width=3)
    # pier end hut
    d.rectangle([188, 222, 214, 238], fill=(8, 8, 18))

    # cracks racing across the ground
    for start in [(90, 236), (330, 236), (470, 236)]:
        x, y = start
        pts = [(x, y)]
        for _ in range(4):
            x += rng.randint(-26, 26)
            y += rng.randint(4, 10)
            pts.append((x, min(y, 270)))
        d.line(pts, fill=(255, 107, 74), width=2, joint="curve")
    # scattered debris
    for _ in range(26):
        x = rng.randint(10, 590)
        y = rng.randint(240, 268)
        d.ellipse([x, y, x + 2, y + 2], fill=(201, 212, 242))

    # magnitude badge
    d.ellipse([18, 16, 86, 84], fill=AMBER)
    d.ellipse([22, 20, 82, 80], outline=(10, 17, 40), width=2)
    badge_f = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
    d.text((52, 50), "M 5.0", font=badge_f, fill=(10, 17, 40), anchor="mm")
    return scene


# ---------------------------------------------------------------- cards
CARDS = [
    ("MACY'S PARADE \u00b7 NEW YORK", AMBER,
     "Macy's stages its 100th parade \u2014 a day late",
     "First-ever postponement: same balloons and floats, 1,000 clowns, "
     "LL Cool J and Gloria Gaynor join."),
    ("AFGHANISTAN \u00b7 KUNAR", RED,
     "School blast kills 10, wounds 110",
     "Mostly children; the blast came from a neighbouring "
     "mining-explosives depot, officials say."),
    ("ISRAEL \u00b7 POLITICS", VIOLET,
     "Netanyahu offers Eisenkot first turn as PM",
     "Rotation offer for a unity government after the inconclusive "
     "27 October election."),
    ("TAIWAN \u00b7 ELECTIONS", TEAL,
     "Taiwan votes in local polls and nuclear referendum",
     "33 Chinese warplanes flew near the island as 19.6 million voters "
     "went to the polls."),
    ("AUSTRALIA \u00b7 VICTORIA", GREEN,
     "Conservatives end 12 years of Labor in Victoria",
     "Liberal-National coalition wins at least 49 of 88 seats; Jess Wilson "
     "set to be premier."),
    ("GAZA \u00b7 AID", RED,
     "Israeli drone strike kills two MSF staff",
     "Watchmen hit at a Gaza City clinic; 17 MSF staff have been killed "
     "since October 2023."),
    ("MYANMAR \u00b7 CONFLICT", RED,
     "Airstrikes kill 49; wedding venue hit",
     "21 dead, including five children, at a wedding in Moe Bye, witnesses "
     "say; tolls unverified."),
    ("PERU \u00b7 VRAEM", AMBER,
     "Army helicopter crash kills eight",
     "Mi-17 went down on a rescue mission in the coca-growing valley; "
     "the pilot is the sole survivor."),
    ("UKRAINE WAR \u00b7 DRONES", VIOLET,
     "Russia claims 1,246 drones downed in one night",
     "Near-record tally, unverified; Ukraine says it stopped 141 of 162 "
     "Russian drones launched."),
    ("ECONOMY \u00b7 BLACK FRIDAY", GREEN,
     "Black Friday online spend hits record $13.1bn",
     "US shoppers spent 11.1% more than last year, Adobe Analytics reports."),
]

TICKER = [
    "DOW 50,774.94 +1.18%    S&P 500 7,297.49 +1.60%    NASDAQ 24,129.50 +2.31%    NIKKEI 58,711.11 +2.11%    KOSPI 4,915.68 +4.34%",
    "TAIEX 39,308.08 +0.40%    HANG SENG 22,694.77 +2.11%    FTSE 100 10,698.81 +0.84%    DAX 25,441.24 +0.90%    CAC 40 8,156.09 +0.58%",
]


def build(out_path):
    F = fonts()
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # faint vertical gradient on the page
    for y in range(H):
        k = y / (H - 1)
        d.line([(0, y), (W, y)],
               fill=(int(10 + 6 * k), int(17 + 7 * k), int(40 + 10 * k)))

    # ---- masthead ----
    title_f = F["serif_b"](38)
    d.text((28, 26), "THE WORLD IN ONE PAGE", font=title_f, fill=INK)
    d.text((996, 24), "SATURDAY", font=F["sans_b"](15), fill=AMBER, anchor="ra")
    d.text((996, 46), "28 NOVEMBER 2026", font=F["sans_b"](22), fill=INK, anchor="ra")
    d.line([(28, 92), (996, 92)], fill=AMBER, width=2)
    d.text((28, 102), "TEN STORIES FROM ONE DAY  \u00b7  SATURDAY 28 NOVEMBER 2026",
           font=F["sans_b"](13), fill=MUTED)

    # ---- hero panel ----
    d.rounded_rectangle([28, 128, 996, 400], radius=10, fill=PANEL,
                        outline=CARD_EDGE, width=1)
    scene = paint_quake_scene()
    mask = Image.new("L", (600, 272), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 600, 272], radius=10, fill=255)
    # square off the right edge of the scene so it meets the text column
    ImageDraw.Draw(mask).rectangle([590, 0, 600, 272], fill=255)
    img.paste(scene, (28, 128), mask)
    d.line([(628, 128), (628, 400)], fill=CARD_EDGE, width=1)

    hx = 648
    d.text((hx, 148), "LOS ANGELES \u00b7 UNITED STATES",
           font=F["sans_b"](13), fill=AMBER)
    d.line([(hx, 172), (hx + 52, 172)], fill=AMBER, width=2)
    head_f = F["sans_b"](30)
    head_lines = wrap(d, "SHAKEN: 5.0 QUAKE RATTLES LOS ANGELES", head_f, 996 - hx)
    y = 206
    for line in head_lines[:3]:
        d.text((hx, y), line, font=head_f, fill=INK)
        y += 36
    deck_f = F["sans"](15)
    deck = ("Dozens of aftershocks followed the 9:30 a.m. tremor near "
            "Manhattan Beach, the largest M4.5 at 11:41 a.m. Glass "
            "shattered at LAX; the pier closed. No major damage.")
    y = 312
    for line in wrap(d, deck, deck_f, 996 - hx)[:4]:
        d.text((hx, y), line, font=deck_f, fill=(199, 210, 236))
        y += 20

    # ---- ten cards, 2 columns x 5 rows ----
    cw, chh, gx, gy = 474, 88, 20, 10
    x0, y0 = 28, 416
    for i, (tag, colour, head, detail) in enumerate(CARDS):
        cx = x0 + (i % 2) * (cw + gx)
        cy = y0 + (i // 2) * (chh + gy)
        d.rounded_rectangle([cx, cy, cx + cw, cy + chh], radius=8,
                            fill=CARD, outline=CARD_EDGE, width=1)
        d.rounded_rectangle([cx, cy, cx + 5, cy + chh], radius=2, fill=colour)
        tx = cx + 16
        d.text((tx, cy + 8), tag, font=F["sans_b"](12), fill=colour)
        head_f = F["sans_b"](17)
        hl = wrap(d, head, head_f, cw - 28)[:2]
        hy = cy + 25
        for line in hl:
            d.text((tx, hy), line, font=head_f, fill=INK)
            hy += 19
        det_f = F["sans"](12)
        dl = wrap(d, detail, det_f, cw - 28)
        dy = cy + 62
        for li, line in enumerate(dl[:2]):
            if li == 1 and len(dl) > 2:
                line = fit(d, line, det_f, cw - 28)
            d.text((tx, dy), line, font=det_f, fill=MUTED)
            dy += 14

    # ---- market ticker: Friday 27 November close ----
    d.line([(28, 908), (996, 908)], fill=CARD_EDGE, width=1)
    d.text((28, 918), "MARKETS \u00b7 FRIDAY 27 NOVEMBER CLOSE  (US MARKETS SHUT SATURDAY; FRIDAY WAS AN EARLY CLOSE)",
           font=F["sans_b"](12), fill=AMBER)
    mono_size = 15
    while mono_size > 10:
        mono = F["mono"](mono_size)
        if max(d.textlength(t, font=mono) for t in TICKER) <= 968:
            break
        mono_size -= 1
    d.text((28, 940), TICKER[0], font=mono, fill=INK)
    d.text((28, 962), TICKER[1], font=mono, fill=INK)

    # ---- footer ----
    d.text((512, 992),
           "Sources: CNN \u00b7 USA Today \u00b7 AP \u00b7 Reuters \u00b7 MSF \u00b7 Adobe Analytics \u00b7 Peru defence ministry  \u2014  compiled 29 Nov 2026",
           font=F["sans"](11), fill=FAINT, anchor="ma")

    img.save(out_path, "PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
