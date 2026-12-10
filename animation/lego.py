"""Персонажи в стиле LEGO: минифигурки из «пластика».

Пластик: жёсткие грани, блик сверху-слева, тонкая светлая кромка (бевел),
студы на торсе и голове, C-образные руки, плоский плащ-«лист».
"""
import math

from engine import clamp, lerp, rot, shade
from paint import shade_ellipse, shade_shape

INK = (34, 26, 40)
LIGHT = (-0.62, -0.78)

# ------------------------------------------------------------------ палитры
D = dict(
    plastic=(250, 247, 240),
    bill=(250, 166, 42), bill_sh=(196, 104, 18),
    foot=(246, 158, 36),
    hat=(196, 192, 208), hat_sh=(120, 116, 138), band=(44, 40, 56),
    coat=(122, 84, 190), coat_hi=(158, 122, 222), coat_sh=(74, 44, 126),
    cape=(190, 40, 66), cape_sh=(120, 22, 44),
    scarf=(46, 88, 158),
    glove=(255, 255, 253),
    gold=(250, 204, 84), gold_sh=(172, 124, 26),
    eye=(255, 255, 255), pupil=(30, 32, 54),
)

B = dict(
    suit=(58, 64, 92), suit_sh=(30, 32, 48),
    cape=(24, 26, 40), cape_sh=(12, 12, 22),
    skin=(236, 198, 168),
    belt=(244, 198, 66), belt_sh=(176, 128, 28),
    emblem=(250, 206, 62),
    glove=(40, 70, 130), boot=(26, 28, 42),
)


# ------------------------------------------------------------- пластик
def _poly_round(pts, steps=2):
    """Углы с фаской (LEGO любит скруглённые грани)."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1 = pts[(i - 1) % n], pts[i]
        p2 = pts[(i + 1) % n]
        v1 = (p0[0] - p1[0], p0[1] - p1[1])
        v2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1 = math.hypot(*v1) or 1
        l2 = math.hypot(*v2) or 1
        c = 0.16
        a = (p1[0] + v1[0] / l1 * l1 * c, p1[1] + v1[1] / l1 * l1 * c)
        b = (p1[0] + v2[0] / l2 * l2 * c, p1[1] + v2[1] / l2 * l2 * c)
        out.append(a)
        out.append((a[0] * 0.4 + p1[0] * 0.6 + (b[0] - a[0]) * 0.1,
                    a[1] * 0.4 + p1[1] * 0.6 + (b[1] - a[1]) * 0.1))
        out.append((a[0] * 0.5 + b[0] * 0.5, a[1] * 0.5 + b[1] * 0.5))
        out.append((b[0] * 0.75 + p1[0] * 0.25, b[1] * 0.75 + p1[1] * 0.25))
        out.append(b)
    return out


def print_shape(cv, pts, color, outline=None, ow=0.0, seed=1, alpha=1.0):
    """Плоская печать на детали (без объёма)."""
    if outline is not None and ow > 0:
        cv.poly(pts, outline=outline, width=ow)
    cv.poly(pts, fill=color)


def plastic(cv, pts, color, s=1.0, depth=0.3, gloss=0.55, bevel=True,
            outline=INK, ow=3.2, seed=1, alpha=1.0, tint=None, shine=False):
    """Деталь из пластика: объём + блик + светлая кромка."""
    if len(pts) < 3:
        return
    shade_shape(cv, pts, color, light=LIGHT, depth=depth,
                tint=tint or (0.22, 0.2, 0.34), noise=0.0,
                rim=shade(color, 0.55), rim_amt=0.4, rim_side=(-1, -1),
                outline=outline, ow=ow * s, alpha=alpha, seed=seed, blur=2.0)
    if shine and depth > 0:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        w = max(xs) - min(xs)
        h = max(ys) - min(ys)
        if w > 40 and h > 40:
            for k in (0, 1):
                a = (min(xs) + w * (0.16 + k * 0.06), min(ys) + h * (0.10 + k * 0.05))
                b = (min(xs) + w * (0.62 + k * 0.05), min(ys) + h * (0.03 + k * 0.04))
                cv.line([a, b], fill=shade(color, gloss) + (110,),
                        width=max(1.0, 3.0 * s))
    if bevel:
        # тёмная кромка снизу-справа
        shade_shape(cv, pts, shade(color, -0.35), depth=0.9, noise=0.0,
                    tint=(0.1, 0.1, 0.2), outline=None, ow=0, alpha=alpha,
                    blur=1.0, seed=seed + 2) if False else None


def stud(cv, cx, cy, r, color, s=1.0, seed=1, alpha=1.0):
    """Стод (пупырышек) сверху."""
    if r < 1.2:
        return
    shade_ellipse(cv, cx, cy, r, r * 0.92, shade(color, -0.16), depth=0.22,
                  noise=0.0, outline=INK, ow=max(1.0, 1.6 * s), blur=1.2,
                  seed=seed, alpha=alpha)
    shade_ellipse(cv, cx, cy - r * 0.06, r * 0.78, r * 0.72, color, depth=0.16,
                  noise=0.0, outline=None, blur=1.2, seed=seed + 1, alpha=alpha)
    shade_ellipse(cv, cx - r * 0.28, cy - r * 0.3, r * 0.34, r * 0.26,
                  shade(color, 0.55), depth=0.1, noise=0.0, outline=None,
                  blur=1.4, seed=seed + 2, alpha=alpha)


def brick(cv, x0, y0, x1, y1, color, s=1.0, studs=0, depth=0.3, seed=1,
          alpha=1.0, outline=INK, ow=3.2, shine=True):
    """Прямоугольная пластина со студами сверху."""
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    plastic(cv, pts, color, s=s, depth=depth, seed=seed, alpha=alpha,
            outline=outline, ow=ow, shine=shine)
    if studs:
        for i in range(studs):
            u = (i + 0.5) / studs
            stud(cv, lerp(x0, x1, u), y0 - 4 * s, (x1 - x0) / studs * 0.3, color,
                 s=s, seed=seed + 10 + i, alpha=alpha)


def cyl(cv, a, b, w, color, s=1.0, seed=1, alpha=1.0, caps=True, depth=0.3):
    """Цилиндр (рука/нога) между точками."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    pts = [(ax + nx * w, ay + ny * w), (bx + nx * w, by + ny * w),
           (bx - nx * w, by - ny * w), (ax - nx * w, ay - ny * w)]
    plastic(cv, pts, color, s=s, depth=depth, seed=seed, alpha=alpha, ow=2.8)
    if caps:
        shade_ellipse(cv, ax, ay, w, w, color, depth=0.34, noise=0.0,
                      outline=INK, ow=2.6, blur=1.6, seed=seed + 1, alpha=alpha)
        shade_ellipse(cv, bx, by, w, w, color, depth=0.34, noise=0.0,
                      outline=INK, ow=2.6, blur=1.6, seed=seed + 2, alpha=alpha)


def hand(cv, x, y, r, color, s=1.0, ang=0.0, seed=1, alpha=1.0):
    """C-образная рука минифигурки."""
    shade_ellipse(cv, x, y, r, r, color, depth=0.3, noise=0.0, outline=INK,
                  ow=2.6, blur=1.6, seed=seed, alpha=alpha)
    # вырез
    ox = x + math.cos(ang) * r * 0.45
    oy = y - math.sin(ang) * r * 0.45
    hole = (10, 10, 20)
    shade_ellipse(cv, ox, oy, r * 0.42, r * 0.42, hole, depth=0.5, noise=0.0,
                  outline=None, blur=1.2, seed=seed + 2, alpha=alpha)


# ================================================================= ЧЁРНЫЙ ПЛАЩ
def draw_duck(cv, x, y, s=1.0, facing=1, lean=0.0, head=(0.0, 0.0), blink=0.0,
              eyes="open", beak="closed", brow=0.0, hat=1.0, wings=None,
              feet=None, cape_phase=0.0, cape_amp=0.5, cape_alpha=1.0,
              tail_wag=0.0, alpha=1.0, look=0.0):
    C = D
    hx, hy = head
    seed = int(abs(x) * 0.31 + abs(y) * 0.17) % 400 + 3

    def P(lx, ly):
        lx, ly = rot(lx, ly, 0, 120, lean)
        return x + facing * s * lx, y - s * ly

    def S(v):
        return v * s

    # ---------------- плащ (плоский «лист» из пластика)
    if cape_alpha > 0.01:
        fl = cape_amp * math.sin(cape_phase)
        pts = [P(46, 190), P(-38, 192), P(-86 - 8 * fl, 96), P(-98 - 10 * fl, 14),
               P(-34, 6), P(46, 10), P(84, 96)]
        plastic(cv, pts, C["cape"], s=s, depth=0.34, gloss=0.45, seed=seed,
                alpha=cape_alpha, ow=3.4)
        inner = [P(40, 178), P(-30, 180), P(-70, 100), P(-32, 96), P(44, 150)]
        plastic(cv, inner, C["cape_sh"], s=s, depth=0.28, gloss=0.2,
                seed=seed + 1, alpha=cape_alpha * 0.9, ow=2.2, shine=False)

    # ---------------- ноги + лапы
    feet = feet or ((-1.0, 0.0), (1.0, 0.0))
    for i, side in enumerate((-1, 1)):
        lx = side * 20
        brick(cv, *[P(lx - 17, 92)[0], P(lx - 17, 92)[1], P(lx + 17, 40)[0], P(lx + 17, 40)[1]],
              C["plastic"], s=s, depth=0.3, seed=seed + 10 + i, ow=2.8)
        # оранжевая лапа-«тапок»
        f = feet[i][0] * facing
        fx = lx + i * 2
        foot = [P(fx - 24, 16), P(fx + 22, 16), P(fx + 26, 2), P(fx - 26, 2)]
        plastic(cv, foot, C["foot"], s=s, depth=0.34, gloss=0.5,
                seed=seed + 20 + i, ow=2.8)

    # ---------------- бёдра
    hips = [P(-34, 96), P(34, 96), P(34, 74), P(-34, 74)]
    plastic(cv, hips, C["coat_sh"], s=s, depth=0.3, seed=seed + 30, ow=3.0)

    # ---------------- торс (трапеция)
    torso = [P(-40, 76), P(40, 76), P(28, 180), P(-28, 180)]
    plastic(cv, torso, C["coat"], s=s, depth=0.34, gloss=0.5, seed=seed + 31, ow=3.4)
    # печать: лацкан и пуговицы
    lap = [P(-2, 172), P(22, 170), P(18, 98), P(-2, 98)]
    print_shape(cv, lap, C["coat_hi"], outline=INK, ow=S(1.6), seed=seed + 32)
    for by in (152, 128, 104):
        p = P(8, by)
        shade_ellipse(cv, p[0], p[1], S(6), S(6), C["gold"], depth=0.18,
                      noise=0.0, outline=INK, ow=S(1.2), blur=0.8, seed=seed + int(by))
    # синий шарф-печать у шеи
    scarf = [P(-26, 172), P(26, 172), P(22, 150), P(-22, 150)]
    plastic(cv, scarf, C["scarf"], s=s, depth=0.24, seed=seed + 33, ow=2.2, shine=False)

    # ---------------- голова-цилиндр
    hcx, hcy = P(0, 246)
    hcx += hx * s * facing
    hcy -= hy * s
    hr = S(52)
    head_pts = []
    for i in range(28):
        a = i * math.pi / 14
        head_pts.append((hcx + math.cos(a) * hr, hcy + math.sin(a) * hr * 1.02))
    plastic(cv, head_pts, C["plastic"], s=s, depth=0.3, gloss=0.4, seed=seed + 40, ow=3.4)
    # стод на макушке
    stud(cv, hcx, hcy - hr * 0.95, hr * 0.42, C["plastic"], s=s, seed=seed + 41)

    # ---------------- клюв
    b0 = (hcx + facing * hr * 0.5, hcy + S(12))
    bill = [(b0[0], b0[1] - S(16)), (b0[0] + facing * S(56), b0[1] - S(10)),
            (b0[0] + facing * S(62), b0[1] + S(6)), (b0[0], b0[1] + S(16))]
    plastic(cv, bill, C["bill"], s=s, depth=0.36, gloss=0.5, seed=seed + 50, ow=3.0)
    if beak == "open":
        mouth = [(b0[0] + facing * S(10), b0[1] + S(4)),
                 (b0[0] + facing * S(44), b0[1] + S(2)),
                 (b0[0] + facing * S(36), b0[1] + S(18)),
                 (b0[0] + facing * S(10), b0[1] + S(16))]
        shade_shape(cv, mouth, (92, 26, 44), depth=0.5, noise=0.0, outline=INK,
                    ow=S(2.2), seed=seed + 51)

    # ---------------- глаза (печать на голове)
    if s > 0.25:
        band = []
        for i in range(22):
            a = i * math.pi / 11
            band.append((hcx + math.cos(a) * S(46), hcy - S(20) + math.sin(a) * S(22)))
        print_shape(cv, band, (146, 112, 202), outline=INK, ow=S(1.6), seed=seed + 55)
        e1 = (hcx + facing * S(-4), hcy - S(22))
        e2 = (hcx + facing * S(30), hcy - S(22))
        er = S(18)
        for k, e in enumerate((e1, e2)):
            if eyes == "closed" or blink > 0.55:
                cv.line([(e[0] - er, e[1]), (e[0] + er, e[1])], fill=INK,
                        width=max(1.0, 3.4 * s))
                continue
            eh = er * (1 - blink) * (1.1 if eyes == "wide" else 1.0)
            shade_ellipse(cv, e[0], e[1], er, eh, C["eye"], depth=0.14, noise=0.0,
                          outline=INK, ow=2.0 * s, blur=1.0, seed=seed + 60 + k)
            px = e[0] + (look + 0.7) * facing * S(5)
            shade_ellipse(cv, px, e[1] + S(2), S(7), S(7.5), C["pupil"],
                          depth=0.2, noise=0.0, outline=None, blur=0.8,
                          seed=seed + 62 + k)
        # брови — печать
        for e in (e1, e2):
            y0 = e[1] - S(22 - brow * 6)
            cv.line([(e[0] - S(12), y0 + brow * S(6)), (e[0] + S(12), y0 - brow * S(4))],
                    fill=(58, 44, 70), width=max(1.0, 3.0 * s))

    # ---------------- шляпа федеральный «штиль»
    if hat > 0.01:
        dy = (1 - hat) * S(70)
        brim_y = hcy - hr * 0.86 + dy
        # поля — сплюснутый эллипс со стодом-макушкой
        shade_ellipse(cv, hcx, brim_y, S(92), S(20), C["hat"], depth=0.4,
                      noise=0.0, rim=shade(C["hat"], 0.5), rim_amt=0.5, outline=INK,
                      ow=3.2 * s, blur=2.0, seed=seed + 70)
        shade_ellipse(cv, hcx, brim_y - S(3), S(86), S(15), shade(C["hat"], 0.22),
                      depth=0.16, noise=0.0, outline=None, blur=3.0,
                      seed=seed + 71)
        # тулья
        crown = [(hcx - S(40), brim_y), (hcx + S(40), brim_y),
                 (hcx + S(34), brim_y - S(46)), (hcx - S(34), brim_y - S(46))]
        plastic(cv, crown, C["hat"], s=s, depth=0.36, gloss=0.5, seed=seed + 72, ow=3.0)
        band = [(hcx - S(42), brim_y), (hcx + S(42), brim_y),
                (hcx + S(40), brim_y - S(14)), (hcx - S(40), brim_y - S(14))]
        plastic(cv, band, C["band"], s=s, depth=0.22, seed=seed + 73, ow=2.2, shine=False)

    # ---------------- руки (минифигурка: плечо → локоть → C-кисть)
    a0 = wings[0][0] if wings is not None else 0.5
    # 0 = вниз, + = вперёд; выше горизонтали не поднимаем (кисть не лезет на лицо)
    a0 = max(-1.15, min(1.35, a0))
    a1 = max(-1.25, min(1.35, a0 + 0.45))
    a2 = a1
    if a0 > 0.25:
        for k, pt in enumerate((P(-24, 150), P(-6, 138), P(8, 126))):
            shade_ellipse(cv, pt[0], pt[1], S(16 - k * 3), S(11 - k * 2),
                          (20, 12, 30), depth=0.2, noise=0.0, outline=None,
                          blur=5.0, alpha=0.45, seed=seed + 95 + k)
    sx, sy = -44, 150
    ex = sx + math.sin(a0) * 28
    ey = sy - math.cos(a0) * 28
    wx = ex + math.sin(a1) * 26
    wy = ey - math.cos(a1) * 26
    pts = [P(sx, sy), P(ex, ey), P(wx, wy)]
    cyl(cv, pts[0], pts[1], S(13), C["coat"], s=s, seed=seed + 80, caps=False)
    cyl(cv, pts[1], pts[2], S(11), C["coat"], s=s, seed=seed + 82, caps=False)
    # шарнир локтя
    shade_ellipse(cv, pts[1][0], pts[1][1], S(9), S(9), C["coat_hi"], depth=0.3,
                  noise=0.0, outline=INK, ow=S(1.8), blur=1.0, seed=seed + 84)
    hand(cv, pts[2][0], pts[2][1], S(14), C["glove"], s=s, ang=a2, seed=seed + 90)


# ================================================================= БЭТМЕН
def draw_batman(cv, x, y, s=1.0, facing=1, lean=0.0, arms=(0.3, 0.25), crouch=0.0,
                spread=1.0, cape_phase=0.0, cape_amp=0.35, head_tilt=0.0,
                eyes="glow", mouth="grit", blink=0.0, legs=(0.0, 0.0)):
    C = B
    seed = int(abs(x) * 0.23 + abs(y) * 0.19) % 400 + 11

    def P(lx, ly):
        lx, ly = rot(lx, ly, 0, 130, lean)
        return x + facing * s * lx, y - s * ly

    def S(v):
        return v * s

    # ---------------- плащ
    fl = cape_amp * math.sin(cape_phase * 1.5)
    pts = [P(48, 216), P(-42, 220), P(-94 - 8 * spread - 6 * fl, 130),
           P(-108 - 14 * spread, 8), P(-36, 2), P(52, 6), P(92, 120)]
    plastic(cv, pts, C["cape"], s=s, depth=0.42, gloss=0.3, seed=seed, ow=3.4)
    inner = [P(40, 206), P(-30, 208), P(-70, 128), P(-30, 124), P(44, 180)]
    plastic(cv, inner, C["cape_sh"], s=s, depth=0.3, gloss=0.15, seed=seed + 1,
            ow=2.2, shine=False)

    # ---------------- ноги
    for i, side in enumerate((-1, 1)):
        lx = side * 22 + legs[i] * facing * 10
        brick(cv, *[P(lx - 18, 104)[0], P(lx - 18, 104)[1], P(lx + 18, 34)[0], P(lx + 18, 34)[1]],
              C["suit_sh"], s=s, depth=0.3, seed=seed + 10 + i, ow=2.8)
        boot = [P(lx - 22, 30), P(lx + 22, 30), P(lx + 26, 2), P(lx - 24, 2)]
        plastic(cv, boot, C["boot"], s=s, depth=0.32, seed=seed + 20 + i, ow=2.8)

    # ---------------- бёдра и торс
    hips = [P(-36, 108), P(36, 108), P(36, 86), P(-36, 86)]
    plastic(cv, hips, C["suit_sh"], s=s, depth=0.3, seed=seed + 30, ow=3.0)
    torso = [P(-48, 88), P(48, 88), P(36, 208), P(-36, 208)]
    plastic(cv, torso, C["suit"], s=s, depth=0.36, gloss=0.45, seed=seed + 31, ow=3.4)
    # пояс
    belt = [P(-46, 106), P(46, 106), P(45, 88), P(-45, 88)]
    print_shape(cv, belt, C["belt"], outline=INK, ow=S(2.0), seed=seed + 32)
    for i in range(4):
        p = P(-26 + i * 17, 97)
        shade_ellipse(cv, p[0], p[1], S(5), S(5), C["belt_sh"], depth=0.18,
                      noise=0.0, outline=INK, ow=S(1.0), blur=0.6, seed=seed + 33 + i)
    # эмблема-печать
    ec = P(0, 176)
    shade_ellipse(cv, ec[0], ec[1], S(20), S(16), C["emblem"], depth=0.2,
                  noise=0.0, outline=INK, ow=2.2 * s, blur=1.0, seed=seed + 40)
    bw = S(13)
    bat = [(ec[0] - bw, ec[1] - S(2)), (ec[0] - bw * 0.5, ec[1] + S(2)),
           (ec[0] - bw * 0.26, ec[1] - S(5)), (ec[0], ec[1] + S(4)),
           (ec[0] + bw * 0.26, ec[1] - S(5)), (ec[0] + bw * 0.5, ec[1] + S(2)),
           (ec[0] + bw, ec[1] - S(2)), (ec[0] + bw * 0.4, ec[1] + S(8)),
           (ec[0] - bw * 0.4, ec[1] + S(8))]
    shade_shape(cv, bat, (26, 24, 32), depth=0.2, noise=0.0, outline=None,
                blur=1.0, seed=seed + 41)
    # «молнии» на груди
    for side in (-1, 1):
        cv.line([P(side * 30, 200), P(side * 18, 150)], fill=shade(C["suit"], 0.22),
                width=max(1.0, 3 * s))

    # ---------------- голова-цилиндр с капюшоном
    hcx, hcy = P(0, 262)
    head_tilt_local = head_tilt
    hr = S(48)
    # уши
    for side in (-1, 1):
        ear = [(hcx + side * S(26), hcy - hr * 0.55),
               (hcx + side * S(40), hcy - hr * 1.95),
               (hcx + side * S(8), hcy - hr * 0.95)]
        plastic(cv, ear, C["suit_sh"], s=s, depth=0.34, seed=seed + 50 + side, ow=2.6)
    head_pts = []
    for i in range(28):
        a = i * math.pi / 14
        head_pts.append((hcx + math.cos(a) * hr, hcy + math.sin(a) * hr))
    plastic(cv, head_pts, C["suit_sh"], s=s, depth=0.34, gloss=0.4,
            seed=seed + 52, ow=3.2)
    # подбородок
    jaw = [(hcx - S(24), hcy + S(6)), (hcx + S(24), hcy + S(6)),
           (hcx + S(20), hcy + S(30)), (hcx - S(20), hcy + S(30))]
    plastic(cv, jaw, C["skin"], s=s, depth=0.28, seed=seed + 54, ow=2.2, shine=False)
    # глаза
    for side, ex in ((-1, -16), (1, 15)):
        e = (hcx + facing * S(ex), hcy - S(6))
        if eyes == "closed" or blink > 0.5:
            cv.line([(e[0] - S(11), e[1]), (e[0] + S(11), e[1])],
                    fill=(225, 240, 255), width=max(1.0, 3.4 * s))
        else:
            ep = [(e[0] - S(12), e[1] - S(2)), (e[0] + S(11), e[1] + S(3)),
                  (e[0] + S(10), e[1] - S(5)), (e[0] - S(9), e[1] - S(7))]
            shade_shape(cv, ep, (240, 250, 255), depth=0.12, noise=0.0,
                        outline=None, blur=0.8, seed=seed + 60 + side)
    # рот
    if mouth == "grit":
        cv.line([(hcx - S(9), hcy + S(20)), (hcx + S(9), hcy + S(19))],
                fill=(72, 40, 44), width=max(1.0, 2.4 * s))
    elif mouth in ("smile", "frown"):
        d = 1 if mouth == "smile" else -1
        cv.line([(hcx - S(9), hcy + S(19)), (hcx, hcy + S(19) + d * S(4)),
                 (hcx + S(9), hcy + S(19))], fill=(88, 46, 48), width=max(1.0, 2.4 * s))
    elif mouth == "open":
        shade_ellipse(cv, hcx, hcy + S(21), S(9), S(6), (74, 28, 38), depth=0.4,
                      noise=0.0, outline=INK, ow=1.6 * s, blur=0.8, seed=seed + 65)

    # ---------------- руки
    for i, ang in enumerate(arms):
        sx = -48 if i == 0 else 48
        sy = 192
        a0 = max(-1.15, min(1.35, ang))
        a1 = max(-1.25, min(1.45, a0 + 0.45))
        ex = sx + math.sin(a0) * 26
        ey = sy - math.cos(a0) * 26
        wx = ex + math.sin(a1) * 30
        wy = ey - math.cos(a1) * 30
        pts = [P(sx, sy), P(ex, ey), P(wx, wy)]
        if a0 > 0.25:
            for k, pt in enumerate((P(-26, 176), P(-8, 162), P(8, 148))):
                shade_ellipse(cv, pt[0], pt[1], S(15 - k * 3), S(10 - k * 2),
                              (8, 8, 16), depth=0.2, noise=0.0, outline=None,
                              blur=5.0, alpha=0.5, seed=seed + 96 + k)
        col = C["suit_sh"] if i == 0 else C["suit"]
        cyl(cv, pts[0], pts[1], S(13), col, s=s, seed=seed + 70 + i * 4, caps=False)
        cyl(cv, pts[1], pts[2], S(11), col, s=s, seed=seed + 72 + i * 4, caps=False)
        shade_ellipse(cv, pts[1][0], pts[1][1], S(9), S(9),
                      shade(col, 0.12), depth=0.3, noise=0.0, outline=INK,
                      ow=S(1.8), blur=1.0, seed=seed + 74 + i * 4)
        hand(cv, pts[2][0], pts[2][1], S(11), C["glove"], s=s,
             ang=math.pi / 2 - a1, seed=seed + 80 + i)
