"""Мини-движок рисования: фигуры, персонажи, фоны, эффекты, звук.

Всё рисуется процедурно (Pillow, супер-сэмплинг x2) — кадр собирается
из примитивов в полярной системе "skeleton" для персонажей.
"""
import math
import os
import struct
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
SS = 2  # supersampling
FPS = 24

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)


def lerp(a, b, t):
    return a + (b - a) * t


def seg(t, t0, t1):
    """Нормированный прогресс t внутри [t0, t1] (с зажимом)."""
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))


def ease_in_out(t):
    t = clamp(t)
    return 3 * t * t - 2 * t * t * t


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = clamp(t)
    return t ** 3


def ease_out_back(t, s=1.70158):
    t = clamp(t)
    return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2


def ease_out_elastic(t):
    t = clamp(t)
    if t in (0.0, 1.0):
        return t
    return 2 ** (-10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi / 3)) + 1


def pop(t, t0, dur=0.18):
    """Импульс 0..1..0 для эффекта."""
    u = seg(t, t0, t0 + dur)
    if u <= 0 or u >= 1:
        return 0.0
    return math.sin(u * math.pi)


# ---------------------------------------------------------------- color
def mix(c1, c2, t):
    t = clamp(t)
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1[:3], c2[:3]))


def shade(c, f):
    if f >= 0:
        return mix(c, (255, 255, 255), f)
    return mix(c, (0, 0, 0), -f)


def rgba(c, a):
    return (c[0], c[1], c[2], int(clamp(a, 0, 1) * 255))


# ---------------------------------------------------------------- fonts
_font_cache = {}


def font(size, bold=True):
    key = (size, bold)
    if key not in _font_cache:
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        _font_cache[key] = ImageFont.truetype(FONT_DIR + name, max(6, int(size)))
    return _font_cache[key]


def M(*xy):
    return [(x * SS, y * SS) for x, y in xy]


# ---------------------------------------------------------------- draw helpers
class Canvas:
    def __init__(self, w=W, h=H, bg=(255, 255, 255), rgba=False):
        self.w, self.h = w, h
        mode = "RGBA" if rgba else "RGB"
        if rgba and len(bg) == 3:
            bg = (bg[0], bg[1], bg[2], 0)
        self.img = Image.new(mode, (w * SS, h * SS), bg)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.zoom = 1.0
        self.ox = 0.0
        self.oy = 0.0

    def cam(self, zoom=1.0, ox=0.0, oy=0.0):
        self.zoom, self.ox, self.oy = zoom, ox, oy

    def _p(self, x, y):
        z = self.zoom
        if z == 1.0 and self.ox == 0 and self.oy == 0:
            return x, y
        return ((x - self.w / 2) * z + self.w / 2 + self.ox,
                (y - self.h / 2) * z + self.h / 2 + self.oy)

    # координаты уже в "логических" пикселях, SS применяется внутри
    def poly(self, pts, fill=None, outline=None, width=3, joint="curve"):
        if len(pts) < 2:
            return
        pts = [self._p(*pt) for pt in pts]
        width = width * self.zoom
        p = M(*pts)
        if fill is not None:
            self.d.polygon(p, fill=fill)
        if outline is not None and width > 0:
            self.d.line(p + [p[0]], fill=outline, width=int(width * SS), joint=joint)

    def ellipse(self, cx, cy, rx, ry, fill=None, outline=None, width=3):
        cx, cy = self._p(cx, cy)
        rx, ry = rx * self.zoom, ry * self.zoom
        width = width * self.zoom
        box = [(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS]
        if fill is not None or outline is None:
            self.d.ellipse(box, fill=fill)
        if outline is not None and width > 0:
            self.d.ellipse(box, outline=outline, width=int(width * SS))

    def circle(self, cx, cy, r, fill=None, outline=None, width=3):
        self.ellipse(cx, cy, r, r, fill, outline, width)

    def line(self, pts, fill, width=3, joint="curve"):
        pts = [self._p(*pt) for pt in pts]
        self.d.line(M(*pts), fill=fill, width=max(1, int(width * self.zoom * SS)), joint=joint)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=None, width=3):
        x0, y0 = self._p(x0, y0)
        x1, y1 = self._p(x1, y1)
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        r = r * self.zoom
        width = width * self.zoom
        box = [x0 * SS, y0 * SS, x1 * SS, y1 * SS]
        self.d.rounded_rectangle(box, radius=r * SS, fill=fill)
        if outline is not None and width > 0:
            self.d.rounded_rectangle(box, radius=r * SS, outline=outline, width=int(width * SS))

    def text(self, xy, s, size, fill, anchor="mm", bold=True, outline=None, ow=3,
             spacing=0):
        f = font(size * self.zoom * SS, bold)
        x, y = self._p(*xy)
        x, y = x * SS, y * SS
        ow = ow * self.zoom * SS
        if outline is not None and ow > 0:
            self.d.text((x, y), s, font=f, fill=outline, anchor=anchor,
                        stroke_width=int(ow * SS), stroke_fill=outline, spacing=spacing)
        self.d.text((x, y), s, font=f, fill=fill, anchor=anchor, spacing=spacing)

    def line_text(self, xy, s, size, fill, outline=None, ow=4):
        """Текст с толстой обводкой (как в комиксах)."""
        self.text(xy, s, size, fill, outline=outline, ow=ow)

    # --- композит: вставить другое полотно
    def paste(self, other, x=0, y=0, alpha=1.0):
        if alpha >= 1.0:
            self.img.paste(other.img, (int(x * SS), int(y * SS)))
        else:
            o = other.img.convert("RGBA")
            a = o.split()[3].point(lambda v: int(v * alpha))
            o.putalpha(a)
            self.img.paste(o, (int(x * SS), int(y * SS)), o)

    def finish(self, blur=0.0):
        img = self.img.resize((self.w, self.h), Image.LANCZOS)
        if blur > 0:
            img = img.filter(ImageFilter.GaussianBlur(blur))
        return img

    def overlay(self, img, x=0, y=0):
        """Вставить готовое RGBA-изображение (логические пиксели)."""
        big = img.resize((img.width * SS, img.height * SS), Image.LANCZOS)
        self.img.paste(big, (int(x * SS), int(y * SS)), big)


def rot(px, py, cx, cy, ang):
    if not ang:
        return px, py
    c, s = math.cos(ang), math.sin(ang)
    dx, dy = px - cx, py - cy
    return cx + dx * c - dy * s, cy + dx * s + dy * c


def star_pts(cx, cy, r1, r2, n, ang0=0.0):
    pts = []
    for i in range(n * 2):
        a = ang0 + i * math.pi / n
        r = r1 if i % 2 == 0 else r2
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts
