"""Живописные примитивы: градиентная светотень, текстура «кисти», контровой свет.

Каждая фигура рисуется как маска (alpha), тонируется по направлению света,
умножается на лёгкий шум (эффект краски) и получает светлый контур со стороны
источника света. Поверх кладётся ink-обводка.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from engine import SS

_CACHE = {}


def _bbox(pts, pad):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0 = int(math.floor(min(xs) - pad))
    y0 = int(math.floor(min(ys) - pad))
    x1 = int(math.ceil(max(xs) + pad))
    y1 = int(math.ceil(max(ys) + pad))
    return x0, y0, max(2, x1 - x0), max(2, y1 - y0)


def grain(size, seed=1, octaves=(2.6, 7.0, 19.0)):
    """Кэшированный шум-«краска» в диапазоне примерно 0.5..1.5."""
    key = (size, seed)
    if key in _CACHE:
        return _CACHE[key]
    w, h = size
    rng = np.random.RandomState(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 1.0
    tot = 0.0
    for f in octaves:
        sw, sh = max(2, int(w / f)), max(2, int(h / f))
        base = rng.normal(0, 1, (sh, sw)).astype(np.float32)
        im = np.asarray(Image.fromarray(base, mode="F").resize((w, h), Image.BICUBIC))
        acc += im * amp
        tot += amp
        amp *= 0.6
    acc /= tot
    acc = np.clip(0.5 + acc * 0.55, 0.2, 1.5)
    _CACHE[key] = acc
    return acc


def shade_shape(cv, pts, base, light=(-0.62, -0.78), depth=0.34, tint=(0.22, 0.16, 0.34),
                noise=0.07, rim=None, rim_amt=0.55, rim_side=(1.0, 1.0), blur=2.2,
                outline=(26, 22, 36), ow=4.0, seed=1, glow=None, alpha=1.0,
                rim_sharp=True):
    """Нарисовать фигуру с живописной светотенью."""
    if len(pts) < 3:
        return
    orig = list(pts)
    pts = [cv._p(x, y) for x, y in pts]
    z = cv.zoom
    pad = (ow + blur + 6) * z
    x0, y0, w, h = _bbox(pts, pad)
    # обрезаем по кадру (с запасом)
    cx0, cy0 = max(0, x0), max(0, y0)
    cx1, cy1 = min(cv.w, x0 + w), min(cv.h, y0 + h)
    if cx1 - cx0 < 2 or cy1 - cy0 < 2:
        return
    lw, lh = int((cx1 - cx0) * SS), int((cy1 - cy0) * SS)
    if lw < 2 or lh < 2:
        return
    local = [((px - cx0) * SS, (py - cy0) * SS) for px, py in pts]
    mask = Image.new("L", (lw, lh), 0)
    ImageDraw.Draw(mask).polygon(local, fill=255)
    m = np.asarray(mask, dtype=np.float32) / 255.0

    # ---- градиент по направлению к свету
    yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
    nx = (xx / max(1, lw - 1)) - 0.5
    ny = (yy / max(1, lh - 1)) - 0.5
    lx, ly = light
    g = np.clip(0.5 - (nx * lx + ny * ly) * 0.95, 0.0, 1.0)  # 0 у света, 1 в тени

    # ---- мягкая внутренняя тень у краёв
    inner = np.asarray(Image.fromarray((m * 255).astype(np.uint8))
                       .filter(ImageFilter.BoxBlur(max(1, int(blur * SS * 0.7)))),
                       dtype=np.float32) / 255.0
    ao = np.clip(m - inner * 0.72, 0, 1)

    col = np.array(base, dtype=np.float32)
    sh = np.array(tint, dtype=np.float32) * 255.0
    f = np.clip(1.0 - depth * (g ** 1.4) - 0.3 * ao, 0.2, 1.55)
    rgb = col[None, None, :] * f[:, :, None]
    # подмешать холодный оттенок в тень
    tmask = np.clip((g ** 2.0) * depth * 0.9, 0, 0.85)[:, :, None]
    rgb = rgb * (1 - tmask) + (col[None, None, :] * 0.7 + sh[None, None, :] * 0.3) * tmask

    # ---- текстура краски
    if noise > 0:
        gr = grain((lw, lh), seed=seed)[:, :, None]
        rgb *= (1.0 + (gr - 1.0) * noise * 2.0)

    # ---- контровой свет
    if rim is not None and rim_amt > 0:
        off = (int(-rim_side[0] * max(1.5, 3 * z * SS)), int(-rim_side[1] * max(1.5, 3 * z * SS)))
        rimask = inner if not rim_sharp else m
        shifted = np.roll(rimask, (off[1], off[0]), axis=(0, 1))
        band = np.clip(rimask - shifted, 0, 1) * m
        ra = np.clip(band * 2.6, 0, 1)[:, :, None] * rim_amt
        rimc = np.array(rim, dtype=np.float32)
        rgb = rgb * (1 - ra) + rimc[None, None, :] * ra

    if glow is not None:
        rgb = rgb * 0.75 + np.array(glow, dtype=np.float32) * 0.25

    rgb = np.clip(rgb, 0, 255)
    a = (m * 255).astype(np.uint8)
    if alpha < 1.0:
        a = (a * alpha).astype(np.uint8)
    rgba = np.dstack([rgb.astype(np.uint8), a])
    layer = Image.fromarray(rgba, mode="RGBA")

    # ---- композит
    ox, oy = cx0 * SS, cy0 * SS
    if layer.width + ox > cv.img.width:
        layer = layer.crop((0, 0, cv.img.width - ox, layer.height))
    if layer.height + oy > cv.img.height:
        layer = layer.crop((0, 0, layer.width, cv.img.height - oy))
    if layer.width > 0 and layer.height > 0:
        cv.img.paste(layer, (int(ox), int(oy)), layer)

    # ---- ink-обводка (по исходным координатам, до применения камеры)
    if outline is not None and ow > 0:
        cv.poly(orig, outline=outline, width=ow)


def shade_sphere(cv, cx, cy, rx, ry, base, light=(-0.6, -0.8), gloss=0.55,
                 tint=(0.35, 0.28, 0.5), rim=(255, 240, 238), rim_amt=0.45, seed=2,
                 outline=(26, 22, 36), ow=3.4, blur=2.0, noise=0.05):
    """Объёмная сфера/эллипс с бликом."""
    pts = [(cx + math.cos(a) * rx, cy + math.sin(a) * ry)
           for a in [i * math.pi / 14 for i in range(28)]]
    shade_shape(cv, pts, base, light=light, depth=0.5, tint=tint, noise=noise,
                rim=rim, rim_amt=rim_amt, outline=outline, ow=ow, blur=blur, seed=seed)
    # блик
    hx = cx + light[0] * rx * 0.42
    hy = cy + light[1] * ry * 0.42
    hl = [(hx + math.cos(a) * rx * 0.34, hy + math.sin(a) * ry * 0.26)
          for a in [i * math.pi / 10 for i in range(20)]]
    hi = tuple(int(c + (255 - c) * gloss) for c in base)
    shade_shape(cv, hl, hi, depth=0.28, tint=(0.2, 0.15, 0.25), noise=0.0,
                rim=None, outline=None, blur=4.0, seed=seed + 1)


def shade_ellipse(cv, cx, cy, rx, ry, base, **kw):
    pts = [(cx + math.cos(a) * rx, cy + math.sin(a) * ry)
           for a in [i * math.pi / 12 for i in range(24)]]
    shade_shape(cv, pts, base, **kw)


def blob(cv, x, y, rx, ry, base, ang=0.0, **kw):
    shade_ellipse(cv, x, y, rx, ry, base, **kw)


def stroke(cv, pts, col, width, outline=None, ow=0, taper=True):
    if outline is not None and ow:
        cv.line(pts, fill=outline, width=width + ow)
    cv.line(pts, fill=col, width=width)
