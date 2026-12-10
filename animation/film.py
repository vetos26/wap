"""Мультфильм «Чёрный Плащ против Бэтмена» — сцены и таймлайн."""
import math
import os
import random

import numpy as np
from PIL import Image

from models import draw_batman as _draw_batman, draw_duck as _draw_duck, INK, D, B as BAT

# масштаб персонажей под кадр 1280x720 (фигуры рисуются «в натуральную величину»)
DUCK_SCALE = 1.16
BAT_SCALE = 0.82


def draw_duck(cv, x, y, **kw):
    kw["s"] = kw.get("s", 1.0) * DUCK_SCALE
    return _draw_duck(cv, x, y, **kw)


def draw_batman(cv, x, y, **kw):
    kw["s"] = kw.get("s", 1.0) * BAT_SCALE
    return _draw_batman(cv, x, y, **kw)
from engine import (FPS, H, SS, W, Canvas, clamp, ease_in, ease_in_out, ease_out,
                    ease_out_back, ease_out_elastic, font, lerp, mix, pop, rot,
                    shade, star_pts)
from scenes import (CITY_MID, SKY_BOT, SKY_TOP, bubble, caption, cloud, comic_text,
                    confetti, dust, heart, impact, letterbox, moon, rain, rooftop,
                    searchlight, sky, skyline, speed_lines, stars, vignette)

FLOOR = 660  # линия пола на крыше
VO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "media", "vo")


# ------------------------------------------------------------------ утилиты
def wob(t, f=1.0, ph=0.0):
    return math.sin(t * f * 2 * math.pi + ph)


def talking(t, speed=9.0):
    """0..1 — «говорит ли» персонаж (для артикуляции)."""
    v = math.sin(t * speed) * 0.6 + math.sin(t * speed * 1.7) * 0.4
    return clamp(v * 1.6)


class Cam:
    def __init__(self, zoom=1.0, ox=0.0, oy=0.0, shake=0.0):
        self.zoom, self.ox, self.oy, self.shake = zoom, ox, oy, shake

    def apply(self, cv, t):
        sx = sy = 0.0
        if self.shake > 0.01:
            sx = math.sin(t * 63.0) * self.shake + math.sin(t * 41.0) * self.shake * 0.6
            sy = math.cos(t * 57.0) * self.shake + math.cos(t * 37.0) * self.shake * 0.5
        cv.cam(self.zoom, self.ox + sx, self.oy + sy)


def base_bg(cv, t, cam_zoom=1.0, cam_ox=0.0, cam_oy=0.0, flash=0.0, rain_on=True,
            rain_a=90, moon_on=True, search=True, near=True, street_glow=True):
    sky(cv)
    stars(cv, t, alpha=1 - flash * 0.5)
    if moon_on:
        moon(cv, 1010 + cam_ox * 0.05, 150 + cam_oy * 0.05, 66, glow=1.0)
    for i, (x, y, w, h) in enumerate(((140, 120, 300, 60), (620, 60, 340, 54), (980, 240, 260, 44))):
        cloud(cv, x - t * (6 + i * 4), y, w, h)
    skyline(cv, 0, 600, t, cam_ox * 0.3)
    skyline(cv, 1, 626, t, cam_ox * 0.6)
    if search:
        for k, ph in ((0, 0.0), (1, 2.1)):
            searchlight(cv, 300 + k * 620, 640, 0.30 * math.sin(t * 0.35 + ph), 780, 22, 26)
    if near:
        skyline(cv, 2, 700, t, cam_ox * 0.9)
    rooftop(cv, FLOOR)
    if street_glow:
        for i in range(7):
            x = 90 + i * 190
            cv.circle(x, FLOOR + 88, 60, fill=(255, 190, 90, 14))
            cv.circle(x, FLOOR + 88, 26, fill=(255, 210, 120, 30))
    if rain_on:
        rain(cv, t, density=150, alpha=rain_a)
    if flash > 0.01:
        cv.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(220, 230, 255, int(150 * flash)))


def subtitle(cv, u, speaker, text, color=(255, 255, 255), a=0.0, b=1.0, y=None):
    """Субтитр-реплика внизу (появляется в [a,b] локального времени)."""
    al = min(clamp((u - a) / 0.18), clamp((b - u) / 0.18))
    if al <= 0:
        return
    size = 29
    f = font(size * SS, True)
    maxw = 1000
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        test = (cur + " " + wd).strip()
        if f.getlength(test) / SS > maxw and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = test
    lines.append(cur)
    box_h = 58 + len(lines) * 36
    y_top = (y if y is not None else H - 74 - box_h)
    cv.rrect(124, y_top, 1156, y_top + box_h, 14, (10, 8, 18, int(200 * al)))
    cv.rrect(124, y_top, 1156, y_top + box_h, 14, None, (255, 255, 255, int(26 * al)), 2)
    cv.text((150, y_top + 24), speaker.upper(), 20, color + (int(220 * al),), anchor="lm")
    for i, ln in enumerate(lines):
        cv.text((150, y_top + 56 + i * 36), ln, size, (250, 250, 255, int(255 * al)), anchor="lm")


COL_DUCK = (255, 214, 92)
COL_BAT = (150, 200, 255)
COL_NAR = (235, 235, 245)


def pop_text(cv, t, t0, text, xy, size, col, dur=0.5, angle=0.0, hold=True,
             until=None, fade=0.3):
    u = (t - t0) / dur
    if u < 0:
        return
    if not hold and u > 1.35:
        return
    if until is not None and t > until:
        return
    sc = ease_out_elastic(clamp(u))
    a = 1.0
    if until is not None:
        a = clamp((until - t) / fade)
    if a <= 0:
        return
    comic_text(cv, xy, text, size * sc, fill=col, angle=angle)


# ------------------------------------------------------------------ сцены
def shot_city(cv, u, t):
    """1. Панорама Готэма."""
    zoom = lerp(1.02, 1.12, ease_in_out(u))
    cam = Cam(zoom, lerp(-20, 30, u), lerp(0, -10, u), shake=0.0)
    flash = pop(t, 3.6, 0.35)
    cam.apply(cv, t)
    base_bg(cv, t, flash=flash * 0.8)
    # прожекторы-лучи в небе
    for k in range(2):
        searchlight(cv, 260 + k * 700, FLOOR + 60, 0.42 * math.sin(t * 0.5 + k * 2), 900, 34, 22)
    cv.cam(1, 0, 0)
    subtitle(cv, u, "Рассказчик",
             "Готэм-Сити. Дождливая ночь. Крыша самого высокого небоскрёба.",
             COL_NAR, 0.05, 0.48)
    subtitle(cv, u, "Рассказчик",
             "Здесь и начнётся величайшая битва в истории города. Ну, или что-то в этом роде.",
             COL_NAR, 0.52, 1.02)


def shot_title(cv, u, t):
    """2. Заставка."""
    cv.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(8, 8, 18))
    # лучи
    cx, cy = 640, 340
    for i in range(16):
        a = i * math.pi / 8 + t * 0.15
        cv.poly([(cx, cy), (cx + math.cos(a) * 1200, cy + math.sin(a) * 1200),
                 (cx + math.cos(a + 0.11) * 1200, cy + math.sin(a + 0.11) * 1200)],
                fill=(120, 60, 190, 26))
    g = math.sin(t * 2) * 0.02 + 1
    pop_text(cv, t, 0.15, "ЧЁРНЫЙ ПЛАЩ", (640, 236), 94, (255, 205, 60), 0.55, -3,
             until=4.35, fade=0.5)
    u2 = clamp((u - 0.45) / 0.35)
    if u2 > 0:
        cv.text((640, 352), "ПРОТИВ", 62 * ease_out_back(u2), (255, 255, 255),
                outline=(20, 16, 30), ow=6)
    pop_text(cv, t, 0.75, "БЭТМЕНА", (640, 462), 104, (120, 190, 255), 0.5, 2,
             until=4.35, fade=0.5)
    if u > 1.15:
        fl = 0.6 + 0.4 * math.sin(t * 20)
        cv.text((640, 560), "мультфильм", 32, (230, 230, 240, int(180 * fl)),
                outline=(10, 10, 20), ow=4)
    # искры
    for i in range(30):
        rnd = math.sin(i * 12.9898) * 43758.5453
        fx = (rnd % 1.0) * W
        fy = ((rnd * 7) % 1.0) * H
        a = int(120 * (0.5 + 0.5 * math.sin(t * 5 + i)))
        cv.circle(fx, fy, 2 + (i % 3), fill=(255, 240, 200, a))
    vignette(cv, 0.6)


def duck_alpha(u, a=0.0, b=1.0, fade=0.25):
    return min(clamp((u - a) / fade), clamp((b - u) / fade))


def shot_duck_intro(cv, u, t):
    """3. Чёрный Плащ представляется."""
    cam = Cam(lerp(1.12, 1.2, u), lerp(60, 20, ease_out(u)), 10, shake=pop(t, 1.1, 0.3) * 4)
    cam.apply(cv, t)
    base_bg(cv, t)
    # появление
    ap = ease_out_back(clamp(u / 0.35))
    dx, dy = 400, FLOOR + 10
    draw_duck(cv, dx, dy + (1 - ap) * 120, s=1.28, facing=1,
              lean=-0.04 + 0.02 * wob(t, 0.7), blink=0.0,
              eyes="open", beak="open" if talking(t) > 0.45 else "closed",
              brow=0.35 - 0.5 * pop(t, 4.6, 0.5),
              wings=((2.3 + 0.12 * wob(t, 1.1), 2.5, 2.2), (0.4, 0.6, 0.5)),
              cape_phase=t * 2.6, cape_amp=0.55, head=(0, 6 * wob(t, 0.9)),
              feet=((-4, 0), (44, 2)))
    # блик-звезда на груди
    st = pop(t, 3.2, 0.6)
    if st > 0:
        for k in range(8):
            a = k * math.pi / 4 + t
            cv.line([(dx + 34, dy - 300), (dx + 34 + math.cos(a) * 70 * st, dy - 300 - math.sin(a) * 70 * st)],
                    fill=(255, 245, 180, int(200 * st)), width=5)
    cv.cam(1, 0, 0)
    subtitle(cv, u, "Чёрный Плащ",
             "Я — Чёрный Плащ! Ужас, летящий на крыльях ночи!", COL_DUCK, 0.12, 0.46)
    subtitle(cv, u, "Чёрный Плащ",
             "Самый смелый, самый ловкий и, не побоюсь этого слова, самый скромный герой Готэма!",
             COL_DUCK, 0.5, 1.0)


def shot_bat_appear(cv, u, t):
    """4. Появление Бэтмена."""
    flash = pop(t, 0.9, 0.4) * 1.0
    cam = Cam(lerp(1.32, 1.18, ease_in_out(clamp(u / 0.8))), lerp(-120, -60, ease_out(u)),
              lerp(30, 0, u), shake=pop(t, 1.0, 0.35) * 6)
    cam.apply(cv, t)
    base_bg(cv, t, flash=flash)
    # силуэт-тень вырастает
    gr = ease_out(clamp((u - 0.05) / 0.3))
    bat_x, bat_y = 900, FLOOR + 6
    if gr > 0.02:
        draw_batman(cv, bat_x, bat_y + (1 - gr) * 70, s=1.42, facing=-1,
                    arms=(-0.45 - 0.15 * wob(t, 0.6), -0.6), cape_phase=t * 2.2,
                    cape_amp=0.5, spread=1.15, head_tilt=0.03 * wob(t, 0.8),
                    eyes="glow", mouth="grit")
    # молния
    if 0.75 < u < 1.0:
        bolt = [(760, 0), (820, 180), (770, 190), (860, 380), (800, 390), (900, 560)]
        cv.poly(bolt, fill=(235, 240, 255, 220))
        cv.poly([(x + 12, y) for x, y in bolt], fill=(180, 200, 255, 120))
    cv.cam(1, 0, 0)
    subtitle(cv, u, "Бэтмен",
             "Я — ночь. Я — возмездие. Я — Бэтмен.", COL_BAT, 0.18, 0.55)
    subtitle(cv, u, "Бэтмен", "И ты стоишь на моей крыше.", COL_BAT, 0.6, 1.0)


def shot_faceoff(cv, u, t):
    """5. Дуэль взглядов."""
    zoom = lerp(1.0, 1.06, ease_in_out(u)) + pop(t, 1.6, 0.3) * 0.05
    cam = Cam(zoom, 0, 0, shake=pop(t, 1.55, 0.4) * 7)
    cam.apply(cv, t)
    base_bg(cv, t, flash=pop(t, 1.6, 0.3) * 0.7)
    breath_d = 3 * wob(t, 0.8)
    draw_duck(cv, 340, FLOOR + 8 + breath_d, s=1.24, facing=1, lean=-0.06,
              eyes="open", brow=0.7, beak="smirk",
              wings=((0.9 + 0.1 * wob(t, 2), 1.1, 1.0), (0.2, 0.4, 0.3)),
              cape_phase=t * 3.0, cape_amp=0.62, hat=1.0, feet=((-4, 0), (44, 2)))
    draw_batman(cv, 940, FLOOR + 8 - breath_d, s=1.4, facing=-1, lean=0.03,
                arms=(-0.5, -0.7), cape_phase=t * 3.0, cape_amp=0.55, spread=1.2,
                eyes="glow", mouth="grit")
    # надпись VS
    vs = ease_out_elastic(clamp((u - 0.18) / 0.5))
    if vs > 0:
        cv.text((640, 300), "VS", 170 * vs, (255, 70, 70), outline=(20, 14, 24), ow=10)
        cv.text((640, 300), "VS", 170 * vs, (255, 120, 90, 120))
    if u > 0.5:
        pop_text(cv, t, 4.5, "ГРОМ!", (640, 520), 58, (255, 230, 120), 0.4, 0,
                 until=5.2, fade=0.3)
    cv.cam(1, 0, 0)


def shot_attack(cv, u, t):
    """6. Кряк-атака: бросок и промах."""
    cam = Cam(lerp(1.1, 1.16, u), lerp(-40, 0, u), 0, shake=pop(t, 0.5, 0.3) * 5)
    cam.apply(cv, t)
    base_bg(cv, t)
    wind = ease_in_out(clamp(u / 0.18))
    throw = clamp((u - 0.18) / 0.14)
    arm = lerp(1.2, -0.5, ease_out(throw)) if throw > 0 else lerp(0.9, 1.35, wind)
    draw_duck(cv, 330, FLOOR + 8, s=1.28, facing=1, lean=-0.05 + 0.1 * wind * (1 - throw),
              eyes="wide", brow=0.4, beak="open" if throw > 0 else "closed",
              wings=((arm, arm - 0.15, arm - 0.2), (0.2, 0.35, 0.3)),
              cape_phase=t * 3.2, cape_amp=0.6, feet=((-4, 0), (44, 2)))
    # снаряд-«бумеранг»
    if throw > 0:
        bx = lerp(470, 1180, ease_in(throw))
        by = lerp(FLOOR - 270, FLOOR - 380, throw) - 60 * math.sin(throw * math.pi)
        if throw < 1.0:
            ang = throw * 14
            pts = star_pts(bx, by, 26, 10, 4, ang)
            cv.poly(pts, fill=(255, 210, 80), outline=INK, width=3.4)
            for k in range(3):
                cv.line([(bx - 60 - k * 26, by + 6 + k * 6), (bx - 30 - k * 26, by + 2 + k * 6)],
                        fill=(255, 255, 255, 150), width=3)
    if throw >= 0.99:
        comic_text(cv, (1050, 210), "ВЖУХ!", 46, fill=(190, 220, 255))
    if u > 0.55:
        comic_text(cv, (890, 470), "МИМО!", 54, fill=(255, 120, 120))
    cv.cam(1, 0, 0)
    subtitle(cv, u, "Чёрный Плащ", "Кряк-атака! Берегись, летучая мышь!", COL_DUCK, 0.02, 0.55)


def shot_dodge(cv, u, t):
    """7. Бэтмен уклоняется, летают бумеранги."""
    cam = Cam(1.18, 30, 0, shake=pop(t, 1.25, 0.3) * 6)
    cam.apply(cv, t)
    base_bg(cv, t)
    # три бумеранга летят справа налево с промахом
    for i, t0 in enumerate((0.05, 0.35, 0.65)):
        p = clamp((u - t0) / 0.25)
        if 0 < p < 1:
            bx = lerp(1240, 560, p)
            by = FLOOR - 330 + i * 60 + 40 * math.sin(p * math.pi * 2)
            pts = star_pts(bx, by, 22, 9, 4, p * 18 + i)
            cv.poly(pts, fill=(255, 210, 80), outline=INK, width=3)
            for k in range(4):
                cv.line([(bx + 30 + k * 30, by + k * 4 - 8), (bx + 54 + k * 30, by + k * 4 - 8)],
                        fill=(255, 255, 255, 120), width=3)
    # Бэтмен уклоняется (наклоны)
    dodge = 0.0
    for t0 in (0.1, 0.4, 0.7):
        dodge += math.sin(clamp((u - t0) / 0.2) * math.pi) * (1 if int(t0 * 10) % 2 == 0 else -1)
    draw_batman(cv, 900 + dodge * 26, FLOOR + 6, s=1.4, facing=-1, lean=-0.16 * dodge,
                arms=(-0.6 + dodge * 0.3, -0.4), cape_phase=t * 2.8, cape_amp=0.6,
                eyes="narrow", mouth="grit")
    if u > 0.3:
        comic_text(cv, (300, 260), "ВЖИК!", 48, fill=(180, 215, 255))
    cv.cam(1, 0, 0)
    subtitle(cv, u, "Бэтмен", "Три промаха, утка. Может, хватит уже?", COL_BAT, 0.1, 0.9)


def shot_hat(cv, u, t):
    """8. Бэтаранг сбивает шляпу."""
    hit = clamp((u - 0.28) / 0.05)
    cam = Cam(1.16 + hit * 0.06, 20, 0, shake=hit * pop(t, 1.35, 0.25) * 9)
    cam.apply(cv, t)
    base_bg(cv, t)
    # летящая шляпа
    hat_fly = clamp((u - 0.3) / 0.55)
    hat_x = lerp(360, 720, hat_fly)
    hat_y = FLOOR - 420 - 260 * math.sin(hat_fly * math.pi * 0.9) + 160 * hat_fly
    hat_rot = hat_fly * 9
    draw_duck(cv, 350, FLOOR + 8, s=1.28, facing=1, lean=-0.03,
              eyes="wide" if u > 0.28 else "open", brow=0.8 if u > 0.28 else 0.2,
              beak="open" if u > 0.3 else "smirk", hat=0.0 if u > 0.3 else 1.0,
              wings=((1.9, 2.15, 1.95) if u > 0.3 else (0.5, 0.9, 0.7),
                     (0.3, 0.5, 0.4)),
              cape_phase=t * 3.4, cape_amp=0.55, feet=((-4, 0), (46, 4)))
    if 0 < hat_fly < 1:
        cv.circle(hat_x, hat_y, 30, fill=D["band"], outline=INK, width=4)
        cv.poly([(hat_x - 22, hat_y + 6), (hat_x + 22, hat_y + 6),
                 (hat_x + 16, hat_y - 44), (hat_x - 16, hat_y - 44)],
                fill=D["hat"], outline=INK, width=3)
    if u > 0.2:
        comic_text(cv, (760, 180), "ДЗЫНЬ!", 54, fill=(255, 240, 130))
    if u > 0.32:
        for k in range(6):
            a = k * math.pi / 3
            r = 60 + 30 * math.sin(t * 9 + k)
            cv.line([(640 + math.cos(a) * 30, FLOOR - 400 + math.sin(a) * 30),
                     (640 + math.cos(a) * r, FLOOR - 400 + math.sin(a) * r)],
                    fill=(255, 255, 200, 160), width=4)
    cv.cam(1, 0, 0)
    subtitle(cv, u, "Чёрный Плащ", "Ай! Моя шляпа! Это была любимая шляпа, между прочим!",
             COL_DUCK, 0.35, 0.98)


def shot_fight(cv, u, t):
    """9. Драка: рывок, панч, блок, POW."""
    cam = Cam(1.12, 0, 0, shake=pop(t, 1.7, 0.4) * 10)
    cam.apply(cv, t)
    base_bg(cv, t)
    dash = ease_in_out(clamp(u / 0.35))
    back = ease_in_out(clamp((u - 0.55) / 0.35))
    duck_x = lerp(300, 560, dash) - 70 * back
    duck_y = FLOOR + 8 - 60 * math.sin(clamp(u / 0.55) * math.pi)
    if 0.05 < u < 0.6:
        speed_lines(cv, duck_x, duck_y - 220, t, n=18, r0=60, r1=420, alpha=120)
    # удар крылом
    hit = clamp((u - 0.5) / 0.12)
    arm = lerp(0.4, 1.6, hit) if u < 0.62 else lerp(1.6, 0.4, clamp((u - 0.62) / 0.3))
    draw_duck(cv, duck_x, duck_y, s=1.3, facing=1, lean=-0.16 + 0.22 * hit,
              eyes="wide", brow=0.9 if u > 0.2 else 0.3, beak="open" if 0.2 < u < 0.75 else "smirk",
              wings=((arm, arm - 0.25, arm - 0.3), (0.3, 0.4, 0.4)),
              cape_phase=t * 4.2, cape_amp=0.85, feet=((-4, 0), (46, 2)))
    # Бэтмен блокирует
    block = pop(t, 1.75, 0.5)
    draw_batman(cv, 940, FLOOR + 6, s=1.4, facing=-1, lean=0.05 + block * 0.1,
                arms=(-1.5 - block * 0.5, -1.1), cape_phase=t * 3.0, cape_amp=0.6,
                eyes="narrow", mouth="grit")
    if u > 0.52:
        r = 120 * ease_out(clamp((u - 0.52) / 0.25))
        impact(cv, 770, FLOOR - 300, r, t, col=(255, 226, 90))
        if u > 0.56:
            pop_text(cv, t, 1.75, "БАМ!", (770, FLOOR - 500), 96, (255, 240, 110), 0.4, -6,
                     until=3.4, fade=0.35)
    cv.cam(1, 0, 0)


def shot_tangle(cv, u, t):
    """10. Утка запуталась в плаще."""
    cam = Cam(lerp(1.2, 1.1, u), lerp(-60, -10, u), 20, shake=0.0)
    cam.apply(cv, t)
    base_bg(cv, t)
    # утка лежит/барахтается
    bar = math.sin(t * 8) * 6
    draw_duck(cv, 420 + bar, FLOOR + 30, s=1.14, facing=1, lean=-0.42,
              eyes="wide", brow=0.1, beak="open" if wob(t, 3) > 0 else "closed",
              wings=((2.4 + 0.2 * wob(t, 5), 2.5, 2.2), (1.6, 1.9, 1.7)),
              cape_phase=t * 5.0, cape_amp=0.9, feet=((-10, 26), (46, 30)),
              head=(0, 3 * wob(t, 4)))
    draw_batman(cv, 900, FLOOR + 6, s=1.4, facing=-1, arms=(-1.35, -1.15),
                cape_phase=t * 2.2, cape_amp=0.35, eyes="glow", mouth="smile")
    if u > 0.25:
        comic_text(cv, (420, 150), "ПУТАНИЦА!", 44, fill=(255, 200, 120))
    cv.cam(1, 0, 0)


def shot_ally(cv, u, t):
    """11. Бэтмен предлагает руку."""
    cam = Cam(lerp(1.1, 1.16, u), 20, 10, shake=0.0)
    cam.apply(cv, t)
    base_bg(cv, t)
    # бэт-сигнал в небе
    ba = clamp((u - 0.1) / 0.5)
    if ba > 0:
        mx, my = 300, 170
        cv.ellipse(mx, my, 92, 92, fill=(255, 244, 190, int(60 * ba)))
        cv.ellipse(mx, my, 74, 74, fill=(255, 248, 214, int(210 * ba)))
        bw = 44 * ba
        cv.poly([(mx - bw, my - 6), (mx - bw * 0.45, my + 4), (mx - bw * 0.25, my - 14),
                 (mx, my + 14), (mx + bw * 0.25, my - 14), (mx + bw * 0.45, my + 4),
                 (mx + bw, my - 6), (mx + bw * 0.35, my + 24), (mx - bw * 0.35, my + 24)],
                fill=(26, 22, 34, int(230 * ba)))
    hand = ease_out(clamp((u - 0.35) / 0.35))
    draw_batman(cv, 900, FLOOR + 6, s=1.4, facing=-1,
                arms=(lerp(-1.4, -0.15, hand), -1.0), cape_phase=t * 2.0,
                cape_amp=0.32, eyes="glow", mouth="smile")
    draw_duck(cv, 430, FLOOR + 8, s=1.24, facing=1, lean=-0.05,
              eyes="open", brow=0.15, beak="closed",
              wings=((lerp(0.3, 1.15, hand), 1.0, 0.8), (0.2, 0.4, 0.3)),
              cape_phase=t * 2.4, cape_amp=0.4, hat=1.0, feet=((-4, 0), (44, 2)))
    if hand > 0.9:
        st = pop(t, 2.0, 0.5)
        for k in range(6):
            a = k * math.pi / 3
            cv.line([(740, FLOOR - 300), (740 + math.cos(a) * 50 * st, FLOOR - 300 - math.sin(a) * 50 * st)],
                    fill=(255, 250, 200, int(200 * st)), width=4)
    cv.cam(1, 0, 0)
    subtitle(cv, u, "Бэтмен", "Пошли. В городе сигнал. И… неплохо для утки.", COL_BAT, 0.14, 0.88)


def shot_reply(cv, u, t):
    """12. Ответ Плаща (крупный план)."""
    cam = Cam(lerp(1.34, 1.3, u), lerp(-40, -10, u), 30, shake=0.0)
    cam.apply(cv, t)
    base_bg(cv, t, rain_on=True, rain_a=110)
    draw_batman(cv, 1010, FLOOR + 20, s=1.5, facing=-1, arms=(-1.35, -1.1),
                cape_phase=t * 2.0, cape_amp=0.3, eyes="glow", mouth="smile")
    hat_wobble = 0.06 * wob(t, 1.4)
    draw_duck(cv, 400, FLOOR + 20, s=1.42, facing=1, lean=-0.03,
              eyes="open", brow=0.05, beak="open" if talking(t) > 0.45 else "smirk",
              hat=1.0, cape_phase=t * 2.2, cape_amp=0.35, head=(0, 4 * wob(t, 0.9)),
              wings=((0.35, 0.55, 0.45), (0.2, 0.3, 0.3)),
              feet=((-4, 0), (44, 2)))
    cv.cam(1, 0, 0)
    subtitle(cv, u, "Чёрный Плащ",
             "Неплохо, Бэтс. Давай повторим как-нибудь. Только шляпу верни.",
             COL_DUCK, 0.12, 0.86)


def shot_leap(cv, u, t):
    """13. Прыжок в ночь."""
    cam = Cam(lerp(1.12, 1.0, u), 0, lerp(-20, 10, u), shake=0.0)
    cam.apply(cv, t)
    sky(cv)
    stars(cv, t)
    moon(cv, 640, 210, 130, glow=1.0)
    for i in range(3):
        cloud(cv, 120 + i * 380 - t * 10, 120 + i * 40, 300, 60)
    skyline(cv, 0, 640, t, 0)
    skyline(cv, 1, 670, t, 0)
    # силаuetы уходят вверх-вправо
    p = ease_in(clamp(u / 0.85))
    dy = lerp(FLOOR + 40, 250, p)
    dx = lerp(560, 760, p)
    speed_lines(cv, dx, dy - 220, t, n=24, r0=120, r1=760, alpha=110)
    sc = lerp(1.25, 0.8, p)
    draw_duck(cv, dx - 250, dy + 150 * p, s=sc, facing=1, lean=-0.18,
              eyes="wide", beak="open",
              wings=((2.35, 2.6, 2.4), (1.7, 2.0, 1.8)),
              hat=1.0, cape_phase=t * 4.0, cape_amp=1.1, feet=((-10, 26), (36, 30)))
    draw_batman(cv, dx + 230, dy + 210 * p, s=sc * 1.05, facing=1,
                arms=(-1.55, -1.25), cape_phase=t * 3.4, cape_amp=1.2, spread=1.35,
                eyes="glow", mouth="grit")
    cv.cam(1, 0, 0)
    if u > 0.3:
        comic_text(cv, (170, 230), "ВПЕРЁД!", 50, fill=(255, 230, 120), angle=-4)


def shot_outro(cv, u, t):
    """14. Финал: город, ничья."""
    cam = Cam(lerp(1.16, 1.02, ease_in_out(u)), lerp(20, -20, u), 0)
    cam.apply(cv, t)
    base_bg(cv, t, rain_a=70)
    # бэт-сигнал
    ba = clamp((u - 0.05) / 0.4)
    mx, my = 980, 165
    cv.ellipse(mx, my, 150, 150, fill=(10, 12, 34, int(180 * ba)))
    if ba > 0:
        cv.ellipse(mx, my, 84, 84, fill=(255, 244, 190, int(45 * ba)))
        cv.ellipse(mx, my, 66, 66, fill=(255, 248, 214, int(190 * ba)))
        bw = 40 * ba
        cv.poly([(mx - bw, my - 6), (mx - bw * 0.45, my + 4), (mx - bw * 0.25, my - 12),
                 (mx, my + 12), (mx + bw * 0.25, my - 12), (mx + bw * 0.45, my + 4),
                 (mx + bw, my - 6), (mx + bw * 0.35, my + 22), (mx - bw * 0.35, my + 22)],
                fill=(26, 22, 34, int(225 * ba)))
    if u > 0.32:
        pop_text(cv, t, 2.75, "НИЧЬЯ", (500, 210), 84, (255, 235, 150), 0.5, -3,
                 until=7.4, fade=0.6)
    cv.cam(1, 0, 0)
    subtitle(cv, u, "Рассказчик",
             "Так закончилась величайшая битва Готэма.", COL_NAR, 0.08, 0.44)
    subtitle(cv, u, "Рассказчик",
             "Ничья. И, кажется, начало большой дружбы.", COL_NAR, 0.48, 0.95)
    # закрывающаяся шторка
    fade = clamp((u - 0.93) / 0.07)
    if fade > 0:
        cv.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(0, 0, 0, int(255 * fade)))


def shot_end(cv, u, t):
    cv.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(6, 6, 14))
    for i in range(40):
        rnd = math.sin(i * 78.233) * 12.9898
        fx = (rnd % 1.0) * W
        fy = ((rnd * 3) % 1.0) * H
        a = int(90 * (0.5 + 0.5 * math.sin(t * 3 + i * 0.7)))
        cv.circle(fx, fy, 1.6 + (i % 2), fill=(255, 245, 220, a))
    a = clamp((u - 0.05) / 0.25)
    if a > 0:
        cv.text((640, 300), "КОНЕЦ", 130 * (0.9 + 0.1 * ease_out_back(a)),
                (255, 214, 92, int(255 * a)), outline=(20, 16, 26), ow=8)
    if u > 0.2:
        b = clamp((u - 0.2) / 0.3)
        cv.text((640, 430), "Чёрный Плащ против Бэтмена", 40, (240, 240, 250, int(235 * b)),
                outline=(10, 10, 18), ow=5)
        cv.text((640, 486), "мультфильм • 2026", 28, (190, 200, 225, int(200 * b)))
    if u > 0.55:
        c = clamp((u - 0.55) / 0.3)
        cv.text((640, 570), "Ни один плащ не пострадал. Почти.", 26,
                (210, 210, 230, int(170 * c)))


# ------------------------------------------------------------------ таймлайн
SHOTS = [
    ("city", 13.4, shot_city),
    ("title", 5.0, shot_title),
    ("duck", 12.4, shot_duck_intro),
    ("bat", 9.4, shot_bat_appear),
    ("faceoff", 9.0, shot_faceoff),
    ("attack", 7.6, shot_attack),
    ("dodge", 8.4, shot_dodge),
    ("hat", 9.0, shot_hat),
    ("fight", 9.4, shot_fight),
    ("tangle", 7.0, shot_tangle),
    ("ally", 9.0, shot_ally),
    ("reply", 8.6, shot_reply),
    ("leap", 8.0, shot_leap),
    ("outro", 10.0, shot_outro),
    ("end", 4.2, shot_end),
]


def timeline():
    """Список (name, t0, t1, fn)."""
    out, t = [], 0.0
    for name, d, fn in SHOTS:
        out.append((name, t, t + d, fn))
        t += d
    return out, t


VOICE_CUES = [
    # (файл, глобальное время старта, громкость)
    ("n1.mp3", 0.8, 0.95),
    ("d1.mp3", 19.4, 1.0),
    ("b1.mp3", 31.9, 1.0),
    ("d2.mp3", 49.5, 1.0),
    ("b2.mp3", 57.3, 1.0),
    ("d3.mp3", 65.2, 1.0),
    ("b3.mp3", 84.9, 1.0),
    ("d4.mp3", 93.4, 1.0),
    ("n2.mp3", 114.3, 0.95),
]


def render_frame(i, tl=None):
    t = i / FPS
    if tl is None:
        tl, total = timeline()
    for name, t0, t1, fn in tl:
        if t0 <= t < t1:
            u = (t - t0) / (t1 - t0)
            cv = Canvas()
            fn(cv, u, t - t0)
            letterbox(cv)
            return cv.finish()
    cv = Canvas()
    cv.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(0, 0, 0))
    return cv.finish()
