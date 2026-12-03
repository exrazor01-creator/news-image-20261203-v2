#!/usr/bin/env python3
"""THE DAILY WORLD -- Thursday 3 December 2026.

A one-page newspaper drawn from scratch with the Python standard
library only. Every pixel is computed here: a hand-made 3x5 bitmap
font, geometric illustrations, and a zlib+struct PNG encoder.
Writes entry.png (1024x1024) into $MAKEFUN_OUTPUT_DIR (/output).
No network, no clock, no randomness -- the output is byte-identical
on every run.
"""

import math
import os
import struct
import zlib

W = H = 1024

PAPER = (247, 242, 230)
PAPER_DIM = (238, 231, 214)
INK = (22, 22, 22)
RED = (164, 31, 31)
BLUE = (31, 58, 110)
GREY = (96, 92, 84)
SKY = (36, 90, 120)
FLAME = (198, 84, 24)
WHITE = (255, 255, 255)
BLACK = (12, 12, 12)

# ---------------------------------------------------------------- font
# Each glyph is five rows of three cells; '#' is ink, '.' is empty.
# Lowercase letters are real small forms, not scaled capitals.

GLYPH = {
    "0": ("###", "#.#", "#.#", "#.#", "###"),
    "1": (".#.", "##.", ".#.", ".#.", "###"),
    "2": ("###", "..#", "###", "#..", "###"),
    "3": ("###", "..#", "###", "..#", "###"),
    "4": ("#.#", "#.#", "###", "..#", "..#"),
    "5": ("###", "#..", "###", "..#", "###"),
    "6": ("###", "#..", "###", "#.#", "###"),
    "7": ("###", "..#", ".#.", ".#.", ".#."),
    "8": ("###", "#.#", "###", "#.#", "###"),
    "9": ("###", "#.#", "###", "..#", "###"),
    "A": (".#.", "#.#", "###", "#.#", "#.#"),
    "B": ("##.", "#.#", "##.", "#.#", "##."),
    "C": (".##", "#..", "#..", "#..", ".##"),
    "D": ("##.", "#.#", "#.#", "#.#", "##."),
    "E": ("###", "#..", "##.", "#..", "###"),
    "F": ("###", "#..", "##.", "#..", "#.."),
    "G": (".##", "#..", "#.#", "#.#", ".##"),
    "H": ("#.#", "#.#", "###", "#.#", "#.#"),
    "I": ("###", ".#.", ".#.", ".#.", "###"),
    "J": ("..#", "..#", "..#", "#.#", ".#."),
    "K": ("#.#", "#.#", "##.", "#.#", "#.#"),
    "L": ("#..", "#..", "#..", "#..", "###"),
    "M": ("#.#", "###", "#.#", "#.#", "#.#"),
    "N": ("#.#", "###", "###", "#.#", "#.#"),
    "O": (".#.", "#.#", "#.#", "#.#", ".#."),
    "P": ("##.", "#.#", "##.", "#..", "#.."),
    "Q": (".#.", "#.#", "#.#", "##.", ".##"),
    "R": ("##.", "#.#", "##.", "#.#", "#.#"),
    "S": (".##", "#..", ".#.", "..#", "##."),
    "T": ("###", ".#.", ".#.", ".#.", ".#."),
    "U": ("#.#", "#.#", "#.#", "#.#", "###"),
    "V": ("#.#", "#.#", "#.#", "#.#", ".#."),
    "W": ("#.#", "#.#", "#.#", "###", "###"),
    "X": ("#.#", "#.#", ".#.", "#.#", "#.#"),
    "Y": ("#.#", "#.#", ".#.", ".#.", ".#."),
    "Z": ("###", "..#", ".#.", "#..", "###"),
    "a": ("...", ".##", "#.#", "###", ".##"),
    "b": ("#..", "##.", "#.#", "#.#", "##."),
    "c": ("...", ".##", "#..", "#..", ".##"),
    "d": ("..#", ".##", "#.#", "#.#", ".##"),
    "e": ("...", ".##", "###", "#..", ".##"),
    "f": (".##", "#..", "##.", "#..", "#.."),
    "g": ("...", ".##", "#.#", ".##", "..#"),
    "h": ("#..", "#..", "##.", "#.#", "#.#"),
    "i": (".#.", "...", "##.", ".#.", "###"),
    "j": ("..#", "...", "..#", "..#", "##."),
    "k": ("#..", "#.#", "##.", "#.#", "#.#"),
    "l": ("##.", ".#.", ".#.", ".#.", "###"),
    "m": ("...", "###", "###", "#.#", "#.#"),
    "n": ("...", "##.", "#.#", "#.#", "#.#"),
    "o": ("...", ".#.", "#.#", "#.#", ".#."),
    "p": ("...", "##.", "#.#", "##.", "#.."),
    "q": ("...", ".##", "#.#", ".##", "..#"),
    "r": ("...", "##.", "#.#", "#..", "#.."),
    "s": ("...", ".##", "#..", ".#.", "##."),
    "t": (".#.", "###", ".#.", ".#.", ".##"),
    "u": ("...", "#.#", "#.#", "#.#", ".##"),
    "v": ("...", "#.#", "#.#", "#.#", ".#."),
    "w": ("...", "#.#", "#.#", "###", "###"),
    "x": ("...", "#.#", ".#.", "#.#", "#.#"),
    "y": ("...", "#.#", "#.#", ".##", "..#"),
    "z": ("...", "###", ".#.", "#..", "###"),
    " ": ("...", "...", "...", "...", "..."),
    ".": ("...", "...", "...", "...", ".#."),
    ",": ("...", "...", "...", ".#.", "#.."),
    ":": ("...", ".#.", "...", ".#.", "..."),
    ";": ("...", ".#.", "...", ".#.", "#.."),
    "!": (".#.", ".#.", ".#.", "...", ".#."),
    "?": ("###", "..#", ".##", "...", ".#."),
    "'": (".#.", ".#.", "...", "...", "..."),
    '"': ("#.#", "#.#", "...", "...", "..."),
    "-": ("...", "...", "###", "...", "..."),
    "(": ("..#", ".#.", ".#.", ".#.", "..#"),
    ")": ("#..", ".#.", ".#.", ".#.", "#.."),
    "/": ("..#", "..#", ".#.", "#..", "#.."),
    "%": ("#.#", "..#", ".#.", "#..", "#.#"),
    "&": (".#.", "#.#", ".#.", "#.#", ".##"),
    "+": ("...", ".#.", "###", ".#.", "..."),
    "=": ("...", "###", "...", "###", "..."),
    "*": ("...", "#.#", ".#.", "#.#", "..."),
    "$": (".#.", "###", ".#.", "###", ".#."),
    "#": ("#.#", "###", "#.#", "###", "#.#"),
    "°": (".#.", "#.#", ".#.", "...", "..."),
    ">": ("#..", ".#.", "..#", ".#.", "#.."),
    "<": ("..#", ".#.", "#..", ".#.", "..#"),
    "_": ("...", "...", "...", "...", "###"),
    "•": ("...", ".#.", "###", ".#.", "..."),
}

# Normalise fancy punctuation to the glyphs we own.
NORMALISE = {
    "’": "'", "‘": "'", "“": '"', "”": '"',
    "—": "-", "–": "-", "≥": "+", "·": "•",
}


def glyph_of(ch):
    ch = NORMALISE.get(ch, ch)
    return GLYPH.get(ch, GLYPH["?"])


# ------------------------------------------------------------- canvas
class Sheet:
    """An RGB raster with tiny drawing primitives."""

    def __init__(self):
        self.buf = bytearray(W * H * 3)
        for i in range(0, len(self.buf), 3):
            self.buf[i] = PAPER[0]
            self.buf[i + 1] = PAPER[1]
            self.buf[i + 2] = PAPER[2]

    def dot(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def box(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.dot(xx, yy, c)

    def frame(self, x, y, w, h, c, t=1):
        for k in range(t):
            self.box(x + k, y + k, w - 2 * k, 1, c)
            self.box(x + k, y + h - 1 - k, w - 2 * k, 1, c)
            self.box(x + k, y + k, 1, h - 2 * k, c)
            self.box(x + w - 1 - k, y + k, 1, h - 2 * k, c)

    def hline(self, x, y, n, c, t=1):
        for k in range(t):
            for xx in range(x, x + n):
                self.dot(xx, y + k, c)

    def vline(self, x, y, n, c, t=1):
        for k in range(t):
            for yy in range(y, y + n):
                self.dot(x + k, yy, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.dot(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            half = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
            for xx in range(cx - half, cx + half + 1):
                self.dot(xx, yy, c)

    def ring(self, cx, cy, r, c, t=1):
        for k in range(t):
            rr = r - k
            for deg in range(360):
                a = math.radians(deg)
                self.dot(int(cx + rr * math.cos(a)),
                         int(cy + rr * math.sin(a)), c)

    def arc(self, cx, cy, r, a0, a1, c):
        for deg in range(a0, a1 + 1):
            a = math.radians(deg)
            self.dot(int(cx + r * math.cos(a)),
                     int(cy + r * math.sin(a)), c)

    def ellipse(self, cx, cy, rx, ry, c):
        for deg in range(360):
            a = math.radians(deg)
            self.dot(int(cx + rx * math.cos(a)),
                     int(cy + ry * math.sin(a)), c)

    def tri(self, ax, ay, bx, by, cx, cy, c):
        """Scanline-filled triangle."""
        pts = sorted([(ax, ay), (bx, by), (cx, cy)], key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return
        for yy in range(y0, y2 + 1):
            if yy < y1:
                xa = x0 + (x1 - x0) * (yy - y0) / max(1, y1 - y0)
                xb = x0 + (x2 - x0) * (yy - y0) / max(1, y2 - y0)
            else:
                xa = x1 + (x2 - x1) * (yy - y1) / max(1, y2 - y1)
                xb = x0 + (x2 - x0) * (yy - y0) / max(1, y2 - y0)
            lo, hi = int(min(xa, xb)), int(max(xa, xb))
            for xx in range(lo, hi + 1):
                self.dot(xx, yy, c)

    # -- text ------------------------------------------------------
    def stamp(self, ch, x, y, sc, c):
        rows = glyph_of(ch)
        for r, row in enumerate(rows):
            for col, cell in enumerate(row):
                if cell == "#":
                    self.box(x + col * sc, y + r * sc, sc, sc, c)

    def textw(self, txt, sc, track=2):
        if not txt:
            return 0
        return len(txt) * (3 * sc + track) - track

    def write(self, txt, x, y, sc, c, track=2):
        cx = x
        for ch in txt:
            self.stamp(ch, cx, y, sc, c)
            cx += 3 * sc + track
        return cx - track - x

    def centre(self, txt, y, sc, c, track=2):
        w = self.textw(txt, sc, track)
        self.write(txt, (W - w) // 2, y, sc, c, track)

    def flow(self, txt, x, y, w, sc, c, lead=4, track=1):
        """Word-wrap a paragraph; returns the y below the last line."""
        words = txt.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if self.textw(trial, sc, track) <= w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        yy = y
        for ln in lines:
            self.write(ln, x, yy, sc, c, track)
            yy += 5 * sc + lead
        return yy


# ------------------------------------------------------- illustrations
def draw_portrait(sh, x, y, w, h):
    """Halftone bust of the lead subject inside a framed box."""
    sh.frame(x, y, w, h, INK, 2)
    for gy in range(y + 12, y + h - 62, 15):
        for gx in range(x + 12, x + w - 12, 15):
            sh.disc(gx, gy, 1, GREY)
    cx = x + w // 2
    cy = y + 88
    # shoulders and tie
    sh.box(cx - 92, y + 148, 184, h - 156, INK)
    sh.tri(cx - 12, y + 148, cx + 12, y + 148, cx, y + 176, PAPER)
    # head
    sh.disc(cx, cy, 50, (233, 224, 207))
    sh.ring(cx, cy, 50, INK, 2)
    # hair: grey arc over the top of the head
    sh.arc(cx, cy - 4, 48, 195, 345, GREY)
    sh.arc(cx, cy - 4, 44, 200, 340, GREY)
    # glasses
    sh.ring(cx - 23, cy + 2, 13, INK, 2)
    sh.ring(cx + 23, cy + 2, 13, INK, 2)
    sh.hline(cx - 10, cy + 2, 20, INK, 2)
    sh.hline(cx - 38, cy + 2, 4, INK, 2)
    sh.hline(cx + 34, cy + 2, 4, INK, 2)
    # eyes, nose, smile
    sh.disc(cx - 23, cy + 2, 2, INK)
    sh.disc(cx + 23, cy + 2, 2, INK)
    sh.vline(cx, cy + 8, 12, INK, 2)
    sh.arc(cx, cy + 18, 16, 20, 160, INK)


def draw_train(sh, x, y, w, h):
    """Armoured train: engine, carriage, wheels, rails, smoke."""
    sh.box(x, y, w, h, PAPER_DIM)
    sh.frame(x, y, w, h, INK, 1)
    for gx in range(x + 14, x + w - 14, 26):
        sh.disc(gx, y + 12, 1, GREY)
    # smoke puffs above the engine
    sh.disc(x + 62, y + 14, 7, GREY)
    sh.disc(x + 80, y + 8, 5, GREY)
    sh.disc(x + 96, y + 14, 6, GREY)
    # engine and carriage
    sh.box(x + 30, y + 26, 130, 34, RED)
    sh.box(x + 30, y + 26, 130, 6, INK)
    sh.box(x + 172, y + 26, 150, 34, BLUE)
    for wx in (x + 44, x + 84, x + 124, x + 190, x + 232, x + 274):
        sh.box(wx, y + 34, 22, 16, WHITE)
        sh.frame(wx, y + 34, 22, 16, INK, 1)
    # wheels and rails
    for wx in (x + 56, x + 128, x + 200, x + 292):
        sh.disc(wx, y + 68, 8, INK)
        sh.disc(wx, y + 68, 3, PAPER)
    sh.hline(x + 8, y + 80, w - 16, INK, 2)
    sh.hline(x + 8, y + 86, w - 16, INK, 1)
    for sx in range(x + 16, x + w - 16, 34):
        sh.vline(sx, y + 80, 7, INK, 2)


def draw_satellite(sh, x, y, w, h):
    """Satellite on an elliptical low orbit, with stars."""
    sh.box(x, y, w, h, (24, 28, 44))
    sh.frame(x, y, w, h, INK, 1)
    for gx in range(x + 16, x + w - 16, 42):
        for gy in (y + 12, y + 26):
            sh.disc(gx, gy, 1, WHITE)
    cx, cy = x + w // 2, y + h // 2 + 6
    sh.ellipse(cx, cy, 190, 30, GREY)
    # solar panels and body
    sh.box(cx - 96, cy - 26, 62, 12, BLUE)
    sh.box(cx + 34, cy - 26, 62, 12, BLUE)
    sh.frame(cx - 96, cy - 26, 62, 12, WHITE, 1)
    sh.frame(cx + 34, cy - 26, 62, 12, WHITE, 1)
    sh.box(cx - 32, cy - 30, 64, 20, (210, 205, 190))
    sh.frame(cx - 32, cy - 30, 64, 20, WHITE, 1)
    sh.disc(cx, cy - 20, 4, RED)
    # antenna and dish
    sh.line(cx + 20, cy - 30, cx + 44, cy - 52, WHITE)
    sh.disc(cx + 44, cy - 52, 3, RED)
    sh.line(cx - 20, cy - 10, cx - 44, cy + 12, WHITE)
    # Earth glow at the bottom edge
    sh.arc(cx, y + h + 26, 120, 200, 340, SKY)
    sh.arc(cx, y + h + 26, 116, 205, 335, SKY)


def draw_boat(sh, x, y, w, h):
    """Overloaded boat on a rough sea, seen from the side."""
    sh.box(x, y, w, h, (214, 230, 236))
    sh.frame(x, y, w, h, INK, 1)
    # sun
    sh.disc(x + w - 46, y + 18, 10, (226, 178, 60))
    sh.ring(x + w - 46, y + 18, 10, INK, 1)
    # sea: three wavy rules
    for wy in (y + 58, y + 70, y + 82):
        for sx in range(x + 10, x + w - 10, 18):
            sh.hline(sx, wy, 10, SKY, 2)
    # hull: trapezoid filled row by row
    for yy in range(y + 46, y + 62):
        span = 150 - (yy - (y + 46)) * 4
        cx = x + w // 2
        sh.hline(cx - span // 2, yy, span, (122, 74, 40), 1)
    sh.hline(x + w // 2 - 78, y + 46, 156, INK, 2)
    # mast and sail
    cx = x + w // 2
    sh.vline(cx + 6, y + 12, 36, INK, 2)
    sh.tri(cx + 8, y + 14, cx + 8, y + 44, cx + 62, y + 44, WHITE)
    sh.tri(cx + 4, y + 14, cx + 4, y + 44, cx - 40, y + 44, PAPER_DIM)
    # people aboard
    for px in (cx - 52, cx - 28, cx - 4, cx + 22, cx + 46):
        sh.disc(px, y + 40, 4, INK)


def draw_embassy(sh, x, y, w, h):
    """A civic building with a shattered roofline and a fire."""
    sh.box(x, y, w, h, PAPER_DIM)
    sh.frame(x, y, w, h, INK, 1)
    bx, by = x + 60, y + 26
    bw, bh = 200, 52
    # broken roofline
    sh.line(bx, by, bx + 40, by - 10, INK)
    sh.line(bx + 40, by - 10, bx + 80, by, INK)
    sh.line(bx + 80, by, bx + 120, by - 12, INK)
    sh.line(bx + 120, by - 12, bx + 160, by, INK)
    sh.line(bx + 160, by, bx + bw, by, INK)
    # walls and windows
    sh.box(bx, by, bw, bh, (226, 216, 196))
    sh.frame(bx, by, bw, bh, INK, 2)
    for wx in range(bx + 16, bx + bw - 16, 34):
        for wy in (by + 12, by + 30):
            sh.box(wx, wy, 16, 12, BLUE)
            sh.frame(wx, wy, 16, 12, INK, 1)
    # flag on a pole
    sh.vline(bx + bw + 34, by - 16, 62, INK, 2)
    sh.box(bx + bw + 36, by - 16, 30, 14, RED)
    # flames licking the left side
    sh.tri(bx - 34, by + bh, bx - 10, by + bh, bx - 22, by + 12, FLAME)
    sh.tri(bx - 26, by + bh, bx - 2, by + bh, bx - 14, by + 26, RED)
    # smoke
    sh.disc(bx + 30, by - 18, 6, GREY)
    sh.disc(bx + 52, by - 26, 5, GREY)
    sh.disc(bx + 74, by - 20, 4, GREY)


def draw_storm(sh, x, y, w, h):
    """Storm cloud, rain and flood water in one strip."""
    # cloud: overlapping discs
    for cx, cy, r in ((x + 60, y + 26, 22), (x + 96, y + 16, 26),
                      (x + 132, y + 26, 22), (x + 96, y + 30, 24)):
        sh.disc(cx, cy, r, GREY)
    sh.box(x + 40, y + 30, 116, 16, GREY)
    # rain: slanted strokes
    for rx in range(x + 48, x + 156, 16):
        sh.line(rx, y + 52, rx - 8, y + 70, SKY)
    # flood water at the bottom
    for wy in (y + h - 14, y + h - 7):
        for sx in range(x + 8, x + w - 8, 20):
            sh.hline(sx, wy, 12, SKY, 2)


# ------------------------------------------------------------ compose
def double_rule(sh, y):
    sh.hline(30, y, W - 60, INK, 2)
    sh.hline(30, y + 4, W - 60, INK, 1)


def story_panel(sh, x, y, w, head, body, art):
    sh.write(head, x, y, 3, INK, 2)
    sh.hline(x, y + 22, w, INK, 1)
    art(sh, x, y + 30, w, 92)
    sh.flow(body, x, y + 132, w, 2, INK, 4, 1)


def compose():
    sh = Sheet()
    sh.frame(12, 12, W - 24, H - 24, INK, 2)
    sh.frame(18, 18, W - 36, H - 36, INK, 1)

    # masthead
    sh.centre("THE DAILY WORLD", 30, 12, INK, 4)
    sh.hline(30, 102, 330, INK, 1)
    sh.hline(664, 102, 330, INK, 1)
    sh.centre("THURSDAY 3 DECEMBER 2026", 96, 2, RED, 2)
    double_rule(sh, 122)

    # ---- lead story: Buffett -------------------------------------
    sh.write("LEAD STORY - OBITUARY", 30, 146, 2, RED, 2)
    sh.write("BUFFETT DIES AT 96", 30, 168, 7, INK, 5)
    sh.flow("Berkshire Hathaway founder Warren Buffett dies aged 96. "
            "Tributes pour in from Barack Obama, Bill Clinton and "
            "markets around the world.", 30, 216, 680, 2, INK, 4, 1)
    sh.flow("Buffett, the world's most famous investor, led Berkshire "
            "Hathaway for six decades, building it from a failing "
            "textile mill into an empire spanning insurance, "
            "railroads and energy. He was 96.", 30, 258, 680, 2, INK, 4, 1)
    draw_portrait(sh, 724, 146, 270, 190)
    caption = "WARREN BUFFETT, 1930-2026"
    sh.write(caption, 724 + (270 - sh.textw(caption, 2, 1)) // 2,
             342, 2, GREY, 1)
    double_rule(sh, 366)

    # ---- row 1: Kim in Beijing / China space weapon --------------
    story_panel(sh, 30, 382, 470,
                "KIM IN BEIJING",
                "Kim Jong Un makes his first state visit to China in "
                "15 years, arriving by armoured train to meet Xi "
                "Jinping. The two leaders pledge closer political, "
                "economic and security ties.",
                draw_train)
    story_panel(sh, 524, 382, 470,
                "CHINA TESTS SPACE WEAPON",
                "China tested a new space-based weapon in low Earth "
                "orbit in October, Reuters reports, citing four "
                "sources. The Pentagon confirmed the test, raising "
                "fresh fears of an arms race in space.",
                draw_satellite)
    double_rule(sh, 606)

    # ---- row 2: Mauritania / Ukraine ------------------------------
    story_panel(sh, 30, 622, 470,
                "224 MIGRANTS DIE AT SEA",
                "At least 224 migrants die after their boat capsizes "
                "off the coast of Mauritania, in one of the deadliest "
                "shipwrecks of the year on the Atlantic route to Europe.",
                draw_boat)
    story_panel(sh, 524, 622, 470,
                "24 KILLED IN UKRAINE STRIKES",
                "Russian strikes across Ukraine kill 24 people "
                "overnight. A drone damages the German embassy in "
                "Kyiv as air defences battle waves of missiles and drones.",
                draw_embassy)
    double_rule(sh, 846)

    # ---- story 6: California storm band ---------------------------
    sh.write("STORM BATTERS CALIFORNIA", 30, 862, 3, INK, 2)
    sh.flow("A powerful winter storm brings life-threatening flash "
            "floods to Southern California. One person dies in "
            "Ventura County and Los Angeles declares a state of "
            "emergency.", 30, 890, 700, 2, INK, 4, 1)
    draw_storm(sh, 760, 858, 234, 76)

    # ---- ticker ----------------------------------------------------
    sh.box(30, 940, W - 60, 62, BLACK)
    sh.write("MICHAEL CAINE DIES AT 93  •  NOVEMBER FIRST MONTH MORE "
             "THAN 2°C ABOVE PRE-INDUSTRIAL LEVELS",
             44, 948, 2, WHITE, 1)
    sh.write("EPSTEIN FILES BILL HEADS TO TRUMP'S DESK  •  OXFORD "
             "WORD OF THE YEAR: SLOPAGANDA",
             44, 966, 2, WHITE, 1)
    sh.write("INDIA'S LOK SABHA PASSES DELIMITATION BILL - 850 SEATS",
             44, 984, 2, WHITE, 1)
    return sh


# -------------------------------------------------------------- PNG out
def png_bytes(sh):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += sh.buf[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png_bytes(compose()))
    print("wrote", path)


if __name__ == "__main__":
    main()
