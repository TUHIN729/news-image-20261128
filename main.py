#!/usr/bin/env python3
"""One Day on Earth -- 28 November 2026.

Draws a 1024x1024 newspaper-front-page image summing up the real world
news of Saturday 28 November 2026. Pure Python standard library only:
no PIL, no network, fully deterministic (same bytes every run).

Usage:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)   # warm newsprint
INK = (20, 20, 20)        # near-black ink
RED = (179, 39, 30)       # masthead red
BLUE = (29, 78, 137)      # steel blue
GOLD = (176, 124, 0)      # ochre
GREY = (90, 86, 76)       # muted grey
WHITE = (255, 255, 255)
CREAM = (232, 224, 200)

# ------------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 bits, '#' = ink.
_G = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    'X2': ("10001", "01010", "00100", "01010", "10001", "10001", "10001"),
    # bullet / middle dot
    '\u2022': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    # em dash
    '\u2014': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    # curly quotes
    '\u201c': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '\u201d': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    # multiplication sign
    '\u00d7': ("00000", "10001", "01010", "00100", "01010", "10001", "00000"),
}
_FONT = {}
for _ch, _rows in _G.items():
    _FONT[_ch] = tuple(int(_r, 2) for _r in _rows)
_MISSING = _FONT['?']

# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + (x1 - x0) * 3] = bytes(c) * (x1 - x0)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def border(self, x, y, w, h, c, t=2):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c)

    def ring(self, cx, cy, r, c, t=3):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, t, 1, c)
            self.rect(cx + dx - t + 1, cy + dy, t, 1, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # fill triangle by scanline
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        def interp(y, p, q):
            if q[1] == p[1]:
                return p[0]
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
        for y in range(ay, cy + 1):
            if y < by:
                xa, xb = interp(y, (ax, ay), (bx, by)), interp(y, (ax, ay), (cx, cy))
            else:
                xa, xb = interp(y, (bx, by), (cx, cy)), interp(y, (ax, ay), (cx, cy))
            if xa > xb:
                xa, xb = xb, xa
            self.rect(int(xa), y, int(xb) - int(xa) + 1, 1, c)

    # ------------------------------------------------------------- text
    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = _FONT.get(ch, _MISSING)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines."""
        words = s.split()
        lines, cur = [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, max_w, c, leading=None):
        lh = leading if leading is not None else 7 * scale + 4
        for line in self.wrap(s, scale, max_w):
            self.text(x, y, line, scale, c)
            y += lh
        return y

# ------------------------------------------------------------ illustrations
def draw_drone(cv, x, y, s, c):
    """Small quadcopter drone silhouette, scale s."""
    cv.rect(x, y + 8 * s, 20 * s, 5 * s, c)          # body
    cv.rect(x + 8 * s, y + 4 * s, 4 * s, 4 * s, c)   # top pod
    cv.rect(x + 2 * s, y + 13 * s, 3 * s, 5 * s, c)  # legs
    cv.rect(x + 15 * s, y + 13 * s, 3 * s, 5 * s, c)
    cv.rect(x - 4 * s, y + 2 * s, 10 * s, 2 * s, c)  # left rotor
    cv.rect(x + 14 * s, y + 2 * s, 10 * s, 2 * s, c)  # right rotor
    cv.disc(x + 10 * s, y + 10 * s, 2 * s, PAPER)    # eye


def draw_bolt(cv, x, y, s, c):
    pts = [(x + 10 * s, y), (x + 2 * s, y + 14 * s), (x + 8 * s, y + 14 * s),
           (x + 5 * s, y + 26 * s), (x + 16 * s, y + 10 * s), (x + 10 * s, y + 10 * s)]
    cv.triangle(*pts[0], *pts[1], *pts[2], c)
    cv.triangle(*pts[0], *pts[2], *pts[5], c)
    cv.triangle(*pts[3], *pts[4], *pts[5], c)


def draw_wheat(cv, x, y, s, c):
    cv.rect(x + 4 * s, y + 14 * s, 2 * s, 16 * s, c)  # stalk
    for i in range(4):
        gy = y + i * 3 * s
        cv.triangle(x, gy, x + 4 * s, gy + 2 * s, x, gy + 4 * s, c)
        cv.triangle(x + 10 * s, gy, x + 6 * s, gy + 2 * s, x + 10 * s, gy + 4 * s, c)
    cv.triangle(x + 2 * s, y - 2 * s, x + 5 * s, y + 2 * s, x + 8 * s, y - 2 * s, c)


def draw_blast(cv, cx, cy, r, c):
    for k in range(12):
        import math
        a = k * math.pi / 6
        x2 = cx + int(r * math.cos(a))
        y2 = cy + int(r * math.sin(a))
        x3 = cx + int(r * 0.35 * math.cos(a + 0.26))
        y3 = cy + int(r * 0.35 * math.sin(a + 0.26))
        cv.triangle(cx, cy, x2, y2, x3, y3, c)
    cv.disc(cx, cy, r // 3, c)


def draw_ballot(cv, x, y, s, c):
    cv.rect(x, y + 10 * s, 26 * s, 18 * s, c)          # box
    cv.rect(x + 9 * s, y + 4 * s, 8 * s, 8 * s, PAPER)  # slot card
    cv.rect(x + 11 * s, y + 6 * s, 4 * s, 2 * s, c)
    cv.rect(x + 30 * s, y, 2 * s, 6 * s, c)            # check stem
    cv.rect(x + 32 * s, y + 6 * s, 10 * s, 2 * s, c)
    cv.triangle(x + 30 * s, y + 2 * s, x + 34 * s, y + 8 * s, x + 30 * s, y + 8 * s, c)


def draw_plane(cv, x, y, s, c):
    cv.rect(x, y + 6 * s, 34 * s, 4 * s, c)            # fuselage
    cv.triangle(x + 34 * s, y + 6 * s, x + 42 * s, y + 8 * s, x + 34 * s, y + 10 * s, c)
    cv.rect(x + 14 * s, y, 4 * s, 16 * s, c)           # wing
    cv.rect(x + 26 * s, y + 2 * s, 3 * s, 12 * s, c)   # tail wing


# ------------------------------------------------------------------- layout
def build():
    cv = Canvas(W, H, PAPER)
    M = 28                      # outer margin
    CW = W - 2 * M              # content width = 968

    # ---- masthead ------------------------------------------------------
    cv.hline(M, 18, CW, INK, 4)
    cv.text_center(W // 2, 30, "ONE DAY ON EARTH", 9, INK)
    cv.text_center(W // 2, 100, "THE WORLD IN ONE IMAGE", 3, RED)
    cv.hline(M, 132, CW, INK, 2)
    cv.text_center(W // 2, 144, "SATURDAY \u2022 28 NOVEMBER 2026", 3, INK)
    cv.hline(M, 172, CW, INK, 4)

    # ---- lead story: Ukraine ------------------------------------------
    ly = 190
    cv.text(M, ly, "LEAD STORY", 2, RED)
    cv.text(M, ly + 22, "UKRAINE RETAKES", 5, INK)
    cv.text(M, ly + 62, "14 TOWNS", 5, RED)
    cv.para(M, ly + 108, "Counter-offensive \u201cOperation Bear Trap\u201d wins back about 200 sq km "
            "in Kharkiv as Russia claims a record 1,246 drones shot down overnight.",
            2, 600, INK)
    cv.text(M, ly + 178, "AL JAZEERA \u2022 MILITARNY \u2022 REUTERS", 2, GREY)

    # lead illustration panel: dark map with arrows + drone
    px, py, pw, ph = 668, ly - 6, 328, 210
    cv.rect(px, py, pw, ph, BLUE)
    cv.border(px, py, pw, ph, INK, 3)
    # stylised landmass
    cv.triangle(px + 40, py + 150, px + 130, py + 60, px + 260, py + 90, CREAM)
    cv.triangle(px + 130, py + 60, px + 260, py + 90, px + 300, py + 160, CREAM)
    cv.triangle(px + 40, py + 150, px + 260, py + 90, px + 300, py + 160, CREAM)
    # advance arrows
    cv.rect(px + 60, py + 96, 90, 8, RED)
    cv.triangle(px + 150, py + 84, px + 150, py + 116, px + 182, py + 100, RED)
    cv.rect(px + 90, py + 130, 90, 8, RED)
    cv.triangle(px + 180, py + 118, px + 180, py + 150, px + 212, py + 134, RED)
    draw_drone(cv, px + 236, py + 22, 2, WHITE)
    cv.text(px + 16, py + ph - 26, "KHARKIV \u2022 14 SETTLEMENTS", 2, WHITE)

    cv.hline(M, 416, CW, INK, 2)

    # ---- four story cards ---------------------------------------------
    cards = [
        ("KUNAR, AFGHANISTAN", "BLAST AT SCHOOL", "KILLS 7, WOUNDS 97",
         "An explosion at a depot beside a middle school kills seven pupils and "
         "wounds about 97. Officials blame negligence at the depot.",
         "AP \u2022 REUTERS", "blast"),
        ("TAIWAN", "TAIWAN VOTES", "AS JETS CIRCLE",
         "Local elections and a nuclear-power referendum held as China sends 33 "
         "warplanes and 8 warships around the island.",
         "THE HINDU \u2022 REUTERS", "ballot"),
        ("UNITED STATES", "STORM BLACKS OUT", "400,000 HOMES",
         "A Thanksgiving storm leaves hundreds of thousands without power. "
         "Pennsylvania is hit hardest, with nearly 100,000 customers out.",
         "ANADOLU \u2022 POWEROUTAGE.US", "bolt"),
        ("WORLD HUNGER", "HUNGER TO WORSEN", "IN 16 HOTSPOTS",
         "UN food agencies warn conflict and El Nino will deepen hunger in 16 "
         "crisis zones in the months ahead.",
         "UN AGENCIES \u2022 DAWN", "wheat"),
    ]
    gx, gy = M, 436
    cw2, ch2, gap = (CW - 20) // 2, 208, 20
    for i, (kick, h1, h2, deck, src, art) in enumerate(cards):
        cx = gx + (i % 2) * (cw2 + gap)
        cy = gy + (i // 2) * (ch2 + 16)
        cv.border(cx, cy, cw2, ch2, INK, 2)
        cv.rect(cx, cy, cw2, 30, INK)
        cv.text(cx + 12, cy + 8, kick, 2, WHITE)
        cv.text(cx + 12, cy + 44, h1, 3, INK)
        cv.text(cx + 12, cy + 70, h2, 3, RED)
        cv.para(cx + 12, cy + 104, deck, 2, cw2 - 24, INK)
        cv.text(cx + 12, cy + ch2 - 22, src, 2, GREY)
        ax, ay = cx + cw2 - 104, cy + 36
        if art == "blast":
            draw_blast(cv, ax + 36, ay + 36, 30, GOLD)
        elif art == "ballot":
            draw_ballot(cv, ax + 6, ay + 8, 2, BLUE)
            draw_plane(cv, ax - 6, ay + 52, 1, INK)
        elif art == "bolt":
            draw_bolt(cv, ax + 22, ay + 2, 2, GOLD)
            cv.rect(ax + 8, ay + 56, 60, 4, INK)
            cv.rect(ax + 14, ay + 60, 4, 10, INK)
            cv.rect(ax + 54, ay + 60, 4, 10, INK)
        elif art == "wheat":
            draw_wheat(cv, ax + 18, ay + 6, 2, GOLD)
            draw_wheat(cv, ax + 44, ay + 14, 2, GOLD)

    # ---- also-today ticker --------------------------------------------
    ty = 900
    cv.rect(M, ty, CW, 58, RED)
    cv.text(M + 14, ty + 10, "ALSO TODAY", 3, WHITE)
    cv.text(M + 14, ty + 36, "SAUDI DEFENCES DOWN A HOUTHI MISSILE AIMED AT RIYADH", 2, WHITE)
    cv.hline(M, 972, CW, INK, 2)
    cv.text_center(W // 2, 982,
                   "SOURCES: REUTERS \u2022 AP \u2022 AL JAZEERA \u2022 ANADOLU \u2022 THE HINDU \u2022 DAWN",
                   2, GREY)
    return cv


# --------------------------------------------------------------------- PNG
def _chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(
        ">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.png")
    out_dir = out_dir if os.path.isdir(out_dir) else os.path.dirname(out_dir) or "."
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    cv = build()
    n = write_png(cv, path)
    print(f"wrote {path} ({n} bytes, {cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
