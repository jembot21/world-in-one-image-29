#!/usr/bin/env python3
"""Draw a deterministic one-page broadsheet summing world news for 29 Nov 2026."""
from __future__ import annotations

import hashlib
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


# Editorial copy is fixed: the chess result supersedes the v1 Saturday brief.
LEADS = [
    ('SPAIN', 'Snap election', '38.7m voters choose\n350 Congress seats.', 'REPORTED', 'El País / Reuters', 'spain'),
    ('RUSSIA / UKRAINE', 'Drone night', 'Russia claims 1,246 downed;\nstrikes kill 10+ in Ukraine.', 'REPORTED', 'AP / Ukraine AF', 'drones'),
    ('TAIWAN', 'Final count', 'KMT 11, DPP 10 posts;\n1 independent wins.', 'CONFIRMED', 'CEC final tally', 'taiwan'),
    ('WORLD CHESS · GENEVA', 'Sindarov beats Gukesh', 'White wins Game 5 in 47 moves;\nfirst win after 4 draws; leads 3–2.', 'CONFIRMED', 'Game 5 result', 'chess'),
    ('MYANMAR', 'Airstrikes kill 60+', 'Wedding guests among dead,\nopposition sources report.', 'REPORTED', 'AFP / BBC', 'jets'),
    ('AFGHANISTAN', 'School blast: 10 dead', 'Students killed near school\nin Asadabad; 110 wounded.', 'CONFIRMED', 'AP', 'school'),
    ('ECUADOR', 'Floods kill 34', 'El Niño rains flood homes\nin Ecuador and north Peru.', 'REPORTED', 'AFP / AP', 'flood'),
    ('UGANDA', 'mRNA Ebola trial', "Africa’s first starts against\nEbola’s Bundibugyo strain.", 'REPORTED', 'WHO / Reuters', 'vaccine'),
    ('THE HAGUE', 'Duterte trial opens', 'Former Philippine president\ngoes on trial at the ICC.', 'CONFIRMED', 'ICC / Reuters', 'court'),
    ('HORMUZ', 'Tanker-mine claim', 'Iran says two tankers hit;\nUS calls it a fabrication.', 'CLAIM', 'IRGC / Reuters', 'tankers'),
]


def font(size, bold=False, serif=False):
    name = 'DejaVuSerif' if serif else 'DejaVuSans'
    return ImageFont.truetype(os.path.join(FONTS, name + ('-Bold' if bold else '') + '.ttf'), round(size*SCALE))


def box(d, xy, fill, outline=None, weight=1):
    d.rectangle(tuple(round(v*SCALE) for v in xy), fill=fill, outline=outline, width=round(weight*SCALE))


def poly(d, pts, fill):
    d.polygon([(round(x*SCALE), round(y*SCALE)) for x,y in pts], fill=fill)


def stroke(d, pts, fill=INK, weight=1):
    d.line([(round(x*SCALE), round(y*SCALE)) for x,y in pts], fill=fill, width=max(1,round(weight*SCALE)))


def oval(d, xy, fill, outline=None, weight=1):
    d.ellipse(tuple(round(v*SCALE) for v in xy), fill=fill, outline=outline, width=round(weight*SCALE))


def label(d, xy, value, size, bold=False, fill=INK, serif=False):
    d.text(tuple(round(v*SCALE) for v in xy), value, font=font(size,bold,serif), fill=fill, stroke_width=0)


def fitted(d, xy, value, size, limit, bold=False, fill=INK, serif=False):
    f=font(size,bold,serif)
    assert d.textlength(value,font=f) <= limit*SCALE, (value, size, limit)
    label(d,xy,value,size,bold,fill,serif)


BLUE='#254A61'
TEAL='#2D716C'
GOLD='#D5A246'
CREAM='#FAE9C3'
RUST='#A94236'


def scene(kind):
    """Draw a complete, standalone editorial scene on a 160×140 canvas."""
    im=Image.new('RGB',(160*SCALE,140*SCALE), '#E8DFC9')
    d=ImageDraw.Draw(im)
    def house(x,y,w=35,wall=CREAM):
        box(d,(x,y,x+w,y+33),wall)
        poly(d,[(x-4,y),(x+w/2,y-18),(x+w+4,y)],RUST)
        box(d,(x+w*.4,y+14,x+w*.64,y+33),BLUE)
        box(d,(x+5,y+7,x+12,y+16),BLUE)
    def aircraft(x,y,s=1):
        pts=[(0,-17),(3,-5),(19,4),(19,8),(3,4),(3,14),(8,18),(8,21),(0,18),(-8,21),(-8,18),(-3,14),(-3,4),(-19,8),(-19,4),(-3,-5)]
        poly(d,[(x+a*s,y+b*s) for a,b in pts],BLUE)
    if kind=='spain':
        box(d,(0,0,160,140),GOLD)
        box(d,(0,0,160,30),RUST); box(d,(0,108,160,140),RUST)
        poly(d,[(28,72),(113,72),(136,58),(51,58)],CREAM)
        box(d,(28,73,113,125),BLUE)
        poly(d,[(113,73),(136,59),(136,112),(113,125)],'#183A4C')
        stroke(d,[(61,67),(104,67)],INK,4)
        poly(d,[(73,22),(113,34),(101,65),(61,53)],PAPER)
        stroke(d,[(76,40),(82,48),(101,35)],TEAL,4)
        label(d,(44,87),'VOTO',21,True,CREAM)
    elif kind=='drones':
        box(d,(0,0,160,140),'#172C42')
        oval(d,(119,12,139,32),CREAM)
        for x,y,w in [(0,86,23),(27,70,24),(55,93,16),(76,81,24),(105,66,21),(132,89,28)]:
            box(d,(x,y,x+w,140),BLUE)
            for yy in range(y+8,131,14):
                for xx in range(x+5,x+w-3,9): box(d,(xx,yy,xx+3,yy+5),GOLD)
        for x,y in [(36,27),(84,49),(125,58)]:
            stroke(d,[(x-13,y),(x+13,y)],CREAM,3)
            stroke(d,[(x,y-5),(x,y+8)],CREAM,3)
            for a in (-13,13): oval(d,(x+a-5,y-3,x+a+5,y+3),CREAM)
        # A distant orange glow, no invented location or casualty depiction.
        poly(d,[(58,140),(65,122),(70,130),(76,115),(82,135),(90,140)],RUST)
    elif kind=='taiwan':
        box(d,(0,0,160,140),'#B5CFCA')
        for x,y,w in [(0,55,23),(26,72,23),(53,48,20),(109,61,21),(135,76,25)]: box(d,(x,y,x+w,108),BLUE)
        for y,w in [(22,10),(33,16),(44,22),(55,27),(66,31),(77,35)]: box(d,(88-w/2,y,88+w/2,y+12),TEAL)
        stroke(d,[(88,8),(88,23)],BLUE,2)
        box(d,(8,88,152,133),PAPER,BLUE,2)
        label(d,(16,89),'KMT 11',21,True,BLUE)
        label(d,(16,111),'DPP 10',21,True,TEAL)
    elif kind=='chess':
        box(d,(0,0,160,140),BLUE)
        # Close-up of e5–h8: the three pieces known from the final moves.
        for row in range(4):
            for col in range(4):
                box(d,(12+col*34,10+row*27,46+col*34,37+row*27),CREAM if (row+col)%2 else '#B38854')
        # Black king h8, white rook g7, white pawn e7. Hand-drawn pieces.
        x,y=131,23
        stroke(d,[(x,y-12),(x,y-1)],INK,3); stroke(d,[(x-5,y-8),(x+5,y-8)],INK,3)
        poly(d,[(x-8,y-1),(x+8,y-1),(x+5,y+7),(x+10,y+10),(x-10,y+10),(x-5,y+7)],INK)
        x,y=97,50
        box(d,(x-9,y-11,x+9,y-5),PAPER,INK)
        for dx in (-8,0,8): box(d,(x+dx-2,y-15,x+dx+2,y-10),PAPER,INK)
        poly(d,[(x-6,y-5),(x+6,y-5),(x+5,y+7),(x+10,y+9),(x+10,y+12),(x-10,y+12),(x-10,y+9),(x-5,y+7)],PAPER)
        x,y=29,50
        oval(d,(x-5,y-11,x+5,y-1),PAPER,INK)
        poly(d,[(x-3,y-2),(x+3,y-2),(x+6,y+8),(x+9,y+11),(x-9,y+11),(x-6,y+8)],PAPER)
        label(d,(27,115),'47.e7  3–2',19,True,CREAM)
    elif kind=='jets':
        box(d,(0,0,160,140),'#D8BC9D')
        poly(d,[(0,100),(30,70),(57,94),(96,65),(160,97),(160,140),(0,140)],TEAL)
        aircraft(42,29,.8); aircraft(119,43,.65)
        house(17,108,36); house(95,105,41)
        for x,y,r in [(78,94,15),(75,76,12),(82,60,9)]: oval(d,(x-r,y-r,x+r,y+r),'#77776C')
    elif kind=='school':
        box(d,(0,0,160,140),'#D4D8C5')
        poly(d,[(0,89),(40,30),(77,83),(118,16),(160,83),(160,140),(0,140)],'#A5AD98')
        box(d,(23,77,139,129),CREAM)
        poly(d,[(15,78),(82,48),(147,78)],RUST)
        for x in (35,61,110): box(d,(x,88,x+14,106),BLUE)
        box(d,(82,98,100,129),BLUE)
        box(d,(58,69,105,86),PAPER)
        label(d,(61,69),'SCHOOL',10,True)
        # A closed school gate and an abandoned book, without gore.
        stroke(d,[(11,130),(150,130)],BLUE,3)
        poly(d,[(22,133),(37,130),(48,135),(34,139)],PAPER)
        stroke(d,[(37,131),(34,138)],RUST,1)
    elif kind=='flood':
        box(d,(0,0,160,140),'#B5CBCD')
        for x,y in [(12,45),(66,59),(116,37)]: house(x,y,33)
        box(d,(0,83,160,140),'#377A8A')
        for x,y in [(4,94),(43,108),(93,94),(116,123),(11,127)]:
            stroke(d,[(x,y),(x+11,y+2),(x+23,y)],'#A4CFCE',2)
        for x in range(20,161,27): stroke(d,[(x,8),(x-9,29)],BLUE,2)
    elif kind=='vaccine':
        box(d,(0,0,160,140),'#A9CDBB')
        poly(d,[(0,104),(50,77),(160,99),(160,140),(0,140)],TEAL)
        poly(d,[(15,84),(53,41),(94,84)],PAPER)
        box(d,(21,84,87,119),PAPER)
        poly(d,[(54,64),(69,118),(39,118)],BLUE)
        box(d,(24,85,47,104),TEAL)
        stroke(d,[(35,88),(35,100)],PAPER,3); stroke(d,[(29,94),(41,94)],PAPER,3)
        box(d,(104,47,145,120),CREAM,BLUE,2)
        box(d,(108,35,141,49),BLUE)
        box(d,(104,80,145,107),PAPER)
        label(d,(108,84),'mRNA',11,True,TEAL)
        stroke(d,[(115,59),(115,74)],PAPER,3)
    elif kind=='court':
        box(d,(0,0,160,140),'#C9C0CD')
        poly(d,[(9,47),(80,13),(151,47)],BLUE)
        box(d,(14,48,146,59),CREAM)
        for x in (24,55,86,117):
            box(d,(x,61,x+17,115),CREAM)
            box(d,(x-3,60,x+20,65),PAPER)
            box(d,(x-3,111,x+20,117),PAPER)
        for y,x in [(119,13),(126,7),(133,0)]: box(d,(x,y,160-x,y+6),BLUE)
        label(d,(60,31),'ICC',16,True,CREAM)
    elif kind=='tankers':
        box(d,(0,0,160,140),'#A7BEC1')
        poly(d,[(0,0),(49,0),(35,27),(13,45),(0,74)],'#AB9471')
        poly(d,[(160,30),(143,51),(133,93),(160,113)],'#AB9471')
        box(d,(0,106,160,140),BLUE)
        def tanker(x,y,s):
            poly(d,[(x,y),(x+83*s,y),(x+72*s,y+16*s),(x+10*s,y+16*s)],RUST)
            box(d,(x+12*s,y-13*s,x+29*s,y),CREAM)
            box(d,(x+17*s,y-19*s,x+27*s,y-13*s),BLUE)
            for dx in (38,52,66): box(d,(x+dx*s,y-6*s,x+(dx+10)*s,y),CREAM)
            stroke(d,[(x+13*s,y+21*s),(x+65*s,y+21*s)],PAPER,1.5)
        tanker(19,61,1); tanker(49,103,.95)
        # No drawn mine or explosion: the reported mechanism is unverified.
        box(d,(7,5,153,27),PAPER)
        label(d,(12,6),'UNVERIFIED',18,True,RUST)
    return im


def render():
    im=Image.new('RGB',(PAGE*SCALE,PAGE*SCALE),PAPER)
    d=ImageDraw.Draw(im)
    fitted(d,(24,9),'THE WORLD IN ONE IMAGE',36,976,True,serif=True)
    box(d,(24,56,1000,60),INK)
    fitted(d,(24,62),'SUNDAY 29 NOVEMBER 2026',51,976,True)
    # Five pairs of equal cards: one third scene, two thirds high-contrast copy.
    metrics=[]
    for i,(place,headline,summary,status,source,kind) in enumerate(LEADS):
        col=i%2; row=i//2
        x=24+col*494; y=132+row*142
        w=482; h=134; sw=156
        tile=scene(kind).resize((sw*SCALE,h*SCALE),Image.Resampling.LANCZOS)
        im.paste(tile,(x*SCALE,y*SCALE))
        tx=x+sw+11; tw=w-sw-11
        fitted(d,(tx,y-3),place,18,tw,True,BLUE)
        # Fixed manual two-line headline breaks retain a large, uniform type size.
        heads={
            'Airstrikes kill 60+':['Airstrikes','kill 60+'],
            'Sindarov beats Gukesh':['Sindarov beats','Gukesh'],
            'School blast: 10 dead':['School blast:','10 students dead'],
            'mRNA Ebola trial':['mRNA Ebola','trial starts'],
            'Duterte trial opens':['Duterte trial','opens at ICC'],
            'Tanker-mine claim':['Tanker-mine','claim'],
        }.get(headline,[headline])
        hy=y+19
        for j,v in enumerate(heads): fitted(d,(tx,hy+j*27),v,26,tw,True)
        sy=y+76
        # All lead summaries are exactly two lines, at one uniform body size.
        for j,v in enumerate(summary.split('\n')): fitted(d,(tx,sy+j*20),v,18.3,tw)
        # The source is part of the card, never a separate microscopic footnote.
        source_line=status+' · '+source
        fitted(d,(tx,y+119),source_line,16,tw,True,RUST if status=='CLAIM' else INK)
        stroke(d,[(x,y+h+4),(x+w,y+h+4)],'#B9AD99',1)
        metrics.append({'story':place,'scene_fraction':round(sw/w,3),'summary_lines':2})
    # Only the two explicitly demoted leads survive as briefs.
    fitted(d,(24,847),'PAKISTAN  Troops sent to Saudi Arabia.  REPORTED · Reuters / Al Jazeera',19,976)
    fitted(d,(24,872),'ISRAEL  Eisenkot ends Netanyahu unity talks.  REPORTED · Reuters / BBC',19,976)
    box(d,(24,903,1000,934),BLUE)
    fitted(d,(34,906),'MARKETS  S&P 500 +1.6%   Shanghai +3.73%   Brent $90.84  · Reuters',20,956,True,PAPER)
    box(d,(24,945,1000,1008),'#E8DFCE')
    fitted(d,(34,948),'DATE CHECK',17,150,True,RUST)
    fitted(d,(188,948),'29 Nov events / first reports. Taiwan voted 28 Nov; final count Sunday.',17,800)
    fitted(d,(34,970),'CONFIRMED: result / record.  REPORTED: sourced account.  CLAIM: unverified.',17,956)
    fitted(d,(34,990),'Russia’s drone tally is its claim. Markets: reported figures, not a Sunday session.',16.4,956)
    print(json.dumps({'leads':metrics,'briefs':2,'headline_px':26,'body_px':18.3},sort_keys=True))
    return im.resize((PAGE,PAGE),Image.Resampling.LANCZOS)


def main():
    out=os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
    os.makedirs(out,exist_ok=True)
    image=render()
    path=os.path.join(out,'entry.png')
    image.save(path,format='PNG',optimize=True)
    assert image.size==(1024,1024)
    assert os.path.getsize(path)<=1024*1024
    with open(path,'rb') as f: digest=hashlib.sha256(f.read()).hexdigest()
    print(json.dumps({'path':path,'bytes':os.path.getsize(path),'size':image.size,'sha256':digest},sort_keys=True))


if __name__=='__main__':
    main()
