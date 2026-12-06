"""The World in One Day: Saturday 5 December 2026.

A single 1024x1024 PNG that sums up the world news of 5 December 2026,
drawn entirely in code. Python standard library only: the picture is
painted into an RGB framebuffer with a hand built stroke font (every
letter is a small set of line segments on a 4 by 7 grid) and simple
geometric glyphs, then encoded as a PNG with zlib and struct.

The program is deterministic: no clock, no network, no randomness
beyond a fixed seed star field, so two runs write the same bytes.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024


# ---------------------------------------------------------------- canvas

class Canvas:
    """A minimal RGB framebuffer with thick line and shape painting."""

    def __init__(self, w, h, colour):
        self.w = w
        self.h = h
        self.px = bytearray(colour) * (w * h)

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = colour[0]
            self.px[i + 1] = colour[1]
            self.px[i + 2] = colour[2]

    def rect(self, x0, y0, x1, y1, colour):
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h, int(y1))
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(colour) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, colour, thick=1):
        x0, y0, x1, y1 = float(x0), float(y0), float(x1), float(y1)
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        r = thick // 2
        for s in range(steps + 1):
            t = s / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.rect(cx - r, cy - r, cx + r + 1, cy + r + 1, colour)

    def disc(self, cx, cy, rad, colour):
        r2 = rad * rad
        for y in range(int(cy - rad), int(cy + rad) + 1):
            dy = y - cy
            if dy * dy > r2:
                continue
            span = (r2 - dy * dy) ** 0.5
            self.rect(cx - span, y, cx + span + 1, y + 1, colour)

    def ring(self, cx, cy, rad, colour, thick=2):
        steps = int(rad * 6) + 12
        for s in range(steps + 1):
            a = 6.283185307 * s / steps
            self.line(cx + rad * _cos(a), cy + rad * _sin(a),
                      cx + rad * _cos(a + 0.11), cy + rad * _sin(a + 0.11),
                      colour, thick)

    def poly(self, points, colour):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            hits = []
            n = len(points)
            for i in range(n):
                xa, ya = points[i]
                xb, yb = points[(i + 1) % n]
                if (ya <= y < yb) or (yb <= y < ya):
                    hits.append(xa + (y - ya) * (xb - xa) / (yb - ya))
            hits.sort()
            for i in range(0, len(hits) - 1, 2):
                self.rect(hits[i], y, hits[i + 1] + 1, y + 1, colour)


def _sin(a):
    return _SIN[int((a % 6.283185307) / 6.283185307 * 360) % 360]


def _cos(a):
    return _SIN[int(((a + 1.570796327) % 6.283185307) / 6.283185307 * 360) % 360]


_SIN = []
for _deg in range(360):
    _x = _deg * 3.141592653589793 / 180.0
    _term = _x
    _total = 0.0
    _sign = 1.0
    _pow = _x
    _fact = 1.0
    for _k in range(1, 12):
        _total += _sign * _pow / _fact
        _sign = -_sign
        _pow *= _x * _x
        _fact *= (2 * _k) * (2 * _k + 1)
    _SIN.append(_total)


def save_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


# ---------------------------------------------------------------- stroke font
# Each glyph is a list of strokes on a 4 wide, 7 tall grid, y pointing down.
# A stroke is a list of (x, y) points joined by straight segments.

FONT = {
    "A": [[(0, 7), (2, 0), (4, 7)], [(0.9, 4.4), (3.1, 4.4)]],
    "B": [[(0, 0), (0, 7)], [(0, 0), (2.8, 0), (4, 1.4), (2.8, 3), (0, 3)],
          [(2.8, 3), (4, 4.4), (2.8, 7), (0, 7)]],
    "C": [[(4, 1.2), (2.6, 0), (1, 0.6), (0, 2.2), (0, 4.8), (1, 6.4),
           (2.6, 7), (4, 5.8)]],
    "D": [[(0, 0), (0, 7)], [(0, 0), (2.4, 0), (4, 2), (4, 5), (2.4, 7), (0, 7)]],
    "E": [[(4, 0), (0, 0), (0, 7), (4, 7)], [(0, 3.5), (2.9, 3.5)]],
    "F": [[(4, 0), (0, 0), (0, 7)], [(0, 3.5), (2.9, 3.5)]],
    "G": [[(4, 1.2), (2.6, 0), (1, 0.6), (0, 2.2), (0, 4.8), (1, 6.4),
           (2.6, 7), (4, 5.6), (4, 3.6), (2.4, 3.6)]],
    "H": [[(0, 0), (0, 7)], [(4, 0), (4, 7)], [(0, 3.5), (4, 3.5)]],
    "I": [[(1, 0), (3, 0)], [(2, 0), (2, 7)], [(1, 7), (3, 7)]],
    "J": [[(4, 0), (4, 5.4), (3, 7), (1, 7), (0, 6)]],
    "K": [[(0, 0), (0, 7)], [(4, 0), (0.4, 3.4)], [(1.4, 2.4), (4, 7)]],
    "L": [[(0, 0), (0, 7), (4, 7)]],
    "M": [[(0, 7), (0, 0), (2, 3.2), (4, 0), (4, 7)]],
    "N": [[(0, 7), (0, 0), (4, 7), (4, 0)]],
    "O": [[(1.2, 0), (2.8, 0), (4, 1.8), (4, 5.2), (2.8, 7), (1.2, 7),
           (0, 5.2), (0, 1.8), (1.2, 0)]],
    "P": [[(0, 7), (0, 0), (2.8, 0), (4, 1.3), (2.8, 3), (0, 3)]],
    "Q": [[(1.2, 0), (2.8, 0), (4, 1.8), (4, 5.2), (2.8, 7), (1.2, 7),
           (0, 5.2), (0, 1.8), (1.2, 0)], [(2.4, 4.6), (4.2, 7.2)]],
    "R": [[(0, 7), (0, 0), (2.8, 0), (4, 1.3), (2.8, 3), (0, 3)],
          [(2, 3), (4, 7)]],
    "S": [[(4, 1.1), (2.7, 0), (1.2, 0), (0, 1.3), (0, 2.5), (1.2, 3.5),
           (2.8, 3.5), (4, 4.6), (4, 5.8), (2.7, 7), (1.2, 7), (0, 5.9)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 7)]],
    "U": [[(0, 0), (0, 5.2), (1.2, 7), (2.8, 7), (4, 5.2), (4, 0)]],
    "V": [[(0, 0), (2, 7), (4, 0)]],
    "W": [[(0, 0), (1, 7), (2, 3.4), (3, 7), (4, 0)]],
    "X": [[(0, 0), (4, 7)], [(4, 0), (0, 7)]],
    "Y": [[(0, 0), (2, 3.1)], [(4, 0), (2, 3.1), (2, 7)]],
    "Z": [[(0, 0), (4, 0), (0, 7), (4, 7)]],
    "0": [[(1.2, 0), (2.8, 0), (4, 1.8), (4, 5.2), (2.8, 7), (1.2, 7),
           (0, 5.2), (0, 1.8), (1.2, 0)]],
    "1": [[(1.1, 1.3), (2.4, 0), (2.4, 7)], [(1.1, 7), (3.3, 7)]],
    "2": [[(0, 1.3), (1.2, 0), (2.8, 0), (4, 1.3), (0, 7), (4, 7)]],
    "3": [[(0.3, 0.5), (2.7, 0), (4, 1.5), (2.5, 3.4), (4, 4.9), (2.7, 7),
           (0.3, 6.5)]],
    "4": [[(2.8, 7), (2.8, 0), (0, 4.6), (4, 4.6)]],
    "5": [[(4, 0), (0, 0), (0, 3), (2.8, 3), (4, 4.6), (2.8, 7), (0, 7)]],
    "6": [[(3.7, 1.1), (2.1, 0), (0.6, 1.7), (0, 4.2), (1.3, 7), (2.8, 7),
           (4, 5.5), (2.7, 3.4), (0, 3.6)]],
    "7": [[(0, 0), (4, 0), (1.6, 7)]],
    "8": [[(1.2, 0), (2.8, 0), (4, 1.1), (2.5, 3.5), (4, 5.5), (2.8, 7),
           (1.2, 7), (0, 5.5), (1.5, 3.5), (0, 1.1), (1.2, 0)]],
    "9": [[(0.3, 6), (2, 7), (3.4, 5.3), (4, 2.8), (2.7, 0), (1.2, 0),
           (0, 1.5), (1.3, 3.6), (4, 3.6)]],
    ".": [[(2, 6.5), (2, 7)]],
    ",": [[(2.3, 5.4), (1.8, 7.2)]],
    "'": [[(2, 0), (2, 1.7)]],
    "$": [[(4, 1.1), (2.7, 0), (1.2, 0), (0, 1.3), (0, 2.5), (1.2, 3.5),
           (2.8, 3.5), (4, 4.6), (4, 5.8), (2.7, 7), (1.2, 7), (0, 5.9)],
          [(2, 0), (2, 7)]],
    "%": [[(0, 0), (1.6, 0), (1.6, 1.6), (0, 1.6), (0, 0)],
          [(3.8, 0), (0.2, 7)],
          [(2.4, 5.4), (4, 5.4), (4, 7), (2.4, 7), (2.4, 5.4)]],
    "/": [[(3.6, 0), (0.4, 7)]],
    "-": [[(0.6, 3.5), (3.4, 3.5)]],
    ":": [[(2, 1.5), (2, 2.1)], [(2, 5), (2, 5.6)]],
    "!": [[(2, 0), (2, 4.6)], [(2, 6.4), (2, 7)]],
    "?": [[(0, 1.3), (1.2, 0), (2.8, 0), (4, 1.4), (2, 3.7), (2, 5)],
          [(2, 6.5), (2, 7)]],
    "(": [[(3, 0), (1.4, 2.2), (1.4, 4.8), (3, 7)]],
    ")": [[(1, 0), (2.6, 2.2), (2.6, 4.8), (1, 7)]],
    "+": [[(2, 1.7), (2, 5.3)], [(0.5, 3.5), (3.5, 3.5)]],
    " ": [],
}


def text_width(text, scale, spacing):
    if not text:
        return 0
    return len(text) * (4 * scale + spacing) - spacing


def draw_text(cv, x, y, text, scale, colour, thick=2, spacing=None):
    if spacing is None:
        spacing = scale * 1.1
    pen = float(x)
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[" "])
        for stroke in glyph:
            pts = [(pen + gx * scale, y + gy * scale) for gx, gy in stroke]
            for i in range(len(pts) - 1):
                cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                        colour, thick)
        pen += 4 * scale + spacing
    return pen


def wrap_text(text, scale, spacing, max_w):
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale, spacing) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- picture

INK = (232, 236, 244)
PAPER = (10, 14, 26)
PANEL = (19, 26, 42)
PANEL_EDGE = (44, 58, 86)
MUTED = (148, 163, 188)
GOLD = (240, 185, 60)
CYAN = (86, 200, 220)
RED = (232, 84, 74)
GREEN = (92, 200, 120)
ORANGE = (240, 140, 60)
VIOLET = (168, 132, 240)
PINK = (236, 120, 170)


def stars(cv, count, seed=20261205):
    state = seed
    for _ in range(count):
        state = (1103515245 * state + 12345) % (2 ** 31)
        x = state % WIDTH
        state = (1103515245 * state + 12345) % (2 ** 31)
        y = state % HEIGHT
        state = (1103515245 * state + 12345) % (2 ** 31)
        bright = 60 + state % 90
        cv.set(x, y, (bright, bright, bright + 20))


def icon(cv, kind, cx, cy, s, colour):
    """Small geometric glyphs, s is the half size of the drawing box."""
    if kind == "syringe":
        cv.line(cx - s, cy + s, cx + s * 0.2, cy - s * 0.2, colour, 5)
        cv.line(cx + s * 0.2, cy - s * 0.2, cx + s, cy - s, colour, 3)
        cv.line(cx + s * 0.45, cy - s * 0.45, cx + s * 0.75, cy - s * 0.15,
                colour, 3)
        cv.line(cx - s, cy + s * 0.55, cx - s * 0.55, cy + s, colour, 4)
    elif kind == "missile":
        cv.poly([(cx, cy - s), (cx + s * 0.45, cy + s * 0.3),
                 (cx + s * 0.45, cy + s), (cx - s * 0.45, cy + s),
                 (cx - s * 0.45, cy + s * 0.3)], colour)
        cv.poly([(cx - s * 0.45, cy + s * 0.55), (cx - s, cy + s),
                 (cx - s * 0.45, cy + s)], colour)
        cv.poly([(cx + s * 0.45, cy + s * 0.55), (cx + s, cy + s),
                 (cx + s * 0.45, cy + s)], colour)
    elif kind == "flame":
        cv.poly([(cx, cy - s), (cx + s * 0.62, cy + s * 0.25),
                 (cx + s * 0.45, cy + s), (cx - s * 0.45, cy + s),
                 (cx - s * 0.62, cy + s * 0.25)], colour)
        cv.poly([(cx, cy - s * 0.1), (cx + s * 0.3, cy + s * 0.5),
                 (cx, cy + s), (cx - s * 0.3, cy + s * 0.5)],
                (255, 214, 120))
    elif kind == "mic":
        cv.rect(cx - s * 0.32, cy - s, cx + s * 0.32, cy + s * 0.25, colour)
        cv.line(cx, cy + s * 0.25, cx, cy + s * 0.8, colour, 4)
        cv.line(cx - s * 0.6, cy + s, cx + s * 0.6, cy + s, colour, 4)
        cv.ring(cx, cy - s * 0.35, s * 0.62, colour, 3)
    elif kind == "chip":
        cv.rect(cx - s * 0.62, cy - s * 0.62, cx + s * 0.62, cy + s * 0.62,
                colour)
        cv.rect(cx - s * 0.3, cy - s * 0.3, cx + s * 0.3, cy + s * 0.3, PANEL)
        for f in (-0.55, 0.0, 0.55):
            cv.line(cx + f * s, cy - s, cx + f * s, cy - s * 0.62, colour, 3)
            cv.line(cx + f * s, cy + s * 0.62, cx + f * s, cy + s, colour, 3)
            cv.line(cx - s, cy + f * s, cx - s * 0.62, cy + f * s, colour, 3)
            cv.line(cx + s * 0.62, cy + f * s, cx + s, cy + f * s, colour, 3)
    elif kind == "ship":
        cv.poly([(cx - s, cy + s * 0.15), (cx + s, cy + s * 0.15),
                 (cx + s * 0.66, cy + s * 0.62), (cx - s * 0.66, cy + s * 0.62)],
                colour)
        cv.rect(cx - s * 0.5, cy - s * 0.5, cx + s * 0.1, cy + s * 0.15, colour)
        cv.rect(cx + s * 0.2, cy - s * 0.85, cx + s * 0.42, cy + s * 0.15,
                colour)
        for wx in (-0.75, -0.25, 0.25, 0.75):
            cv.line(cx + wx * s - s * 0.18, cy + s * 0.88,
                    cx + wx * s + s * 0.18, cy + s * 0.88, CYAN, 3)
    elif kind == "atom":
        cv.disc(cx, cy, s * 0.16, colour)
        cv.ring(cx, cy, s * 0.52, colour, 3)
        cv.ring(cx, cy, s * 0.95, colour, 2)
    elif kind == "plane":
        cv.poly([(cx + s, cy - s * 0.15), (cx - s * 0.2, cy - s * 0.15),
                 (cx - s, cy + s * 0.5), (cx - s * 0.35, cy + s * 0.5),
                 (cx - s * 0.05, cy + s * 0.2), (cx + s * 0.35, cy + s * 0.2),
                 (cx + s * 0.5, cy + s * 0.62), (cx + s * 0.75, cy + s * 0.62)],
                colour)
    elif kind == "chart":
        cv.line(cx - s, cy - s, cx - s, cy + s, colour, 3)
        cv.line(cx - s, cy + s, cx + s, cy + s, colour, 3)
        pts = [(cx - s * 0.85, cy - s * 0.55), (cx - s * 0.4, cy - s * 0.1),
               (cx - s * 0.05, cy - s * 0.35), (cx + s * 0.4, cy + s * 0.3),
               (cx + s * 0.85, cy + s * 0.62)]
        for i in range(len(pts) - 1):
            cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                    colour, 4)
        cv.poly([(cx + s * 0.85, cy + s * 0.62), (cx + s * 0.5, cy + s * 0.6),
                 (cx + s * 0.83, cy + s * 0.25)], colour)


def hero_scene(cv, x0, y0, x1, y1):
    """Tianwen-2 at the asteroid Kamoalewa: rock, probe, Earth below."""
    cv.disc(x0 + 445, y1 - 52, 40, (38, 78, 140))
    cv.disc(x0 + 432, y1 - 66, 32, (52, 104, 168))
    cv.disc(x0 + 420, y1 - 76, 11, (96, 168, 110))
    cv.disc(x0 + 458, y1 - 40, 8, (96, 168, 110))
    rock = [(x0 + 70, y0 + 130), (x0 + 120, y0 + 70), (x0 + 210, y0 + 55),
            (x0 + 275, y0 + 105), (x0 + 255, y0 + 185), (x0 + 160, y0 + 215),
            (x0 + 85, y0 + 185)]
    cv.poly(rock, (128, 116, 104))
    cv.disc(x0 + 130, y0 + 120, 20, (104, 94, 84))
    cv.disc(x0 + 215, y0 + 150, 14, (104, 94, 84))
    cv.disc(x0 + 175, y0 + 90, 10, (148, 136, 122))
    px, py = x0 + 330, y0 + 105
    cv.rect(px - 26, py - 16, px + 26, py + 16, (210, 216, 226))
    cv.rect(px - 78, py - 30, px - 30, py + 30, (52, 92, 180))
    cv.rect(px + 30, py - 30, px + 78, py + 30, (52, 92, 180))
    for gx in range(px - 74, px - 32, 12):
        cv.line(gx, py - 30, gx, py + 30, (30, 58, 120), 2)
    for gx in range(px + 34, px + 78, 12):
        cv.line(gx, py - 30, gx, py + 30, (30, 58, 120), 2)
    cv.line(px - 8, py + 16, px - 30, y0 + 168, GOLD, 4)
    cv.disc(px - 33, y0 + 176, 9, GOLD)
    cv.line(px + 6, py - 16, px + 20, py - 44, (210, 216, 226), 3)
    cv.disc(px + 21, py - 46, 4, RED)


TILES = [
    ("syringe", GREEN, "HIV SHIELD AT $40",
     "Lenacapavir lands in Zambia, $40 a year"),
    ("missile", RED, "KYIV UNDER FIRE",
     "Russian ballistic barrage on the capital, 2 dead, 17 hurt"),
    ("flame", ORANGE, "TUNNEL FIRE KILLS 26",
     "Truck blaze tears through a Fujian highway tunnel"),
    ("mic", CYAN, "WALTZ TO THE PODIUM",
     "Trump names Mike Waltz press secretary from Jan 1"),
    ("chip", VIOLET, "AI HOTLINE PLEA",
     "MI6 chief urges an AI crisis hotline with China"),
    ("ship", GOLD, "RED SEA ON EDGE",
     "Tanker hit near Fujairah, Saudi answers Houthis"),
    ("atom", PINK, "SAROV BLAST",
     "Five dead at Russia's main nuclear research centre"),
    ("plane", MUTED, "PLANES GROUNDED",
     "Rare FAA ground stop in a copper to fiber upgrade snarl"),
    ("chart", RED, "MARKETS SLIDE",
     "Nasdaq off 2.4 percent, Nvidia filing delayed"),
]

TICKER = ("SAUDI CUTS OIL PRICES FOR ASIA - EUROVISION LEGEND RALPH SIEGEL "
          "DIES AT 81 - DOHA FORUM CITES 1.6M RUSSIAN CASUALTIES - GAZA "
          "HOSPITAL STRIKE KILLS SIX")


def panel(cv, x0, y0, x1, y1):
    cv.rect(x0, y0, x1, y1, PANEL)
    cv.line(x0, y0, x1, y0, PANEL_EDGE, 2)
    cv.line(x0, y1, x1, y1, PANEL_EDGE, 2)
    cv.line(x0, y0, x0, y1, PANEL_EDGE, 2)
    cv.line(x1, y0, x1, y1, PANEL_EDGE, 2)


def build():
    cv = Canvas(WIDTH, HEIGHT, PAPER)
    stars(cv, 260)

    # masthead
    title = "THE WORLD IN ONE DAY"
    scale = 8.2
    tw = text_width(title, scale, scale * 1.1)
    draw_text(cv, (WIDTH - tw) / 2, 30, title, scale, INK, 4)
    sub = "SATURDAY 5 DECEMBER 2026"
    scale2 = 3.4
    tw2 = text_width(sub, scale2, scale2 * 1.6)
    draw_text(cv, (WIDTH - tw2) / 2, 108, sub, scale2, GOLD, 3,
              spacing=scale2 * 1.6)
    cv.line(32, 142, WIDTH - 32, 142, PANEL_EDGE, 2)

    # hero
    hx0, hy0, hx1, hy1 = 32, 158, WIDTH - 32, 478
    panel(cv, hx0, hy0, hx1, hy1)
    hero_scene(cv, hx0, hy0, hx1, hy1)
    tx = hx0 + 500
    draw_text(cv, tx, hy0 + 34, "SPACE", 3.2, CYAN, 3)
    for i, ln in enumerate(wrap_text("CHINA SAMPLES AN ASTEROID", 5.6,
                                     5.6 * 1.1, hx1 - tx - 28)):
        draw_text(cv, tx, hy0 + 92 + i * 62, ln, 5.6, INK, 4)
    body = ("Tianwen-2 touches Kamoalewa, the smallest body ever "
            "sampled. Rock samples ride home in 2027.")
    for i, ln in enumerate(wrap_text(body, 2.6, 2.6 * 1.1, hx1 - tx - 28)):
        draw_text(cv, tx, hy0 + 224 + i * 32, ln, 2.6, MUTED, 2)

    # tiles, 3 by 3
    gx, gy = 32, 494
    tw_cell, th_cell, gap = 309, 138, 12
    for idx, (kind, accent, head, subtext) in enumerate(TILES):
        cx0 = gx + (idx % 3) * (tw_cell + gap)
        cy0 = gy + (idx // 3) * (th_cell + gap)
        cx1, cy1 = cx0 + tw_cell, cy0 + th_cell
        panel(cv, cx0, cy0, cx1, cy1)
        cv.rect(cx0, cy0, cx0 + 6, cy1, accent)
        icon(cv, kind, cx0 + 52, cy0 + 66, 30, accent)
        lines = wrap_text(head, 2.55, 2.55 * 1.1, tw_cell - 108)
        for i, ln in enumerate(lines[:2]):
            draw_text(cv, cx0 + 96, cy0 + 16 + i * 28, ln, 2.55, INK, 2)
        sub_lines = wrap_text(subtext, 1.7, 1.7 * 1.1, tw_cell - 108)
        base = cy0 + 16 + len(lines[:2]) * 28 + 8
        for i, ln in enumerate(sub_lines[:3]):
            draw_text(cv, cx0 + 96, base + i * 19, ln, 1.7, MUTED, 1)

    # ticker, two centred lines
    ty = gy + 3 * th_cell + 2 * gap + 14
    cv.line(32, ty - 8, WIDTH - 32, ty - 8, PANEL_EDGE, 2)
    tscale = 2.0
    for i, ln in enumerate(wrap_text(TICKER, tscale, tscale * 1.1,
                                     WIDTH - 120)):
        twd = text_width(ln, tscale, tscale * 1.1)
        draw_text(cv, (WIDTH - twd) / 2, ty + 6 + i * 26, ln, tscale, GOLD, 2)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else os.path.dirname(
            os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    save_png(build(), os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
