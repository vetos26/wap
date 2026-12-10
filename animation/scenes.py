"""Фоны, эффекты и комикс-элементы."""
import math
import random

import numpy as np
from PIL import Image

from engine import (H, SS, W, Canvas, clamp, ease_out, font, lerp, mix, rgba, rot,
                    shade, star_pts)

SKY_TOP = (16, 22, 62)
SKY_BOT = (108, 74, 152)
CITY_FAR = (46, 46, 96)
CITY_MID = (30, 30, 64)
CITY_NEAR = (16, 16, 38)


def sky(cv, top=SKY_TOP, bot=SKY_BOT, h=H):
    step = 6
    for y in range(0, h, step):
        cv.poly([(0, y), (W, y), (W, y + step + 1), (0, y + step + 1)],
                fill=mix(top, bot, y / h))


_star_cache = None


def stars(cv, t, alpha=1.0, seed=7):
    global _star_cache
    if _star_cache is None:
        rnd = random.Random(seed)
        _star_cache = [(rnd.uniform(0, W), rnd.uniform(0, 430),
                        rnd.uniform(0.7, 2.2), rnd.uniform(0, 6.28)) for _ in range(110)]
    for (x, y, r, ph) in _star_cache:
        tw = 0.55 + 0.45 * math.sin(t * 2.4 + ph)
        a = int(170 * alpha * tw)
        cv.circle(x, y, r, fill=(255, 255, 255, a))


def moon(cv, x, y, r, glow=1.0):
    if glow > 0:
        for k in range(6, 0, -1):
            cv.circle(x, y, r * (1 + k * 0.16), fill=(230, 232, 255, int(7 * glow)))
    cv.circle(x, y, r, fill=(248, 246, 222))
    cv.circle(x - r * 0.3, y - r * 0.2, r * 0.16, fill=(232, 228, 200))
    cv.circle(x + r * 0.35, y + r * 0.28, r * 0.11, fill=(232, 228, 200))
    cv.circle(x + r * 0.05, y + r * 0.5, r * 0.08, fill=(232, 228, 200))


def cloud(cv, x, y, w, h, col=(255, 255, 255, 26)):
    for i in range(3):
        cv.ellipse(x + i * w * 0.28, y - (i % 2) * h * 0.12, w * 0.45, h * 0.6, fill=col)


def _buildings(seed, base_y, min_h, max_h, col, wmin=60, wmax=110, win_alpha=1.0,
               win_col=(255, 214, 130), lit=0.35, antenna=True):
    rnd = random.Random(seed)
    out = []
    x = -60
    while x < W + 120:
        bw = rnd.uniform(wmin, wmax)
        bh = rnd.uniform(min_h, max_h)
        y = base_y - bh
        style = rnd.random()
        out.append((x, y, bw, bh, style))
        x += bw + rnd.uniform(6, 26)
    return out


def skyline(cv, layer=0, base_y=620, t=0.0, scroll=0.0, antenna=True, lit=0.33, win_alpha=1.0,
            win_col=(255, 214, 130)):
    """layer 0 = далёкий, 1 = средний, 2 = передний."""
    if layer == 0:
        col, wmin, wmax, minh, maxh = CITY_FAR, 70, 130, 120, 330
        seed = 11
    elif layer == 1:
        col, wmin, wmax, minh, maxh = CITY_MID, 80, 150, 160, 400
        seed = 22
    else:
        col, wmin, wmax, minh, maxh = CITY_NEAR, 100, 180, 220, 470
        seed = 33
    blds = _buildings(seed, base_y, minh, maxh, col, wmin, wmax)
    for i, (x, y, bw, bh, style) in enumerate(blds):
        x = x - scroll * (0.25 + layer * 0.35)
        cv.poly([(x, y), (x + bw, y), (x + bw, base_y + 40), (x, base_y + 40)], fill=col)
        # крыша-уступ
        if style > 0.55 and layer > 0:
            cv.poly([(x + bw * 0.2, y), (x + bw * 0.8, y), (x + bw * 0.7, y - 18), (x + bw * 0.3, y - 18)], fill=col)
        elif style > 0.35 and layer == 0:
            cv.poly([(x + bw * 0.4, y), (x + bw * 0.6, y), (x + bw * 0.5, y - 46)], fill=col)
        # антенна
        if antenna and layer >= 1 and i % 3 == 0:
            cv.line([(x + bw * 0.5, y), (x + bw * 0.5, y - 40)], fill=col, width=3)
        # окна
        if layer >= 1:
            wy = y + 22
            while wy < base_y - 16:
                wx = x + 14
                while wx < x + bw - 16:
                    on = ((int(wx * 7 + wy * 13 + seed) % 100) / 100.0) < lit
                    if on:
                        a = int(210 * win_alpha)
                        cv.poly([(wx, wy), (wx + 8, wy), (wx + 8, wy + 12), (wx, wy + 12)],
                                fill=(*win_col, a))
                    wx += 20
                wy += 28


def searchlight(cv, x, y, ang, length=900, width=26, alpha=40, col=(190, 210, 255)):
    dx, dy = math.sin(ang), -math.cos(ang)
    px, py = -dy * width, dx * width
    for k in range(4):
        a = alpha * (1 - k * 0.22)
        wd = 1 + k * 0.5
        cv.poly([(x, y), (x + dx * length + px * wd, y + dy * length + py * wd),
                 (x + dx * length - px * wd, y + dy * length - py * wd)],
                fill=(*col, int(a)))


def rooftop(cv, base_y=560, col=(24, 24, 46), edge=(44, 44, 74), window=False):
    cv.poly([(0, base_y), (W, base_y), (W, H), (0, H)], fill=col)
    cv.poly([(0, base_y - 10), (W, base_y - 10), (W, base_y + 6), (0, base_y + 6)], fill=edge)
    # блики на парапете
    for i in range(0, W, 120):
        cv.poly([(i, base_y - 10), (i + 60, base_y - 10), (i + 50, base_y + 2), (i + 6, base_y + 2)],
                fill=(255, 255, 255, 10))


def rain(cv, t, density=170, alpha=90, ang=0.22):
    rnd = random.Random(1234)
    for i in range(density):
        x0 = rnd.uniform(0, W + 200)
        y0 = rnd.uniform(0, H)
        sp = rnd.uniform(700, 1200)
        y = (y0 + t * sp) % (H + 120) - 60
        x = (x0 + y * ang) % (W + 200) - 100
        L = rnd.uniform(14, 30)
        cv.line([(x, y), (x - L * ang, y + L)], fill=(200, 220, 255, alpha), width=2)


def speed_lines(cv, cx, cy, t, n=26, r0=90, r1=760, alpha=110, ang0=0.0):
    rnd = random.Random(9)
    for i in range(n):
        a = rnd.uniform(0, math.pi * 2)
        len_ = rnd.uniform(0.35, 1.0)
        ph = rnd.uniform(0, 1)
        r = r0 + (r1 - r0) * ((t * 1.6 + ph) % 1.0)
        x0 = cx + math.cos(a) * r
        y0 = cy + math.sin(a) * r
        x1 = cx + math.cos(a) * (r + (r1 - r0) * 0.28 * len_)
        y1 = cy + math.sin(a) * (r + (r1 - r0) * 0.28 * len_)
        cv.line([(x0, y0), (x1, y1)], fill=(255, 255, 255, alpha), width=3)


def impact(cv, cx, cy, r, t, style="star", col=(255, 226, 90), core=(255, 255, 255)):
    """Взрыв/удар: звезда + лучи."""
    if r <= 1:
        return
    for k in range(12):
        a = k * math.pi / 6 + t * 0.4
        L = r * (1.3 + 0.35 * math.sin(t * 9 + k))
        cv.poly([(cx + math.cos(a) * r * 0.35, cy + math.sin(a) * r * 0.35),
                 (cx + math.cos(a + 0.12) * L, cy + math.sin(a + 0.12) * L),
                 (cx + math.cos(a - 0.12) * L * 0.9, cy + math.sin(a - 0.12) * L * 0.9)],
                fill=col)
    cv.circle(cx, cy, r * 0.62, fill=col)
    cv.circle(cx, cy, r * 0.4, fill=core)


def comic_text(cv, xy, s, size, fill=(255, 60, 60), angle=0.0, outline=(255, 255, 255),
               ow=8):
    """Взрывной текст с обводкой и лёгким поворотом (без обрезки)."""
    from PIL import ImageDraw
    f = font(size * SS, True)
    bb = f.getbbox(s)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = int(size * 0.6 * SS)
    Wc, Hc = tw + pad * 2, th + pad * 2
    tmp = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp, "RGBA")
    if outline is not None and len(outline) == 3:
        outline = outline + (255,)
    d.text((Wc / 2, Hc / 2), s, font=f, fill=fill, anchor="mm",
           stroke_width=int(ow * SS), stroke_fill=outline)
    if angle:
        tmp = tmp.rotate(angle, resample=Image.BICUBIC, expand=True)
    out = tmp.resize((max(1, tmp.width // SS), max(1, tmp.height // SS)), Image.LANCZOS)
    cv.overlay(out, xy[0] - out.width / 2, xy[1] - out.height / 2)


def bubble(cv, x, y, w, h, text, size=30, tail=(0, 0), fill=(255, 255, 255),
           textcol=(30, 24, 40), alpha=1.0, tail_dir=1, align="center"):
    """Облако речи с хвостиком. tail — точка, куда смотрит хвост (абсолютная)."""
    a = int(255 * alpha)
    f = fill + (a,) if len(fill) == 3 else fill
    # хвост
    tx, ty = tail
    bx = clamp(tx, x + 30, x + w - 30)
    cv.poly([(bx - 26, y + h - 6), (tx, ty), (bx + 20, y + h - 12)], fill=f)
    cv.rrect(x, y, x + w, y + h, 26, f)
    # текст с переносами
    words = text.split()
    lines, cur = [], ""
    fnt = font(size, True)
    for wd in words:
        test = (cur + " " + wd).strip()
        if fnt.getlength(test) > (w - 40) * SS and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = test
    lines.append(cur)
    lh = size * 1.25
    y0 = y + h / 2 - (len(lines) - 1) * lh / 2
    for i, ln in enumerate(lines):
        cv.text((x + w / 2, y0 + i * lh), ln, size, textcol + (a,) if len(textcol) == 3 else textcol)


def caption(cv, x, y, w, h, text, size=28, fill=(255, 236, 140), textcol=(40, 30, 20)):
    cv.rrect(x, y, x + w, y + h, 8, fill, outline=(40, 30, 20), width=3)
    cv.text((x + w / 2, y + h / 2), text, size, textcol)


def dust(cv, x, y, t, n=7, spread=120, alpha=150):
    for i in range(n):
        a = -0.2 - i * 0.35
        r = 20 + 60 * (0.5 + 0.5 * math.sin(t * 6 + i))
        cx = x + math.cos(a) * spread * (0.4 + 0.6 * ((t * 1.3 + i * 0.13) % 1))
        cy = y + math.sin(a) * spread * 0.25
        cv.circle(cx, cy, r, fill=(220, 220, 235, alpha // 3))
        cv.circle(cx, cy, r * 0.6, fill=(240, 240, 250, alpha // 2))


def heart(cv, x, y, s, col=(255, 90, 130)):
    cv.circle(x - 0.32 * s, y - 0.2 * s, 0.34 * s, fill=col)
    cv.circle(x + 0.32 * s, y - 0.2 * s, 0.34 * s, fill=col)
    cv.poly([(x - 0.62 * s, y - 0.05 * s), (x + 0.62 * s, y - 0.05 * s), (x, y + 0.7 * s)], fill=col)


def confetti(cv, t, n=60, colset=((255, 210, 80), (255, 100, 140), (110, 210, 255), (170, 255, 140))):
    rnd = random.Random(55)
    for i in range(n):
        x0 = rnd.uniform(0, W)
        y0 = rnd.uniform(0, H)
        sp = rnd.uniform(120, 320)
        y = (y0 + t * sp) % (H + 60) - 30
        x = x0 + 40 * math.sin(t * 2 + i)
        c = colset[i % len(colset)]
        cv.poly([(x, y), (x + 10, y + 5), (x + 6, y + 16), (x - 4, y + 10)], fill=c)


def vignette(cv, strength=0.55):
    """Рамочное затемнение по краям (в логическом размере)."""
    for i in range(9):
        a = int(255 * strength * (i / 9.0) ** 1.6 / 3)
        cv.poly([(0, 0), (W, 0), (W, H), (0, H)], outline=(0, 0, 0, a), width=120 + i * 8)


def letterbox(cv, h=54):
    cv.poly([(0, 0), (W, 0), (W, h), (0, h)], fill=(0, 0, 0))
    cv.poly([(0, H - h), (W, H - h), (W, H), (0, H)], fill=(0, 0, 0))
