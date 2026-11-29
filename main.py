#!/usr/bin/env python3
"""Draw a deterministic one-page broadsheet summing world news for 29 Nov 2026."""
from __future__ import annotations

import hashlib
import itertools
import json
import os
import shutil
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(HERE, "vendor")
FONTS = os.path.join(HERE, "fonts")
PAGE = 1024
SCALE = 3
PAPER = (247, 244, 236)
INK = (34, 32, 30)
RED = (139, 36, 31)
OCHRE = (145, 101, 48)
RULE = (83, 78, 70)
FAINT = (203, 198, 188)


def _wheel_for_python() -> str:
    tag = f"cp{sys.version_info[0]}{sys.version_info[1]}"
    names = sorted(n for n in os.listdir(VENDOR) if n.endswith(".whl") and f"-{tag}-" in n)
    if not names:
        raise SystemExit(f"No vendored Pillow wheel for {tag}")
    return os.path.join(VENDOR, names[0])


def ensure_pillow() -> None:
    """Load Pillow from the matching bundled wheel for a stable render stack."""
    wheel = _wheel_for_python()
    with open(wheel, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    dest = os.path.join(tempfile.gettempdir(), "makefun-pillow", digest[:20])
    marker = os.path.join(dest, ".complete")
    if not os.path.exists(marker):
        tmp = dest + f".tmp-{os.getpid()}"
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp, exist_ok=True)
        with zipfile.ZipFile(wheel) as zf:
            for info in zf.infolist():
                name = info.filename
                if name.endswith("/"):
                    continue
                out = os.path.abspath(os.path.join(tmp, name))
                root = os.path.abspath(tmp) + os.sep
                if not out.startswith(root):
                    raise RuntimeError("unsafe vendored wheel member")
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with zf.open(info) as src, open(out, "wb") as dst:
                    shutil.copyfileobj(src, dst)
        try:
            os.rename(tmp, dest)
        except OSError:
            shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(dest, exist_ok=True)
        with open(marker, "w", encoding="ascii") as fh:
            fh.write("complete\n")
    sys.path.insert(0, dest)
    import PIL  # noqa: F401


ensure_pillow()
from PIL import Image, ImageDraw, ImageFont  # noqa: E402


LEADS = [
    dict(kicker="EUROPE · ELECTIONS", headline="Spain Votes in Snap Election",
        summary="38.7 million voters choose 350 Congress seats; 176 for a majority. Polls: conservative People's Party 31.5 per cent; Socialists 29; Vox 18.",
         stat="350 DEPUTIES CHOSEN", status="REPORTED", source="EL PAÍS · REUTERS",
         why="A PP–Vox win puts the far right in national government for the first time since Franco.", category="politics", scene=0, region="EUROPE"),
    dict(kicker="UKRAINE · WAR", headline="Russia Claims 1,246 Drone Shootdowns",
         summary="Russia: 1,246 Ukrainian drones downed overnight, among the war's highest counts. Russian strikes killed at least 10 across Ukraine. Kyiv said it was ready for a ceasefire on the contact line; its night tally: 162 drones, 141 downed.",
         stat="10 KILLED IN STRIKES", status="REPORTED", source="AP · UKRAINE AF",
         why="Both capitals now count the night in drones — the air war is the war.", category="conflict", scene=3, region="EUROPE", status_note="KYIV COUNT · OFFICIAL"),
    dict(kicker="TAIPEI · ELECTION", headline="Taiwan Final Count: KMT 11, DPP 10",
         summary="KMT won 11 of 22 mayoral/county posts; DPP won 10. Chiang Wan-an held Taipei (53.7 per cent); DPP flipped Taichung. Voters passed nuclear referendum, ending ‘nuclear-free homeland’ policy.",
         stat="7,434,677 YES VOTES", status="CONFIRMED", source="CEC FINAL TALLY",
         why="The DPP's best local night in a decade reshapes the map Beijing watches.", category="politics", scene=10, region="EAST ASIA"),
    dict(kicker="ISRAEL · POLITICS", headline="Netanyahu Floats a Rotating Premiership",
         summary="Netanyahu and rival Gadi Eisenkot discussed a rotating-premiership unity government; Eisenkot later ruled out further talks.",
         stat="UNITY TALKS STALL", status="REPORTED", source="REUTERS · BBC",
         category="politics", scene=1, region="MIDDLE EAST"),
    dict(kicker="GULF · CONFLICT", headline="Pakistan Sends Troops to Saudi Arabia",
         summary="Pakistan sent troops to Saudi Arabia as Houthi attacks continued. Saudi-led coalition said it intercepted three Houthi ballistic missiles aimed south.",
         stat="3 MISSILES INTERCEPTED", status="REPORTED", source="REUTERS · AL JAZEERA",
         category="conflict", scene=2, region="MIDDLE EAST"),
    dict(kicker="AFGHANISTAN · DISASTER", headline="Blast Near School Kills 10 Students",
         summary="Blast near Asadabad school killed 10 students, wounded 110 in Kunar province.",
         stat="110 WOUNDED", status="CONFIRMED", source="AP",
         category="disaster", scene=4, region="S. & C. ASIA"),
    dict(kicker="MYANMAR · CONFLICT", headline="Airstrikes Kill More Than 60",
         summary="Myanmar airstrikes killed more than 60, including wedding guests, opposition sources said.",
         stat="60+ KILLED", status="REPORTED", source="AFP · BBC",
         category="conflict", scene=5, region="SE ASIA"),
    dict(kicker="SOUTH AMERICA · CLIMATE", headline="El Niño Floods Kill 34 in Ecuador",
         summary="El Niño-linked heavy rains flooded coastal Ecuador and northern Peru; Ecuador reported 34 deaths.",
         stat="34 DEAD IN ECUADOR", status="REPORTED", source="AFP · AP",
         category="climate", scene=6, region="LATIN AM."),
    dict(kicker="AFRICA · HEALTH", headline="Uganda Starts First mRNA Ebola Trial",
         summary="Uganda began Africa's first mRNA vaccine trial against Ebola's Bundibugyo strain.",
         stat="FIRST TRIAL IN AFRICA", status="REPORTED", source="WHO · REUTERS",
         category="health", scene=7, region="AFRICA"),
    dict(kicker="THE HAGUE · JUSTICE", headline="Duterte's ICC Trial Begins",
         summary="ICC trial of former Philippine president Rodrigo Duterte opened in The Hague.",
         stat="TRIAL OPENS AT THE ICC", status="CONFIRMED", source="ICC · REUTERS",
         category="justice", scene=8, region="EUROPE"),
    dict(kicker="MARKETS", headline="Stocks Rally as Oil Slides",
         summary="Stocks rose worldwide as falling fuel prices eased inflation worries. S&P 500 gained 1.6%; Shanghai jumped 3.73%.",
         stat="S&P 500 +1.6%", status="CONFIRMED", source="REUTERS",
         category="markets", scene=9, region="GLOBAL"),
    dict(kicker="STRAIT OF HORMUZ · WAR", headline="Iran Says Two Tankers Struck Mines",
         summary="Iran's Revolutionary Guard said two unnamed tankers struck naval mines in the strait; blockade continues. Washington called the unverified claim a fabrication.",
         stat="CLAIM — UNVERIFIED", status="CLAIM", source="IRGC · REUTERS",
         category="conflict", scene=11, region="MIDDLE EAST"),
]

NUMBERS = [
    ("1,246", "Ukrainian drones Russia says it downed overnight"),
    ("110", "wounded in the Afghanistan school blast"),
    ("60+", "killed in Myanmar's airstrikes"),
    ("34", "dead in Ecuador's El Niño floods"),
    ("7,297", "S&P 500 close, up 1.6 per cent"),
    ("$90.84", "Brent crude, a barrel"),
    ("5.0", "magnitude of the Los Angeles quake; 40+ aftershocks"),
    ("3", "Houthi missiles the Saudi coalition says it stopped"),
]

BRIEFS = [
    ("HORMUZ", "Iran says two tankers struck mines in the strait amid a US blockade."),
    ("GEORGIA", "Tens of thousands rally in Tbilisi for a European path."),
    ("GAZA", "Two Doctors Without Borders staff are killed in Gaza."),
    ("CHINA", 'Beijing says reunification with Taiwan "cannot be stopped".'),
    ("SWITZERLAND", "Voters are expected to loosen the rules on arms exports."),
    ("ALBANIA", "Student-led protests in Tirana turn violent."),
    ("AUSTRALIA", "The coalition wins the Victoria state election."),
    ("MEASLES", "Measles deaths hit a historic low, the WHO says."),
    ("BINANCE", "A hack of the crypto exchange is blamed on North Korea."),
    ("OPENAI–APPLE", "OpenAI sues Apple over alleged theft of device technology."),
    ("HONDURAS", "A bus crash kills at least 9 people and injures 28."),
    ("WASHINGTON", "Two American Airlines jets bump wings while taxiing at Reagan National."),
    ("NIGERIA", "The Dangote refinery plans a blockbuster stock-market listing."),
    ("KYIV", "Ukraine sanctions 148 people and entities tied to Russia's defence sector."),
    ("SAUDI ARABIA", "Riyadh reshapes its Vision 2030 spending plans."),
    ("US GRID", "America is building only about a tenth of the power lines it needs."),
    ("YEMEN", "Gunmen hijack a vessel off Yemen, then leave it."),
    ("TÜRKİYE", "Ankara urges Islamic countries to help shape a new world order."),
    ("DAVIS CUP", "Spain face hosts Italy in today's final in Bologna; Italy chase a fourth straight title."),
    ("QATAR GP", "Russell starts on pole in Lusail, Antonelli beside him and Norris third."),
    ("CHESS", "Gukesh and Sindarov draw game four in Geneva; the world title match is level at 2–2."),
]


def font(name: str, size: float):
    files = {
        "serif": "DejaVuSerif.ttf",
        "serif_bold": "DejaVuSerif-Bold.ttf",
        "sans": "DejaVuSans.ttf",
        "sans_bold": "DejaVuSans-Bold.ttf",
        "sans_italic": "LiberationSans-Italic.ttf",
    }
    return ImageFont.truetype(os.path.join(FONTS, files[name]), int(round(size * SCALE)))


def width(draw: ImageDraw.ImageDraw, text: str, f) -> float:
    return draw.textlength(text, font=f) / SCALE


def wrap(draw: ImageDraw.ImageDraw, text: str, f, max_width: float) -> list[str]:
    lines: list[str] = []
    cur = ""
    for word in text.split():
        candidate = word if not cur else cur + " " + word
        if width(draw, candidate, f) <= max_width + 0.05:
            cur = candidate
        else:
            if cur:
                lines.append(cur)
            cur = word
            if width(draw, cur, f) > max_width + 0.05:
                raise ValueError(f"word does not fit: {word}")
    if cur:
        lines.append(cur)
    return lines


def text(draw, x: float, y: float, value: str, f, fill=INK) -> None:
    draw.text((round(x * SCALE), round(y * SCALE)), value, font=f, fill=fill)


def tracked(draw, x: float, y: float, value: str, f, tracking: float, fill=INK) -> float:
    cx = x
    for i, ch in enumerate(value):
        text(draw, cx, y, ch, f, fill)
        cx += width(draw, ch, f) + (tracking if i + 1 < len(value) else 0.0)
    return cx - x


def paragraph(draw, x: float, y: float, value: str, f, max_width: float, line_height: float, max_lines: int | None = None, fill=INK) -> int:
    lines = wrap(draw, value, f, max_width)
    if max_lines is not None and len(lines) > max_lines:
        raise ValueError(f"copy needs {len(lines)} lines: {value}")
    for i, line in enumerate(lines):
        text(draw, x, y + i * line_height, line, f, fill)
    return len(lines)


def line(draw, x1: float, y1: float, x2: float, y2: float, fill=RULE, w: float = 1.0) -> None:
    draw.line((round(x1 * SCALE), round(y1 * SCALE), round(x2 * SCALE), round(y2 * SCALE)), fill=fill, width=max(1, round(w * SCALE)))


def rect(draw, x0: float, y0: float, x1: float, y1: float, fill=None, outline=INK, w: float = 1.2) -> None:
    draw.rectangle((round(x0 * SCALE), round(y0 * SCALE), round(x1 * SCALE), round(y1 * SCALE)), fill=fill, outline=outline, width=max(1, round(w * SCALE)))


def ellipse(draw, x0: float, y0: float, x1: float, y1: float, fill=None, outline=INK, w: float = 1.2) -> None:
    draw.ellipse((round(x0 * SCALE), round(y0 * SCALE), round(x1 * SCALE), round(y1 * SCALE)), fill=fill, outline=outline, width=max(1, round(w * SCALE)))


# One ink per editorial category; body copy always stays in black.
COLORS = {
    "politics": "#244B72", "conflict": "#A23C43", "disaster": "#B96732",
    "climate": "#3985A5", "health": "#197C77", "justice": "#76527F",
    "markets": "#397345",
}
BRIEF_CATEGORIES = ["conflict", "politics", "conflict", "politics", "politics",
                    "politics", "politics", "health", "markets", "justice",
                    "disaster", "disaster", "markets", "conflict", "markets",
                    "climate", "conflict", "politics", "politics", "conflict",
                    "justice"]
BRIEF_REGIONS = ["MIDDLE EAST", "EUROPE", "MIDDLE EAST", "EAST ASIA", "EUROPE",
                 "EUROPE", "OCEANIA", "GLOBAL", "GLOBAL", "N. AMERICA",
                 "LATIN AM.", "N. AMERICA", "AFRICA", "EUROPE", "MIDDLE EAST",
                 "N. AMERICA", "MIDDLE EAST", "MIDDLE EAST", "EUROPE",
                 "MIDDLE EAST", "EUROPE"]
REGION_COLORS = {
    "EUROPE": COLORS["politics"], "MIDDLE EAST": COLORS["conflict"],
    "EAST ASIA": "#376B91", "S. & C. ASIA": COLORS["disaster"],
    "SE ASIA": "#76527F", "N. AMERICA": COLORS["markets"],
    "LATIN AM.": COLORS["climate"], "AFRICA": COLORS["health"],
    "OCEANIA": "#9B6752",
    "GLOBAL": "#4B6476",
}
REGIONS = ["EUROPE", "MIDDLE EAST", "EAST ASIA", "S. & C. ASIA", "SE ASIA",
           "N. AMERICA", "LATIN AM.", "AFRICA", "OCEANIA", "GLOBAL"]


def polygon(draw, points, fill):
    draw.polygon([(round(x * SCALE), round(y * SCALE)) for x, y in points], fill=fill)


def illustration(image, x, y, w, h, kind, number):
    """A full-column, four-colour scene, drawn only with flat shapes."""
    palettes = [
        ("#F3BE36", "#C43639", "#FFF0BC", "#26384F"),
        ("#2B8CA6", "#195C7C", "#F8E3AB", "#173447"),
        ("#E9A342", "#BB6538", "#FFE5A6", "#793B48"),
        ("#122A50", "#305776", "#F5C86A", "#EC7456"),
        ("#459B9A", "#286C70", "#FFE2AE", "#B24E35"),
        ("#352E63", "#925572", "#F6BC64", "#F4D9A0"),
        ("#429CB5", "#277D94", "#F6CF8A", "#14516F"),
        ("#32A388", "#1C7564", "#FAE3AC", "#123F53"),
        ("#855786", "#57396B", "#F9DDAA", "#322E55"),
        ("#142F45", "#28546A", "#F3C759", "#71D99A"),
        ("#1D5C88", "#21816F", "#F9E5AE", "#17364C"),
        ("#17394B", "#24556A", "#F4C35A", "#D94D38"),
    ]
    sky, ground, pale, dark = palettes[kind]
    tile = Image.new("RGB", (round(w * SCALE), round(h * SCALE)), sky)
    d = ImageDraw.Draw(tile)
    # Scene coordinates are shared by all twelve illustrations.
    def r(a,b,c,e,color):
        rect(d,a/160*w,b/48*h,c/160*w,e/48*h,fill=color,outline=None)
    def poly(points,color):
        polygon(d,[(a/160*w,b/48*h) for a,b in points],color)
    def l(a,b,c,e,color,weight=1.2):
        line(d,a/160*w,b/48*h,c/160*w,e/48*h,color,weight)
    def oval(a,b,c,e,color):
        ellipse(d,a/160*w,b/48*h,c/160*w,e/48*h,fill=color,outline=None)
    r(0,36,160,48,ground)
    if kind == 0:
        r(0,0,160,10,ground); r(0,28,160,36,ground)
        r(57,22,112,44,dark); poly([(57,22),(69,16),(121,16),(112,22)],pale)
        l(77,20,100,20,dark,1.6); poly([(82,6),(103,9),(98,20),(77,17)],pale)
        l(85,12,89,16,dark); l(89,16,97,10,dark)
    elif kind == 1:
        for a,b,c in [(28,22,13),(43,14,17),(64,25,14),(81,9,13),(98,18,17),(121,24,16)]:
            r(a,b,a+c,40,dark if a%2 else ground)
        oval(68,15,88,33,pale); r(67,25,90,41,pale)
        for a in (33,48,86,104,126): r(a,28,a+3,31,sky)
        r(0,41,160,48,dark)
    elif kind == 2:
        oval(117,5,135,21,pale)
        poly([(0,35),(32,23),(72,38),(112,29),(160,36),(160,48),(0,48)],ground)
        for a,b in [(47,19),(79,12),(110,25)]:
            poly([(a,b),(a+20,b-8),(a+15,b+1),(a-3,b+6)],dark)
            poly([(a-3,b+2),(a-12,b+7),(a-3,b+5)],pale)
        r(14,34,30,43,dark)
    elif kind == 3:
        for a,b,c in [(23,29,14),(41,24,19),(64,31,14),(86,22,20),(113,30,22)]: r(a,b,a+c,48,ground)
        for a,b in [(46,10),(91,8),(124,17)]:
            l(a-9,b,a+9,b,dark,1.6); l(a,b-4,a,b+4,dark,1.4)
            for q in (-9,9): oval(a+q-3,b-2,a+q+3,b+2,dark)
        r(0,43,160,48,dark)
    elif kind == 4:
        poly([(0,35),(29,7),(60,35),(92,3),(137,36)],ground)
        poly([(77,16),(92,3),(106,16)],pale)
        r(62,26,113,45,pale); poly([(56,27),(87,13),(119,27)],dark)
        r(83,33,94,45,dark); r(68,31,77,36,ground); r(100,31,108,36,ground)
    elif kind == 5:
        for a,b in [(22,14),(97,8),(131,29)]:
            oval(a-8,b,a+15,b+7,ground); oval(a,b-3,a+8,b+6,ground)
        poly([(41,24),(111,18),(123,20),(99,24),(89,37),(82,37),(85,25),(64,27),(54,34),(48,34),(52,26)],dark)
        poly([(77,22),(67,11),(74,11),(94,21)],dark)
        r(0,43,160,48,pale)
    elif kind == 6:
        for a,b,c in [(23,24,19),(48,18,23),(78,27,22),(111,21,24)]:
            r(a,b,a+c,40,pale); poly([(a-3,b),(a+c/2,b-8),(a+c+3,b)],ground)
        r(0,36,160,48,dark)
        for a in range(23,151,15): l(a,3,a-4,13,ground,1.4)
        for a,b in [(15,41),(51,44),(91,40),(126,44)]: l(a,b,a+19,b,sky,1)
    elif kind == 7:
        poly([(0,38),(26,26),(64,34),(98,24),(160,37),(160,48),(0,48)],ground)
        r(47,14,62,37,dark); r(38,22,71,29,dark)
        r(96,15,119,41,pale); r(99,10,116,16,dark); r(96,30,119,40,dark)
        r(104,21,111,33,ground); r(101,25,114,29,ground)
    elif kind == 8:
        poly([(42,16),(91,3),(141,16)],dark); r(42,17,141,21,pale)
        for a in (49,73,98,123): r(a,21,a+10,41,pale)
        r(37,41,146,45,dark); l(92,8,92,36,dark,1.3); l(69,24,115,24,dark,1.3)
        for a in (70,113):
            l(a,24,a-6,33,dark,.8); l(a,24,a+6,33,dark,.8)
            poly([(a-8,33),(a+8,33),(a+4,37),(a-4,37)],dark)
    elif kind == 9:
        for a,b,c in [(25,31,17),(48,25,20),(75,30,16),(98,17,18),(124,10,18)]: r(a,b,a+c,48,ground)
        points=[(25,34),(49,28),(68,31),(90,20),(110,23),(139,7)]
        for a,b in zip(points,points[1:]): l(*a,*b,dark,2.4)
        poly([(131,7),(140,6),(139,15)],dark)
    elif kind == 10:
        # Taiwan's island silhouette, split between the two parties' colours.
        r(0,0,160,48,"#195A7E")
        # Keep the island and ballot in the open lower-right of the copy plate.
        island=[(142,28),(148,30),(150,33),(146,36),(143,39),(140,43),
                (136,47),(132,45),(135,41),(137,37),(138,34),(139,30)]
        def island_shape(points, color):
            poly([(142+(a-142)*.35,b) for a,b in points],color)
        island_shape(island,"#53B383")
        island_shape([(142,28),(148,30),(150,33),(146,36),(143,39),(140,38),
                      (141,34),(139,30)],"#3F8BC4")
        r(105,32,124,46,pale); r(108,34,121,44,"#F5F0DA")
        l(110,39,114,42,"#2A8B59",1.7); l(114,42,120,35,"#2A8B59",1.7)
        for a,b in ((99,37),(128,43),(153,29)):
            oval(a-1.2,b-1.2,a+1.2,b+1.2,"#F6D566")
    elif kind == 11:
        r(0,0,160,48,"#123A50")
        poly([(0,11),(160,3),(160,12),(0,20)],"#267B91")
        poly([(0,30),(160,23),(160,34),(0,40)],"#267B91")
        for a,b in ((92,36),(127,43)):
            poly([(a,b),(a+18,b-2),(a+27,b),(a+21,b+3),(a+4,b+3)],pale)
            r(a+9,b-5,a+16,b-1,"#F2C96C")
            l(a+5,b+4,a+26,b+4,"#B5E2D4",.7)
        # Use the same scene transform for the burst as for both ships.
        for a,b in ((117,31),(122,27),(129,31),(124,36),(116,37),(131,37)):
            l(124,32,a,b,"#F3A047",1.3)
        oval(121,29,127,35,"#F3A047")
    # Story number also keys the map; no extra reporting is introduced.
    ellipse(d,w-18,h-16,w-4,h-2,fill="#23384B",outline=pale,w=.5)
    f = font("sans_bold", 7.0)
    label = str(number)
    text(d,w-11-width(d,label,f)/2,h-13.8,label,f,pale)
    image.paste(tile,(round(x*SCALE),round(y*SCALE)))


def lead_layout(draw, col_w, body_size, head_size):
    """Measure paper-first story cards and balance them across four columns."""
    head_font = font("serif_bold", head_size)
    body_font = font("sans", body_size)
    why_font = font("sans_italic", 8.8)
    stat_font = font("sans_bold", 8.0)
    source_font = font("sans_bold", 7.3)
    kicker_font = font("sans_bold", 7.0)
    result = []
    for i, lead in enumerate(LEADS):
        heads = wrap(draw, lead["headline"], head_font, col_w-8)
        body = wrap(draw, lead["summary"], body_font, col_w-8)
        why = wrap(draw, "WHY IT MATTERS — " + lead.get("why", ""), why_font,
                   col_w-12) if lead.get("why") else []
        kicker_w = width(draw, lead["kicker"], kicker_font)
        status_w = width(draw, lead["status"], font("sans_bold", 6.0))+7
        note_w = width(draw, lead.get("status_note", ""), font("sans_bold", 5.5))+7 if lead.get("status_note") else 0
        if kicker_w + status_w + note_w + 20 > col_w:
            raise ValueError(f"kicker/status do not fit: {lead['kicker']}")
        head_y = 7.5
        head_line = head_size + 0.15
        art_y = head_y + len(heads)*head_line + 1.0
        art_h = 46.0
        body_y = art_y + art_h + 1.2
        body_line = body_size
        stat_y = body_y + len(body)*body_line + 0.6
        source_y = stat_y + 8.4
        why_y = source_y + 8.0 + (0.5 if why else 0.0)
        bottom = why_y + len(why)*9.6 if why else source_y + 8.0
        height = bottom
        if width(draw, lead["stat"], stat_font) > col_w-12:
            raise ValueError(f"stat does not fit: {lead['stat']}")
        if width(draw, lead["source"], source_font) > col_w-12:
            raise ValueError(f"source does not fit: {lead['source']}")
        result.append(dict(index=i, heads=heads, body=body, why=why,
                           head_y=head_y, art_y=art_y, art_h=art_h,
                           body_y=body_y, why_y=why_y, stat_y=stat_y,
                           source_y=source_y, height=height))
    # Preserve left-to-right reading order by row, then balance measured
    # story heights through the second and third rows.
    candidates = []
    first_row = tuple(range(4))
    for second_row in itertools.permutations(range(4, 8)):
        for third_row in itertools.permutations(range(8, 12)):
            groups = tuple((first_row[c], second_row[c], third_row[c]) for c in range(4))
            heights = tuple(sum(result[i]["height"] for i in group) for group in groups)
            candidates.append((max(heights), max(heights)-min(heights), groups, heights))
    return result, min(candidates), head_font, body_font, why_font, stat_font, source_font


# Simplified, local map geometry: no downloads or runtime dependencies.
LAND = [
    [(-168,71),(-147,71),(-137,60),(-126,54),(-124,41),(-114,29),(-99,20),(-89,21),(-83,10),(-77,8),(-86,22),(-81,26),(-81,31),(-68,46),(-54,53),(-62,60),(-81,62),(-97,75),(-122,73)],
    [(-73,59),(-48,60),(-22,77),(-42,83),(-62,78)],
    [(-81,12),(-68,10),(-51,1),(-35,-7),(-40,-23),(-54,-40),(-68,-55),(-75,-40),(-79,-14)],
    [(-11,36),(-9,44),(1,49),(8,55),(5,61),(22,71),(38,68),(30,59),(44,50),(43,41),(29,40),(25,35),(15,37),(9,44),(3,41)],
    [(-17,35),(0,37),(12,33),(30,31),(34,22),(43,12),(51,11),(43,-5),(39,-17),(32,-28),(20,-35),(12,-20),(9,-1),(-5,5),(-17,16)],
    [(30,68),(59,73),(89,75),(119,73),(144,60),(178,65),(170,53),(145,47),(141,35),(129,40),(122,30),(113,22),(109,7),(103,1),(98,10),(91,22),(80,8),(72,22),(60,26),(54,15),(44,13),(34,30),(43,41),(44,50)],
    [(112,-11),(131,-12),(138,-18),(152,-24),(151,-37),(136,-39),(116,-33)],
    [(47,-13),(50,-17),(47,-26),(44,-22)],
    [(130,32),(137,36),(142,44),(145,43),(141,34)],
    [(96,5),(106,-6),(118,-8),(128,-3),(117,0),(107,-3)],
    [(166,-34),(178,-40),(172,-47),(166,-44)],
    [(-8,50),(-3,50),(0,58),(-5,59)],
]
LAND += [
    [(-10,51),(-6,51),(-6,55),(-9,55)],
    [(119,-5),(120,0),(118,7),(109,7),(108,1),(113,-3)],
    [(120,6),(123,9),(125,7),(126,12),(123,18),(120,18),(121,13),(118,9)],
    [(80,6),(82,8),(81,10),(79,9)],
    [(-85,22),(-74,20),(-75,23),(-81,24)],
    [(-74,19),(-69,18),(-68,20),(-73,20)],
]
MAP_LOCATIONS = [
    ("Spain",-3.7,40.4,-14,7), ("Ukraine",31,49,13,-1),
    ("Taiwan",121,23.7,12,1), ("Israel",35.2,31.8,-14,8),
    ("Saudi Arabia",45,24,8,12), ("Afghanistan",69,34.5,8,-5),
    ("Myanmar",96,21,12,1), ("Ecuador",-78.5,-1.5,-7,3),
    ("Uganda",32.6,0.3,-3,10), ("The Hague",4.3,52.1,-9,-7),
    ("New York (markets)",-74,40.7,-5,-7), ("Hormuz Strait",56,26,8,11),
]


def world_map(draw, left, top, right, bottom):
    rect(draw,left,top,right,bottom,fill="#237B98",outline=None)
    mx,my,mw,mh=left+8,top+8,168,(bottom-top)-16
    def project(lon,lat):
        return mx+(lon+180)/360*mw,my+(82-lat)/142*mh
    for latitude in (-30,0,30,60):
        yy=project(0,latitude)[1]
        line(draw,mx,yy,mx+mw,yy,"#4D99AE",.4)
    for shape in LAND:
        polygon(draw,[project(*point) for point in shape],"#E9D79A")
    # Number labels are displaced, but each leader ends at its true location.
    occupied=[]
    for i,(_,lon,lat,dx,dy) in enumerate(MAP_LOCATIONS):
        px,py=project(lon,lat)
        candidates=[]
        for radius in (6,10,15,21):
            for ox,oy in ((-1,-1),(1,-1),(-1,1),(1,1),(0,-1),(0,1),(-1,0),(1,0)):
                cx,cy=px+radius*ox,py+radius*oy
                if not (mx+5<cx<mx+mw-5 and my+5<cy<my+mh-5): continue
                collisions=sum(max(0,11-abs(cx-a))*max(0,11-abs(cy-b)) for a,b in occupied)
                candidates.append((collisions,radius,cx,cy))
        _,_,cx,cy=min(candidates)
        occupied.append((cx,cy))
        line(draw,px,py,cx,cy,"#FFF1CB",.6)
        ellipse(draw,px-1.3,py-1.3,px+1.3,py+1.3,fill="#AB253A",outline=None)
        ellipse(draw,cx-4.4,cy-4.4,cx+4.4,cy+4.4,fill="#AB253A",outline=PAPER,w=.4)
        f=font("sans_bold",6.5); label=str(i+1)
        text(draw,cx-width(draw,label,f)/2,cy-4.3,label,f,"#FFFFFF")
    key_x=left+190
    tracked(draw,key_x,top+4,"THE DAY ON THE MAP",font("sans_bold",7.8),.55,"#FFF1CB")
    for i,(label,*_) in enumerate(MAP_LOCATIONS):
        col,row=i//6,i%6; x=key_x+col*210; y=top+16+row*8.6
        f=font("sans_bold",6.8)
        text(draw,x,y,str(i+1).zfill(2),f,"#FFD47D")
        text(draw,x+18,y,label,font("sans",7.2),"#FFF3DC")



def brief_lines(draw, lead, item, bold, regular, max_width):
    """Wrap the full brief, allowing its first line for the coloured lead-in."""
    lead_w=width(draw,lead,bold)+5
    words=item.split(); lines=[]; cur=""; limit=max_width-lead_w
    for word in words:
        attempt=(cur+" "+word).strip()
        if width(draw,attempt,regular)>limit and cur:
            lines.append(cur); cur=word; limit=max_width
        else:
            cur=attempt
    if cur: lines.append(cur)
    return lead_w,lines


def render() -> Image.Image:
    assert len(LEADS) == len(MAP_LOCATIONS) == 12
    assert len(BRIEFS) == len(BRIEF_REGIONS) == len(BRIEF_CATEGORIES) == 21
    assert len(NUMBERS) == 8
    img=Image.new("RGB",(PAGE*SCALE,PAGE*SCALE),PAPER)
    d=ImageDraw.Draw(img)
    left,right=24.0,1000.0

    # The date is now the second masthead headline, with the strap aligned on
    # its baseline and the deck details packed beneath it.
    title_font=font("serif_bold",56)
    text(d,left,-9,"THE WORLD IN ONE IMAGE",title_font)
    bar_colors=list(COLORS.values())
    for i,color in enumerate(bar_colors):
        a=left+(right-left)*i/len(bar_colors); b=left+(right-left)*(i+1)/len(bar_colors)
        rect(d,a,104,b,106,fill=color,outline=None)
    date_font=font("serif_bold",50)
    tag_font=font("sans",9.9)
    date_headline="Sunday 29 November 2026"
    tag="All the world news that fits in one image"
    assert width(d,date_headline,date_font)+width(d,tag,tag_font)+20 <= right-left
    text(d,left,35,date_headline,date_font)
    text(d,right-width(d,tag,tag_font),73,tag,tag_font)
    tracked(d,left,95,"12 LEADS · 8 NUMBERS · 21 BRIEFS — FIVE CONTINENTS, ONE DAY.",font("sans_bold",7.8),.4,COLORS["politics"])

    timeline_y,timeline_h=107.0,15.0
    rect(d,left,timeline_y,right,timeline_y+timeline_h,fill="#E7EEE9",outline=None)
    tracked(d,left+4,timeline_y+5,"SUNDAY IN UTC",font("sans_bold",6.8),.25,COLORS["politics"])
    line(d,left+111,timeline_y+3,left+111,timeline_y+timeline_h-3,"#AABAB2",.7)
    events=["00:30 Taiwan final count in", "08:00 Spain's polls open",
            "14:00 Davis Cup final, Bologna", "16:00 Qatar Grand Prix, Lusail",
            "19:00 Spain's polls close"]
    event_left=left+113; event_w=(right-event_left)/len(events)
    event_font=font("sans_bold",6.4)
    for i,event in enumerate(events):
        x=event_left+i*event_w
        if i: line(d,x,timeline_y+3,x,timeline_y+timeline_h-3,"#C4D0C9",.55)
        assert width(d,event,event_font) <= event_w-6, event
        text(d,x+3,timeline_y+5,event,event_font,COLORS["politics"])

    region_counts={r:0 for r in REGIONS}
    for story in LEADS: region_counts[story["region"]]+=1
    for region in BRIEF_REGIONS: region_counts[region]+=1
    assert sum(region_counts.values()) == 33
    tabs_y,tabs_h=123.0,11.0
    tab_w=(right-left)/len(REGIONS)
    tab_font=font("sans_bold",6.1)
    for i,region in enumerate(REGIONS):
        x=left+i*tab_w
        rect(d,x,tabs_y,x+tab_w,tabs_y+tabs_h,fill=REGION_COLORS[region],outline=None)
        tab=f"{region} {region_counts[region]}"
        assert width(d,tab,tab_font) <= tab_w-5, tab
        text(d,x+2.5,tabs_y+3.2,tab,tab_font,"#FFFFFF")

    # The lower deck is measured first so the lead cards can use every safe
    # pixel above it without colliding with the map, briefs, or date check.
    box_x,box_w=752.0,right-752.0
    brief_right=box_x-14
    brief_gap=8.0
    brief_cols=3
    brief_w=(brief_right-left-brief_gap*(brief_cols-1))/brief_cols
    brief_regular=font("sans",12.0)
    brief_bold=font("sans_bold",12.0)
    brief_leading=12.2
    brief_buckets=[[] for _ in range(brief_cols)]
    brief_used=[0.0]*brief_cols
    for i,(lead,item) in enumerate(BRIEFS):
        lead_w,lines=brief_lines(d,lead,item,brief_bold,brief_regular,brief_w-2)
        col=min(range(brief_cols),key=lambda c:brief_used[c])
        brief_buckets[col].append((i,lead,item,lead_w,lines))
        brief_used[col]+=len(lines)*brief_leading+.3
    brief_height=max(brief_used)

    date_check="Everything here happened, or was first reported, on Sunday 29 November 2026; disputed claims are attributed to those who made them."
    definitions="CONFIRMED: official count or several outlets · OFFICIAL: an authority's word · REPORTED: one outlet or witnesses · CLAIM: one side's word, unverified."
    sources="Reporting: Reuters, Al Jazeera, AFP, AP and agency reports of 29 November 2026."
    box_inner=box_w-14
    date_font=font("sans",7.6)
    def_font=font("sans",7.3)
    source_font=font("sans",7.6)
    date_lines=wrap(d,date_check,date_font,box_inner)
    definition_parts=["CONFIRMED: official count or several outlets",
                      "OFFICIAL: an authority's word",
                      "REPORTED: one outlet or witnesses",
                      "CLAIM: one side's word, unverified."]
    definition_lines=[wrap(d,part,def_font,box_inner) for part in definition_parts]
    source_lines=wrap(d,sources,source_font,box_inner)
    date_box_need=(20+len(date_lines)*8.6+5+sum(len(lines) for lines in definition_lines)*9.2+
                   5+len(source_lines)*8.6+6)
    lower_h=max(23+brief_height,date_box_need+8)
    lower_bottom=1019.0
    lower_top=lower_bottom-lower_h

    map_h=78.0
    row_gap=0.0
    map_top=lower_top-row_gap-map_h
    lead_bottom=map_top-1.0
    lead_start=135.0
    col_gap=10.0
    col_w=(right-left-col_gap*3)/4
    body_size,head_size=15.0,16.0
    layouts,balance,hf,bf,wf,sf,sourcef=lead_layout(d,col_w,body_size,head_size)
    _,_,groups,group_heights=balance
    capacity=lead_bottom-lead_start
    if max(group_heights)>capacity:
        raise ValueError(f"Lead cards need {max(group_heights):.1f}px; only {capacity:.1f}px available")

    lead_metrics=[]
    for col,(indices,total) in enumerate(zip(groups,group_heights)):
        x=left+col*(col_w+col_gap)
        spacing=(capacity-total)/(len(indices)-1)
        assert spacing>=0,(col,spacing)
        y=lead_start
        for row,i in enumerate(indices):
            entry=layouts[i]; story=LEADS[i]
            color=COLORS[story["category"]]
            kicker_font=font("sans_bold",7.0)
            status_font=font("sans_bold",6.0)
            note_font=font("sans_bold",5.5)
            kicker_y=y
            kicker_w=tracked(d,x+4,kicker_y,story["kicker"],kicker_font,.18,color)
            status_w=width(d,story["status"],status_font)+7
            chip_x=x+col_w-3-status_w
            note_x=chip_x
            if story.get("status_note"):
                note_w=width(d,story["status_note"],note_font)+6
                note_x=chip_x-note_w-2
                rect(d,note_x,kicker_y,note_x+note_w,kicker_y+8.2,fill="#F2D88C",outline=None)
                text(d,note_x+3,kicker_y+1.0,story["status_note"],note_font,"#3B3023")
            rect(d,chip_x,kicker_y,chip_x+status_w,kicker_y+8.2,fill=PAPER,outline=color,w=.55)
            text(d,chip_x+3,kicker_y+1.0,story["status"],status_font,color)
            assert x+4+kicker_w+5 < (note_x if story.get("status_note") else chip_x), story["kicker"]

            for n,value in enumerate(entry["heads"]):
                yy=y+entry["head_y"]+n*(head_size+.15)
                text(d,x+5,yy,value,hf,INK)
            illustration(img,x,y+entry["art_y"],col_w,entry["art_h"],story["scene"],i+1)
            for n,value in enumerate(entry["body"]):
                yy=y+entry["body_y"]+n*body_size
                text(d,x+5,yy,value,bf,INK)
            stat_font=sf
            source_font=sourcef
            stat_y=y+entry["stat_y"]
            source_y=y+entry["source_y"]
            text(d,x+5,stat_y,story["stat"],stat_font,color)
            text(d,x+5,source_y,story["source"],source_font,"#514B43")
            for n,value in enumerate(entry["why"]):
                yy=y+entry["why_y"]+n*9.6
                text(d,x+5,yy,value,wf,"#4B4338")
            lead_metrics.append(dict(story=i+1,column=col+1,top=round(y,2),bottom=round(y+entry["height"],2)))
            y+=entry["height"]
            if row<len(indices)-1:
                rule_y=y+spacing/2
                line(d,x,rule_y,x+col_w,rule_y,FAINT,.55)
                y+=spacing
        assert abs(y-lead_bottom)<.1,(col,y,lead_bottom)
    for col in range(1,4):
        xx=left+col*col_w+(col-.5)*col_gap
        line(d,xx,lead_start,xx,lead_bottom,FAINT,.5)

    map_left,map_right=left,660.0
    number_left,number_right=672.0,right
    world_map(d,map_left,map_top,map_right,map_top+map_h)
    rect(d,number_left,map_top,number_right,map_top+map_h,fill="#EFE5DA",outline=None)
    line(d,number_left,map_top,number_right,map_top,RULE,1.1)
    tracked(d,number_left+5,map_top+2,"THE DAY IN NUMBERS",font("sans_bold",7.5),.45,RED)
    number_cell=(number_right-number_left)/4
    figure_font=font("serif_bold",12.2)
    caption_font=font("sans",6.7)
    for i,(figure,caption) in enumerate(NUMBERS):
        row,col=divmod(i,4)
        x=number_left+col*number_cell
        y=map_top+13+row*32.0
        if col: line(d,x,map_top+12,x,map_top+map_h-3,"#CBBBAA",.5)
        if row: line(d,number_left+3,y-2,number_right-3,y-2,"#CBBBAA",.5)
        text(d,x+4,y,figure,figure_font,RED)
        paragraph(d,x+4,y+14,caption,caption_font,number_cell-8,6.9,3)

    # Briefs stay in three balanced columns at a readable 12 px. The complete
    # expanded date check and source note occupy their own warm-paper box.
    tracked(d,left,lower_top+4,"AROUND THE WORLD — 21 BRIEFS",font("sans_bold",8.0),.55,COLORS["politics"])
    brief_top=lower_top+18
    for col,bucket in enumerate(brief_buckets):
        x=left+col*(brief_w+brief_gap)
        if col:
            line(d,x-brief_gap/2,lower_top+3,x-brief_gap/2,lower_bottom-3,FAINT,.55)
        y=brief_top
        for i,lead,item,lead_w,lines in bucket:
            text(d,x,y,lead,brief_bold,COLORS[BRIEF_CATEGORIES[i]])
            for n,value in enumerate(lines):
                text(d,x+(lead_w if n==0 else 0),y+n*brief_leading,value,brief_regular,INK)
            y+=len(lines)*brief_leading+.3
        assert y<=lower_bottom-3,(col,y,lower_bottom)

    rect(d,box_x,lower_top,box_x+box_w,lower_bottom,fill="#F3EEE5",outline=RULE,w=.7)
    tracked(d,box_x+6,lower_top+5,"DATE CHECK",font("sans_bold",8.0),.55,RED)
    date_y=lower_top+20
    paragraph(d,box_x+7,date_y,date_check,date_font,box_inner,8.6,len(date_lines))
    definitions_y=date_y+len(date_lines)*8.6+5
    for lines in definition_lines:
        paragraph(d,box_x+7,definitions_y," ".join(lines),def_font,box_inner,9.2,len(lines))
        definitions_y+=len(lines)*9.2
    sources_y=definitions_y+5
    line(d,box_x+6,sources_y-2,box_x+box_w-6,sources_y-2,"#C6BCAD",.5)
    paragraph(d,box_x+7,sources_y,sources,source_font,box_inner,8.6,len(source_lines))
    assert sources_y+len(source_lines)*8.6<=lower_bottom-4

    print(json.dumps(dict(body_font=round(body_size),headline_font=round(head_size),
                          lead_column_heights=[round(v,2) for v in group_heights],
                          lead_capacity=round(capacity,2),region_counts=region_counts,
                          brief_heights=[round(v,2) for v in brief_used],
                          leads=lead_metrics),sort_keys=True))
    return img.resize((PAGE,PAGE),Image.Resampling.LANCZOS)


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    image = render()
    path = os.path.join(out_dir, "entry.png")
    image.save(path, format="PNG", optimize=True)
    if os.path.getsize(path) > 1024 * 1024:
        image.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, format="PNG", optimize=True)
    if os.path.getsize(path) > 1024 * 1024:
        raise RuntimeError("entry.png exceeds 1 MiB")
    # A fixed RGB chroma threshold makes the colour coverage reproducible.
    with Image.open(path) as saved:
        pixels=list(saved.convert("RGB").getdata())
    strong=sum(max(pixel)-min(pixel)>60 for pixel in pixels)
    print(f"strongly-coloured pixels (RGB max−min > 60): {100*strong/len(pixels):.2f}%")
    print(f"wrote {path} ({os.path.getsize(path)} bytes, 1024x1024)")


if __name__ == "__main__":
    main()
