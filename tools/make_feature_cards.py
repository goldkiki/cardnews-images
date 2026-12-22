"""경기 결과가 아닌 특집(올스타 등) 카드를 그린다. 틀(배경·대회명 박스·보라/청록 상자·폰트)은 make_day_cards.py 와 같다.

usage: python3 tools/make_feature_cards.py <출력 폴더> <설정 json>

설정 json 예:
{
 "sport": "basketball",
 "title": "2026-27 WKBL 올스타 페스티벌",          # 상단 흰 박스
 "cover": {"logo": "",                            # 비우면 WKBL 시즌 로고(농구) / 배구는 logos/... 경로
           "kicker": "올스타 특집",                 # 김포평화제목 큰 글씨 (여러 줄은 "\n")
           "lines": [["한 줄", 40, "w"], ["강조", 44, "y"]],
           "char": "basketball/kiki_jersey_pose_1"},
 "pages": [                                       # 본문 카드, 한 장씩
   {"heading": "언제 · 어디서", "sub": "작은 설명(선택)",
    "sections": [["노랑 소제목", ["흰 줄", "흰 줄"]], ...],
    "note": "맨 아래 작은 글씨(선택)",
    "char": "basketball/kiki_shoot_1"}            # 선택, 상자 아래쪽에 작게
 ],
 "closing": {"lines": ["노랑 제목", "흰 줄"], "foot": "작은 줄", "char": "common/kiki_lightstick_up_1"}
}
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

from sk import SK  # 스킬 자산 위치 (tools/sk.py)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1]
C = json.load(open(sys.argv[2], encoding="utf-8"))
os.makedirs(OUT, exist_ok=True)

W, H = 1080, 1350
NAVY, YEL, WHITE = "#1B2A52", "#FFE678", "#FFFFFF"
SPORT = C["sport"]
BOX = "#4A247A" if SPORT == "basketball" else "#0C6E77"
NOTO = f"{SK}/card-news-fonts/assets/noto_sans_cjk_kr_bold.otf"
GIMPO = f"{SK}/card-news-fonts/assets/gimpo_title.ttf"
_F = {}


def font(size, path=NOTO):
    k = (path, size)
    if k not in _F:
        _F[k] = ImageFont.truetype(path, size)
    return _F[k]


def tsize(t, f):
    b = f.getbbox(t)
    return b[2] - b[0], b[3] - b[1], b


def draw_c(d, cx, cy, t, f, fill):
    w, h, b = tsize(t, f)
    d.text((cx - w / 2 - b[0], cy - h / 2 - b[1]), t, font=f, fill=fill)


def fit(t, size, maxw, path=NOTO):
    while size > 18 and tsize(t, font(size, path))[0] > maxw:
        size -= 1
    return font(size, path)


def load(p):
    im = Image.open(p).convert("RGBA")
    return im.crop(im.split()[-1].getbbox())


def char(name, h):
    im = load(f"{SK}/kiki-characters/assets/{name}.png")
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


bg = Image.open(f"{SK}/26-27-womens-{SPORT}-card-news/assets/court_background.png").convert("RGB")
s = max(W / bg.width, H / bg.height)
bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
_l, _t = (bg.width - W) // 2, (bg.height - H) // 2
BG = bg.crop((_l, _t, _l + W, _t + H)).convert("RGBA")


def base():
    im = BG.copy()
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((100, 64, 980, 160), 48, fill=WHITE)
    draw_c(d, 540, 112, C["title"], fit(C["title"], 44, 820), NAVY)
    return im, d


def color(c):
    return YEL if c == "y" else WHITE


def cover():
    im, d = base()
    cv = C["cover"]
    if cv.get("logo"):
        logo = load(os.path.join(REPO, cv["logo"]))
        lw = cv.get("logo_w", 400)
    else:
        logo = load(f"{SK}/card-news-logos/assets/tournaments/wkbl_2026_27.png")
        lw = cv.get("logo_w", 190)
    logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    y = 180
    im.alpha_composite(logo, (540 - logo.width // 2, y))
    y += logo.height + 12
    for t in cv["kicker"].split("\n"):
        draw_c(d, 540, y + 44, t, fit(t, 76, 860, GIMPO), NAVY)
        y += 96
    lines = cv["lines"]
    heights = [sz + 18 for _, sz, _ in lines]
    bh = sum(heights) + 70
    top = y + 16
    d.rounded_rectangle((100, top, 980, top + bh), 40, fill=BOX)
    yy = top + 35
    for (t, sz, c), hh in zip(lines, heights):
        draw_c(d, 540, yy + hh / 2, t, fit(t, sz, 800), color(c))
        yy += hh
    ch = char(cv["char"], min(400, 1290 - (top + bh) - 20))
    im.alpha_composite(ch, (540 - ch.width // 2, top + bh + 20))
    return im


def page(P):
    im, d = base()
    d.rounded_rectangle((100, 200, 980, 1290), 48, fill=BOX)
    secs = P["sections"]
    nlines = sum(len(x[1]) for x in secs)
    hh, lh, gap = 52, 46, 26
    ch_h = 220 if P.get("char") else 0
    total = 70 + (40 if P.get("sub") else 0) + 30 + len(secs) * (hh + gap) + nlines * lh \
        + (40 if P.get("note") else 0) + (ch_h + 10 if ch_h else 0)
    y = 200 + (1090 - total) / 2
    draw_c(d, 540, y + 35, P["heading"], fit(P["heading"], 62, 820), WHITE)
    y += 70
    if P.get("sub"):
        draw_c(d, 540, y + 20, P["sub"], fit(P["sub"], 30, 820), WHITE)
        y += 40
    y += 30
    for head, lines in secs:
        draw_c(d, 540, y + hh / 2, head, fit(head, 42, 800), YEL)
        y += hh
        for t in lines:
            draw_c(d, 540, y + lh / 2, t, fit(t, 34, 800), WHITE)
            y += lh
        y += gap
    if P.get("note"):
        draw_c(d, 540, y + 16, P["note"], fit(P["note"], 24, 800), WHITE)
        y += 40
    if ch_h:
        ch = char(P["char"], ch_h)
        im.alpha_composite(ch, (540 - ch.width // 2, round(y + 10)))
    return im


def closing():
    im, d = base()
    cl = C["closing"]
    lines = cl["lines"]
    ch_h = 280
    total = 64 + (len(lines) - 1) * 52 + (54 if cl.get("foot") else 0) + 30 + ch_h
    d.rounded_rectangle((100, 290, 980, 1220), 48, fill=BOX)
    y = 290 + (930 - total) / 2
    draw_c(d, 540, y + 32, lines[0], fit(lines[0], 52, 820), YEL)
    y += 64 + 10
    for t in lines[1:]:
        draw_c(d, 540, y + 20, t, fit(t, 36, 820), WHITE)
        y += 52
    if cl.get("foot"):
        y += 10
        draw_c(d, 540, y + 20, cl["foot"], fit(cl["foot"], 28, 820), WHITE)
        y += 44
    y += 30
    ch = char(cl["char"], ch_h)
    im.alpha_composite(ch, (540 - ch.width // 2, round(y)))
    return im


cards = [cover()] + [page(p) for p in C["pages"]] + [closing()]
for i, im in enumerate(cards, 1):
    im.convert("RGB").save(os.path.join(OUT, f"{i:02d}.png"))
print("ok", len(cards))
