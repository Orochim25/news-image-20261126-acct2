#!/usr/bin/env python3
"""Front page for Thursday 26 November 2026 (account 2).

Flat-vector broadsheet, drawn with Pillow only. Run `python3 build.py`
and it writes entry.png next to this file: 1024x1024, deterministic
(no timestamps, no randomness), so two runs are byte-identical.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)      # cream newsprint
PAPER2 = (238, 232, 216)     # slightly darker cream for panels
INK = (22, 22, 26)
NAVY = (20, 33, 61)
NAVY2 = (28, 48, 88)
BRICK = (166, 58, 42)
BRICK2 = (140, 44, 30)
GOLD = (176, 141, 58)
GREY = (110, 108, 100)
LINE = (60, 58, 52)
WHITE = (255, 255, 255)
SKY = (174, 205, 226)
NIGHT = (18, 26, 48)

REGION_COLORS = {
    "N. AMERICA": (24, 90, 160),
    "LATIN AM.": (0, 128, 118),
    "EUROPE": (52, 84, 168),
    "MIDDLE EAST": (166, 58, 42),
    "N. AFRICA": (198, 138, 30),
    "SUB-SAH. AFRICA": (118, 88, 158),
    "SOUTH ASIA": (198, 92, 38),
    "EAST ASIA": (178, 40, 78),
    "SE ASIA": (28, 138, 88),
    "OCEANIA": (58, 128, 178),
}

# ---------------------------------------------------------------- fonts
NOTO = "/usr/share/fonts/truetype/noto/"
FONT_FILES = {
    "serif_b": [NOTO + "NotoSerif-Bold.ttf"],
    "serif": [NOTO + "NotoSerif-Regular.ttf"],
    "serif_i": [NOTO + "NotoSerif-Italic.ttf", NOTO + "NotoSerif-Regular.ttf"],
    "sans_b": [NOTO + "NotoSans-Bold.ttf"],
    "sans": [NOTO + "NotoSans-Regular.ttf"],
    "sans_i": [NOTO + "NotoSans-Italic.ttf", NOTO + "NotoSans-Regular.ttf"],
}


def font(kind, size):
    for path in FONT_FILES[kind]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def tw(f, s):
    return f.getlength(s)


# ---------------------------------------------------------------- text helpers
def wrap_text(s, f, maxw):
    """Greedy word wrap; returns a list of lines that all fit maxw."""
    words = s.split()
    if not words:
        return [""]
    lines, cur = [], words[0]
    for w in words[1:]:
        trial = cur + " " + w
        if tw(f, trial) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    # hard-split any single word still too wide
    out = []
    for ln in lines:
        while tw(f, ln) > maxw and len(ln) > 1:
            cut = len(ln) // 2
            while cut > 0 and tw(f, ln[:cut]) > maxw:
                cut -= 1
            cut = max(cut, 1)
            out.append(ln[:cut])
            ln = ln[cut:]
        out.append(ln)
    return out


def fit_font(kind, s, start, maxw, minimum=8):
    """Largest size <= start whose text fits maxw."""
    size = start
    while size > minimum:
        f = font(kind, size)
        if tw(f, s) <= maxw:
            return f
        size -= 1
    return font(kind, minimum)


def draw_lines(d, x, y, lines, f, fill, leading=None):
    """Draw wrapped lines; returns y just below the last line."""
    if leading is None:
        leading = int(f.size * 1.22)
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def box(d, x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)


def hline(d, x0, x1, y, fill=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def centered(d, cx, y, s, f, fill):
    d.text((cx - tw(f, s) / 2, y), s, font=f, fill=fill)

# ---------------------------------------------------------------- the day
DAY_LINE = ("THE WORLD IN ONE DAY  ·  45 STORIES  ·  10 REGIONS  ·  17 FIELDS  ·  "
            "ALL FIRST REPORTED ON THURSDAY 26 NOVEMBER 2026")
MASTHEAD = "Thursday 26 November 2026"
MASTHEAD_SUB = ("Trump hits 14 economies with new tariffs  ·  "
                "Macy's 100th parade washed out  ·  "
                "Gaza strikes kill Hamas minister")

REGIONS = ["N. AMERICA", "LATIN AM.", "EUROPE", "MIDDLE EAST", "N. AFRICA",
           "SUB-SAH. AFRICA", "SOUTH ASIA", "EAST ASIA", "SE ASIA", "OCEANIA"]

NUMBERS = [("45", "STORIES ON THE PAGE"),
           ("14", "ECONOMIES HIT BY TARIFFS"),
           ("250,000+", "WITHOUT POWER"),
           ("€1.78TN", "EU BUDGET STALLED"),
           ("3.25%", "BANK OF KOREA RATE"),
           ("18 YEARS", "SINCE 26/11")]

UTC_STRIP = [("00:40", "TARIFFS UNVEILED, WASHINGTON"),
             ("01:00", "IDF STRIKE, DEIR AL-BALAH"),
             ("04:40", "IDF: HAMAS MAN HIT"),
             ("10:00", "EU SUMMIT OPENS"),
             ("11:00", "METSOLA SPEAKS"),
             ("13:20", "WREATH AT TAJ"),
             ("16:15", "GAZA TOLL: 9 KILLED"),
             ("17:54", "KATZ THREATENS OFFENSIVE"),
             ("19:30", "MUMBAI VIGIL")]

# n, headline, deck, why, sources, place, region, field, status, scene, badge, lon, lat
HEROES = [
    dict(n=1, headline="TRUMP HITS 14 ECONOMIES WITH NEW TARIFFS",
         deck=("Announced late Wednesday in Washington and first reported "
               "Thursday 26 November (UTC): new duties — 20% on China, 15% "
               "on the EU, Japan, Korea, Taiwan and Switzerland, 35% on "
               "Vietnam. A public hearing is set for 25 January."),
         why=("The move rewrites the terms of trade for a fifth of world "
              "commerce — and invites retaliation before Christmas."),
         src="Reuters / AP", place="WASHINGTON", region="N. AMERICA",
         field="Trade", status="CONFIRMED", scene="tariffs",
         badge="14 ECONOMIES", lon=-77.0, lat=39.0),
    dict(n=2, headline="MACY'S 100TH PARADE WASHED OUT BY NOR'EASTER",
         deck=("First weather postponement in 100 years: the march moves to "
               "Saturday 28 November. The storm knocks out power for "
               "250,000+ homes from New Jersey to North Carolina."),
         why=("The parade is Thanksgiving's centrepiece — and the storm is "
              "the day's biggest American story."),
         src="WSJ / CNN / NBC", place="NEW YORK", region="N. AMERICA",
         field="Weather", status="CONFIRMED", scene="macys",
         badge=None, lon=-74.0, lat=41.0),
    dict(n=3, headline="ISRAEL KILLS 9 IN GAZA, INCLUDING HAMAS MINISTER",
         deck=("Overnight strikes kill deputy education minister Khaled Abu "
               "Nada and his wife in Deir al-Balah — a third straight night "
               "of attacks despite the year-old ceasefire."),
         why=("Netanyahu says about 80 Hamas men were killed in a month; "
              "the ceasefire is fraying in public."),
         src="Reuters / CNN", place="GAZA", region="MIDDLE EAST",
         field="War", status="CONFIRMED", scene="gaza",
         badge=None, lon=34.5, lat=31.5),
    dict(n=4, headline="EU SUMMIT ENDS EARLY: NO BUDGET DEAL",
         deck=("No deal on the €1.78tn budget or the €45bn Ukraine loan; "
               "Pablo Hernández de Cos is named the next ECB chief."),
         why=("The deadlock now runs to a December deadline — and Ukraine's "
              "2027 funding is still only a proposal."),
         src="Consilium / Euronews", place="BRUSSELS", region="EUROPE",
         field="Diplomacy", status="CONFIRMED", scene="eu",
         badge=None, lon=4.4, lat=50.8),
    dict(n=5, headline="GUKESH–SINDAROV GAME 3: 60-MOVE DRAW",
         deck=("Gukesh's Berlin surprise earns a 50-minute clock lead, but "
               "Sindarov holds; level at 1.5–1.5, Game 4 on Saturday."),
         why=("The defending champion's boldest opening yet — and the "
              "challenger would not blink."),
         src="NDTV / Chess.com", place="GENEVA", region="EUROPE",
         field="Sport", status="CONFIRMED", scene="chess",
         badge="1.5–1.5", lon=6.1, lat=46.2),
    dict(n=6, headline="BANK OF KOREA LIFTS RATE TO 3.25%",
         deck=("Third hike this year — a two-year high — as the AI boom "
               "fuels growth and inflation. KOSPI closes +0.29% at 4,711."),
         why=("Seoul is tightening while the chip rally runs hot — and the "
              "won is watching."),
         src="WSJ / Reuters", place="SEOUL", region="EAST ASIA",
         field="Economy", status="CONFIRMED", scene="korea",
         badge="3.25%", lon=127.0, lat=37.5),
    dict(n=7, headline="PROJECTILE HITS JAZAN REFINERY; 1 WORKER KILLED",
         deck=("Houthi attacks widen to Saudi's Red Sea coast; the "
               "coalition says it downed a drone near Jeddah and missiles "
               "over Riyadh."),
         why=("The war's reach now covers the Kingdom's busiest ports — "
              "and the oil market noticed."),
         src="CNN / Reuters", place="JAZAN, SAUDI ARABIA", region="MIDDLE EAST",
         field="War", status="REPORTED", scene="jazan",
         badge="1 KILLED", lon=42.5, lat=17.0),
    dict(n=8, headline="MUMBAI MARKS 18 YEARS SINCE 26/11",
         deck=("Tributes at the Taj and Gateway of India for the 166 killed "
               "in 2008; the city is on high alert, with an NSG vigil at "
               "19:30."),
         why=("Eighteen years on, 26/11 is still the date India stops to "
              "remember."),
         src="ANI / IANS", place="MUMBAI", region="SOUTH ASIA",
         field="Security", status="CONFIRMED", scene="mumbai",
         badge="166 LIVES", lon=72.8, lat=19.0),
    dict(n=9, headline="KIM TOURS NUCLEAR SITES, ORDERS WIDER DEPLOYMENT",
         deck=("KCNA: Kim inspects warheads and enrichment plants and calls "
               "tactical-nuclear deployment across domains 'urgent'."),
         why=("Pyongyang is expanding its arsenal while Washington's offer "
              "of talks sits unanswered."),
         src="KCNA / NK News", place="PYONGYANG", region="EAST ASIA",
         field="Security", status="REPORTED", scene="kim",
         badge=None, lon=125.8, lat=39.0),
]

# n, headline, deck, place, region, field, status, scene, lon, lat
GRID = [
    dict(n=10, headline="BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
         deck=("Illegal gold mine floods 100m underground after heavy rain; "
               "rescuers search for 13 missing."),
         place="BOGOR", region="SE ASIA", field="Disaster",
         status="CONFIRMED", scene="bogor", lon=106.8, lat=-6.6),
    dict(n=11, headline="UKRAINE HIT 15 REFINERIES IN NOV",
         deck=("Kyiv says it has hit 15 Russian refineries this month; "
               "Moscow vows retaliation."),
         place="KYIV", region="EUROPE", field="War",
         status="REPORTED", scene="refineries", lon=30.5, lat=50.4),
    dict(n=12, headline="PHILIPPINES COMMISSIONS 3 SHIPS",
         deck=("Manila commissions three new patrol ships as South China "
               "Sea patrols grow."),
         place="MANILA", region="SE ASIA", field="Defence",
         status="CONFIRMED", scene="ships", lon=121.0, lat=14.6),
    dict(n=13, headline="MIAMI GROUND STOP: FEDEX JET OFF RUNWAY",
         deck=("FedEx jet runs off the runway; airport ground stop snarls "
               "Thanksgiving travel."),
         place="MIAMI", region="N. AMERICA", field="Transport",
         status="CONFIRMED", scene="miami", lon=-80.2, lat=25.8),
    dict(n=14, headline="US GDP REVISED UP TO 4.3%; TRUMP DISPUTES IT",
         deck=("Q3 growth is revised up to 4.3% — and the president "
               "disputes the number."),
         place="WASHINGTON", region="N. AMERICA", field="Economy",
         status="CONFIRMED", scene=None, lon=-77.0, lat=39.0),
    dict(n=15, headline="KUSHNER URGES NETANYAHU ON CEASEFIRE",
         deck=("The US envoy tells Israel to shift from war to rebuilding "
               "in Gaza."),
         place="JERUSALEM", region="MIDDLE EAST", field="Diplomacy",
         status="CONFIRMED", scene=None, lon=35.2, lat=31.8),
]

# n, headline, region, lon, lat, field
ALSO = [
    (16, "THANKSGIVING DAY: US MARKETS SHUT", "N. AMERICA", -74.0, 41.0, "Markets"),
    (17, "AUSTRALIA ENVOY MEETS TAMIL NADU CHIEF", "OCEANIA", 80.3, 13.1, "Diplomacy"),
    (18, "TAIWAN: 15% US TARIFF TO STAND", "EAST ASIA", 121.6, 25.0, "Trade"),
    (19, "KYIV MALL HIT, 7 HURT IN STRIKE", "EUROPE", 30.5, 50.4, "War"),
    (20, "UK MIGRATION 77,000, LOWEST SINCE '97", "EUROPE", -0.1, 51.5, "Migration"),
    (21, "GERMANY HELD 2 OVER SYNAGOGUE PLOT", "EUROPE", 7.0, 50.9, "Security"),
    (22, "FINCEN BREACH: FIRST AI-AGENT HACKS", "N. AMERICA", -77.0, 39.0, "Tech"),
    (23, "COLOMBIA SIEGE ENDS, 20 HOSTAGES FREE", "LATIN AM.", -74.0, 4.7, "Security"),
    (24, "US–VENEZUELA CARTEL PACT BEGINS", "LATIN AM.", -66.9, 10.5, "Diplomacy"),
    (25, "MALAYSIA SUES GOOGLE FOR $146M", "SE ASIA", 101.7, 3.1, "Justice"),
    (26, "BANGKOK REFINERY BLAST INJURES 9", "SE ASIA", 100.5, 13.8, "Disaster"),
    (27, "EBOLA CASES TOP 12,000 IN CONGO", "SUB-SAH. AFRICA", 15.3, -4.3, "Health"),
    (28, "IRAQ JAILS 11 FOR OIL SMUGGLING", "MIDDLE EAST", 44.4, 33.3, "Justice"),
    (29, "ESTONIA TO SHUT ITS BORDERS", "EUROPE", 24.7, 59.4, "Politics"),
    (30, "KOSPI +0.29%; BRENT −3.9% TO $69.94", "EAST ASIA", 127.0, 37.5, "Markets"),
    (31, "SUPERTANKER HIT BY MINE NEAR HORMUZ", "MIDDLE EAST", 56.2, 26.2, "War"),
    (32, "UN CONDEMNS SUDAN DRONE STRIKES", "N. AFRICA", 32.5, 15.6, "Diplomacy"),
    (33, "LUKASHENKO OFFERS ZELENSKY A LIFT", "EUROPE", 27.6, 53.9, "Diplomacy"),
    (34, "UK CHIEF VISITS UKRAINE FRONTLINE", "EUROPE", 30.5, 50.4, "Defence"),
    (35, "GUINEA-BISSAU DELAYS VOTE TO 2028", "SUB-SAH. AFRICA", -15.6, 11.9, "Politics"),
    (36, "SERBIA SETS DEC 27 PRESIDENTIAL VOTE", "EUROPE", 20.5, 44.8, "Politics"),
    (37, "NIGERIA VOTE CAMPAIGN HIT BY VIOLENCE", "SUB-SAH. AFRICA", 7.5, 9.1, "Politics"),
    (38, "PAKISTAN PROTESTS BLOCK HIGHWAYS", "SOUTH ASIA", 73.1, 33.7, "Politics"),
    (39, "FIVE NATIONS BUY 430 CV90 VEHICLES", "EUROPE", 18.1, 59.3, "Defence"),
    (40, "TWO ITALIANS KILLED IN KUWAIT STRIKE", "MIDDLE EAST", 47.9, 29.4, "War"),
    (41, "MYANMAR REJECTS PART OF ICJ RULING", "SE ASIA", 96.2, 16.8, "Justice"),
    (42, "ZELENSKY WARNS OF MASS STRIKE ON GRID", "EUROPE", 30.5, 50.4, "War"),
    (43, "JUDGES URGE DROPPING NETANYAHU CHARGES", "MIDDLE EAST", 35.2, 31.8, "Justice"),
    (44, "BEARS BEAT LIONS 39–35 ON THANKSGIVING", "N. AMERICA", -83.0, 42.3, "Sport"),
    (45, "DURAN DURAN GUITARIST ANDY TAYLOR DIES AT 65", "EUROPE", -0.1, 51.5, "Culture"),
]

DATECHECK_LEFT = [
    "Cairo tanker fire, 31 dead, 21 injured (25 Nov)",
    "Dow crosses 50,183 (25 Nov)",
    "FCC clears SpaceX 1m satellites (25 Nov)",
    "Houthi claim on Ras Tanura (25 Nov)",
    "Iran claims 2 US drones downed (24 Nov)",
    "RSF strikes kill 19, Blue Nile (24 Nov)",
    "Senegal regain AFCON title (24 Nov)",
    "Pakistan's first astronaut docks at Tiangong (25 Nov)",
]
DATECHECK_NOTYET = [
    "Macy's parade itself (Sat 28 Nov)",
    "Gukesh–Sindarov Game 4 (Sat 28 Nov)",
    "EU summit day 2 (Fri 27 Nov)",
    "Tariff hearing (25 Jan)",
]

ALL_STORIES = []
for h in HEROES:
    ALL_STORIES.append((h["n"], h["region"], h["field"], h["lon"], h["lat"]))
for g in GRID:
    ALL_STORIES.append((g["n"], g["region"], g["field"], g["lon"], g["lat"]))
for a in ALSO:
    ALL_STORIES.append((a[0], a[2], a[5], a[3], a[4]))

REGION_COUNTS = {r: 0 for r in REGIONS}
for _n, r, _f, _lo, _la in ALL_STORIES:
    REGION_COUNTS[r] += 1

FIELD_COUNTS = {}
for _n, _r, f, _lo, _la in ALL_STORIES:
    if f:
        FIELD_COUNTS[f] = FIELD_COUNTS.get(f, 0) + 1
FIELD_ORDER = ["War", "Security", "Diplomacy", "Justice", "Sport", "Tech",
               "Defence", "Culture", "Disaster", "Economy", "Trade",
               "Migration", "Politics", "Health", "Transport", "Markets",
               "Weather"]

# ---------------------------------------------------------------- scenes
def layer(w, h):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def skyline(d, w, h, base_y, color, win_color=(250, 220, 120), seed=7):
    """Row of dark buildings with a few lit windows, bottom-anchored."""
    x = 0
    i = 0
    while x < w:
        bw = 26 + ((i * 37 + seed) % 30)
        bh = 26 + ((i * 53 + seed * 3) % 46)
        d.rectangle([x, base_y - bh, min(x + bw, w), base_y], fill=color)
        for wy in range(base_y - bh + 6, base_y - 4, 12):
            for wx in range(x + 5, min(x + bw - 4, w - 4), 11):
                if ((wx * 7 + wy * 13 + i) % 5) == 0:
                    d.rectangle([wx, wy, wx + 4, wy + 5], fill=win_color)
        x += bw + 3
        i += 1


def rain(d, w, h, n=26, color=(140, 160, 185)):
    for i in range(n):
        x = (i * 53 + 11) % w
        y = (i * 37 + 5) % h
        d.line([(x, y), (x - 5, y + 14)], fill=color, width=2)


def smoke(d, x, y, r, color=(120, 118, 112)):
    for dx, dy, rr in ((0, 0, r), (r, -r // 2, int(r * 0.75)),
                       (-r, -r // 2, int(r * 0.7)), (0, -r, int(r * 0.6))):
        d.ellipse([x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr],
                  fill=color)


def flame(d, cx, by, s, c1=(232, 120, 30), c2=(245, 200, 60)):
    d.polygon([(cx - s, by), (cx - int(s * 0.55), by - int(s * 1.5)),
               (cx, by - int(s * 2.1)), (cx + int(s * 0.55), by - int(s * 1.4)),
               (cx + s, by)], fill=c1)
    d.polygon([(cx - int(s * 0.5), by), (cx, by - int(s * 1.2)),
               (cx + int(s * 0.5), by)], fill=c2)


def scene_tariffs(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(178, 204, 224))
    d.ellipse([w - 58, 10, w - 22, 46], fill=(250, 236, 170))
    d.rectangle([0, int(h * 0.68), w, h], fill=(28, 58, 92))
    for i in range(5):
        x = (i * 61 + 8) % w
        d.arc([x, int(h * 0.70), x + 34, int(h * 0.70) + 16], 180, 360,
              fill=(120, 170, 210), width=2)
    d.polygon([(14, int(h * 0.66)), (w - 14, int(h * 0.66)),
               (w - 40, int(h * 0.82)), (40, int(h * 0.82))], fill=(18, 30, 52))
    cols = [(196, 90, 40), (0, 128, 118), (176, 58, 42), (52, 84, 168)]
    for r in range(2):
        for c in range(5):
            x0 = 30 + c * 52
            y0 = int(h * 0.66) - (r + 1) * 26
            d.rectangle([x0, y0, x0 + 48, y0 + 24],
                        fill=cols[(r * 5 + c) % 4], outline=(20, 30, 48))
    return img


def scene_macys(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(174, 205, 226))
    rain(d, w, h)
    br = int(h * 0.30)
    for fx, fy, col in ((0.22, 0.38, (178, 52, 44)),
                        (0.52, 0.32, (224, 178, 44)),
                        (0.80, 0.38, (52, 84, 168))):
        cx, cy = int(w * fx), int(h * fy)
        r = br
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col,
                  outline=(20, 30, 48), width=2)
        d.line([(cx - 10, cy + r), (cx, cy + r + 12)], fill=(20, 30, 48), width=2)
        d.line([(cx + 10, cy + r), (cx, cy + r + 12)], fill=(20, 30, 48), width=2)
        d.polygon([(cx - 8, cy + r + 12), (cx + 8, cy + r + 12),
                   (cx + 5, cy + r + 20), (cx - 5, cy + r + 20)],
                  fill=(120, 84, 52))
    skyline(d, w, h, h, (22, 34, 56))
    return img


def scene_gaza(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=NIGHT)
    for i in range(24):
        x = (i * 47 + 9) % w
        y = (i * 29 + 4) % int(h * 0.55)
        d.ellipse([x, y, x + 2, y + 2], fill=(220, 220, 200))
    d.ellipse([w - 62, 8, w - 26, 44], fill=(238, 230, 190))
    smoke(d, int(w * 0.30), int(h * 0.42), 16, (96, 94, 88))
    smoke(d, int(w * 0.62), int(h * 0.34), 13, (110, 108, 100))
    skyline(d, w, h, h, (10, 14, 28), win_color=(250, 200, 90))
    flame(d, int(w * 0.78), h - 6, 12)
    return img


def scene_eu(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(30, 52, 110))
    cx, cy, r = int(w * 0.32), int(h * 0.42), int(h * 0.30)
    import math
    for i in range(12):
        a = math.pi * 2 * i / 12 - math.pi / 2
        sx, sy = cx + int(r * math.cos(a)), cy + int(r * math.sin(a))
        d.polygon([(sx, sy - 6), (sx + 2, sy - 2), (sx + 6, sy), (sx + 2, sy + 2),
                   (sx, sy + 6), (sx - 2, sy + 2), (sx - 6, sy), (sx - 2, sy - 2)],
                  fill=(250, 210, 60))
    d.ellipse([int(w * 0.58), int(h * 0.62), w - 14, h - 8], fill=(232, 226, 208))
    d.rectangle([int(w * 0.60), int(h * 0.70), w - 16, h - 10], fill=(200, 192, 172))
    for i, col in enumerate([(52, 84, 168), (178, 52, 44), (0, 128, 118),
                             (250, 210, 60), (166, 58, 42)]):
        x0 = int(w * 0.60) + 8 + i * 26
        d.rectangle([x0, int(h * 0.56), x0 + 18, int(h * 0.70)], fill=col,
                    outline=(20, 30, 48))
    for i in range(4):
        x0 = int(w * 0.58) + 6 + i * 44
        d.rectangle([x0, int(h * 0.76), x0 + 10, h - 12], fill=(90, 84, 74))
    return img


def scene_chess(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(238, 232, 216))
    s = h - 8
    x0, y0 = 8, 4
    cell = max(s // 8, 1)
    s = cell * 8
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([x0 + c * cell, y0 + r * cell,
                             x0 + (c + 1) * cell, y0 + (r + 1) * cell],
                            fill=(20, 33, 61))
    d.rectangle([x0, y0, x0 + s, y0 + s], outline=(20, 30, 48), width=2)

    def piece(c, r, fill):
        ins = max(1, cell // 4)
        px0, py0 = x0 + c * cell + ins, y0 + r * cell + ins
        px1, py1 = x0 + (c + 1) * cell - ins, y0 + (r + 1) * cell - ins
        if px1 <= px0:
            px1 = px0 + 1
        if py1 <= py0:
            py1 = py0 + 1
        d.ellipse([px0, py0, px1, py1], fill=fill, outline=(20, 30, 48),
                  width=1)

    piece(2, 5, (232, 226, 208))
    piece(5, 2, (166, 58, 42))
    ins = max(1, cell // 4)
    d.rectangle([x0 + 4 * cell + ins, y0 + 4 * cell + ins,
                 x0 + 5 * cell - ins, y0 + 5 * cell - ins],
                fill=(250, 210, 60), outline=(20, 30, 48), width=1)
    cx = x0 + s + 24
    cy = h // 2
    d.rounded_rectangle([cx, cy - 16, cx + 74, cy + 16], radius=6,
                        fill=(20, 30, 48))
    d.ellipse([cx + 8, cy - 10, cx + 30, cy + 10], fill=(240, 236, 220))
    d.ellipse([cx + 44, cy - 10, cx + 66, cy + 10], fill=(240, 236, 220))
    d.line([(cx + 19, cy), (cx + 19, cy - 7)], fill=(166, 58, 42), width=2)
    d.line([(cx + 55, cy), (cx + 55, cy - 7)], fill=(166, 58, 42), width=2)
    return img


def scene_korea(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(24, 72, 52))
    cx = w // 2
    d.polygon([(cx - 90, int(h * 0.52)), (cx + 90, int(h * 0.52)),
               (cx, int(h * 0.34))], fill=(232, 226, 208))
    d.rectangle([cx - 84, int(h * 0.52), cx + 84, int(h * 0.56)],
                fill=(232, 226, 208))
    for i in range(5):
        x0 = cx - 78 + i * 34
        d.rectangle([x0, int(h * 0.56), x0 + 14, int(h * 0.84)],
                    fill=(232, 226, 208))
    d.rectangle([cx - 92, int(h * 0.84), cx + 92, int(h * 0.88)],
                fill=(232, 226, 208))
    for i, y in enumerate((int(h * 0.90), int(h * 0.82), int(h * 0.74))):
        d.ellipse([w - 66, y - 8, w - 26, y + 8], fill=(250, 210, 60),
                  outline=(160, 120, 20), width=2)
    d.line([(w - 108, int(h * 0.92)), (w - 62, int(h * 0.62)),
            (w - 40, int(h * 0.72)), (w - 16, int(h * 0.44))],
           fill=(232, 90, 50), width=5)
    d.polygon([(w - 16, int(h * 0.44)), (w - 34, int(h * 0.44)),
               (w - 16, int(h * 0.62))], fill=(232, 90, 50))
    return img


def scene_jazan(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, int(h * 0.55)], fill=(226, 150, 80))
    d.rectangle([0, int(h * 0.55), w, h], fill=(60, 48, 44))
    d.ellipse([w - 70, 8, w - 30, 48], fill=(250, 220, 150))
    sc = h / 88.0
    for x0, twd, th0 in ((18, 22, 58), (52, 30, 78), (96, 18, 48),
                         (150, 34, 66), (196, 20, 52)):
        th = int(th0 * sc)
        d.rectangle([x0, h - th, x0 + twd, h], fill=(30, 26, 24))
        ch = max(6, int(18 * sc))
        d.rectangle([x0 + twd // 2 - 3, h - th - ch, x0 + twd // 2 + 3, h - th],
                    fill=(30, 26, 24))
    smoke(d, 66, int(h * 0.30), max(6, int(13 * sc)), (90, 84, 78))
    smoke(d, 168, int(h * 0.24), max(6, int(11 * sc)), (90, 84, 78))
    flame(d, 120, h - 4, max(8, int(16 * sc)))
    flame(d, 210, h - 4, max(6, int(11 * sc)))
    return img


def scene_mumbai(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(240, 224, 190))
    d.rectangle([0, int(h * 0.78), w, h], fill=(52, 96, 150))
    for i in range(4):
        x = (i * 71 + 10) % w
        d.arc([x, int(h * 0.80), x + 40, int(h * 0.80) + 12], 180, 360,
              fill=(220, 235, 245), width=2)
    cx = int(w * 0.30)
    d.rectangle([cx - 52, int(h * 0.42), cx - 30, int(h * 0.78)], fill=(196, 170, 120))
    d.rectangle([cx + 30, int(h * 0.42), cx + 52, int(h * 0.78)], fill=(196, 170, 120))
    d.pieslice([cx - 52, int(h * 0.22), cx + 52, int(h * 0.62)], 180, 360,
               fill=(196, 170, 120))
    d.pieslice([cx - 26, int(h * 0.40), cx + 26, int(h * 0.66)], 180, 360,
               fill=(240, 224, 190))
    dx = int(w * 0.74)
    d.ellipse([dx - 34, int(h * 0.44), dx + 34, int(h * 0.78)], fill=(214, 188, 138))
    d.rectangle([dx - 44, int(h * 0.60), dx - 38, int(h * 0.78)], fill=(214, 188, 138))
    d.rectangle([dx + 38, int(h * 0.60), dx + 44, int(h * 0.78)], fill=(214, 188, 138))
    for i in range(5):
        x = 16 + i * 52
        flame(d, x + 8, h - 6, 7)
    return img


def scene_kim(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=NIGHT)
    for i in range(20):
        x = (i * 53 + 7) % w
        y = (i * 31 + 3) % int(h * 0.5)
        d.ellipse([x, y, x + 2, y + 2], fill=(220, 220, 200))
    cx, cy = int(w * 0.34), int(h * 0.44)
    ay = max(14, int(h * 0.34))
    for rx, ry, col in ((58, 16, (120, 180, 230)), (16, ay, (250, 210, 60)),
                        (38, ay, (220, 220, 220))):
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=col, width=3)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(250, 210, 60))
    sc = h / 88.0
    for x0, twd, th0 in ((int(w * 0.66), 34, 62), (int(w * 0.82), 28, 48)):
        th = int(th0 * sc)
        d.polygon([(x0, h), (x0 + 6, h - th), (x0 + twd - 6, h - th),
                   (x0 + twd, h)], fill=(96, 100, 110))
        smoke(d, x0 + twd // 2, h - th - 10, 7, (140, 140, 140))
    return img


def scene_bogor(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(96, 82, 66))
    for i, (px, py, pr) in enumerate(((30, 30, 18), (w - 40, 22, 22),
                                      (w - 70, 60, 14), (44, 66, 12))):
        d.polygon([(px - pr, py + pr), (px, py - pr), (px + pr, py + pr)],
                  fill=(70, 60, 48))
    cx = w // 2
    d.pieslice([cx - 62, int(h * 0.30), cx + 62, h], 180, 360, fill=(12, 10, 10))
    d.rectangle([cx - 62, int(h * 0.62), cx + 62, h], fill=(12, 10, 10))
    d.ellipse([cx - 14, int(h * 0.40), cx + 14, int(h * 0.40) + 28],
              fill=(250, 210, 60))
    d.rectangle([0, int(h * 0.82), w, h], fill=(52, 96, 150))
    for i in range(4):
        x = (i * 67 + 6) % w
        d.arc([x, int(h * 0.84), x + 36, int(h * 0.84) + 14], 180, 360,
              fill=(220, 235, 245), width=2)
    return img


def scene_refineries(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(34, 32, 40))
    d.ellipse([w - 58, 8, w - 24, 42], fill=(238, 230, 190))
    sc = h / 88.0
    for x0, twd, th0 in ((16, 20, 52), (48, 28, 70), (90, 16, 44),
                         (140, 32, 60), (186, 18, 46)):
        th = int(th0 * sc)
        d.rectangle([x0, h - th, x0 + twd, h], fill=(16, 14, 16))
        ch = max(6, int(14 * sc))
        d.rectangle([x0 + twd // 2 - 3, h - th - ch, x0 + twd // 2 + 3, h - th],
                    fill=(16, 14, 16))
    smoke(d, 62, int(h * 0.28), max(6, int(12 * sc)), (80, 78, 72))
    smoke(d, 156, int(h * 0.34), max(6, int(10 * sc)), (80, 78, 72))
    flame(d, 110, h - 4, max(8, int(18 * sc)))
    flame(d, 196, h - 4, max(6, int(12 * sc)))
    return img


def scene_ships(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, int(h * 0.62)], fill=(174, 205, 226))
    d.rectangle([0, int(h * 0.62), w, h], fill=(40, 90, 140))
    for i in range(4):
        x = (i * 71 + 8) % w
        d.arc([x, int(h * 0.66), x + 42, int(h * 0.66) + 14], 180, 360,
              fill=(220, 235, 245), width=2)
    for i, (sx, sc) in enumerate(((16, (24, 40, 64)), (96, (52, 84, 168)),
                                  (176, (166, 58, 42)))):
        d.polygon([(sx, int(h * 0.66)), (sx + 74, int(h * 0.66)),
                   (sx + 66, int(h * 0.80)), (sx + 8, int(h * 0.80))],
                  fill=sc)
        d.rectangle([sx + 26, int(h * 0.52), sx + 48, int(h * 0.66)], fill=sc)
        d.rectangle([sx + 46, int(h * 0.40), sx + 48, int(h * 0.52)], fill=(20, 30, 48))
        d.polygon([(sx + 48, int(h * 0.40)), (sx + 66, int(h * 0.45)),
                   (sx + 48, int(h * 0.50))], fill=(250, 210, 60))
    return img


def scene_miami(w, h):
    img, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(150, 158, 168))
    rain(d, w, h, n=20, color=(110, 120, 135))
    cx, cy = w // 2, int(h * 0.40)
    d.ellipse([cx - 78, cy - 12, cx + 78, cy + 12], fill=(250, 250, 250),
              outline=(20, 30, 48), width=2)
    d.polygon([(cx + 40, cy - 4), (cx + 96, cy - 26), (cx + 96, cy - 12),
               (cx + 52, cy + 2)], fill=(220, 224, 228), outline=(20, 30, 48))
    d.polygon([(cx - 30, cy + 2), (cx - 70, cy + 22), (cx - 58, cy + 24),
               (cx - 14, cy + 8)], fill=(220, 224, 228), outline=(20, 30, 48))
    d.polygon([(cx + 74, cy - 2), (cx + 96, cy - 18), (cx + 100, cy - 6),
               (cx + 82, cy + 4)], fill=(200, 204, 210), outline=(20, 30, 48))
    d.rectangle([0, int(h * 0.82), w, h], fill=(40, 40, 46))
    for i in range(6):
        x = 12 + i * 44
        d.rectangle([x, int(h * 0.90), x + 22, int(h * 0.90) + 4],
                    fill=(250, 220, 90))
    return img


SCENES = {"tariffs": scene_tariffs, "macys": scene_macys, "gaza": scene_gaza,
          "eu": scene_eu, "chess": scene_chess, "korea": scene_korea,
          "jazan": scene_jazan, "mumbai": scene_mumbai, "kim": scene_kim,
          "bogor": scene_bogor, "refineries": scene_refineries,
          "ships": scene_ships, "miami": scene_miami}


def draw_scene(img, box, key):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    art = SCENES[key](w, h)
    img.paste(art, (x0, y0), art)


# ---------------------------------------------------------------- world map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 72), (-60, 60), (-55, 47), (-65, 45), (-75, 40), (-80, 32),
     (-85, 30), (-90, 21), (-95, 19), (-105, 20), (-115, 28), (-125, 40),
     (-140, 60), (-160, 58), (-168, 66)],
    [(-80, 10), (-75, 11), (-60, 5), (-50, 0), (-35, -8), (-40, -20),
     (-50, -30), (-60, -38), (-70, -52), (-75, -40), (-80, -20), (-80, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (30, 70),
     (25, 71), (18, 69), (12, 65), (5, 60), (-2, 58), (-10, 54), (-10, 48)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (43, 11), (48, 11), (51, 10), (46, 0), (40, -10), (35, -18),
     (32, -26), (28, -33), (20, -35), (15, -30), (12, -18), (12, -5),
     (9, 4), (-8, 4), (-13, 8)],
    [(30, 70), (40, 68), (55, 68), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (160, 55), (150, 59),
     (140, 50), (135, 43), (130, 40), (127, 35), (122, 30), (120, 25),
     (115, 22), (108, 18), (105, 10), (100, 8), (98, 12), (95, 16),
     (92, 20), (90, 22), (86, 20), (82, 16), (80, 10), (77, 8), (75, 12),
     (72, 20), (68, 23), (66, 25), (60, 25), (57, 26), (52, 28), (50, 29),
     (48, 30), (44, 29), (40, 32), (36, 36), (33, 36), (30, 36), (28, 38),
     (30, 42), (30, 45), (30, 50), (30, 55), (30, 60), (30, 65)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -11), (137, -12), (135, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
    [(139, 31), (141, 38), (143, 42), (145, 44), (141, 45), (139, 39),
     (136, 35), (133, 34), (131, 31)],
    [(167, -41), (170, -43), (173, -41), (176, -38), (174, -36), (172, -35),
     (169, -38), (167, -41)],
]


def project(lon, lat, x0, y0, mw, mh):
    return (x0 + (lon + 180.0) / 360.0 * mw,
            y0 + (90.0 - lat) / 180.0 * mh)


def draw_map(d, x0, y0, x1, y1, dots):
    """dots: list of (n, region, lon, lat)."""
    mw, mh = x1 - x0, y1 - y0
    box(d, x0, y0, x1, y1, fill=(226, 220, 200), outline=LINE, width=1)
    for k in range(1, 12):
        gx = x0 + k * mw / 12
        d.line([(gx, y0), (gx, y1)], fill=(206, 198, 176), width=1)
    for k in range(1, 6):
        gy = y0 + k * mh / 6
        d.line([(x0, gy), (x1, gy)], fill=(206, 198, 176), width=1)
    for poly in CONTINENTS:
        pts = [project(lo, la, x0, y0, mw, mh) for lo, la in poly]
        d.polygon(pts, fill=(206, 196, 168), outline=(150, 140, 118))
    for n, region, lon, lat in dots:
        px, py = project(lon, lat, x0, y0, mw, mh)
        col = REGION_COLORS[region]
        r = 7 if n < 10 else 8
        d.ellipse([px - r, py - r, px + r, py + r], fill=col,
                  outline=WHITE, width=1)
        f = font("sans_b", 8 if n < 10 else 7)
        d.text((px, py), str(n), font=f, fill=WHITE, anchor="mm")

# ---------------------------------------------------------------- panels
def num_badge(d, cx, cy, n):
    r = 12 if n >= 10 else 11
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BRICK, outline=WHITE,
              width=2)
    f = font("sans_b", 12 if n < 10 else 10)
    d.text((cx, cy), str(n), font=f, fill=WHITE, anchor="mm")


def tag_bar(d, x0, y, w, st):
    col = REGION_COLORS[st["region"]]
    box(d, x0, y, x0 + w, y + 15, fill=col)
    f = font("sans_b", 10)
    d.text((x0 + 6, y + 2), "%s · %s" % (st["place"], st["field"].upper()),
           font=f, fill=WHITE)
    sf = font("sans_b", 9)
    s = st["status"]
    d.text((x0 + w - 6 - tw(sf, s), y + 3), s, font=sf, fill=WHITE)


def hero_text(d, x0, y, w, st, big):
    """Headline + deck + why + source inside a hero panel. Returns end y."""
    x = x0 + 6
    tw_ = w - 12
    hsize = 17 if big else 15
    hf = font("serif_b", hsize)
    lines = wrap_text(st["headline"], hf, tw_)
    while len(lines) > 2 and hsize > 12:
        hsize -= 1
        hf = font("serif_b", hsize)
        lines = wrap_text(st["headline"], hf, tw_)
    y = draw_lines(d, x, y, lines[:2], hf, INK,
                   leading=int(hsize * 1.12))
    y += 2
    df = font("sans", 11 if big else 10)
    dl = wrap_text(st["deck"], df, tw_)
    y = draw_lines(d, x, y, dl[:3] if big else dl[:2], df, (40, 40, 44),
                   leading=13 if big else 12)
    y += 2
    if big:
        wf = font("sans_i", 10)
        wl = wrap_text(st["why"], wf, tw_)
        y = draw_lines(d, x, y, wl[:2], wf, (90, 60, 55), leading=12)
        y += 2
        sf = font("sans_i", 9)
        d.text((x, y), st["src"], font=sf, fill=GREY)
        y += 11
    return y


def hero_panel(img, d, x0, y0, w, h, st, big=True):
    box(d, x0, y0, x0 + w, y0 + h, fill=PAPER2, outline=LINE, width=1)
    sh = 88 if big else 56
    draw_scene(img, (x0 + 1, y0 + 1, x0 + w - 1, y0 + sh), st["scene"])
    num_badge(d, x0 + 16, y0 + 16, st["n"])
    if st.get("badge"):
        bf = font("sans_b", 10)
        bt = st["badge"]
        bw = tw(bf, bt) + 12
        box(d, x0 + w - bw - 6, y0 + 8, x0 + w - 6, y0 + 26, fill=BRICK)
        d.text((x0 + w - bw, y0 + 10), bt, font=bf, fill=WHITE)
    if st["n"] == 1:
        rf = font("sans_b", 10)
        rt = "TOP STORY"
        rw = tw(rf, rt) + 12
        box(d, x0 + w // 2 - rw // 2, y0 + 8, x0 + w // 2 + rw // 2, y0 + 26,
            fill=BRICK)
        d.text((x0 + w // 2, y0 + 10), rt, font=rf, fill=WHITE, anchor="ma")
    tag_bar(d, x0 + 1, y0 + sh, w - 2, st)
    hero_text(d, x0, y0 + sh + 19, w, st, big)


def grid_panel(img, d, x0, y0, w, h, st):
    box(d, x0, y0, x0 + w, y0 + h, fill=PAPER2, outline=LINE, width=1)
    if st.get("scene"):
        draw_scene(img, (x0 + 1, y0 + 1, x0 + w - 1, y0 + 56), st["scene"])
        num_badge(d, x0 + 16, y0 + 16, st["n"])
        tag_bar(d, x0 + 1, y0 + 56, w - 2, st)
        ty = y0 + 56 + 19
    else:
        num_badge(d, x0 + 16, y0 + 16, st["n"])
        tag_bar(d, x0 + 1, y0 + 30, w - 2, st)
        ty = y0 + 30 + 19
    x = x0 + 6
    tw_ = w - 12
    hf = font("serif_b", 15)
    lines = wrap_text(st["headline"], hf, tw_)
    while len(lines) > 2:
        hf = font("serif_b", hf.size - 1)
        lines = wrap_text(st["headline"], hf, tw_)
    y = draw_lines(d, x, ty, lines[:2], hf, INK, leading=17)
    y += 1
    df = font("sans", 10)
    dl = wrap_text(st["deck"], df, tw_)
    draw_lines(d, x, y, dl[:2], df, (40, 40, 44), leading=12)


# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = 14, 1010
    pw = x1 - x0
    y = 8

    # top line
    box(d, x0, y, x1, y + 20, fill=NAVY)
    f = fit_font("sans_b", DAY_LINE, 11, pw - 16)
    centered(d, (x0 + x1) // 2, y + 4, DAY_LINE, f, WHITE)
    y += 24

    # masthead
    mf = fit_font("serif_b", MASTHEAD, 58, pw)
    centered(d, (x0 + x1) // 2, y, MASTHEAD, mf, NAVY)
    y += mf.size + 8
    hline(d, x0, x1, y, fill=INK, width=2)
    hline(d, x0, x1, y + 3, fill=INK, width=1)
    y += 7
    sf = fit_font("serif_i", MASTHEAD_SUB, 15, pw)
    centered(d, (x0 + x1) // 2, y, MASTHEAD_SUB, sf, BRICK)
    y += sf.size + 6

    # region chips
    rf = font("sans_b", 11)
    chips = [("%s %d" % (r, REGION_COUNTS[r]), REGION_COLORS[r])
             for r in REGIONS]
    total = sum(tw(rf, t) + 14 for t, _ in chips) + 4 * (len(chips) - 1)
    if total > pw:
        rf = font("sans_b", 10)
        total = sum(tw(rf, t) + 14 for t, _ in chips) + 4 * (len(chips) - 1)
    cx = x0 + (pw - total) // 2
    for t, col in chips:
        wch = tw(rf, t) + 14
        box(d, cx, y, cx + wch, y + 18, fill=col)
        d.text((cx + 7, y + 3), t, font=rf, fill=WHITE)
        cx += wch + 4
    y += 22

    # fields strip
    fparts = ["%s %d" % (f, FIELD_COUNTS[f]) for f in FIELD_ORDER
              if f in FIELD_COUNTS]
    fline = "%d FIELDS   " % len(fparts) + "  ·  ".join(fparts)
    ff = fit_font("sans", fline, 10, pw)
    centered(d, (x0 + x1) // 2, y, fline, ff, (60, 58, 52))
    y += 15

    # numbers strip
    nb = 6
    gap = 4
    bw = (pw - gap * (nb - 1)) // nb
    for i, (big, lab) in enumerate(NUMBERS):
        bx0 = x0 + i * (bw + gap)
        box(d, bx0, y, bx0 + bw, y + 36, fill=PAPER2, outline=LINE, width=1)
        bf = fit_font("serif_b", big, 24, bw - 10)
        centered(d, bx0 + bw // 2, y + 3, big, bf, BRICK)
        lf = fit_font("sans_b", lab, 9, bw - 8)
        centered(d, bx0 + bw // 2, y + 24, lab, lf, NAVY)
    y += 40

    # UTC strip (two lines)
    box(d, x0, y, x1, y + 32, fill=NAVY)
    uf = font("sans_b", 10)
    line1 = "THE DAY IN UTC    " + "  ·  ".join(
        "%s %s" % (t, e) for t, e in UTC_STRIP[:5])
    line2 = " " * 17 + "  ·  ".join(
        "%s %s" % (t, e) for t, e in UTC_STRIP[5:])
    d.text((x0 + 8, y + 3), line1, font=uf, fill=WHITE)
    d.text((x0 + 8, y + 17), line2, font=uf, fill=WHITE)
    y += 34

    # heroes row 1 (big)
    cw = (pw - 16) // 3
    for i, st in enumerate(HEROES[:3]):
        hero_panel(img, d, x0 + i * (cw + 8), y, cw, 240, st, big=True)
    y += 242

    # heroes rows 2 and 3 (small)
    for row in (HEROES[3:6], HEROES[6:9]):
        for i, st in enumerate(row):
            hero_panel(img, d, x0 + i * (cw + 8), y, cw, 132, st, big=False)
        y += 134

    # bottom: map + ALSO
    y0b = y
    map_w = 322
    hf2 = font("sans_b", 11)
    d.text((x0, y0b), "WHERE IT HAPPENED", font=hf2, fill=NAVY)
    d.text((x0 + map_w + 8, y0b), "ALSO ON 26 NOVEMBER — 30 MORE STORIES",
           font=hf2, fill=NAVY)
    y0b += 16
    dots = [(n, r, lo, la) for n, r, _f, lo, la in ALL_STORIES]
    draw_map(d, x0, y0b, x0 + map_w, y0b + 138, dots)
    ly = y0b + 142
    lf = font("sans", 8)
    d.text((x0, ly), "DOTS = STORY NUMBERS · COLOURS = REGIONS",
           font=lf, fill=GREY)
    ly += 11
    rline = "  ".join("%s %d" % (r, REGION_COUNTS[r]) for r in REGIONS)
    for ln in wrap_text(rline, lf, map_w):
        d.text((x0, ly), ln, font=lf, fill=GREY)
        ly += 10
    # ALSO columns
    ax0 = x0 + map_w + 8
    colw = (x1 - ax0 - 10) // 2
    af = font("sans", 10)
    ab = font("sans_b", 10)
    for ci in range(2):
        items = ALSO[ci * 15:(ci + 1) * 15]
        cx = ax0 + ci * (colw + 10)
        yy = y0b
        for n, head, _r, _lo, _la, _f in items:
            f2 = af
            if tw(ab, "%d " % n) + tw(f2, head) > colw:
                f2 = font("sans", 9)
            d.text((cx, yy), "%d" % n, font=ab, fill=BRICK)
            d.text((cx + 20, yy), head, font=f2, fill=INK)
            yy += 12
    y = y0b + 188

    # DATE CHECK
    box(d, x0, y, x1, y + 38, fill=PAPER2, outline=LINE, width=1)
    df = font("sans", 9)
    db = font("sans_b", 9)
    lab = "DATE CHECK — "
    lab2 = "LEFT OUT (earlier): "
    first_w = pw - 16 - tw(db, lab) - tw(db, lab2)
    lines = wrap_text(" · ".join(DATECHECK_LEFT), df, first_w)
    yy = y + 3
    d.text((x0 + 8, yy), lab, font=db, fill=BRICK)
    xx = x0 + 8 + tw(db, lab)
    d.text((xx, yy), lab2, font=db, fill=INK)
    xx += tw(db, lab2)
    d.text((xx, yy), lines[0], font=df, fill=INK)
    yy += 11
    for ln in lines[1:]:
        d.text((x0 + 8, yy), ln, font=df, fill=INK)
        yy += 11
    d.text((x0 + 8, yy),
           "NOT YET (after cutoff): " + " · ".join(DATECHECK_NOTYET),
           font=df, fill=INK)
    y += 40

    # footer
    gf = fit_font("serif_b",
                  "EVERY STORY HERE HAPPENED OR WAS FIRST REPORTED ON "
                  "THURSDAY 26 NOVEMBER 2026 — NOTHING OLDER, NOTHING LATER.",
                  11, pw)
    centered(d, (x0 + x1) // 2, y, "EVERY STORY HERE HAPPENED OR WAS FIRST "
             "REPORTED ON THURSDAY 26 NOVEMBER 2026 — NOTHING OLDER, "
             "NOTHING LATER.", gf, BRICK)
    y += 12
    sf2 = font("sans", 8)
    centered(d, (x0 + x1) // 2, y,
             "Sources: Reuters, AP, CNN, Al Jazeera, AFP, DW, Xinhua, Korea "
             "Times, Consilium, Euronews. Image: 1024 × 1024 · 45 stories, "
             "17 fields, 10 regions.", sf2, GREY)
    y += 9
    centered(d, (x0 + x1) // 2, y,
             "STATUS LEGEND: CONFIRMED = verified by multiple sources · "
             "REPORTED = press report, not yet independently confirmed · "
             "CLAIM = one side's account", sf2, GREY)
    y += 9
    print("final y:", y, "page height:", H)
    img.save(os.path.join(HERE, "entry.png"))
    print("saved entry.png",
          os.path.getsize(os.path.join(HERE, "entry.png")), "bytes")


if __name__ == "__main__":
    build()
