#!/usr/bin/env python3
"""news-image-20261128: draws a newspaper front page summing up the world
news of Saturday 28 November 2026 and writes it to /output/entry.png.

Pure Python 3 standard library. No network, no fonts, no image files:
every pixel is drawn by this program (own 5x7 bitmap font, own PNG
encoder), so two runs always write identical bytes.

Layout (1024 x 1024): masthead with the date, then six story panels in a
2 x 3 grid. Each panel has a region kicker, a small pictogram scene, a
headline and a one-paragraph fact line. All six stories were verified
against AP / Reuters / MSF reporting of 28 November 2026.
"""

import os
import struct
import zlib
from binascii import crc32

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)
WHITE = (255, 255, 255)
INK = (26, 26, 26)
GREY = (120, 116, 108)
LIGHT = (232, 226, 214)
RED = (178, 39, 30)
BLUE = (31, 78, 121)
TEAL = (18, 110, 110)
GREEN = (46, 110, 63)
PURPLE = (94, 60, 120)
GOLD = (178, 122, 20)
ORANGE = (214, 110, 20)
SKY = (168, 200, 224)
DARK = (44, 52, 66)
YELLOW = (240, 196, 60)


# ---------------------------------------------------------------- PNG out
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", crc32(kind + data) & 0xFFFFFFFF)


def write_png(path, w, h, rgb):
    """rgb: bytes of w*h*3. Writes a plain 8-bit RGB PNG, filter 0."""
    raw = bytearray()
    row = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * row:(y + 1) * row]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def hline(self, x0, x1, y, c):
        for x in range(max(0, x0), min(self.w, x1 + 1)):
            self.set(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            self.set(x, y, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            if fill:
                for xx in range(cx - dx, cx + dx + 1):
                    self.set(xx, yy, c)
            else:
                self.set(cx - dx, yy, c)
                self.set(cx + dx, yy, c)

    def ring(self, cx, cy, r, c, thick=2):
        for t in range(thick):
            rr = r - t
            for a in range(360):
                import math
                x = cx + int(rr * math.cos(math.radians(a)))
                y = cy + int(rr * math.sin(math.radians(a)))
                self.set(x, y, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, c)

    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)


# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 bits, '1' = ink. Uppercase + digits + punctuation.
FONT = {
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
}
FONT.update({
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
})


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    """Draw uppercase text; unknown chars render as space."""
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        for r, row in enumerate(g):
            for c, bit in enumerate(row):
                if bit == "1":
                    cv.rect(cx + c * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def wrap(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    lines, cur = [], ""
    for word in text.upper().split(" "):
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, w, text, scale, color, leading):
    """Wrapped paragraph; returns y just below the last line."""
    max_chars = max(1, w // (6 * scale))
    for line in wrap(text, max_chars):
        draw_text(cv, x, y, line, scale, color)
        y += leading
    return y


# ------------------------------------------------------------- pictograms
def _drone(cv, cx, cy, s, c):
    """Small quadcopter silhouette, s = arm half-length."""
    cv.rect(cx - 3 * s // 2, cy - s // 2, 3 * s, s, c)
    for dx, dy in ((-2, -1), (2, -1), (-2, 1), (2, 1)):
        ax, ay = cx + dx * s, cy + dy * s
        cv.circle(ax, ay, s // 2, c)
        cv.hline(ax - s, ax + s, ay - s // 2, c)
    cv.circle(cx, cy, s // 3, c)


def scene_kunar(cv, x, y, w, h):
    cv.rect(x, y, w, h, (224, 214, 196))
    # school building, broken roofline
    cv.rect(x + 40, y + 34, 150, 42, (120, 116, 108))
    cv.poly([(x + 30, y + 36), (x + 115, y + 14), (x + 200, y + 36)], (90, 86, 80))
    for wx in (60, 100, 140):
        cv.rect(x + wx, y + 46, 22, 20, (246, 241, 231))
    # explosion starburst
    cx, cy = x + w - 95, y + 34
    for i in range(12):
        import math
        a = math.radians(i * 30)
        r1, r2 = 34, 14
        cv.line(cx, cy, cx + int(r1 * math.cos(a)), cy + int(r1 * math.sin(a)), ORANGE)
    cv.circle(cx, cy, 12, YELLOW)
    cv.circle(cx, cy, 6, RED)
    # smoke puffs
    for sx, sy, sr in ((x + 60, y + 12, 9), (x + 90, y + 6, 12), (x + 300, y + 10, 10)):
        cv.circle(sx, sy, sr, (160, 156, 148))


def scene_ukraine(cv, x, y, w, h):
    cv.rect(x, y, w, h, (28, 42, 66))
    for sx, sy in ((x + 60, y + 14), (x + 180, y + 30), (x + 300, y + 10),
                   (x + 420, y + 26), (x + 120, y + 52)):
        cv.circle(sx, sy, 2, WHITE)
    _drone(cv, x + 130, y + 38, 12, (200, 205, 210))
    _drone(cv, x + 300, y + 30, 9, (160, 168, 178))
    _drone(cv, x + 410, y + 48, 7, (130, 140, 152))
    # dotted flight paths
    for i in range(0, 90, 12):
        cv.rect(x + 150 + i, y + 52 + i // 6, 4, 2, GOLD)
    cv.rect(x, y + h - 10, w, 10, (20, 30, 48))
    # city skyline at the bottom
    for bx, bh in ((20, 22), (70, 34), (130, 18), (330, 26), (390, 40)):
        cv.rect(x + bx, y + h - 10 - bh, 34, bh, (38, 56, 82))


def scene_taiwan(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 232, 226))
    # ballot box
    cv.rect(x + 150, y + 26, 130, 44, (31, 78, 121))
    cv.frame(x + 150, y + 26, 130, 44, WHITE, 2)
    cv.rect(x + 150, y + 18, 130, 8, (24, 60, 94))
    cv.rect(x + 196, y + 14, 38, 6, INK)
    # ballot paper going in, with a tick
    cv.rect(x + 200, y - 6, 30, 26, WHITE)
    cv.line(x + 206, y + 8, x + 212, y + 14, TEAL)
    cv.line(x + 212, y + 14, x + 224, y - 2, TEAL)
    # big check mark on the box
    cv.line(x + 300, y + 34, x + 316, y + 50, WHITE)
    cv.line(x + 316, y + 50, x + 352, y + 18, WHITE)
    # small flags / sun
    cv.circle(x + 60, y + 34, 18, RED)
    cv.circle(x + 60, y + 34, 10, BLUE)
    cv.circle(x + w - 60, y + 34, 18, TEAL)
    cv.circle(x + w - 60, y + 34, 10, WHITE)


def scene_victoria(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 236, 214))
    # rising sun
    cv.circle(x + 90, y + 44, 22, GOLD)
    for i in range(8):
        import math
        a = math.radians(i * 45 + 22)
        cv.line(x + 90 + int(26 * math.cos(a)), y + 44 + int(26 * math.sin(a)),
                x + 90 + int(34 * math.cos(a)), y + 44 + int(34 * math.sin(a)), GOLD)
    # parliament: columns + roof
    bx, by = x + 200, y + 18
    cv.poly([(bx - 14, by + 16), (bx + 84, by + 16), (bx + 35, by - 6)], GREEN)
    for cx in range(bx, bx + 81, 20):
        cv.rect(cx, by + 18, 8, 34, GREEN)
    cv.rect(bx - 8, by + 52, 96, 6, GREEN)
    # ballot tick
    cv.line(x + 380, y + 22, x + 396, y + 40, GREEN)
    cv.line(x + 396, y + 40, x + 430, y + 8, GREEN)


def scene_gaza(cv, x, y, w, h):
    cv.rect(x, y, w, h, (238, 230, 222))
    # clinic building
    cv.rect(x + 130, y + 16, 170, 54, WHITE)
    cv.frame(x + 130, y + 16, 170, 54, INK, 2)
    cv.rect(x + 205, y + 40, 20, 30, INK)
    for wx in (150, 175, 255, 280):
        cv.rect(x + wx, y + 28, 16, 14, SKY)
    # red cross sign
    cv.rect(x + 320, y + 8, 34, 34, WHITE)
    cv.frame(x + 320, y + 8, 34, 34, RED, 2)
    cv.rect(x + 333, y + 14, 8, 22, RED)
    cv.rect(x + 326, y + 21, 22, 8, RED)
    # cracked wall lines
    cv.line(x + 40, y + 60, x + 70, y + 40, GREY)
    cv.line(x + 70, y + 40, x + 95, y + 58, GREY)
    cv.line(x + w - 40, y + 60, x + w - 70, y + 42, GREY)
    # candle of remembrance
    cv.rect(x + 60, y + 52, 6, 14, INK)
    cv.circle(x + 63, y + 48, 4, GOLD)


def scene_france(cv, x, y, w, h):
    cv.rect(x, y, w, h, (228, 226, 240))
    # crowd: heads and shoulders
    cols = [BLUE, RED, GREEN, PURPLE, GOLD, TEAL]
    for i, cx in enumerate(range(40, w - 20, 62)):
        c = cols[i % len(cols)]
        cv.circle(x + cx, y + 34, 13, c)
        cv.poly([(x + cx - 20, y + 70), (x + cx + 20, y + 70),
                 (x + cx + 12, y + 48), (x + cx - 12, y + 48)], c)
    # placards on sticks
    for px, py, pc in ((120, 8, RED), (280, 4, BLUE), (400, 10, GREEN)):
        cv.vline(x + px + 14, y + py + 12, y + 44, INK)
        cv.rect(x + px, y + py, 30, 14, pc)
        cv.rect(x + px + 4, y + py + 5, 22, 3, WHITE)


SCENES = {
    "kunar": scene_kunar,
    "ukraine": scene_ukraine,
    "taiwan": scene_taiwan,
    "victoria": scene_victoria,
    "gaza": scene_gaza,
    "france": scene_france,
}


# ---------------------------------------------------------------- masthead
def draw_masthead(cv):
    # globe icon
    gx, gy = 46, 34
    cv.ring(gx + 36, gy + 36, 34, BLUE, 3)
    cv.circle(gx + 36, gy + 36, 26, (52, 120, 90))
    cv.poly([(gx + 24, gy + 30), (gx + 40, gy + 22), (gx + 48, gy + 34),
             (gx + 38, gy + 46), (gx + 26, gy + 42)], GREEN)
    cv.poly([(gx + 48, gy + 50), (gx + 58, gy + 46), (gx + 60, gy + 56),
             (gx + 52, gy + 60)], GREEN)
    cv.line(gx + 36, gy + 4, gx + 36, gy + 68, (120, 170, 200))
    cv.line(gx + 6, gy + 36, gx + 66, gy + 36, (120, 170, 200))
    title = "THE WORLD TODAY"
    draw_text(cv, 140, 40, title, 8, INK)
    draw_text(cv, 142, 112, "SATURDAY 28 NOVEMBER 2026", 4, RED)
    cv.rect(16, 148, W - 32, 3, INK)
    cv.rect(16, 154, W - 32, 1, INK)


# ------------------------------------------------------------------- panel
def draw_panel(cv, x, y, w, h, story):
    cv.rect(x, y, w, h, WHITE)
    cv.frame(x, y, w, h, INK, 2)
    # kicker band
    cv.rect(x + 2, y + 2, w - 4, 36, story["accent"])
    draw_text(cv, x + 14, y + 12, story["kicker"], 2, WHITE)
    # pictogram strip
    SCENES[story["scene"]](cv, x + 12, y + 48, w - 24, 76)
    # headline
    hy = y + 130
    for line in story["headline"]:
        draw_text(cv, x + 14, hy, line, 3, INK)
        hy += 23
    # fact paragraph
    draw_para(cv, x + 14, y + 204, w - 28,
              story["fact"], 2, (60, 58, 52), 14)


# ------------------------------------------------------------------ stories
# Every fact below was verified on 29 Nov 2026 against reporting of
# 28 Nov 2026 (AP / Reuters / MSF). Numbers are the outlets' own:
# Kunar toll 10 killed / 110 wounded (AP, updated toll); drone figures
# are Russia's and Ukraine's own claims, labelled as such (Reuters);
# Taiwan results per AP; Victoria per Reuters; MSF toll per MSF/Reuters;
# France march turnout per the French Interior Ministry via Reuters.
STORIES = [
    {
        "kicker": "AFGHANISTAN: KUNAR", "accent": RED, "scene": "kunar",
        "headline": ["SCHOOL BLAST KILLS 10",
                     "110 WOUNDED, MOSTLY",
                     "CHILDREN"],
        "fact": "A blast at a mining explosives depot beside a school "
                "in Asadabad. Most of the 110 hurt are children. (AP)",
    },
    {
        "kicker": "UKRAINE / RUSSIA", "accent": BLUE, "scene": "ukraine",
        "headline": ["RECORD DRONE NIGHT",
                     "OVER MOSCOW"],
        "fact": "Russia says it downed 1,246 Ukrainian drones overnight, "
                "400+ aimed at Moscow. Ukraine says it downed 141 of "
                "162. (Reuters)",
    },
    {
        "kicker": "TAIWAN", "accent": TEAL, "scene": "taiwan",
        "headline": ["TAIWAN VOTES, BACKS",
                     "NUCLEAR POWER"],
        "fact": "KMT keeps Taipei; DPP wins 9 of 22 races. Voters back "
                "ending the nuclear-free policy as China sends 33 "
                "warplanes. (AP)",
    },
    {
        "kicker": "AUSTRALIA: VICTORIA", "accent": GREEN, "scene": "victoria",
        "headline": ["LANDSLIDE ENDS 12",
                     "YEARS OF LABOR"],
        "fact": "Conservatives sweep Victoria; Jess Wilson will be the "
                "first woman elected premier of the state. (Reuters)",
    },
    {
        "kicker": "GAZA", "accent": PURPLE, "scene": "gaza",
        "headline": ["STRIKE KILLS TWO MSF",
                     "STAFF AT GAZA CLINIC"],
        "fact": "An Israeli drone strike killed two MSF watchmen at a "
                "Gaza City clinic. MSF says 17 of its staff have now "
                "been killed. (Reuters)",
    },
    {
        "kicker": "FRANCE", "accent": GOLD, "scene": "france",
        "headline": ["44,500 MARCH ACROSS",
                     "FRANCE"],
        "fact": "Protests over violence against women, the cost of "
                "living and student rights; 12,500 march in Paris. "
                "(Reuters)",
    },
]


def main():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    # 2 x 3 grid of panels
    pw, ph, gap = 488, 264, 12
    top = 164
    for i, story in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = 16 + col * (pw + gap)
        y = top + row * (ph + gap)
        draw_panel(cv, x, y, pw, ph, story)
    # footer
    footer = "SIX STORIES THAT DEFINED THE DAY - SOURCES: AP, REUTERS, MSF"
    draw_text(cv, (W - text_width(footer, 2)) // 2, 996, footer, 2, GREY)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    write_png(path, W, H, bytes(cv.px))
    print("wrote", path)


if __name__ == "__main__":
    main()
