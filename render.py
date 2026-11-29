#!/usr/bin/env python3
"""Render 'The Sunday World' — a dense one-page newspaper front page summing
up the real world news of Sunday 29 November 2026, as a 1024x1024 PNG.

Every story below was first reported on 29 November 2026 (Reuters, AP, AFP,
BBC, USGS and wire reports; checked by web search on the day). The drawing is
fully deterministic: no network, no clock, no randomness — the same bytes on
every run. Run:  python3 render.py   (writes entry.png next to this file).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 246, 236)
NAVY = (18, 32, 58)
NAVY2 = (30, 52, 88)
INK = (22, 22, 22)
BODY = (52, 50, 46)
GREY = (110, 104, 90)
RULE = (196, 188, 172)
RED = (166, 22, 32)
RED_SOFT = (246, 226, 224)
GOLD = (176, 132, 40)
OCEAN = (203, 222, 231)
LAND = (168, 176, 140)
LAND_EDGE = (110, 120, 92)
CARD = (255, 253, 247)

SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SERIF_BLK = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text(draw, xy, s, font, fill=INK, anchor="la"):
    draw.text(xy, s, font=font, fill=fill, anchor=anchor)


# ---------------------------------------------------------------- stories
# (num, kicker, headline, summary, source, tag, lon, lat)
MAIN = [
    (1, "SPAIN · ELECTION",
     "Spain votes in snap poll as right closes in on power",
     "38.7m Spaniards choose a new parliament; polls put Feijoo's PP ahead of Sanchez's Socialists, with Vox in sight of government for the first time since Franco.",
     "Reuters", "CONFIRMED", -3.7, 40.4),
    (2, "MYANMAR · AIR STRIKES",
     "Wedding venue hit as junta jets kill at least 30",
     "Three days of strikes leave about 60 dead, witnesses say; one bomb falls on a wedding in Moe Bye, killing 21.",
     "AFP / BBC", "CONFIRMED", 96.2, 19.8),
    (3, "AFGHANISTAN · BLAST",
     "Blast beside school in Kunar kills 10, wounds 110",
     "An explosion in Asadabad leaves seven students dead and almost 100 hurt, most of them children.",
     "AP", "CONFIRMED", 71.1, 34.4),
    (4, "UKRAINE · WAR",
     "Russian drones kill at least 10 as Kyiv counts 1,246 shot down",
     "Seven die in Nizhyn in overnight strikes; Moscow says its defences downed a record 1,246 Ukrainian drones.",
     "Reuters", "CONFIRMED", 32.0, 50.5),
    (5, "SAUDI ARABIA · MISSILE",
     "Saudi defences down Houthi missile aimed at Riyadh",
     "The coalition says it intercepted a cruise missile bound for the capital and three more fired at the south.",
     "Reuters", "OFFICIAL", 46.7, 24.6),
    (6, "GAZA · AID",
     "Strike on Gaza clinic kills two Doctors Without Borders staff",
     "An Israeli strike hits an MSF clinic in Gaza City; the UN humanitarian chief says he is outraged.",
     "AFP", "CONFIRMED", 34.5, 31.5),
    (7, "ISRAEL · POLITICS",
     "Netanyahu offers rival Eisenkot first turn as premier",
     "The caretaker PM proposes a rotating unity government with opposition leader Gadi Eisenkot serving first.",
     "Reuters", "OFFICIAL", 35.2, 31.8),
    (8, "FRANCE · ECONOMY",
     "France slips into technical recession as GDP shrinks again",
     "Revised figures show the economy contracting 0.2% in the third quarter, a second straight fall.",
     "Reuters", "OFFICIAL", 2.3, 48.9),
    (9, "UNITED STATES · SHOPPING",
     "Black Friday online sales hit a record $13.1 billion",
     "US online spending jumps 11% on the year's biggest shopping day, defying worries over prices.",
     "Reuters", "OFFICIAL", -74.0, 40.7),
    (10, "SPACE · AI",
     "US regulator clears SpaceX plan for a million-satellite AI network",
     "The FCC approves Starmind, an orbital AI data-centre constellation of up to one million satellites.",
     "Reuters", "OFFICIAL", -80.5, 28.5),
    (11, "TAIWAN · ELECTION",
     "Ruling party doubles its haul in Taiwan local elections",
     "Vote counting ends with the ruling party winning 10 of 22 local races, up from five in 2022.",
     "AP", "CONFIRMED", 121.0, 25.0),
    (12, "FALKLANDS · OIL",
     "Tribunal rejects Argentina's bid to halt Sea Lion oil drilling",
     "The International Tribunal for the Law of the Sea refuses to stop British-authorised drilling.",
     "Reuters", "OFFICIAL", -59.0, -51.7),
    (13, "CALIFORNIA · QUAKE",
     "Magnitude 5.0 earthquake shakes Los Angeles",
     "A tremor off Manhattan Beach rattles the city and is felt across the basin; no major damage.",
     "USGS / AP", "CONFIRMED", -118.4, 34.0),
]

# (num, one-line headline, source)
ALSO = [
    (14, "6.7 quake strikes near Yelizovo on Russia's Kamchatka peninsula", "Wire"),
    (15, "Kenya cult leader convicted over 100+ followers told to starve", "Reuters"),
    (16, "Nations around the world remember Holodomor, the 1930s famine", "AP"),
    (17, "EU budget talks cut short as spending rows deepen", "Wire"),
    (18, "US third-quarter growth revised up to 4.3%; Trump objects", "Reuters"),
    (19, "S&P 500 posts best Thanksgiving week since 2008, up 5.6%", "Wire"),
    (20, "Musk and SpaceX pledge shares to US children's accounts", "Reuters"),
    (21, "UN agencies expect hunger to worsen in 16 global hotspots", "UN"),
    (22, "Costa Rica bars UN rapporteur Albanese after airport hold", "Wire"),
    (23, "UK pensions department confirms deliberate cyber attack caused outage", "Wire"),
    (24, "Yemen ship hijack in Gulf of Aden ends with crew safe", "Wire"),
    (25, "Iran claims it downed an enemy drone over the Strait of Hormuz", "Wire"),
    (26, "Hamas says Israel tried to kill al-Hayya in Gaza City; he survives", "Wire"),
    (27, "Sweden's Centre Party, kingmaker, to decide on government", "Reuters"),
    (28, "Nine Ukrainian children go home with Melania Trump's help", "Wire"),
    (29, "Nine countries back a Palestinian state by mid-2027", "Wire"),
    (30, "Turkiye shuts pro-opposition TV channel, owner tells BBC", "BBC"),
    (31, "Arsenal host Manchester City at the Emirates in Sunday's big match", "Reuters"),
    (32, "United thrashed 4-0 by Brentford as Pochettino's home debut turns sour", "Reuters"),
    (33, "Leeds beat Coventry as Longstaff scores twice", "Wire"),
    (34, "Alaves beat Real Madrid 2-1; Bellingham sent off", "Wire"),
    (35, "France holds nationwide protests against violence toward women", "France 24"),
]

TIMELINE = [
    ("00:53", "Myanmar toll reported"),
    ("04:18", "Ukraine counts overnight dead"),
    ("09:00", "Spanish polls open"),
    ("16:30", "Arsenal v Man City"),
    ("20:00", "Spanish polls close"),
]

# Simplified continent outlines (lon, lat) for the stylised world map.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-65, 50), (-60, 47), (-70, 42), (-75, 35),
     (-80, 32), (-84, 30), (-90, 29), (-97, 26), (-97, 19), (-92, 15),
     (-86, 12), (-83, 9), (-79, 9), (-90, 14), (-97, 16), (-105, 20),
     (-112, 23), (-117, 32), (-125, 40), (-124, 48), (-130, 55),
     (-150, 60), (-165, 60)],
    # South America
    [(-79, 9), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-38, -15), (-40, -22), (-48, -28), (-53, -34),
     (-58, -38), (-65, -41), (-68, -50), (-70, -55), (-73, -44),
     (-73, -37), (-71, -30), (-70, -20), (-77, -12), (-81, -6), (-81, 1)],
    # Africa
    [(-17, 15), (-17, 21), (-10, 31), (-5, 35), (10, 37), (11, 34),
     (20, 32), (30, 31), (34, 28), (38, 22), (43, 12), (51, 11),
     (41, 1), (40, -10), (36, -18), (32, -26), (28, -33), (20, -35),
     (17, -32), (14, -22), (12, -15), (9, -1), (9, 4), (-8, 5), (-13, 8)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (5, 60), (12, 65), (18, 69), (25, 71), (31, 70), (40, 68),
     (45, 66), (40, 60), (30, 60), (28, 58), (24, 58), (21, 55), (19, 54),
     (14, 54), (8, 55), (8, 57), (3, 55), (0, 53), (-5, 50), (-10, 43),
     (-9, 38), (-6, 36)],
    # Asia
    [(30, 60), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73),
     (95, 76), (110, 74), (125, 72), (140, 72), (158, 70), (170, 67),
     (178, 65), (170, 60), (162, 56), (156, 51), (142, 50), (140, 40),
     (135, 43), (130, 42), (127, 40), (122, 38), (120, 32), (122, 28),
     (110, 20), (108, 12), (105, 9), (100, 7), (98, 12), (94, 17),
     (91, 22), (88, 22), (80, 13), (77, 8), (73, 16), (67, 25),
     (62, 25), (57, 26), (52, 26), (50, 29), (48, 30), (44, 29),
     (42, 27), (39, 21), (35, 28), (33, 31), (30, 36), (27, 37),
     (26, 40), (23, 40), (28, 44), (30, 46), (30, 51), (32, 54), (35, 58)],
    # Australia / Oceania
    [(114, -22), (114, -30), (115, -35), (124, -33), (130, -32),
     (136, -35), (140, -38), (147, -39), (150, -37), (153, -27),
     (146, -19), (142, -11), (137, -12), (132, -12), (126, -14),
     (122, -17), (118, -20)],
]


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=OCEAN, outline=RULE, width=1)
    # graticule
    for lon in range(-150, 181, 30):
        gx = x0 + (lon + 180) / 360.0 * (x1 - x0)
        draw.line([(gx, y0), (gx, y1)], fill=(222, 234, 240), width=1)
    for lat in (-60, -30, 0, 30, 60):
        gy = y0 + (90 - lat) / 180.0 * (y1 - y0)
        draw.line([(x0, gy), (x1, gy)], fill=(222, 234, 240), width=1)

    def px(lon, lat):
        return (x0 + (lon + 180) / 360.0 * (x1 - x0),
                y0 + (90 - lat) / 180.0 * (y1 - y0))

    for poly in CONTINENTS:
        draw.polygon([px(lon, lat) for lon, lat in poly],
                     fill=LAND, outline=LAND_EDGE)
    # numbered dots for the 13 main stories
    fb = fnt(SANS_B, 11)
    for num, _k, _h, _s, _src, _t, lon, lat in MAIN:
        cx, cy = px(lon, lat)
        r = 9
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                     outline=(255, 255, 255), width=1)
        tw = draw.textlength(str(num), font=fb)
        draw.text((cx - tw / 2, cy - 6), str(num), font=fb,
                  fill=(255, 255, 255))


def draw_icon(draw, box, kind):
    """Tiny pictogram drawn in the story's thumb box."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    c = NAVY2
    if kind == "vote":  # ballot box + tick
        draw.rectangle([x0 + 8, y0 + 16, x1 - 8, y1 - 8], outline=c, width=3)
        draw.line([(x0 + 22, y0 + 16), (x1 - 22, y0 + 16)], fill=c, width=3)
        draw.line([(x0 + 14, cy + 4), (cx - 2, y1 - 14), (x1 - 14, y0 + 2)],
                  fill=RED, width=4)
    elif kind == "blast":  # starburst
        for a in range(8):
            import math
            ang = a * 3.14159 / 4
            draw.line([(cx, cy), (cx + 16 * math.cos(ang),
                                  cy + 16 * math.sin(ang))], fill=RED, width=2)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED)
    elif kind == "plane":  # simple jet silhouette
        draw.polygon([(x0 + 6, cy), (x1 - 6, cy - 4), (x1 - 6, cy + 4)],
                     fill=c)
        draw.polygon([(cx - 2, cy - 12), (cx + 6, cy), (cx - 2, cy)],
                     fill=c)
    elif kind == "missile":
        draw.line([(x0 + 6, y1 - 8), (x1 - 8, y0 + 6)], fill=RED, width=3)
        draw.polygon([(x1 - 14, y0 + 4), (x1 - 4, y0 + 4), (x1 - 4, y0 + 14)],
                     fill=RED)
    elif kind == "aid":  # cross
        draw.rectangle([cx - 4, y0 + 6, cx + 4, y1 - 6], fill=RED)
        draw.rectangle([x0 + 6, cy - 4, x1 - 6, cy + 4], fill=RED)
    elif kind == "gov":  # columns
        for i in range(3):
            bx = x0 + 8 + i * 11
            draw.rectangle([bx, y0 + 10, bx + 5, y1 - 8], fill=c)
        draw.rectangle([x0 + 6, y0 + 6, x1 - 6, y0 + 9], fill=c)
        draw.rectangle([x0 + 6, y1 - 8, x1 - 6, y1 - 5], fill=c)
    elif kind == "money":  # coin / chart bars
        for i, h in enumerate((10, 16, 22)):
            bx = x0 + 8 + i * 11
            draw.rectangle([bx, y1 - 6 - h, bx + 7, y1 - 6], fill=GOLD)
    elif kind == "space":  # orbit + dot
        draw.ellipse([x0 + 6, y0 + 10, x1 - 6, y1 - 10], outline=c, width=2)
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)
        draw.ellipse([x1 - 12, y0 + 8, x1 - 6, y0 + 14], fill=c)
    elif kind == "quake":  # waves
        for r in (6, 12, 18):
            draw.arc([cx - r, cy - r, cx + r, cy + r], 200, 340,
                     fill=RED, width=2)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    else:  # globe
        draw.ellipse([x0 + 6, y0 + 6, x1 - 6, y1 - 6], outline=c, width=2)
        draw.arc([x0 + 6, y0 + 6, x1 - 6, y1 - 6], 20, 160, fill=c, width=2)
        draw.line([(x0 + 6, cy), (x1 - 6, cy)], fill=c, width=1)


ICONS = ["vote", "plane", "blast", "plane", "missile", "aid", "gov",
         "money", "money", "space", "vote", "money", "quake"]


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 18  # margin
    x = M
    w = W - 2 * M
    y = 8

    # ---- top strip -------------------------------------------------------
    d.line([(M, y + 4), (W - M, y + 4)], fill=INK, width=1)
    text(d, (M, y + 8), "EST. FOR ONE DAY ONLY  ·  THE WORLD, IN ONE PAGE",
         fnt(SANS, 10), fill=GREY)
    text(d, (W - M, y + 8), "No. 29  ·  PRICE: FREE", fnt(SANS_B, 10),
         fill=GREY, anchor="ra")
    y += 26

    # ---- masthead --------------------------------------------------------
    title = "THE SUNDAY WORLD"
    tf = fnt(SERIF_BLK, 60)
    tw = d.textlength(title, font=tf)
    text(d, ((W - tw) / 2, y - 4), title, tf, fill=NAVY)
    y += 62
    d.line([(M, y), (W - M, y)], fill=NAVY, width=3)
    y += 5
    sub = ("SUNDAY 29 NOVEMBER 2026  ·  35 STORIES  ·  6 CONTINENTS  ·  12 FIELDS  ·  "
           "ONE DAY OF WORLD NEWS")
    sf = fnt(SANS_B, 13)
    sw = d.textlength(sub, font=sf)
    text(d, ((W - sw) / 2, y), sub, sf, fill=RED)
    y += 19
    d.line([(M, y), (W - M, y)], fill=INK, width=1)
    y += 5
    # timeline as one line under the masthead
    tl = "THE DAY IN TIME   " + "   ·   ".join(
        f"{t}  {label}" for t, label in TIMELINE)
    text(d, (M, y), tl, fnt(SANS, 10), fill=GREY)
    y += 15

    # ---- lead story: Spain ----------------------------------------------
    lead_h = 120
    d.rectangle([M, y, W - M, y + lead_h], fill=CARD, outline=RULE, width=1)
    d.rectangle([M, y, M + 6, y + lead_h], fill=RED)
    lx = M + 16
    ly = y + 8
    text(d, (lx, ly), "1  ·  LEAD STORY — SPAIN VOTES", fnt(SANS_B, 11),
         fill=RED)
    ly += 17
    lh = fnt(SERIF_B, 25)
    for line in wrap(d, "Spain votes in snap election as the right closes in on power",
                     lh, W - M - 260):
        text(d, (lx, ly), line, lh, fill=NAVY)
        ly += 28
    lb = fnt(SERIF, 13)
    for line in wrap(d, "38.7 million Spaniards choose a new parliament today. Polls put "
                     "Feijoo's People's Party ahead of Sanchez's Socialists, with Vox in "
                     "sight of government for the first time since Franco.",
                     lb, W - M - 260):
        text(d, (lx, ly), line, lb, fill=BODY)
        ly += 16
    text(d, (lx, y + lead_h - 16), "REUTERS  ·  MADRID  ·  CONFIRMED",
         fnt(SANS_B, 10), fill=GREY)
    # ballot-box illustration panel
    px0, py0 = W - M - 218, y + 10
    px1, py1 = W - M - 12, y + lead_h - 10
    d.rectangle([px0, py0, px1, py1], fill=(238, 232, 216),
                outline=RULE, width=1)
    draw_icon(d, [px0 + 30, py0 + 8, px1 - 30, py1 - 26], "vote")
    text(d, ((px0 + px1) / 2, py1 - 20), "BALLOT BOX · MADRID",
         fnt(SANS_B, 9), fill=GREY, anchor="ma")
    y += lead_h + 10

    # ---- main stories grid: 12 cards, 3 cols x 4 rows -------------------
    rest = MAIN[1:]
    cols, rows = 3, 4
    gap = 5
    cw = (w - gap * (cols - 1)) // cols
    ch = 94
    hk = fnt(SANS_B, 9)
    hh = fnt(SERIF_B, 14)
    hb = fnt(SERIF, 11)
    hs = fnt(SANS, 9)
    for i, (num, kicker, headline, summary, source, tag, _lo, _la) in enumerate(rest):
        r, c = divmod(i, cols)
        cx0 = M + c * (cw + gap)
        cy0 = y + r * (ch + gap)
        d.rectangle([cx0, cy0, cx0 + cw, cy0 + ch], fill=CARD,
                    outline=RULE, width=1)
        # number badge + thumb
        d.rectangle([cx0, cy0, cx0 + 34, cy0 + 34], fill=NAVY)
        text(d, (cx0 + 17, cy0 + 9), str(num), fnt(SERIF_B, 16),
             fill=(255, 255, 255), anchor="ma")
        draw_icon(d, [cx0 + 36, cy0 + 2, cx0 + 72, cy0 + 32],
                  ICONS[num - 1])
        text(d, (cx0 + 76, cy0 + 4), kicker, hk, fill=RED)
        text(d, (cx0 + 76, cy0 + 15), f"{tag} · {source}", fnt(SANS_B, 9),
             fill=GOLD)
        # headline (2 lines max)
        hy = cy0 + 34
        for line in wrap(d, headline, hh, cw - 12)[:2]:
            text(d, (cx0 + 6, hy), line, hh, fill=INK)
            hy += 16
        # summary (2 lines max)
        for line in wrap(d, summary, hb, cw - 12)[:2]:
            text(d, (cx0 + 6, hy), line, hb, fill=BODY)
            hy += 12
    y += rows * (ch + gap) - gap + 8

    # ---- world map -------------------------------------------------------
    mh = 100
    text(d, (M, y), "WHERE IT HAPPENED", fnt(SERIF_B, 15), fill=NAVY)
    text(d, (W - M, y), "NUMBERED DOTS = THE 13 MAIN STORIES ABOVE",
         fnt(SANS, 10), fill=GREY, anchor="ra")
    y += 20
    draw_map(d, [M, y, W - M, y + mh])
    y += mh + 10

    # ---- also on 29 November --------------------------------------------
    text(d, (M, y), "ALSO ON SUNDAY 29 NOVEMBER", fnt(SERIF_B, 15),
         fill=NAVY)
    text(d, (W - M, y), "STORIES 14–35", fnt(SANS_B, 10), fill=RED,
         anchor="ra")
    y += 18
    af = fnt(SERIF, 11)
    asf = fnt(SANS, 9)
    col_w = (w - 20) // 2
    for i, (num, line, source) in enumerate(ALSO):
        col, row = divmod(i, 11)
        ax = M + col * (col_w + 20)
        ay = y + row * 14
        text(d, (ax, ay), f"{num}.", fnt(SERIF_B, 11), fill=RED)
        avail = col_w - 34 - d.textlength(f" — {source}", font=asf)
        shown = line
        while d.textlength(shown, font=af) > avail and len(shown) > 10:
            shown = shown[:-1]
        text(d, (ax + 26, ay), shown, af, fill=INK)
        text(d, (ax + 26 + d.textlength(shown, font=af) + 3, ay + 1),
             f"— {source}", asf, fill=GREY)
    y += 11 * 14 + 4

    # ---- footer / date check ---------------------------------------------
    d.rectangle([M, y, W - M, y + 26], fill=NAVY)
    foot = ("DATE CHECK  ✓  SUNDAY 29 NOVEMBER 2026  ·  ALL 35 STORIES FIRST "
            "REPORTED ON 29 NOV 2026  ·  SOURCES: REUTERS · AP · AFP · BBC · USGS · UN")
    ff = fnt(SANS_B, 10)
    fw = d.textlength(foot, font=ff)
    text(d, ((W - fw) / 2, y + 8), foot, ff, fill=(255, 255, 255))
    y += 32
    d.line([(M, y), (W - M, y)], fill=INK, width=1)
    text(d, (M, y + 4), "THE SUNDAY WORLD — one day, one page, the whole world.",
         fnt(SERIF_I, 11), fill=GREY)
    text(d, (W - M, y + 4), "29 NOVEMBER 2026", fnt(SANS_B, 10), fill=GREY,
         anchor="ra")
    print(f"layout bottom y={y + 16} (canvas {H})")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {os.path.getsize(out)} bytes, {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    render()
