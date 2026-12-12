"""경기 결과 카드를 그린다. 한 경기면 4장(01 표지, 02 결과, 03 경기 흐름, 04 마무리),
"games": [{left,right,result,flow}, ...] 로 두 경기를 주면 6장(표지, 경기마다 결과·흐름, 마무리).
tools/make_cards_example_2026-11-09.py 의 틀(배경·대회명 박스·상자·엠블럼·캐릭터)을 설정 json으로 바꿔 쓰는 판이다.

usage: python3 tools/make_day_cards.py <출력 폴더> <설정 json>

설정 json 예 (배구):
{
 "sport": "volleyball",                      # basketball | volleyball
 "title": "2026-27 V-리그 여자부 · 2라운드",
 "left":  {"file": "hyundai_hillstate", "name": "현대건설", "outline": true},
 "right": {"file": "gs_kixx", "name": "GS칼텍스"},
 "chars": {"cover": "kiki_jersey_cheer_1", "result": "kiki_shirt_hold_1", "closing": "kiki_jersey_cheer_1"},
 "cover": {"logo": "logos/v_league_2026_27_gold.png", "logo_w": 400,
           "date": "12월 10일",
           "lines": [["현대건설 3 : 0 GS칼텍스", 46, "w"], ["...", 34, "w"], ["강조 줄", 46, "y"]]},
 "result": {"date": "12월 10일 · 서울 장충체육관", "score": "3 : 0",
            "boxes": [["1세트", "25-21"], ["2세트", "26-24"]],
            "players": ["한 줄", "한 줄"]},
 "flow": [["1세트 25-21", ["설명 줄"]], ...],
 "closing": ["노랑 제목", "흰 줄", "흰 줄"]
}
농구는 cover.logo 를 비우면 WKBL 시즌 로고를 쓴다. 배구는 logos/v_league_2026_27_gold.png.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SK = "/root/.claude/skills/synced/cb94fcbf-0c60-4c80-8390-fd8ace2f3e41_81959943-3978-4796-8e6d-d6065c67dbbf"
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


def outline(im, px=3):
    pad = Image.new("RGBA", (im.width + 2 * (px + 2), im.height + 2 * (px + 2)), (0, 0, 0, 0))
    pad.paste(im, (px + 2, px + 2))
    a = pad.split()[-1].filter(ImageFilter.MaxFilter(px * 2 + 1))
    base = Image.new("RGBA", pad.size, (255, 255, 255, 0))
    base.putalpha(a)
    base.alpha_composite(pad)
    return base


def emblem(side, area):
    im = load(f"{SK}/card-news-logos/assets/teams/{side['file']}.png")
    r = im.width / im.height
    h = (area / r) ** 0.5
    im = im.resize((round(h * r), round(h)), Image.LANCZOS)
    return outline(im) if side.get("outline") else im


def char(name, h):
    im = load(f"{SK}/kiki-characters/assets/{SPORT}/{name}.png")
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


# ---------- 01 표지 ----------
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
    for t in (cv["date"], "경기 결과"):
        f = font(66, GIMPO)
        w, h, b = tsize(t, f)
        draw_c(d, 540, y + 40, t, f, NAVY)
        y += 86
    lines = cv["lines"]
    heights = [sz + 18 for _, sz, _ in lines]
    bh = sum(heights) + 70
    top = y + 20
    d.rounded_rectangle((100, top, 980, top + bh), 40, fill=BOX)
    yy = top + 35
    for (t, sz, c), hh in zip(lines, heights):
        draw_c(d, 540, yy + hh / 2, t, fit(t, sz, 800), color(c))
        yy += hh
    ch = char(C["chars"]["cover"], min(300, 1290 - (top + bh) - 20))
    im.alpha_composite(ch, (540 - ch.width // 2, top + bh + 20))
    return im


# ---------- 02 결과 ----------
def result(G):
    im, d = base()
    r = G["result"]
    le, re_ = emblem(G["left"], 150 * 150), emblem(G["right"], 150 * 150)
    EH = max(le.height, re_.height)
    nb = len(r["boxes"])
    ch_h = 150
    total = 32 + 30 + EH + 20 + 42 + 28 + (100 + 12 + 24 + 30 if nb else 0) + 36 + 16 + len(r["players"]) * 44 + 20 + ch_h
    d.rounded_rectangle((100, 290, 980, 1220), 48, fill=BOX)
    y = 290 + (930 - total) / 2
    draw_c(d, 540, y + 16, r["date"], fit(r["date"], 32, 800), YEL)
    y += 32 + 30
    im.alpha_composite(le, (250 - le.width // 2, round(y + (EH - le.height) / 2)))
    im.alpha_composite(re_, (830 - re_.width // 2, round(y + (EH - re_.height) / 2)))
    ss = 130 if len(r["score"]) <= 5 else 100
    draw_c(d, 540, y + EH / 2, r["score"], font(ss), YEL)
    y += EH + 20
    draw_c(d, 250, y + 21, G["left"]["name"], fit(G["left"]["name"], 42, 300), WHITE)
    draw_c(d, 830, y + 21, G["right"]["name"], fit(G["right"]["name"], 42, 300), WHITE)
    y += 42 + 28
    if nb:
        bw, gap = (200, 13) if nb <= 4 else (160, 10)
        tot = nb * bw + (nb - 1) * gap
        x0 = 540 - tot / 2
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for i in range(nb):
            od.rounded_rectangle((x0 + i * (bw + gap), y, x0 + i * (bw + gap) + bw, y + 100), 16, fill=(255, 255, 255, 46))
        im.alpha_composite(ov)
        d = ImageDraw.Draw(im)
        for i, (a, b) in enumerate(r["boxes"]):
            cx = x0 + i * (bw + gap) + bw / 2
            draw_c(d, cx, y + 30, a, font(28), YEL)
            draw_c(d, cx, y + 72, b, fit(b, 44, bw - 16), WHITE)
        y += 100 + 12
        draw_c(d, 540, y + 12, f"점수는 {G['left']['name']} - {G['right']['name']} 순", font(24), WHITE)
        y += 24 + 30
    draw_c(d, 540, y + 18, "주요 선수 기록", font(36), YEL)
    y += 36 + 16
    for t in r["players"]:
        draw_c(d, 540, y + 20, t, fit(t, 31, 820), WHITE)
        y += 44
    y += 20
    ch = char(C["chars"]["result"], ch_h)
    im.alpha_composite(ch, (540 - ch.width // 2, round(y)))
    return im


# ---------- 03 경기 흐름 ----------
def flow(G):
    im, d = base()
    d.rounded_rectangle((100, 290, 980, 1220), 48, fill=BOX)
    le, re_ = emblem(G["left"], 80 * 80), emblem(G["right"], 80 * 80)
    secs = G["flow"]
    nlines = sum(len(x[1]) for x in secs)
    hh, lh, gap = 40, 34, 14
    total = 90 + 20 + 70 + 24 + len(secs) * (hh + gap) + nlines * lh
    y = 290 + (930 - total) / 2
    im.alpha_composite(le, (260 - le.width // 2, round(y + 45 - le.height / 2)))
    im.alpha_composite(re_, (820 - re_.width // 2, round(y + 45 - re_.height / 2)))
    draw_c(d, 540, y + 45, "VS", font(40), YEL)
    y += 90 + 20
    draw_c(d, 540, y + 35, "이렇게 이겼다", font(56), WHITE)
    y += 70 + 24
    for head, lines in secs:
        draw_c(d, 540, y + hh / 2, head, fit(head, 34, 800), YEL)
        y += hh
        for t in lines:
            draw_c(d, 540, y + lh / 2, t, fit(t, 27, 800), WHITE)
            y += lh
        y += gap
    return im


# ---------- 04 마무리 ----------
def closing():
    im, d = base()
    cl = C["closing"]
    ch_h = 260
    total = 60 + (len(cl) - 1) * 50 + 24 + 40 + 30 + ch_h
    d.rounded_rectangle((100, 290, 980, 1220), 48, fill=BOX)
    y = 290 + (930 - total) / 2
    draw_c(d, 540, y + 30, cl[0], fit(cl[0], 50, 820), YEL)
    y += 60 + 10
    for t in cl[1:]:
        draw_c(d, 540, y + 20, t, fit(t, 36, 820), WHITE)
        y += 50
    y += 14
    draw_c(d, 540, y + 20, "다음 경기 결과도 황금키키와 함께해요", font(28), WHITE)
    y += 40 + 30
    ch = char(C["chars"]["closing"], ch_h)
    im.alpha_composite(ch, (540 - ch.width // 2, round(y)))
    return im


games = C.get("games") or [{"left": C["left"], "right": C["right"], "result": C["result"], "flow": C["flow"]}]
cards = [cover()]
for g in games:
    cards += [result(g), flow(g)]
cards.append(closing())
for i, im in enumerate(cards, 1):
    im.convert("RGB").save(os.path.join(OUT, f"{i:02d}.png"))
print("ok")
