"""Персонажи: Чёрный Плащ (утка-супергерой) и Бэтмен. Векторная мультяшная рисовка."""
import math

from engine import (SS, Canvas, clamp, mix, rot, shade, star_pts, ease_in_out, lerp)

INK = (26, 22, 36)

DUCK = dict(
    body=(248, 243, 231),
    belly=(255, 252, 244),
    bill=(255, 168, 48),
    bill_dark=(226, 128, 28),
    feet=(255, 148, 36),
    hat=(92, 46, 156),
    hat_dark=(64, 30, 116),
    shirt=(120, 88, 196),
    mask=(176, 156, 226),
    cape=(74, 34, 132),
    cape_in=(150, 62, 176),
    feather=(255, 214, 72),
    glove=(255, 255, 255),
)


def _wing(cv, P, S, pts_root, angles, lens, w0, w1, fill, ink, glove=None, dirf=1):
    """Крыло-рука из сегментов с сужением + перчатка на конце."""
    ax, ay = pts_root
    pts = [P(ax, ay)]
    for ang, L in zip(angles, lens):
        ax, ay = ax + math.cos(ang) * L, ay - math.sin(ang) * L
        pts.append(P(ax, ay))
    n = len(pts)
    for i in range(n - 1):
        u = i / max(1, n - 2)
        cv.line([pts[i], pts[i + 1]], fill=ink, width=S(lerp(w0, w1, u) + 8))
    for i in range(n - 1):
        u = i / max(1, n - 2)
        cv.line([pts[i], pts[i + 1]], fill=fill, width=S(lerp(w0, w1, u)))
    # перья-обшлаг
    tip = pts[-1]
    ang = angles[-1]
    for k in (-1, 0, 1):
        a = ang + 2.6 + k * 0.5
        cv.line([tip, (tip[0] + math.cos(a) * 26 * dirf, tip[1] - math.sin(a) * 26)],
                fill=ink, width=S(12))
        cv.line([tip, (tip[0] + math.cos(a) * 26 * dirf, tip[1] - math.sin(a) * 26)],
                fill=fill, width=S(8))
    if glove:
        cv.circle(tip[0], tip[1], 19 * S(1), fill=glove, outline=ink, width=S(3.4))
        fx, fy = tip[0] + math.cos(ang) * 20 * dirf, tip[1] - math.sin(ang) * 20
        cv.ellipse(fx, fy, 15 * S(1), 11 * S(1), fill=glove, outline=ink, width=S(3.2))
    return tip


def draw_duck(cv, x, y, s=1.0, facing=1, lean=0.0, head=(0.0, 0.0), blink=0.0,
              eyes="open", beak="closed", brow=0.0, hat=1.0, wings=None,
              feet=None, cape_phase=0.0, cape_amp=0.5, cape_alpha=1.0,
              tail_wag=0.0, alpha=1.0, look=0.0):
    """Рисует утку. wings: ((s0,s1,s2),(s0,s1,s2)) углы в радианах, 0 = вниз."""
    C = DUCK
    ink = INK
    hx, hy = head

    def P(lx, ly):
        lx, ly = rot(lx, ly, 0, 120, lean)
        return x + facing * s * lx, y - s * ly

    def S(v):
        return max(1.0, v * s)

    # -------- плащ (позади)
    if cape_alpha > 0.01:
        fl = cape_amp * math.sin(cape_phase)
        fl2 = cape_amp * math.sin(cape_phase * 1.6 + 0.9)
        pts = [P(46, 258), P(-40, 264), P(-132 - 16 * fl, 176),
               P(-196 - 26 * fl2, 40)]
        for i in range(4):
            u = i / 3.0
            lx = -196 + u * 286
            ly = 30 + 44 * math.sin(cape_phase * 1.9 + i * 1.4) - 26 * u
            pts.append(P(lx, ly))
        pts.append(P(112, 52))
        pts.append(P(76, 190))
        a = int(255 * cape_alpha)
        cv.poly(pts, fill=(*C["cape"], a), outline=(*ink, a), width=S(4))
        inner = [P(34, 256), P(-104 - 10 * fl, 156), P(-146, 52), P(-56, 78), P(36, 170)]
        cv.poly(inner, fill=(*C["cape_in"], int(190 * cape_alpha)))

    # -------- тело
    body = [P(-58, 250), P(62, 250), P(100, 190), P(96, 96), P(60, 44), P(0, 34),
            P(-60, 46), P(-96, 100), P(-96, 186)]
    cv.poly(body, fill=C["body"], outline=ink, width=S(4.6))
    belly = [P(-4, 232), P(52, 216), P(74, 138), P(56, 52), P(0, 32), P(-50, 54),
             P(-66, 138), P(-42, 216)]
    cv.poly(belly, fill=C["belly"])
    for i in range(3):
        cv.line([P(-24 + i * 20, 200), P(-30 + i * 20, 172)], fill=shade(C["belly"], -0.12), width=S(3))
    # футболка
    shirt = [P(10, 250), P(70, 226), P(84, 150), P(58, 112), P(-4, 122), P(-22, 236)]
    cv.poly(shirt, fill=C["shirt"], outline=ink, width=S(3.6))
    collar = [P(6, 248), P(52, 250), P(46, 214), P(14, 210), P(-10, 230)]
    cv.poly(collar, fill=shade(C["shirt"], -0.16), outline=ink, width=S(3.2))
    em = P(30, 176)
    cv.circle(em[0], em[1], 26 * s, fill=C["feather"], outline=ink, width=S(3.2))
    cv.poly([(em[0] - 2 * s, em[1] - 16 * s), (em[0] + 10 * s, em[1] - 2 * s), (em[0] + 2 * s, em[1] + 1 * s),
             (em[0] + 9 * s, em[1] + 16 * s), (em[0] - 10 * s, em[1] - 3 * s), (em[0] - 2 * s, em[1] - 5 * s)],
            fill=(32, 28, 40))

    # -------- дальнее крыло
    if wings is not None:
        _wing(cv, P, S, (44, 222), wings[1], (64, 56, 40), 26, 18,
              shade(C["body"], -0.07), ink, glove=shade(C["glove"], -0.08), dirf=facing)

    # -------- голова
    def PH(lx, ly):
        px, py = P(lx, ly)
        return px + hx * s * facing, py - hy * s

    hc = (2, 344)
    hcx, hcy = PH(*hc)
    hrx, hry = 98 * s, 92 * s

    # перьевой хохолок на затылке
    for k in (0, 1):
        a = 2.35 + k * 0.30 + 0.07 * math.sin(tail_wag + k)
        t0 = PH(-78, 366)
        t1 = (t0[0] + math.cos(a) * 56 * s * facing, t0[1] - math.sin(a) * 56 * s)
        cv.poly([t0, t1, PH(-86, 350)], fill=C["body"], outline=ink, width=S(3.4))

    cv.ellipse(hcx, hcy, hrx, hry, fill=C["body"], outline=ink, width=S(4.8))
    cv.ellipse(hcx + 24 * s * facing, hcy + 12 * s, hrx * 0.64, hry * 0.6, fill=shade(C["body"], -0.045))

    # -------- клюв
    bx0, by0 = PH(62, 330)
    bl, bw = 100 * s, 40 * s
    if beak == "closed":
        bill = [(bx0, by0 - 14 * s), (bx0 + bl * 0.58, by0 - 24 * s), (bx0 + bl, by0 + 4 * s),
                (bx0 + bl * 0.56, by0 + 16 * s), (bx0, by0 + 22 * s)]
        cv.poly(bill, fill=C["bill"], outline=ink, width=S(4))
        cv.poly([(bx0 + 8, by0 + 2), (bx0 + bl * 0.52, by0 + 12 * s), (bx0 + bl * 0.92, by0 + 5 * s)],
                fill=C["bill_dark"])
    elif beak == "open":
        up = [(bx0, by0 - 16 * s), (bx0 + bl * 0.55, by0 - 34 * s), (bx0 + bl, by0 - 6 * s),
              (bx0 + bl * 0.5, by0 + 2 * s), (bx0, by0 + 0 * s)]
        low = [(bx0, by0 + 4 * s), (bx0 + bl * 0.5, by0 + 6 * s), (bx0 + bl * 0.88, by0 + 16 * s),
               (bx0 + bl * 0.42, by0 + 48 * s), (bx0, by0 + 38 * s)]
        cv.poly(low, fill=C["bill_dark"], outline=ink, width=S(4))
        cv.ellipse(bx0 + 24 * s, by0 + 22 * s, 13 * s, 8 * s, fill=(120, 40, 60))
        cv.poly(up, fill=C["bill"], outline=ink, width=S(4))
    elif beak == "smirk":
        bill = [(bx0, by0 - 14 * s), (bx0 + bl * 0.6, by0 - 26 * s), (bx0 + bl * 1.02, by0 + 2 * s),
                (bx0 + bl * 0.5, by0 + 10 * s), (bx0, by0 + 20 * s)]
        cv.poly(bill, fill=C["bill"], outline=ink, width=S(4))
        cv.line([(bx0 + 10 * s, by0 + 2), (bx0 + bl * 0.75, by0 + 8 * s)], fill=ink, width=S(3))

    # -------- глаза
    if s > 0.25:
        e1 = PH(12, 380)
        e2 = PH(62, 374)
        ex = 24 * s
        if eyes == "closed" or blink > 0.55:
            for e in (e1, e2):
                cv.line([(e[0] - 16 * s, e[1]), (e[0] + 16 * s, e[1])], fill=ink, width=S(4.6))
        else:
            eh = 30 * s * (1 - blink) * (1.3 if eyes == "wide" else 1.0)
            for e in (e1, e2):
                cv.ellipse(e[0], e[1], ex, eh, fill=(255, 255, 255), outline=ink, width=S(3.4))
                if eyes not in ("half",):
                    cv.circle(e[0] + (look + 1.0) * facing * 8 * s, e[1] + 3 * s, 10 * s, fill=ink)
                    cv.circle(e[0] + (look + 1.0) * facing * 8 * s - 3.4 * s, e[1] - 3 * s, 3.2 * s, fill=(255, 255, 255))
        # брови
        for e, d in ((e1, -1), (e2, 1)):
            y0 = e[1] - (the_brow := (34 * s - brow * 10 * s))
            cv.line([(e[0] - 18 * s, y0 + brow * 12 * s), (e[0] + 18 * s, y0 - brow * 6 * s)],
                    fill=ink, width=S(6.5))

    # -------- шляпа
    if hat > 0.01:
        hh = hat
        dy = (1 - hh) * 80
        brim = [PH(-102, 404), PH(104, 404), PH(140, 420), PH(-16, 440), PH(-128, 424)]
        cv.poly([(p[0], p[1] + dy) for p in brim], fill=C["hat_dark"], outline=ink, width=S(4.4))
        crown = [PH(-74, 404), PH(70, 404), PH(58, 486), PH(-24, 498), PH(-80, 474)]
        cv.poly([(p[0], p[1] + dy) for p in crown], fill=C["hat"], outline=ink, width=S(4.6))
        band = [PH(-76, 404), PH(72, 404), PH(70, 430), PH(-76, 430)]
        cv.poly([(p[0], p[1] + dy) for p in band], fill=(38, 34, 52))
        b0 = PH(16, 470)
        tip = PH(-118, 542)
        mx = ((b0[0] + tip[0]) / 2, (b0[1] + tip[1]) / 2)
        nxp = (-(tip[1] - b0[1]), tip[0] - b0[0])
        nl = math.hypot(*nxp) or 1.0
        nxp = (nxp[0] / nl * 20 * s, nxp[1] / nl * 20 * s)
        feat = [b0, (mx[0] + nxp[0], mx[1] + nxp[1]), tip, (mx[0] - nxp[0], mx[1] - nxp[1])]
        feat = [(p[0], p[1] + dy) for p in feat]
        cv.poly(feat, fill=C["feather"], outline=ink, width=S(3.6))
        cv.line([(b0[0], b0[1] + dy), (tip[0], tip[1] + dy)], fill=shade(C["feather"], -0.25), width=S(4))

    # -------- лапы (поверх тела, чтобы были видны)
    feet = feet or ((-2.0, 0.0), (46.0, 2.0))
    for i, (fx, fy) in enumerate(feet):
        leg = [P(fx, 62), P(fx + 4, 12)]
        cv.line(leg, fill=ink, width=S(18))
        cv.line(leg, fill=C["feet"], width=S(13))
        toep = [P(fx - 34, fy + 22), P(fx - 54, fy + 6), P(fx - 12, fy + 2), P(fx + 24, fy + 2),
                P(fx + 52, fy - 6), P(fx + 40, fy + 16), P(fx + 6, fy + 26)]
        cv.poly(toep, fill=C["feet"], outline=ink, width=S(3.8))
        for t in range(3):
            cv.line([P(fx - 6, fy + 10), P(fx + (-28 + t * 26), fy + 6 - t * 2)],
                    fill=shade(C["feet"], -0.15), width=S(2.4))

    # -------- ближнее крыло
    if wings is not None:
        _wing(cv, P, S, (-6, 212), wings[0], (72, 60, 44), 28, 20, C["body"], ink,
              glove=C["glove"], dirf=facing)


# ------------------------------------------------------------------ Бэтмен
BAT = dict(
    suit=(62, 66, 92),
    suit_dark=(44, 47, 66),
    cape=(28, 30, 42),
    belt=(248, 200, 58),
    emblem=(252, 208, 62),
    skin=(240, 205, 176),
    glove=(48, 76, 140),
    boot=(34, 36, 50),
)


def draw_batman(cv, x, y, s=1.0, facing=1, lean=0.0, arms=(-0.35, -0.55), crouch=0.0,
                spread=1.0, cape_phase=0.0, cape_amp=0.35, head_tilt=0.0,
                eyes="glow", mouth="grit", blink=0.0, legs=(0.0, 0.0)):
    C = BAT
    ink = INK

    def P(lx, ly):
        lx, ly = rot(lx, ly, 0, 120, lean)
        return x + facing * s * lx, y - s * ly

    def S(v):
        return max(1.0, v * s)

    hip = 130 - 26 * crouch
    sh = 262 - 34 * crouch
    neck = 282 - 34 * crouch
    headc = 344 - 34 * crouch

    # -------- плащ
    fl = cape_amp * math.sin(cape_phase * 1.6)
    fl2 = cape_amp * math.sin(cape_phase * 1.6 + 1.3)
    pts = [P(44, sh + 6), P(-34, sh + 8), P(-104 - 30 * spread - 10 * fl, sh - 70),
           P(-150 - 40 * spread, 110), P(-162 - 34 * spread - 6 * fl2, 6)]
    n = 5
    for i in range(n):
        u = i / (n - 1)
        lx = -162 - 34 * spread + u * (320 + 60 * spread)
        ly = 6 + 34 * abs(math.sin(u * math.pi * 2.2 + cape_phase * 0.6)) - 18 * fl
        pts.append(P(lx, ly))
    pts.append(P(152 + 30 * spread, 40))
    pts.append(P(124 + 24 * spread, sh - 20))
    pts.append(P(44, sh + 4))
    cv.poly(pts, fill=C["cape"], outline=ink, width=S(4.2))
    if cape_amp > 0.06:
        hl = [P(16, sh - 10), P(-84 - 24 * spread, sh - 76), P(-116 - 20 * spread, 70),
              P(-40, 96), P(26, sh - 46)]
        cv.poly(hl, fill=shade(C["cape"], 0.10))

    # -------- ноги
    for i, side in enumerate((-1, 1)):
        fx = side * 56 * spread + legs[i] * facing * 40
        kx = side * 46 * spread
        cv.line([P(kx, hip), P(fx, 36)], fill=ink, width=S(38))
        cv.line([P(kx, hip), P(fx, 36)], fill=C["suit"] if side > 0 else C["suit_dark"], width=S(30))
        cv.line([P(fx, 36), P(fx, 14)], fill=ink, width=S(34))
        cv.line([P(fx, 36), P(fx, 14)], fill=C["boot"], width=S(28))
        boot = [P(fx - 24, 18), P(fx + 26, 20), P(fx + 30, 0), P(fx - 28, -2)]
        cv.poly(boot, fill=C["boot"], outline=ink, width=S(3.6))

    # -------- торс
    torso = [P(-80, sh + 14), P(30, sh + 26), P(84, sh + 2), P(88, 208), P(70, hip + 20),
             P(0, hip + 6), P(-70, hip + 20), P(-90, 208)]
    cv.poly(torso, fill=C["suit"], outline=ink, width=S(4.6))
    cv.poly([P(14, sh + 2), P(72, sh), P(82, 208), P(64, hip + 16), P(22, hip + 6)],
            fill=shade(C["suit"], 0.09))
    # эмблема
    ec = P(4, 232)
    cv.ellipse(ec[0], ec[1], 32 * s, 24 * s, fill=C["emblem"], outline=ink, width=S(3.4))
    bw = 22 * s
    bat = [(ec[0] - bw, ec[1] - 4 * s), (ec[0] - bw * 0.5, ec[1] + 2 * s), (ec[0] - bw * 0.3, ec[1] - 8 * s),
           (ec[0], ec[1] + 7 * s), (ec[0] + bw * 0.3, ec[1] - 8 * s), (ec[0] + bw * 0.5, ec[1] + 2 * s),
           (ec[0] + bw, ec[1] - 4 * s), (ec[0] + bw * 0.4, ec[1] + 12 * s), (ec[0] - bw * 0.4, ec[1] + 12 * s)]
    cv.poly(bat, fill=(28, 26, 34))
    # пояс
    b0 = P(-78, hip + 26)
    b1 = P(78, hip + 2)
    cv.line([b0, b1], fill=ink, width=S(24))
    cv.line([b0, b1], fill=C["belt"], width=S(18))
    for i in range(4):
        u = 0.16 + i * 0.23
        cv.circle(lerp(b0[0], b1[0], u), lerp(b0[1], b1[1], u), 6.5 * s,
                  fill=C["belt"], outline=ink, width=S(2.4))

    # -------- руки
    for i, ang in enumerate(arms):
        sx = -58 if i == 0 else 60
        ax, ay = sx, sh - 2
        pts = [P(ax, ay)]
        for seg_i, (L, k) in enumerate(((60, 1.0), (56, 0.8))):
            a = ang * (k if seg_i else 1.0) + (0.3 if i else 0.0)
            ax, ay = ax + math.cos(a) * L, ay - math.sin(a) * L
            pts.append(P(ax, ay))
        cv.line(pts, fill=ink, width=S(34))
        cv.line(pts, fill=C["suit_dark"] if i == 0 else C["suit"], width=S(27))
        gp = pts[-1]
        cv.circle(gp[0], gp[1], 18 * s, fill=C["glove"], outline=ink, width=S(3.4))
        for k in (-1, 0, 1):
            fx = gp[0] + math.cos(ang) * 20 * s + k * 7 * s
            fy = gp[1] - math.sin(ang) * 20 * s + k * 9 * s
            cv.poly([(gp[0], gp[1]), (fx, fy), (gp[0] + 6 * s * facing, gp[1] + 14 * s)],
                    fill=C["glove"], outline=ink, width=S(2.4))

    # -------- голова
    def PH(lx, ly):
        p = P(lx, ly)
        return rot(p[0], p[1], *P(0, neck), head_tilt)

    hx, hy = PH(0, headc)
    hr = 80 * s
    # уши
    cv.poly([PH(-62, headc + 22), PH(-78, headc + 128), PH(-16, headc + 58)], fill=C["suit_dark"], outline=ink, width=S(4))
    cv.poly([PH(62, headc + 22), PH(78, headc + 128), PH(16, headc + 58)], fill=C["suit_dark"], outline=ink, width=S(4))
    # капюшон
    cv.ellipse(hx, hy, hr * 1.02, hr, fill=C["suit_dark"], outline=ink, width=S(4.6))
    cv.ellipse(hx - 10 * s * facing, hy + 8 * s, hr * 0.8, hr * 0.84, fill=shade(C["suit_dark"], 0.05))
    # открытая нижняя часть лица
    fc = PH(4, headc - 32)
    jaw = [PH(-50, headc - 2), PH(-34, headc - 46), PH(0, headc - 60), PH(36, headc - 46),
           PH(50, headc - 2), PH(30, headc - 24), PH(0, headc - 18), PH(-32, headc - 24)]
    cv.poly(jaw, fill=C["skin"], outline=ink, width=S(3.2))
    cv.poly([PH(-54, headc + 12), PH(-46, headc - 12), PH(-16, headc - 20), PH(0, headc - 6),
             PH(18, headc - 20), PH(46, headc - 12), PH(54, headc + 12), PH(40, headc - 34), PH(-40, headc - 34)],
            fill=C["suit_dark"])
    # глаза-прорези
    for side, e in ((-1, -34), (1, 30)):
        ec = PH(e, headc + 16)
        ang = 0.22 * side
        if eyes == "closed" or blink > 0.5:
            cv.line([rot(ec[0] - 20 * s, ec[1], ec[0], ec[1], ang), rot(ec[0] + 20 * s, ec[1], ec[0], ec[1], ang)],
                    fill=(230, 242, 255), width=S(5))
        else:
            ep = [rot(ec[0] - 22 * s, ec[1] - 4 * s, ec[0], ec[1], ang),
                  rot(ec[0] + 20 * s, ec[1] + 6 * s, ec[0], ec[1], ang),
                  rot(ec[0] + 18 * s, ec[1] - 8 * s, ec[0], ec[1], ang),
                  rot(ec[0] - 16 * s, ec[1] - 12 * s, ec[0], ec[1], ang)]
            cv.poly(ep, fill=(245, 252, 255))
            if eyes != "narrow":
                cv.circle(ec[0] + 2 * s * facing, ec[1] - 4 * s, 4.4 * s, fill=(30, 60, 110))
    # рот
    mc = PH(4, headc - 48)
    if mouth == "grit":
        cv.ellipse(mc[0], mc[1], 16 * s, 5.5 * s, fill=(58, 30, 34))
        for i in range(3):
            xx = mc[0] - 10 * s + i * 10 * s
            cv.line([(xx, mc[1] - 5 * s), (xx, mc[1] + 5 * s)], fill=(238, 232, 224), width=S(2.4))
    elif mouth == "frown":
        cv.line([PH(-16, headc - 44), PH(4, headc - 50), PH(24, headc - 44)],
                fill=(90, 46, 48), width=S(4))
    elif mouth == "open":
        cv.ellipse(mc[0], mc[1], 18 * s, 13 * s, fill=(64, 24, 32))
        cv.ellipse(mc[0], mc[1] + 6 * s, 10 * s, 6 * s, fill=(220, 110, 120))
    elif mouth == "smile":
        cv.line([PH(-16, headc - 44), PH(4, headc - 54), PH(24, headc - 44)],
                fill=(90, 46, 48), width=S(4))
