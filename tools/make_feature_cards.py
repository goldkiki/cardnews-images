"""경기 결과가 아닌 특집(올스타 등) 카드를 그린다. 틀(배경·대회명 박스·보라/청록 상자·폰트)은 make_day_cards.py 와 같다.

usage: python3 tools/make_feature_cards.py <출력 폴더> <설정 json>

설정 json 예:
{
 "sport": "basketball",
 "title": "2026-27 WKBL 올스타 페스티벌",          # 상단 흰 박스
 "cover": {"logo": "",                            # 비우면 WKBL 시즌 로고(농구) / 배구는 logos/... 경로
           "kicker": "올스타 특집",                 # 김포평화제목 큰 글씨 (여러 줄은 "\n")
           "lines": [["한 줄", 40, "w"], ["강조", 44, "y"]],
           "char": "basketball/kiki_jersey_pose_1",
           "side_images": ["features/x/a.png", "features/x/b.png"]},   # 선택, 캐릭터 양옆 그림
 "theme": "allstar",                              # 선택: 올스타 주황 배경 (기본은 코트 배경)
 "round_images": true,                            # 선택: 그림을 같은 크기 동그라미로
 "title_icon": {"base": "⭐", "top": "🎊", "size": 40, "top_size": 50, "top_rotate": 15, "top_hue": 330},  # 선택: 타이틀 왼쪽 겹친 아이콘 (top_hue: 박의 노란색을 바꿀 색상, 도)
 (글에 이모지를 넣어도 된다. Noto Color Emoji로 그린다. 🏀⭐🏆 같은 한 글자 이모지를 쓴다.)
 "pages": [                                       # 본문 카드, 한 장씩
   {"heading": "언제 · 어디서", "sub": "작은 설명(선택)",
    "sections": [["노랑 소제목", ["흰 줄", "흰 줄"]], ...],
    "note": "맨 아래 작은 글씨(선택)",
    "images": [["features/x/a.png", "이름"], ["features/x/b.png", "이름"]],  # 선택, 제목 위 그림 1~2개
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


EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_EM = {}


def is_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF or 0x231A <= o <= 0x23FF or o in (0x2B50, 0x2B55)


def runs(t):
    """글자를 [(이모지인가, 문자열)] 조각으로 나눈다. 이모지는 한 글자씩."""
    out = []
    for ch in t:
        if ord(ch) == 0xFE0F:
            continue
        e = is_emoji(ch)
        if e or not out or out[-1][0]:
            out.append([e, ch])
        else:
            out[-1][1] += ch
    return out


def emoji_img(ch, size):
    k = (ch, size)
    if k not in _EM:
        f = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox())
        s = size * 1.05 / max(im.size)
        _EM[k] = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    return _EM[k]


def tsize(t, f):
    if not any(is_emoji(c) for c in t):
        b = f.getbbox(t)
        return b[2] - b[0], b[3] - b[1], b
    w = 0
    for e, s in runs(t):
        w += round(f.size * 1.05) + 6 if e else f.getlength(s)
    b = f.getbbox("가")
    return w, b[3] - b[1], (0, b[1], w, b[3])


def draw_c(d, cx, cy, t, f, fill):
    if not any(is_emoji(c) for c in t):
        w, h, b = tsize(t, f)
        d.text((cx - w / 2 - b[0], cy - h / 2 - b[1]), t, font=f, fill=fill)
        return
    w, h, b = tsize(t, f)
    x = cx - w / 2
    for e, s in runs(t):
        if e:
            em = emoji_img(s, f.size)
            CUR[0].alpha_composite(em, (round(x + 3), round(cy - em.height / 2)))
            x += round(f.size * 1.05) + 6
        else:
            d.text((x, cy - h / 2 - b[1]), s, font=f, fill=fill)
            x += f.getlength(s)


CUR = [None]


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


def court_bg():
    bg = Image.open(f"{SK}/26-27-womens-{SPORT}-card-news/assets/court_background.png").convert("RGB")
    s = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
    l, t = (bg.width - W) // 2, (bg.height - H) // 2
    return bg.crop((l, t, l + W, t + H)).convert("RGBA")


def allstar_bg():
    """올스타 테마: 올스타 로고처럼 주황 그라데이션 + 옅은 사선 줄무늬 + 큰 원."""
    top, bot = (248, 166, 80), (232, 112, 28)
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * k) for a, b in zip(top, bot)) + (255,))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for x in range(-H, W, 90):
        od.polygon([(x, 0), (x + 40, 0), (x + 40 + H, H), (x + H, H)], fill=(255, 255, 255, 14))
    od.ellipse((-260, 900, 420, 1580), outline=(255, 255, 255, 40), width=10)
    od.ellipse((720, -220, 1340, 400), outline=(255, 255, 255, 40), width=10)
    im.alpha_composite(ov)
    return im


THEME = C.get("theme", "court")
BG = allstar_bg() if THEME == "allstar" else court_bg()
KICK = "#3A1A5E" if THEME == "allstar" else NAVY


def framed(path, w, r=28, border=6, circle=None):
    """사각 그림(마스코트 등)을 둥근 모서리 + 흰 테두리로. circle=True면 정사각으로 맞춰 동그랗게."""
    if circle is None:
        circle = C.get("round_images", False)
    im = Image.open(os.path.join(REPO, path)).convert("RGBA")
    if circle:
        sq = min(im.size)
        l, t = (im.width - sq) // 2, (im.height - sq) // 2
        im = im.crop((l, t, l + sq, t + sq)).resize((w, w), Image.LANCZOS)
        big = 4
        m = Image.new("L", (w * big, w * big), 0)
        ImageDraw.Draw(m).ellipse((0, 0, w * big - 1, w * big - 1), fill=255)
        im.putalpha(m.resize((w, w), Image.LANCZOS))
        o = w + 2 * border
        rm = Image.new("L", (o * big, o * big), 0)
        ImageDraw.Draw(rm).ellipse((0, 0, o * big - 1, o * big - 1), fill=255)
        out = Image.new("RGBA", (o, o), WHITE)
        out.putalpha(rm.resize((o, o), Image.LANCZOS))
        out.alpha_composite(im, (border, border))
        return out
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    im.putalpha(m)
    out = Image.new("RGBA", (im.width + 2 * border, im.height + 2 * border), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, out.width - 1, out.height - 1), r + border, fill=WHITE)
    out.alpha_composite(im, (border, border))
    return out


def base():
    im = BG.copy()
    CUR[0] = im
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((100, 64, 980, 160), 48, fill=WHITE)
    ti = C.get("title_icon")
    if not ti:
        draw_c(d, 540, 112, C["title"], fit(C["title"], 44, 820), NAVY)
        return im, d
    # 타이틀 왼쪽에 겹친 이모지 아이콘(예: ⭐ 위에 🎊)을 하나 두고, 아이콘+글자를 가운데 정렬
    icon, star_cy = title_icon(ti)
    f = fit(C["title"], 44, 820 - icon.width - 14)
    w, h, b = tsize(C["title"], f)
    x0 = 540 - (icon.width + 14 + w) / 2
    # base 이모지(별) 가운데를 타이틀 글자 줄 가운데(112)에 맞춘다
    im.alpha_composite(icon, (round(x0), round(112 - star_cy + ti.get("dy", 0))))
    d.text((x0 + icon.width + 14 - b[0], 112 - h / 2 - b[1]), C["title"], font=f, fill=NAVY)
    return im, d


def recolor_yellow(im, hue_deg):
    """노란 부분(색상 38~62도)만 다른 색상으로 바꾼다. 밝기·채도는 그대로. (예: 꽃가루 박을 빨강·보라로)"""
    hsv = im.convert("RGB").convert("HSV")
    h, s, v = hsv.split()
    lo, hi, new = round(38 / 360 * 255), round(62 / 360 * 255), round(hue_deg % 360 / 360 * 255)
    h = h.point(lambda x: new if lo <= x <= hi else x)
    out = Image.merge("HSV", (h, s, v)).convert("RGBA")
    out.putalpha(im.split()[-1])
    return out


def title_icon(ti):
    """base 이모지(별)의 왼쪽 위에 top 이모지(꽃가루 박)를 크게, 시계 반대 방향으로 돌려 겹친다.
    {"base": "⭐", "top": "🎊", "size": 40, "top_size": 50, "top_rotate": 15, "top_dx": -0.55, "top_dy": -0.7}
    top_dx·top_dy는 별 크기에 대한 비율(별 왼쪽 위 모서리 기준)."""
    bs, ts = ti.get("size", 40), ti.get("top_size", 50)
    b_im = emoji_img(ti["base"], bs)
    t_im = emoji_img(ti["top"], ts)
    if ti.get("top_hue") is not None:
        t_im = recolor_yellow(t_im, ti["top_hue"])
    t_im = t_im.rotate(ti.get("top_rotate", 15), expand=True, resample=Image.BICUBIC)
    tx, ty = round(bs * ti.get("top_dx", -0.55)), round(bs * ti.get("top_dy", -0.7))
    x_min, y_min = min(0, tx), min(0, ty)
    x_max, y_max = max(b_im.width, tx + t_im.width), max(b_im.height, ty + t_im.height)
    c = Image.new("RGBA", (x_max - x_min, y_max - y_min), (0, 0, 0, 0))
    c.alpha_composite(b_im, (-x_min, -y_min))      # 별 먼저
    c.alpha_composite(t_im, (tx - x_min, ty - y_min))  # 그 위에 꽃가루 박
    return c, -y_min + b_im.height / 2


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
        draw_c(d, 540, y + 44, t, fit(t, 76, 860, GIMPO), KICK)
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
    room = 1300 - (top + bh) - 20
    ch = char(cv["char"], min(400, room))
    cy = top + bh + 20
    im.alpha_composite(ch, (540 - ch.width // 2, cy))
    side = cv.get("side_images") or []
    if len(side) == 2:  # 캐릭터 양옆에 두 그림(예: 두 팀 마스코트)
        for path, cx in zip(side, (245, 835)):
            f = framed(path, 280)
            if f.height > room:
                f = f.resize((round(f.width * room / f.height), room), Image.LANCZOS)
            im.alpha_composite(f, (cx - f.width // 2, round(cy + (min(400, room) - f.height) / 2)))
    return im


def page(P):
    im, d = base()
    d.rounded_rectangle((100, 200, 980, 1290), 48, fill=BOX)
    secs = P["sections"]
    nlines = sum(len(x[1]) for x in secs)
    hh, lh, gap = 52, 46, 26
    ch_h = 220 if P.get("char") else 0
    imgs = [(framed(pth, 250), lab) for pth, lab in P.get("images", [])]
    ih = max((f.height for f, _ in imgs), default=0)
    total = (ih + 60 if imgs else 0) + 70 + (40 if P.get("sub") else 0) + 30 + len(secs) * (hh + gap) + nlines * lh \
        + (40 if P.get("note") else 0) + (ch_h + 10 if ch_h else 0)
    y = 200 + (1090 - total) / 2
    if imgs:
        xs = [310, 770] if len(imgs) == 2 else [540]
        for (f, lab), cx in zip(imgs, xs):
            im.alpha_composite(f, (cx - f.width // 2, round(y)))
            if lab:
                draw_c(d, cx, y + ih + 28, lab, fit(lab, 32, 420), YEL)
        y += ih + 60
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
