#!/usr/bin/env python3
"""THE DAILY WORLD -- front page for Thursday 3 December 2026.

One image that sums up the world's news of 3 December 2026, drawn
entirely in code for the make.fun news-image-20261203 bounty
("$100 USDC, shared by the top 50").

The page is a newspaper front page: a masthead, a lead obituary for
Warren Buffett, then five more stories (Kim Jong Un in Beijing, a
Chinese space-weapon test, a migrant boat disaster off Mauritania,
Russian strikes on Ukraine, and a winter storm flooding Southern
California), plus a ticker of the day's other news.

Pure Python standard library only. No Pillow, no numpy, no network,
no clock, no randomness, so running the program twice writes
byte-identical PNG bytes. The file contains a small RGB canvas, a
hand-made 5x7 bitmap font, six code-drawn illustrations, and a minimal
PNG encoder built on zlib and struct.

Usage:
    MAKEFUN_OUTPUT_DIR=out python3 main.py
Writes out/entry.png (1024 x 1024). Without MAKEFUN_OUTPUT_DIR it
writes /output/entry.png, the path the harness reads.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# Palette: newsprint paper, black ink, and a small set of flat colours.
PAPER = (252, 248, 238)
INK = (18, 18, 18)
MUTED = (96, 92, 84)
RED = (176, 32, 32)
NAVY = (24, 48, 88)
NAVY_DARK = (16, 30, 58)
SKY = (214, 232, 240)
SEA = (38, 96, 140)
SEA_DARK = (22, 66, 104)
GREY = (118, 116, 108)
GREY_DARK = (74, 72, 66)
CLOUD = (226, 230, 234)
GREEN = (34, 84, 48)
GOLD = (198, 144, 44)
ORANGE = (216, 110, 32)
YELLOW = (238, 196, 64)
CREAM = (240, 228, 200)
BROWN = (122, 82, 44)
BROWN_DARK = (90, 58, 30)
SKIN = (232, 196, 160)
HAIR = (210, 210, 208)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (28, 68, 120)


# ----------------------------------------------------------------------
# 5x7 bitmap font. One glyph = 7 strings of 5 bits ("#" = set pixel).
# The page is set entirely in capitals, so only capitals, digits and
# common punctuation are needed.
# ----------------------------------------------------------------------
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

PITCH = 6  # horizontal advance per glyph, in unscaled pixels


def glyph_width(text, scale):
    """Pixel width of `text` rendered at `scale`."""
    return len(text) * PITCH * scale - scale


def wrap_words(text, max_chars):
    """Greedy word wrap into lines of at most `max_chars` characters."""
    out = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            out.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            if len(cur) + 1 + len(word) <= max_chars:
                cur += " " + word
            else:
                out.append(cur)
                cur = word
        out.append(cur)
    return out


# ----------------------------------------------------------------------
# Canvas: a flat RGB buffer plus the drawing primitives the page needs.
# ----------------------------------------------------------------------
class Page:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def dot(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def fill(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i] = color[0]
                self.buf[i + 1] = color[1]
                self.buf[i + 2] = color[2]

    def rule_h(self, x, y, w, color, thick=1):
        for k in range(thick):
            self.fill(x, y + k, w, 1, color)

    def rule_v(self, x, y, h, color, thick=1):
        for k in range(thick):
            self.fill(x + k, y, 1, h, color)

    def border(self, x, y, w, h, color, thick=2):
        self.rule_h(x, y, w, color, thick)
        self.rule_h(x, y + h - thick, w, color, thick)
        self.rule_v(x, y, h, color, thick)
        self.rule_v(x + w - thick, y, h, color, thick)

    def segment(self, x0, y0, x1, y1, color, thick=1):
        """Bresenham line, `thick` pixels wide."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.fill(x - thick // 2, y - thick // 2, thick, thick, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        """Filled circle."""
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.fill(cx - half, yy, half * 2 + 1, 1, color)

    def ring(self, cx, cy, r, color, thick=3):
        """Circle outline, `thick` pixels wide."""
        for k in range(thick):
            rr = r - k
            for yy in range(cy - rr, cy + rr + 1):
                half = int((rr * rr - (yy - cy) ** 2) ** 0.5)
                self.dot(cx - half, yy, color)
                self.dot(cx + half, yy, color)
            for xx in range(cx - rr, cx + rr + 1):
                half = int((rr * rr - (xx - cx) ** 2) ** 0.5)
                self.dot(xx, cy - half, color)
                self.dot(xx, cy + half, color)

    def tri(self, x0, y0, x1, y1, x2, y2, color):
        """Filled triangle, drawn row by row."""
        pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        for y in range(ay, cy + 1):
            if y < by:
                xa = ax + (bx - ax) * (y - ay) / max(1, by - ay)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            else:
                xa = bx + (cx - bx) * (y - by) / max(1, cy - by)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            lo, hi = int(min(xa, xb)), int(max(xa, xb))
            self.fill(lo, y, hi - lo + 1, 1, color)

    def burst(self, cx, cy, outer, inner, spikes, color):
        """Spiky starburst: alternating outer/inner points around a hub."""
        pts = []
        for i in range(spikes * 2):
            ang = math.pi * i / spikes - math.pi / 2
            r = outer if i % 2 == 0 else inner
            pts.append((cx + int(r * math.cos(ang)),
                        cy + int(r * math.sin(ang))))
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.tri(cx, cy, x0, y0, x1, y1, color)

    # ------------------------------------------------------------ text
    def char(self, x, y, ch, scale, color):
        rows = GLYPHS.get(ch.upper(), GLYPHS["?"])
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "1":
                    self.fill(x + c * scale, y + r * scale,
                              scale, scale, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            self.char(cx, y, ch, scale, color)
            cx += PITCH * scale
        return cx

    def text_centred(self, x, y, w, s, scale, color):
        self.text(x + (w - glyph_width(s, scale)) // 2, y, s, scale, color)

    def paragraph(self, x, y, w, s, scale, color):
        """Wrapped paragraph; returns the y just below the last line."""
        leading = 7 * scale + 3
        max_chars = max(1, w // (PITCH * scale))
        for line in wrap_words(s, max_chars):
            self.text(x, y, line, scale, color)
            y += leading
        return y


# ----------------------------------------------------------------------
# Illustrations: six small scenes, one per story, all drawn in code.
# Each takes the page, the top-left corner of its frame, and the frame
# size, and draws inside that frame with a 2px ink border.
# ----------------------------------------------------------------------
def pic_buffett(p, x, y, w, h):
    """Warren Buffett portrait over a rising Berkshire chart."""
    p.fill(x, y, w, h, NAVY)
    cx, cy = x + w // 2, y + h // 2 - 18
    # faint rays fanning out behind the head, kept inside the frame
    for k in range(-4, 5):
        p.segment(cx, cy, cx + k * 38, y + 6, (36, 68, 116), 2)
    # suit: shoulders and torso
    p.tri(x + 62, y + h - 26, x + w - 62, y + h - 26,
          x + w // 2 + 78, y + 128, NAVY_DARK)
    p.tri(x + 62, y + h - 26, x + w - 62, y + h - 26,
          x + w // 2 - 78, y + 128, NAVY_DARK)
    p.fill(x + w // 2 - 80, y + 128, 160, h - 128 - 26, NAVY_DARK)
    # shirt V and tie
    p.tri(x + w // 2 - 26, y + 130, x + w // 2 + 26, y + 130,
          x + w // 2, y + 168, WHITE)
    p.fill(x + w // 2 - 7, y + 148, 14, h - 148 - 26, RED)
    # rising bar chart along the bottom
    base = y + h - 26
    bars = [18, 26, 22, 34, 30, 44, 40, 52]
    bw = (w - 40) // len(bars)
    for i, bh in enumerate(bars):
        p.fill(x + 20 + i * bw, base - bh, bw - 6, bh, GOLD)
    p.rule_h(x + 14, base, w - 28, GOLD, 2)
    # head, grey hair, glasses, smile
    p.disc(cx, cy, 44, SKIN)
    p.disc(cx - 6, cy - 34, 34, HAIR)
    p.fill(cx - 40, cy - 30, 80, 22, NAVY)
    p.disc(cx, cy - 8, 44, SKIN)
    p.fill(cx - 44, cy - 12, 88, 10, SKIN)
    p.ring(cx - 19, cy + 2, 13, INK, 2)
    p.ring(cx + 19, cy + 2, 13, INK, 2)
    p.rule_h(cx - 6, cy + 2, 12, INK, 2)
    p.segment(cx - 12, cy + 24, cx + 12, cy + 24, INK, 2)
    p.border(x, y, w, h, INK, 2)


def pic_train(p, x, y, w, h):
    """Kim Jong Un's armoured train rolling into Beijing."""
    p.fill(x, y, w, h, SKY)
    p.disc(x + w - 46, y + 30, 18, YELLOW)  # sun
    # skyline blocks and a low wall
    p.fill(x, y + h - 58, w, 58, (196, 206, 214))
    for i in range(6):
        p.fill(x + 14 + i * 74, y + h - 84, 44, 26, (176, 188, 198))
    # Chinese flag (red, five yellow stars)
    p.rule_v(x + 30, y + 14, 52, INK, 3)
    p.fill(x + 33, y + 14, 46, 30, RED)
    for fx, fy in [(40, 22), (52, 20), (62, 24), (52, 30), (64, 32)]:
        p.disc(x + fx, y + fy, 2, YELLOW)
    # North Korean flag (white with blue bands and red centre)
    p.rule_v(x + w - 82, y + 14, 52, INK, 3)
    p.fill(x + w - 79, y + 14, 46, 30, WHITE)
    p.fill(x + w - 79, y + 14, 46, 6, BLUE)
    p.fill(x + w - 79, y + 38, 46, 6, BLUE)
    p.fill(x + w - 79, y + 22, 46, 14, RED)
    p.disc(x + w - 56, y + 29, 6, WHITE)
    # train body with gold trim and lit windows
    ty = y + h - 96
    p.fill(x + 40, ty, w - 80, 52, GREEN)
    p.fill(x + 40, ty, w - 80, 8, GOLD)
    p.fill(x + 40, ty + 44, w - 80, 8, GOLD)
    for i in range(6):
        p.fill(x + 58 + i * 62, ty + 14, 40, 22, YELLOW)
        p.rule_v(x + 58 + i * 62 + 20, ty + 14, 22, GREEN, 2)
    # wheels and rails
    for i in range(5):
        p.disc(x + 78 + i * 74, ty + 58, 10, INK)
        p.disc(x + 78 + i * 74, ty + 58, 4, GREY)
    p.rule_h(x + 10, ty + 70, w - 20, INK, 3)
    p.rule_h(x + 10, ty + 80, w - 20, INK, 2)
    p.border(x, y, w, h, INK, 2)


def pic_satellite(p, x, y, w, h):
    """A satellite in low Earth orbit; a test flash on its path."""
    p.fill(x, y, w, h, (10, 16, 34))
    # fixed stars
    for sx, sy in [(24, 18), (70, 44), (130, 14), (200, 40), (260, 16),
                   (330, 48), (400, 20), (440, 60), (30, 80), (180, 70),
                   (300, 84), (420, 90), (90, 92), (240, 96)]:
        p.fill(x + sx, y + sy, 3, 3, WHITE)
    # dotted orbit ellipse
    cx, cy = x + w // 2, y + h // 2 + 8
    for deg in range(0, 360, 3):
        a = math.radians(deg)
        px = cx + int(200 * math.cos(a))
        py = cy + int(34 * math.sin(a))
        p.fill(px, py, 2, 2, (120, 160, 200))
    # Earth's cap: rows of a circle whose centre sits below the frame
    ecx = x + w // 2
    ecy = y + h + 64
    for yy in range(y + h - 30, y + h):
        dy = yy - ecy
        half = int((96 * 96 - dy * dy) ** 0.5)
        p.fill(ecx - half, yy, half * 2 + 1, 1, SEA)
    # solar panels, body, dish
    px, py = x + w // 2 - 108, y + 34
    p.fill(px, py, 74, 26, BLUE)
    p.fill(px + 142, py, 74, 26, BLUE)
    for i in range(1, 5):
        p.rule_v(px + i * 14, py, 26, (140, 180, 220), 1)
        p.rule_v(px + 142 + i * 14, py, 26, (140, 180, 220), 1)
    p.fill(x + w // 2 - 34, y + 30, 68, 34, GOLD)
    p.fill(x + w // 2 - 34, y + 30, 68, 6, YELLOW)
    p.disc(x + w // 2, y + 30, 8, WHITE)
    # the weapon-test flash
    fx, fy = x + w - 66, y + 26
    p.burst(fx, fy, 22, 9, 8, YELLOW)
    p.burst(fx, fy, 12, 5, 8, ORANGE)
    p.disc(fx, fy, 4, WHITE)
    p.border(x, y, w, h, INK, 2)


def pic_boat(p, x, y, w, h):
    """A migrant boat on rough seas off Mauritania."""
    p.fill(x, y, w, h, SKY)
    p.disc(x + w - 40, y + 22, 16, (240, 220, 160))  # low pale sun
    # sea with white wave marks
    p.fill(x, y + h - 46, w, 46, SEA)
    p.fill(x, y + h - 46, w, 4, SEA_DARK)
    for wx in range(0, w, 46):
        p.segment(x + wx, y + h - 30, x + wx + 22, y + h - 22, WHITE, 2)
        p.segment(x + wx + 12, y + h - 14, x + wx + 34, y + h - 8, WHITE, 2)
    # hull: a long trapezoid with a slanted bow, sitting in the water
    hx, hy = x + 34, y + h - 66
    p.fill(hx + 14, hy, w - 96, 22, BROWN)
    p.tri(hx + 14, hy, hx + 14, hy + 22, hx - 2, hy + 22, BROWN)
    p.tri(hx + w - 82, hy, hx + w - 82, hy + 22, hx + w - 66, hy + 22, BROWN)
    p.fill(hx + 14, hy, w - 96, 6, BROWN_DARK)
    # mast and two sails, ink-outlined so they read against the sky
    mx = x + w // 2
    p.rule_v(mx, y + 6, hy - y - 6, INK, 3)
    p.tri(mx, y + 8, mx, hy - 2, mx + 72, hy - 6, WHITE)
    p.segment(mx, y + 8, mx + 72, hy - 6, INK, 1)
    p.segment(mx + 72, hy - 6, mx, hy - 2, INK, 1)
    p.tri(mx, y + 8, mx, hy - 2, mx - 50, hy - 6, CREAM)
    p.segment(mx, y + 8, mx - 50, hy - 6, INK, 1)
    p.segment(mx - 50, hy - 6, mx, hy - 2, INK, 1)
    # people crowded in the boat
    for i in range(5):
        skin = (200, 120, 90) if i % 2 else SKIN
        p.disc(x + 66 + i * 40, hy - 6, 7, skin)
    # a life ring floating beside the boat
    rx, ry = x + w - 52, y + h - 26
    p.ring(rx, ry, 13, ORANGE, 6)
    p.fill(rx - 15, ry - 3, 6, 6, WHITE)
    p.fill(rx + 9, ry - 3, 6, 6, WHITE)
    p.border(x, y, w, h, INK, 2)


def pic_embassy(p, x, y, w, h):
    """The German embassy in Kyiv: columns, flag, blast above the roof."""
    p.fill(x, y, w, h, (232, 226, 214))
    # smoke drifting from the roof
    for sx, sy, sr in [(44, 26, 16), (70, 16, 20), (100, 28, 14)]:
        p.disc(x + sx, y + sy, sr, GREY)
    # blast starburst over the roof corner
    bx, by = x + w - 58, y + 34
    p.burst(bx, by, 30, 12, 9, YELLOW)
    p.burst(bx, by, 17, 7, 9, ORANGE)
    p.disc(bx, by, 6, RED)
    # the building: pediment, columns, door
    by0 = y + h - 78
    p.tri(x + 30, by0, x + w - 30, by0, x + w // 2, by0 - 26, GREY_DARK)
    p.fill(x + 30, by0, w - 60, 78, (176, 170, 158))
    for i in range(5):
        cx = x + 52 + i * 52
        p.fill(cx, by0 + 8, 14, 70, WHITE)
        p.fill(cx - 3, by0 + 4, 20, 6, WHITE)
    p.fill(x + w // 2 - 16, by0 + 40, 32, 38, INK)
    # German flag on a pole (black-red-gold)
    p.rule_v(x + w - 34, y + h - 96, 96, INK, 3)
    p.fill(x + w - 31, y + h - 96, 30, 8, BLACK)
    p.fill(x + w - 31, y + h - 88, 30, 8, RED)
    p.fill(x + w - 31, y + h - 80, 30, 8, GOLD)
    # cracks running down from the blast
    p.segment(x + w - 90, by0 + 6, x + w - 70, by0 + 30, INK, 2)
    p.segment(x + w - 70, by0 + 30, x + w - 84, by0 + 52, INK, 2)
    p.border(x, y, w, h, INK, 2)


def pic_storm(p, x, y, w, h):
    """Winter storm over Southern California: cloud, rain, flood."""
    p.fill(x, y, w, h, (200, 208, 216))
    # heavy storm cloud
    for cx, cy, cr in [(70, 34, 26), (110, 24, 30), (150, 36, 26),
                       (200, 26, 28), (240, 38, 22)]:
        p.disc(x + cx, y + cy, cr, GREY_DARK)
    p.fill(x + 44, y + 40, 220, 22, GREY_DARK)
    # lightning bolt, kept inside the frame
    lx, ly = x + 150, y + 52
    p.tri(lx, ly, lx + 18, ly, lx + 6, ly + 20, YELLOW)
    p.tri(lx + 6, ly + 20, lx + 22, ly + 20, lx + 2, ly + 38, YELLOW)
    # slanted rain
    for i in range(12):
        rx = x + 16 + i * 24
        p.segment(rx, y + 62, rx - 8, y + 88, SEA, 2)
    # flooded street
    p.fill(x, y + h - 34, w, 34, SEA)
    p.fill(x, y + h - 34, w, 4, SEA_DARK)
    for wx in range(0, w, 40):
        p.segment(x + wx, y + h - 20, x + wx + 20, y + h - 14, WHITE, 2)
    # half-submerged house
    hx = x + 30
    p.fill(hx, y + h - 62, 74, 28, BROWN)
    p.tri(hx - 6, y + h - 62, hx + 80, y + h - 62, hx + 37, y + h - 86, RED)
    p.fill(hx + 28, y + h - 50, 18, 16, YELLOW)
    # car roof poking out of the water
    p.fill(x + w - 96, y + h - 44, 66, 12, RED)
    p.fill(x + w - 84, y + h - 54, 40, 12, RED)
    p.border(x, y, w, h, INK, 2)


# ----------------------------------------------------------------------
# Page assembly
# ----------------------------------------------------------------------
def story_block(p, x, y, w, kicker, headline, body,
                head_scale, body_scale, pic=None, pic_h=0):
    """One story: optional illustration, red kicker, headline, body.

    Returns the y just below the block.
    """
    if pic is not None:
        pic(p, x, y, w, pic_h)
        y += pic_h + 10
    p.text(x, y, kicker, 1, RED)
    y += 12
    max_chars = max(1, w // (PITCH * head_scale))
    for line in wrap_words(headline, max_chars):
        p.text(x, y, line, head_scale, INK)
        y += 7 * head_scale + 4
    y += 2
    return p.paragraph(x, y, w, body, body_scale, INK)


def build_page():
    p = Page(W, H, PAPER)
    m = 24                      # outer margin
    w = W - 2 * m               # text width

    # ---- masthead ----
    p.rule_h(m, 14, w, INK, 3)
    p.text_centred(m, 26, w, "THE DAILY WORLD", 7, INK)
    p.text_centred(m, 82, w, "THURSDAY 3 DECEMBER 2026", 2, RED)
    p.rule_h(m, 106, w, INK, 2)
    p.rule_h(m, 110, w, INK, 1)
    p.text(m, 118, "THE WORLD'S NEWS IN ONE PAGE", 1, MUTED)
    right = "SIX STORIES - SIX CORNERS OF THE WORLD"
    p.text(W - m - glyph_width(right, 1), 118, right, 1, MUTED)

    # ---- lead story: Buffett, portrait on the right ----
    y = 140
    p.text(m, y, "OBITUARY - BUSINESS", 1, RED)
    y += 13
    p.text(m, y, "BUFFETT DIES AT 96", 3, INK)
    y += 7 * 3 + 6
    y = p.paragraph(m, y, 600,
                    "WARREN BUFFETT, THE LEGENDARY INVESTOR WHO BUILT "
                    "BERKSHIRE HATHAWAY INTO A GIANT, HAS DIED AT 96. "
                    "LEADERS AND INVESTORS AROUND THE WORLD PAID TRIBUTE "
                    "TO THE 'ORACLE OF OMAHA'.", 2, INK)
    p.text(m, y + 4, "TRIBUTES FROM OBAMA, CLINTON AND MARKETS WORLDWIDE",
           1, MUTED)
    pic_buffett(p, 660, 140, 340, 232)
    p.text_centred(660, 378, 340, "THE ORACLE OF OMAHA, 1930-2026", 1, MUTED)

    p.rule_h(m, 392, w, INK, 2)

    # ---- second row: Kim in Beijing, space weapon ----
    y = 408
    col2 = (w - 24) // 2
    end_a = story_block(p, m, y, col2, "ASIA - DIPLOMACY",
                        "KIM IN BEIJING FOR FIRST STATE VISIT IN 15 YEARS",
                        "NORTH KOREA'S KIM JONG UN ARRIVED BY ARMOURED "
                        "TRAIN FOR A STATE VISIT AT XI JINPING'S "
                        "INVITATION. THE TWO LEADERS PLEDGED CLOSER "
                        "POLITICAL, ECONOMIC AND SECURITY TIES.",
                        2, 1, pic=pic_train, pic_h=104)
    end_b = story_block(p, m + col2 + 24, y, col2, "SPACE - SECURITY",
                        "CHINA TESTED SPACE WEAPON IN ORBIT, PENTAGON SAYS",
                        "CHINA TESTED A NEW SPACE-BASED WEAPON IN LOW "
                        "EARTH ORBIT IN OCTOBER, REUTERS REPORTED, "
                        "CITING FOUR SOURCES. THE PENTAGON CONFIRMED "
                        "THE TEST.",
                        2, 1, pic=pic_satellite, pic_h=104)
    _ = max(end_a, end_b)  # both columns end above the rule below
    p.rule_h(m, 668, w, INK, 2)

    # ---- third row: Mauritania, Ukraine, California ----
    y = 684
    col3 = (w - 40) // 3
    story_block(p, m, y, col3, "AFRICA - MIGRATION",
                "224 DEAD AS MIGRANT BOAT SINKS OFF MAURITANIA",
                "AT LEAST 224 PEOPLE DIED AFTER A BOAT CARRYING "
                "MIGRANTS CAPSIZED OFF THE MAURITANIAN COAST, ONE OF "
                "THE DEADLIEST MIGRANT DISASTERS OF THE YEAR.",
                2, 1, pic=pic_boat, pic_h=96)
    story_block(p, m + col3 + 20, y, col3, "EUROPE - WAR",
                "24 KILLED AS RUSSIA HITS KYIV; GERMAN EMBASSY DAMAGED",
                "RUSSIAN STRIKES ACROSS UKRAINE KILLED 24 PEOPLE, "
                "OFFICIALS SAID. A DRONE DAMAGED THE GERMAN EMBASSY "
                "IN KYIV; BERLIN SAID IT WILL KEEP BACKING UKRAINE.",
                2, 1, pic=pic_embassy, pic_h=96)
    story_block(p, m + 2 * (col3 + 20), y, col3, "AMERICA - WEATHER",
                "STORM FLOODS SOUTHERN CALIFORNIA; LA UNDER EMERGENCY",
                "A POWERFUL WINTER STORM BROUGHT LIFE-THREATENING "
                "FLASH FLOODS TO SOUTHERN CALIFORNIA. ONE MAN DIED "
                "IN VENTURA COUNTY; LOS ANGELES DECLARED AN EMERGENCY.",
                2, 1, pic=pic_storm, pic_h=96)

    # ---- footer ticker ----
    p.rule_h(m, 920, w, INK, 2)
    p.text(m, 932, "ALSO TODAY:", 2, RED)
    p.paragraph(m, 932 + 26, w,
                "MICHAEL CAINE DIES AT 93 * NOVEMBER: FIRST MONTH MORE "
                "THAN 2C ABOVE PRE-INDUSTRIAL LEVELS * EPSTEIN FILES "
                "BILL HEADS TO TRUMP'S DESK AFTER SENATE PASSAGE * "
                "OXFORD WORD OF THE YEAR: 'SLOPAGANDA' * INDIA'S LOK "
                "SABHA PASSES DELIMITATION BILL, 850 SEATS",
                1, INK)
    p.rule_h(m, 1006, w, INK, 3)
    return p


# ----------------------------------------------------------------------
# Minimal PNG encoder: signature, IHDR, one compressed IDAT, IEND.
# ----------------------------------------------------------------------
def _png_chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(page):
    raw = bytearray()
    row = page.w * 3
    for yy in range(page.h):
        raw.append(0)  # filter type 0 (none) for every scanline
        start = yy * row
        raw += page.buf[start:start + row]
    ihdr = struct.pack(">IIBBBBB", page.w, page.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _png_chunk(b"IHDR", ihdr)
    png += _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _png_chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    page = build_page()
    data = encode_png(page)
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), page.w, page.h))


if __name__ == "__main__":
    main()
