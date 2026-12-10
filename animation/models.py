"""Персонажи по референсам: Чёрный Плащ и Бэтмен.

Чёрный Плащ: широкополая серая шляпа, короткое утиное тело, белый живот,
лиловый двубортный мундир с золотыми пуговицами и поясом, синий шарф вокруг
шеи, красный плащ с лиловой подкладкой, белые перчатки, оранжевые лапы.

Бэтмен: высокая фигура, широкие плечи, рельефный костюм, жёлтый пояс,
эмблема, огромный чёрный плащ, капюшон с ушами, светящиеся глаза.
"""
import math

from engine import clamp, lerp, rot, shade
from paint import blob, shade_ellipse, shade_shape, shade_sphere

INK = (30, 22, 38)
LIGHT = (-0.6, -0.8)

# ----------------------------------------------------------------- палитры
D = dict(
    feather=(249, 246, 238),
    bill=(250, 168, 46), bill_hi=(255, 216, 120), bill_sh=(196, 106, 22),
    foot=(246, 158, 38), foot_sh=(190, 104, 20),
    hat=(203, 197, 213), band=(52, 46, 68),
    coat=(128, 90, 192), coat_hi=(168, 130, 226), coat_sh=(74, 46, 128),
    cape=(188, 44, 70), cape_in=(104, 44, 132),
    scarf=(44, 84, 152), scarf_sh=(24, 46, 104),
    glove=(255, 254, 251),
    gold=(252, 206, 92), gold_sh=(178, 128, 26),
    eye=(255, 255, 255), pupil=(36, 40, 68),
)

B = dict(
    suit=(66, 72, 98), suit_sh=(34, 36, 54), suit_hi=(108, 116, 148),
    cape=(24, 26, 40), cape_hi=(64, 70, 104),
    skin=(234, 196, 168),
    belt=(242, 196, 66), belt_dark=(176, 128, 28),
    emblem=(250, 206, 62),
    glove=(46, 78, 138), boot=(28, 30, 44),
)


def _smooth(pts, steps=3):
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1 = pts[(i - 1) % n], pts[i]
        p2, p3 = pts[(i + 1) % n], pts[(i + 2) % n]
        for s_ in range(steps):
            t = s_ / steps
            t2, t3 = t * t, t * t * t
            out.append((
                0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
                0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)))
    return out


def _taper(cv, a, b, w0, w1, base, s, light=LIGHT, tint=(0.18, 0.14, 0.3),
           outline=INK, ow=4, cap_sphere=True, cap_r=1.0, seed=1):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    pts = [(ax + nx * w0, ay + ny * w0), (bx + nx * w1, by + ny * w1),
           (bx - nx * w1, by - ny * w1), (ax - nx * w0, ay - ny * w0)]
    shade_shape(cv, pts, base, light=light, depth=0.42, tint=tint,
                rim=(255, 255, 255), rim_amt=0.18, outline=outline, ow=ow * s,
                seed=seed)
    if cap_sphere:
        shade_sphere(cv, bx, by, w1 * 1.02 * cap_r, w1 * 0.94 * cap_r, base,
                     light=light, outline=outline, ow=ow * s * 0.8, gloss=0.28,
                     rim_amt=0.22, seed=seed + 1)


# ================================================================= ЧЁРНЫЙ ПЛАЩ
def draw_duck(cv, x, y, s=1.0, facing=1, lean=0.0, head=(0.0, 0.0), blink=0.0,
              eyes="open", beak="closed", brow=0.0, hat=1.0, wings=None,
              feet=None, cape_phase=0.0, cape_amp=0.5, cape_alpha=1.0,
              tail_wag=0.0, alpha=1.0, look=0.0):
    C = D
    hx, hy = head
    seed = int(abs(x) * 0.37 + abs(y) * 0.11) % 400

    def P(lx, ly):
        lx, ly = rot(lx, ly, 0, 105, lean)
        return x + facing * s * lx, y - s * ly

    def S(v):
        return v * s

    # ------------------------------------------------ плащ позади
    if cape_alpha > 0.01:
        fl = cape_amp * math.sin(cape_phase)
        fl2 = cape_amp * math.sin(cape_phase * 1.35 + 0.9)
        outer = [P(52, 206), P(-40, 210), P(-108 - 10 * fl, 150),
                 P(-146 - 18 * fl2, 60), P(-158 - 14 * fl, 8)]
        for i in range(4):
            u = i / 3.0
            outer.append(P(-158 + u * 260, 4 + 26 * math.sin(cape_phase * 1.7 + i * 1.4)))
        outer += [P(150, 24), P(112, 152)]
        shade_shape(cv, outer, C["cape"], depth=0.5, tint=(0.3, 0.12, 0.2),
                    rim=(255, 150, 150), rim_amt=0.3, rim_side=(1, -1),
                    outline=INK, ow=S(3.6), alpha=cape_alpha, seed=seed)
        inner = [P(40, 202), P(-92 - 8 * fl, 140), P(-120, 62), P(-40, 78), P(34, 148)]
        shade_shape(cv, inner, C["cape_in"], depth=0.45, tint=(0.22, 0.1, 0.26),
                    outline=INK, ow=S(2.4), alpha=cape_alpha, seed=seed + 2)

    # ------------------------------------------------ тело: белые перья
    body = [P(-52, 196), P(56, 196), P(72, 150), P(66, 100), P(40, 66), P(-2, 58),
            P(-42, 68), P(-66, 104), P(-66, 150)]
    shade_shape(cv, _smooth(body, 2), C["feather"], depth=0.3, tint=(0.22, 0.18, 0.3),
                rim=(255, 255, 255), rim_amt=0.25, outline=INK, ow=S(3.6),
                seed=seed + 1)

    # ------------------------------------------------ мундир
    coat = [P(-8, 190), P(58, 182), P(74, 140), P(66, 96), P(40, 80), P(-8, 86),
            P(-46, 100), P(-58, 146), P(-44, 186)]
    shade_shape(cv, _smooth(coat, 2), C["coat"], depth=0.46, tint=(0.28, 0.2, 0.42),
                rim=(214, 186, 255), rim_amt=0.32, outline=INK, ow=S(3.6),
                seed=seed + 2)
    # борт и лацкан
    lap = [P(2, 190), P(30, 182), P(40, 142), P(22, 120), P(-2, 150)]
    shade_shape(cv, _smooth(lap, 2), C["coat_hi"], depth=0.3, tint=(0.22, 0.18, 0.36),
                outline=INK, ow=S(2.4), seed=seed + 3)
    cv.line([P(30, 186), P(30, 150)], fill=INK, width=S(2.4))
    # пуговицы
    for by in (178, 148, 118):
        p = P(40, by)
        shade_sphere(cv, p[0], p[1], S(8.2), S(8.2), C["gold"], light=LIGHT,
                     gloss=0.65, tint=(0.3, 0.2, 0.1), rim=(255, 245, 210),
                     outline=INK, ow=S(1.8), seed=seed + int(by))
    # пояс мундира
    belt = [P(-44, 112), P(46, 108), P(46, 126), P(-44, 130)]
    shade_shape(cv, belt, C["coat_sh"], depth=0.35, outline=INK, ow=S(2.4),
                seed=seed + 4)
    shade_sphere(cv, *P(6, 119), S(8), S(8), C["gold"], outline=INK, ow=S(1.8),
                 gloss=0.6, seed=seed + 5)
    # белая манишка
    bib = [P(-6, 206), P(26, 204), P(34, 172), P(6, 160), P(-20, 176)]
    shade_shape(cv, _smooth(bib, 2), C["feather"], depth=0.3, tint=(0.22, 0.18, 0.3),
                outline=INK, ow=S(2.2), seed=seed + 3)
    # воротник и шарф
    scarf = [P(-34, 210), P(34, 212), P(26, 178), P(-28, 174)]
    shade_shape(cv, _smooth(scarf, 2), C["scarf"], depth=0.42, tint=(0.14, 0.14, 0.3),
                rim=(140, 180, 255), rim_amt=0.3, outline=INK, ow=S(2.6),
                seed=seed + 6)
    knot = [P(-10, 184), P(-32, 162), P(-46, 176), P(-26, 192)]
    shade_shape(cv, knot, C["scarf_sh"], depth=0.3, outline=INK, ow=S(2.2), seed=seed + 7)

    # ------------------------------------------------ дальняя рука (в бок)
    hand_far = P(-78, 176)
    _taper(cv, P(-52, 186), hand_far, S(15), S(11), C["coat"], s, ow=3.0,
           seed=seed + 8)
    shade_sphere(cv, hand_far[0] + S(4), hand_far[1] - S(10), S(14), S(12),
                 C["glove"], outline=INK, ow=S(2.6), gloss=0.5, seed=seed + 9)

    # ------------------------------------------------ голова
    def PH(lx, ly):
        px, py = P(lx, ly)
        return px + hx * s * facing, py - hy * s

    hc = (4, 268)
    hcx, hcy = PH(*hc)

    # хохолок
    for k in (0, 1):
        a = 2.55 + k * 0.3 + 0.06 * math.sin(tail_wag + k)
        t0 = PH(-62, 292)
        t1 = (t0[0] + math.cos(a) * 44 * s * facing, t0[1] - math.sin(a) * 44 * s)
        shade_shape(cv, [t0, t1, PH(-70, 280)], C["feather"], depth=0.3,
                    outline=INK, ow=S(2.6), seed=seed + 10 + k)

    shade_sphere(cv, hcx, hcy, S(76), S(70), C["feather"], outline=INK, ow=S(3.8),
                 gloss=0.3, rim=(255, 255, 255), rim_amt=0.3, seed=seed + 11)
    cheek = PH(26, 250)
    shade_ellipse(cv, cheek[0], cheek[1], S(44), S(36), (232, 226, 232),
                  depth=0.2, outline=None, blur=5.0, seed=seed + 12)

    # ------------------------------------------------ клюв
    bx0, by0 = PH(54, 256)
    bl = 72 * s
    if beak == "open":
        low = [(bx0, by0 + 2 * s), (bx0 + bl * 0.5, by0 + 6 * s), (bx0 + bl * 0.9, by0 + 18 * s),
               (bx0 + bl * 0.42, by0 + 46 * s), (bx0, by0 + 36 * s)]
        shade_shape(cv, low, C["bill_sh"], depth=0.42, outline=INK, ow=S(3.2), seed=seed + 13)
        mouth = [(bx0 + 12 * s, by0 + 12 * s), (bx0 + bl * 0.48, by0 + 18 * s),
                 (bx0 + bl * 0.42, by0 + 34 * s), (bx0 + 10 * s, by0 + 28 * s)]
        shade_shape(cv, mouth, (96, 28, 46), depth=0.5, outline=INK, ow=S(1.8), seed=seed + 14)
        up = [(bx0, by0 - 18 * s), (bx0 + bl * 0.5, by0 - 30 * s), (bx0 + bl * 0.98, by0 - 6 * s),
              (bx0 + bl * 0.58, by0 + 4 * s), (bx0, by0 + 2 * s)]
        shade_shape(cv, up, C["bill"], depth=0.42, tint=(0.34, 0.16, 0.06),
                    rim=(255, 232, 170), rim_amt=0.4, outline=INK, ow=S(3.2), seed=seed + 15)
    else:
        up = [(bx0, by0 - 16 * s), (bx0 + bl * 0.5, by0 - 24 * s), (bx0 + bl, by0 - 2 * s),
              (bx0 + bl * 0.6, by0 + 12 * s), (bx0, by0 + 12 * s)]
        shade_shape(cv, up, C["bill"], depth=0.42, tint=(0.34, 0.16, 0.06),
                    rim=(255, 232, 170), rim_amt=0.4, outline=INK, ow=S(3.2), seed=seed + 13)
        low = [(bx0 + 4 * s, by0 + 10 * s), (bx0 + bl * 0.56, by0 + 18 * s),
               (bx0 + bl * 0.84, by0 + 10 * s), (bx0 + bl * 0.48, by0 + 4 * s)]
        shade_shape(cv, low, C["bill_sh"], depth=0.34, outline=INK, ow=S(2.4), seed=seed + 14)
        if beak == "smirk":
            cv.line([(bx0 + 10 * s, by0 + 3 * s), (bx0 + bl * 0.66, by0 + 6 * s)],
                    fill=INK, width=S(2.2))

    # ------------------------------------------------ глаза
    if s > 0.25:
        band = []
        for i in range(24):
            a = i * math.pi / 12
            band.append(PH(24 + math.cos(a) * 78, 300 + math.sin(a) * 30))
        shade_shape(cv, band, (146, 112, 202), depth=0.42, tint=(0.2, 0.14, 0.34),
                    rim=(214, 186, 255), rim_amt=0.3, outline=INK, ow=S(2.2),
                    alpha=0.95, seed=seed + 41)
        e1 = PH(2, 302)
        e2 = PH(46, 296)
        er = 28 * s
        if eyes == "closed" or blink > 0.55:
            for e in (e1, e2):
                cv.line([(e[0] - 15 * s, e[1]), (e[0] + 15 * s, e[1])],
                        fill=INK, width=S(3.6))
        else:
            eh = er * (1 - blink) * (1.15 if eyes == "wide" else 1.0)
            for k, e in enumerate((e1, e2)):
                shade_sphere(cv, e[0], e[1], er, eh, C["eye"], light=(-0.3, -0.85),
                             gloss=0.85, tint=(0.3, 0.3, 0.45), rim=(255, 255, 255),
                             rim_amt=0.2, outline=INK, ow=S(2.6), blur=1.2,
                             seed=seed + 20 + k)
                px = e[0] + (look + 0.8) * facing * 7 * s
                shade_sphere(cv, px, e[1] + 4 * s, 8.5 * s, 9 * s, C["pupil"],
                             light=(-0.5, -0.7), gloss=0.75, tint=(0.25, 0.25, 0.4),
                             rim=(110, 130, 210), rim_amt=0.3, outline=None, ow=0,
                             blur=0.8, seed=seed + 30 + k)
        for e in (e1, e2):
            y0 = e[1] - (36 * s - brow * 12 * s)
            shade_shape(cv, [(e[0] - 18 * s, y0 + brow * 12 * s + 3 * s),
                             (e[0] + 18 * s, y0 - brow * 8 * s - 2 * s),
                             (e[0] + 17 * s, y0 - brow * 8 * s + 3 * s),
                             (e[0] - 17 * s, y0 + brow * 12 * s + 7 * s)],
                        (54, 40, 66), depth=0.2, outline=INK, ow=S(1.6), seed=seed + 40)

    # ------------------------------------------------ шляпа
    if hat > 0.01:
        dy = (1 - hat) * 76
        bx, by = PH(4, 342)
        brimw, brimh = 152 * s, 26 * s
        brim = [(bx + math.cos(a) * brimw, by + math.sin(a) * brimh + dy)
                for a in [i * math.pi / 18 for i in range(36)]]
        shade_shape(cv, brim, C["hat"], light=LIGHT, depth=0.52, tint=(0.24, 0.22, 0.36),
                    rim=(255, 252, 255), rim_amt=0.45, outline=INK, ow=S(3.6),
                    seed=seed + 50)
        crown = [PH(-56, 342), PH(58, 342), PH(46, 402), PH(-26, 412), PH(-62, 394)]
        shade_shape(cv, _smooth([(p[0], p[1] + dy) for p in crown], 2), C["hat"],
                    depth=0.55, tint=(0.24, 0.22, 0.38), rim=(255, 252, 255),
                    rim_amt=0.45, outline=INK, ow=S(3.8), seed=seed + 51)
        band = [PH(-58, 342), PH(56, 342), PH(52, 360), PH(-60, 360)]
        shade_shape(cv, [(p[0], p[1] + dy) for p in band], C["band"], depth=0.3,
                    outline=INK, ow=S(2.2), seed=seed + 52)

    # ------------------------------------------------ лапы
    feet = feet or ((-8.0, 0.0), (40.0, 2.0))
    for i, (fx, fy) in enumerate(feet):
        _taper(cv, P(fx, 64), P(fx + 3, 18), S(11), S(9), C["foot"], s, ow=2.8,
               seed=seed + 60 + i)
        f = PH(fx - 28, fy + 22)
        foot = [(f[0], f[1]), (f[0] - 22 * s, f[1] - 12 * s), (f[0] + 4 * s, f[1] - 16 * s),
                (f[0] + 30 * s, f[1] - 14 * s), (f[0] + 44 * s, f[1] - 25 * s),
                (f[0] + 36 * s, f[1] - 2 * s), (f[0] + 6 * s, f[1] + 6 * s)]
        shade_shape(cv, foot, C["foot"], depth=0.44, tint=(0.3, 0.14, 0.06),
                    rim=(255, 220, 160), rim_amt=0.3, outline=INK, ow=S(3.0),
                    seed=seed + 62 + i)

    # ------------------------------------------------ ближняя рука
    angles = wings[0] if wings is not None else (1.0, 1.3, 1.2)
    _duck_arm(cv, P, S, (30, 176), angles, seed=seed + 70)


def _duck_arm(cv, P, S, root, angles, seed=1):
    ax, ay = root
    pts = [P(ax, ay)]
    for ang, L in zip(angles, (48, 42, 22)):
        ax, ay = ax + math.cos(ang) * L, ay - math.sin(ang) * L
        pts.append(P(ax, ay))
    for i in range(len(pts) - 1):
        w = S(16 - i * 2.4)
        _taper(cv, pts[i], pts[i + 1], w, w * 0.86, D["coat"], 1.0, ow=2.8,
               cap_sphere=False, seed=seed + i)
    cuff = pts[-2]
    shade_sphere(cv, cuff[0], cuff[1], S(13), S(12), D["coat_hi"],
                 outline=INK, ow=S(2.2), gloss=0.4, seed=seed + 4)
    for k in (-1, 0, 1):
        shade_sphere(cv, cuff[0] + k * S(7), cuff[1] - S(7), S(3.4), S(3.4),
                     D["gold"], outline=INK, ow=S(1.2), gloss=0.6, seed=seed + 5 + k)
    hand = pts[-1]
    shade_sphere(cv, hand[0], hand[1], S(15), S(13.5), D["glove"], outline=INK,
                 ow=S(2.6), gloss=0.6, rim=(255, 255, 255), rim_amt=0.3,
                 seed=seed + 8)
    ang = angles[-1]
    for k in (-1, 0, 1):
        fx = hand[0] + math.cos(ang + k * 0.4) * S(13)
        fy = hand[1] - math.sin(ang + k * 0.4) * S(13)
        shade_sphere(cv, fx, fy, S(6.5), S(6), D["glove"], outline=INK,
                     ow=S(1.6), gloss=0.6, seed=seed + 11 + k)


# ================================================================= БЭТМЕН
def draw_batman(cv, x, y, s=1.0, facing=1, lean=0.0, arms=(-0.35, -0.55), crouch=0.0,
                spread=1.0, cape_phase=0.0, cape_amp=0.35, head_tilt=0.0,
                eyes="glow", mouth="grit", blink=0.0, legs=(0.0, 0.0)):
    C = B
    seed = int(abs(x) * 0.29 + abs(y) * 0.13) % 400 + 5

    def P(lx, ly):
        lx, ly = rot(lx, ly, 0, 130, lean)
        return x + facing * s * lx, y - s * ly

    def S(v):
        return v * s

    hip = 150 - 26 * crouch
    sh = 320 - 34 * crouch
    neck = 342 - 34 * crouch
    headc = 404 - 34 * crouch

    # ------------------------------------------------ плащ
    fl = cape_amp * math.sin(cape_phase * 1.6)
    fl2 = cape_amp * math.sin(cape_phase * 1.6 + 1.2)
    pts = [P(56, sh + 6), P(-44, sh + 10), P(-118 - 26 * spread - 8 * fl, sh - 70),
           P(-164 - 40 * spread, 130), P(-176 - 34 * spread - 6 * fl2, 4)]
    n = 6
    for i in range(n):
        u = i / (n - 1)
        pts.append(P(-176 - 34 * spread + u * (352 + 60 * spread),
                     4 + 40 * abs(math.sin(u * math.pi * 2.1 + cape_phase * 0.6)) - 20 * fl))
    pts += [P(168 + 30 * spread, 38), P(140 + 24 * spread, sh - 26), P(56, sh + 4)]
    shade_shape(cv, pts, C["cape"], light=LIGHT, depth=0.55, tint=(0.12, 0.14, 0.3),
                rim=(150, 190, 255), rim_amt=0.62, rim_side=(1, -1),
                outline=INK, ow=S(3.8), seed=seed)
    if cape_amp > 0.05:
        hl = [P(20, sh - 8), P(-96 - 22 * spread, sh - 74), P(-128 - 18 * spread, 80),
              P(-54, 104), P(30, sh - 48)]
        shade_shape(cv, hl, C["cape_hi"], depth=0.24, outline=None, blur=6.0,
                    seed=seed + 1)

    # ------------------------------------------------ ноги
    for i, side in enumerate((-1, 1)):
        fx = side * 66 * spread + legs[i] * facing * 34
        kx = side * 56 * spread
        _taper(cv, P(kx, hip), P(fx, 46), S(30), S(23), C["suit"], s, ow=3.2,
               seed=seed + 4 + i)
        _taper(cv, P(fx, 46), P(fx, 14), S(24), S(22), C["boot"], s, ow=3.2,
               cap_sphere=False, seed=seed + 8 + i)
        boot = [P(fx - 26, 18), P(fx + 26, 20), P(fx + 32, 0), P(fx - 30, -2)]
        shade_shape(cv, boot, C["boot"], depth=0.44, tint=(0.1, 0.12, 0.26),
                    rim=(150, 175, 240), rim_amt=0.3, outline=INK, ow=S(3.2),
                    seed=seed + 12 + i)

    # ------------------------------------------------ торс: перевёрнутый треугольник
    torso = [P(-96, sh + 6), P(-70, sh - 22), P(0, sh - 34), P(70, sh - 22),
             P(96, sh + 6), P(78, 250), P(60, hip + 12), P(0, hip), P(-60, hip + 12),
             P(-78, 250)]
    shade_shape(cv, _smooth(torso, 2), C["suit"], depth=0.52, tint=(0.12, 0.14, 0.3),
                rim=(150, 180, 240), rim_amt=0.4, rim_side=(1, -1),
                outline=INK, ow=S(3.8), seed=seed + 2)
    # рельеф
    for r in range(3):
        for c in (-1, 1):
            cx = P(c * 28, 244 - r * 26)
            shade_ellipse(cv, cx[0], cx[1], S(21), S(13), shade(C["suit"], 0.1),
                          depth=0.6, rim=(170, 200, 255), rim_amt=0.22,
                          outline=None, blur=2.6, seed=seed + 20 + r * 2 + c)
    for c in (-1, 1):
        cx = P(c * 46, sh - 14)
        shade_ellipse(cv, cx[0], cx[1], S(30), S(18), shade(C["suit"], 0.07),
                      depth=0.6, rim=(180, 205, 255), rim_amt=0.26, outline=None,
                      blur=3.4, seed=seed + 30 + c)
    # эмблема
    ec = P(0, 262)
    shade_sphere(cv, ec[0], ec[1], S(34), S(25), C["emblem"], light=LIGHT,
                 gloss=0.45, tint=(0.3, 0.2, 0.1), rim=(255, 245, 200),
                 outline=INK, ow=S(2.8), seed=seed + 40)
    bw = 24 * s
    bat = [(ec[0] - bw, ec[1] - 3 * s), (ec[0] - bw * 0.5, ec[1] + 3 * s),
           (ec[0] - bw * 0.28, ec[1] - 8 * s), (ec[0], ec[1] + 7 * s),
           (ec[0] + bw * 0.28, ec[1] - 8 * s), (ec[0] + bw * 0.5, ec[1] + 3 * s),
           (ec[0] + bw, ec[1] - 3 * s), (ec[0] + bw * 0.4, ec[1] + 12 * s),
           (ec[0] - bw * 0.4, ec[1] + 12 * s)]
    shade_shape(cv, bat, (26, 24, 32), depth=0.25, outline=None, blur=1.2, seed=seed + 41)

    # ------------------------------------------------ пояс
    b0 = P(-78, hip + 26)
    b1 = P(78, hip + 4)
    belt_pts = [(b0[0], b0[1] - S(13)), (b1[0], b1[1] - S(13)),
                (b1[0], b1[1] + S(13)), (b0[0], b0[1] + S(13))]
    shade_shape(cv, belt_pts, C["belt"], depth=0.42, tint=(0.3, 0.2, 0.1),
                rim=(255, 240, 180), rim_amt=0.35, outline=INK, ow=S(2.8),
                seed=seed + 50)
    for i in range(5):
        u = 0.12 + i * 0.19
        shade_sphere(cv, lerp(b0[0], b1[0], u), lerp(b0[1], b1[1], u), S(7), S(7),
                     C["belt_dark"], outline=INK, ow=S(1.6), gloss=0.4,
                     seed=seed + 51 + i)

    # ------------------------------------------------ руки
    for i, ang in enumerate(arms):
        sx = -74 if i == 0 else 76
        pts = [P(sx, sh - 6)]
        ax, ay = sx, sh - 6
        for seg_i, (L, k) in enumerate(((66, 1.0), (58, 0.82))):
            a = ang * (k if seg_i else 1.0) + (0.34 if i else 0.0)
            ax, ay = ax + math.cos(a) * L, ay - math.sin(a) * L
            pts.append(P(ax, ay))
        for j in range(len(pts) - 1):
            _taper(cv, pts[j], pts[j + 1], S(21 - j * 3), S(18 - j * 3),
                   C["suit_sh"] if i == 0 else C["suit"], s, ow=3.0,
                   cap_sphere=False, seed=seed + 60 + i * 3 + j)
        gp = pts[-1]
        shade_sphere(cv, gp[0], gp[1], S(17), S(16), C["glove"], outline=INK,
                     ow=S(2.8), gloss=0.4, rim=(150, 190, 255), rim_amt=0.35,
                     seed=seed + 70 + i)

    # ------------------------------------------------ голова
    def PH(lx, ly):
        p = P(lx, ly)
        return rot(p[0], p[1], *P(0, neck), head_tilt)

    hx, hy = PH(0, headc)
    hr = 68 * s
    for side in (-1, 1):
        ear = [PH(side * 48, headc + 26), PH(side * 60, headc + 146),
               PH(side * 16, headc + 54)]
        shade_shape(cv, ear, C["cape"], depth=0.5, tint=(0.1, 0.12, 0.28),
                    rim=(140, 175, 240), rim_amt=0.4, rim_side=(side, -1),
                    outline=INK, ow=S(3.4), seed=seed + 80 + side)
    hood = [PH(-62, headc - 16), PH(-58, headc + 30), PH(-26, headc + 58),
            PH(0, headc + 96), PH(26, headc + 58), PH(60, headc + 30),
            PH(64, headc - 18), PH(32, headc - 56), PH(0, headc - 64),
            PH(-32, headc - 56)]
    shade_shape(cv, _smooth(hood, 2), C["suit_sh"], depth=0.55,
                tint=(0.1, 0.12, 0.28), rim=(160, 190, 245), rim_amt=0.42,
                rim_side=(1, -1), outline=INK, ow=S(3.8), seed=seed + 85)
    # лицо
    jaw = [PH(-30, headc - 4), PH(-24, headc - 40), PH(0, headc - 50),
           PH(26, headc - 40), PH(30, headc - 6), PH(18, headc - 26),
           PH(0, headc - 22), PH(-20, headc - 26)]
    shade_shape(cv, jaw, C["skin"], depth=0.4, tint=(0.3, 0.2, 0.24),
                rim=(255, 220, 200), rim_amt=0.25, outline=INK, ow=S(2.8),
                seed=seed + 90)
    mask_sh = [PH(-34, headc - 2), PH(-30, headc - 18), PH(-10, headc - 24),
               PH(0, headc - 12), PH(12, headc - 24), PH(30, headc - 18),
               PH(34, headc - 2), PH(24, headc - 34), PH(-26, headc - 34)]
    shade_shape(cv, mask_sh, C["suit_sh"], depth=0.3, outline=None, blur=3.5,
                seed=seed + 91)
    # глаза
    for side, e in ((-1, -32), (1, 28)):
        ec = PH(e, headc + 12)
        ang = 0.18 * side
        if eyes == "closed" or blink > 0.5:
            cv.line([rot(ec[0] - 20 * s, ec[1], ec[0], ec[1], ang),
                     rot(ec[0] + 20 * s, ec[1], ec[0], ec[1], ang)],
                    fill=(230, 244, 255), width=S(4.2))
        else:
            ep = [rot(ec[0] - 22 * s, ec[1] - 3 * s, ec[0], ec[1], ang),
                  rot(ec[0] + 20 * s, ec[1] + 6 * s, ec[0], ec[1], ang),
                  rot(ec[0] + 18 * s, ec[1] - 8 * s, ec[0], ec[1], ang),
                  rot(ec[0] - 16 * s, ec[1] - 12 * s, ec[0], ec[1], ang)]
            glow = [(ec[0] + (x - ec[0]) * 1.12, ec[1] + (y - ec[1]) * 1.22) for x, y in ep]
            shade_shape(cv, glow, (140, 200, 255), depth=0.05, outline=None,
                        blur=2.4, alpha=0.6, seed=seed + 92 + side)
            shade_shape(cv, ep, (245, 252, 255), depth=0.2, outline=None,
                        blur=1.0, seed=seed + 94 + side)
    # рот
    mc = PH(2, headc - 44)
    if mouth == "grit":
        cv.line([(mc[0] - 14 * s, mc[1] + 1 * s), (mc[0] + 12 * s, mc[1] - 1 * s)],
                fill=(76, 42, 46), width=S(2.6))
        cv.line([(mc[0] - 12 * s, mc[1] + 4 * s), (mc[0] + 8 * s, mc[1] + 3 * s)],
                fill=(120, 78, 74), width=S(1.6))
    elif mouth in ("frown", "smile"):
        d = -1 if mouth == "smile" else 1
        cv.line([PH(-16, headc - 44), PH(2, headc - 44 + d * 8), PH(20, headc - 44)],
                fill=(96, 50, 52), width=S(3.4))
    elif mouth == "open":
        shade_shape(cv, [(mc[0] - 14 * s, mc[1] - 7 * s), (mc[0] + 14 * s, mc[1] - 5 * s),
                         (mc[0] + 10 * s, mc[1] + 10 * s), (mc[0] - 10 * s, mc[1] + 8 * s)],
                    (74, 28, 38), depth=0.4, outline=INK, ow=S(1.8), seed=seed + 101)
