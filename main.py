#!/usr/bin/env python3
"""News Image 4 December 2026 - variant A (geopolitics lead).

Draws a 1024x1024 newspaper front page summarising the world's news of
Friday 4 December 2026, using only the Python standard library. The lead
story is geopolitical: the US warning that the Ukraine war could spread,
with the Washington peace talks and Estonia sealing its border. Five
supporting stories cover the Hormuz standoff, Kim's visit to Xi, Israel's
coalition crisis, the US bank action over Iran links, Spain's election and
the record El Nino.

Deterministic: fixed palette, fixed layout, fixed text, no timestamps, no
randomness, no network. Running it twice writes byte-identical PNG bytes.

Usage: MAKEFUN_OUTPUT_DIR=out python3 main.py   (writes out/entry.png)
"""

import os
import struct
import zlib
from pathlib import Path

W, H = 1024, 1024

# ---------------------------------------------------------------- font ----
# A 5x7 bitmap font. Each glyph is 7 rows of 5 bits, stored as 7 ints.
# Only capitals, digits and common punctuation: all copy is upper-cased.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0x00, 0x04),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
}

BLANK = (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00)


def glyph(ch):
    return FONT.get(ch, BLANK)


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px per char cell)."""
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width px."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------- canvas -----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[base + (xx - x0) * 3: base + (xx - x0) * 3 + 3] = color

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def circle(self, cx, cy, r, color, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, color)
                elif not fill and abs(d - r * r) <= r:
                    self.set(xx, yy, color)

    def disc_outline(self, cx, cy, r, color):
        self.circle(cx, cy, r, color, fill=False)

    def line(self, x0, y0, x1, y1, color):
        """Bresenham line."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def text(self, x, y, s, scale, color):
        """Draw upper-cased text; returns the x just past the last glyph."""
        cx = x
        for ch in s.upper():
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, scale, color, max_width, leading=None):
        """Wrapped paragraph; returns y just below the last line."""
        lh = leading if leading is not None else 7 * scale + 4
        for line in wrap_text(s, max_width, scale):
            self.text(x, y, line, scale, color)
            y += lh
        return y


# ---------------------------------------------------------- png write -----
def write_png(path, canvas):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        start = y * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    Path(path).write_bytes(png)
    return len(png)


# ------------------------------------------------------------- palette ----
PAPER = bytes((247, 243, 234))
INK = bytes((16, 27, 46))
NAVY = bytes((14, 32, 58))
NAVY2 = bytes((24, 48, 84))
RED = bytes((178, 34, 34))
RED_LT = bytes((214, 69, 65))
GOLD = bytes((196, 148, 44))
GREY = bytes((90, 96, 104))
WHITE = bytes((255, 255, 255))
CREAM = bytes((232, 226, 210))
RULE = bytes((120, 110, 92))

MARGIN = 36
COL_W = (W - 2 * MARGIN - 20) // 2  # two columns, 20 px gutter


def draw_globe(c, cx, cy, r):
    """Stylised wireframe globe in the lead panel."""
    c.disc_outline(cx, cy, r, GOLD)
    c.disc_outline(cx, cy, r - 6, GOLD)
    c.vline(cx, cy - r, 2 * r + 1, GOLD)
    c.hline(cx - r, cy, 2 * r + 1, GOLD)
    # meridians: two ellipses faked with stepped verticals
    for frac in (0.45, 0.8):
        rx = int(r * frac)
        for yy in range(cy - r, cy + r + 1):
            t = (yy - cy) / r
            half = int(rx * (1 - t * t) ** 0.5) if abs(t) < 1 else 0
            c.set(cx - half, yy, GOLD)
            c.set(cx + half, yy, GOLD)
    for frac in (-0.5, 0.0, 0.5):
        yy = cy + int(r * frac)
        half = int(r * (1 - frac * frac) ** 0.5)
        c.hline(cx - half, yy, 2 * half + 1, GOLD)


def draw_warning_triangle(c, cx, cy, s):
    """Red warning triangle with an exclamation mark."""
    top = (cx, cy - s)
    left = (cx - s, cy + s)
    right = (cx + s, cy + s)
    c.line(*top, *left, RED_LT)
    c.line(*left, *right, RED_LT)
    c.line(*right, *top, RED_LT)
    c.line(top[0], top[1] + 4, left[0] + 4, left[1] - 4, RED_LT)
    c.line(top[0], top[1] + 4, right[0] - 4, right[1] - 4, RED_LT)
    c.rect(cx - 2, cy - s // 2, 4, s, WHITE)
    c.rect(cx - 2, cy + s // 2 + 2, 4, 4, WHITE)


def draw_masthead(c):
    c.rect(0, 0, W, 148, NAVY)
    c.hline(0, 148, W, RED, 6)
    c.text_center(W // 2, 18, "THE WORLD TODAY", 8, WHITE)
    c.text_center(W // 2, 92, "FRIDAY  -  4 DECEMBER 2026", 3, GOLD)
    c.text_center(W // 2, 122, "THE DAY'S WORLD NEWS IN ONE PAGE  -  GEOPOLITICS LEADS", 2, CREAM)


def draw_lead(c):
    y = 168
    h = 300
    c.rect(MARGIN, y, W - 2 * MARGIN, h, NAVY)
    c.rect(MARGIN, y, W - 2 * MARGIN, 4, RED)
    # globe art on the right
    gx, gy, gr = W - MARGIN - 108, y + 150, 78
    draw_globe(c, gx, gy, gr)
    draw_warning_triangle(c, gx, gy - 6, 26)
    tx = MARGIN + 28
    tw = W - 2 * MARGIN - 260
    c.text(tx, y + 24, "LEAD STORY  -  GEOPOLITICS", 2, RED_LT)
    c.hline(tx, y + 46, 120, GOLD, 2)
    c.text(tx, y + 58, "UKRAINE WAR COULD", 5, WHITE)
    c.text(tx, y + 102, "SPREAD, RUBIO", 5, WHITE)
    c.text(tx, y + 146, "WARNS NATO", 5, WHITE)
    c.hline(tx, y + 196, tw, GOLD, 3)
    body = (
        "RUBIO TOLD NATO MINISTERS IN BRUSSELS THE WAR RISKS SPREADING "
        "BEYOND UKRAINE. ENVOYS WITKOFF AND KUSHNER MET EUROPEAN CHIEFS IN "
        "WASHINGTON ON PEACE GUARANTEES. ESTONIA SHUT ITS BORDER AS STRIKES "
        "HIT KHARKIV AND KYIV."
    )
    c.para(tx, y + 210, body, 2, CREAM, tw, leading=18)


def draw_card(c, x, y, w, h, kicker, headline, body):
    c.rect(x, y, w, h, WHITE)
    c.hline(x, y, w, RED, 4)
    c.hline(x, y + h - 2, w, RULE, 2)
    c.vline(x, y, h, RULE, 2)
    c.vline(x + w - 2, y, h, RULE, 2)
    pad = 16
    inner = w - 2 * pad
    c.text(x + pad, y + 14, kicker, 2, RED)
    hy = y + 38
    for line in wrap_text(headline, inner, 3):
        c.text(x + pad, hy, line, 3, INK)
        hy += 24
    c.hline(x + pad, hy + 2, 52, GOLD, 3)
    c.para(x + pad, hy + 12, body, 2, GREY, inner, leading=16)


def draw_grid(c):
    cards = [
        ("HORMUZ STANDOFF",
         "IRAN VOWS TO BREAK US OIL BLOCKADE",
         "TEHRAN VOWS TO BREAK THE US NAVAL BLOCKADE IN THE STRAIT OF HORMUZ. "
         "AN LNG CARRIER WAS HIT BY A PROJECTILE."),
        ("ASIA",
         "KIM MEETS XI IN BEIJING",
         "KIM JONG UN ENDS HIS STATE VISIT TO CHINA AFTER TALKS WITH XI "
         "JINPING, PLEDGING CLOSER TIES."),
        ("ISRAEL",
         "COALITION CRISIS HITS NETANYAHU",
         "SIX MPS DEFECT FROM BENNETT'S PARTY AND OPEN TALKS WITH GADI "
         "EISENKOT."),
        ("MONEY AND SANCTIONS",
         "US CUTS BANK OVER IRAN LINKS",
         "US MOVES TO CUT A PAKISTANI BANK'S UAE BRANCHES FROM THE DOLLAR "
         "SYSTEM OVER IRAN LINKS."),
        ("EUROPE",
         "SPAIN TURNS RIGHT",
         "THE PP AND VOX WIN A MAJORITY AS SANCHEZ'S EIGHT-YEAR RULE NEARS "
         "ITS END."),
        ("CLIMATE",
         "STRONGEST EL NINO ON RECORD",
         "THE WMO SAYS THE STRONGEST EL NINO ON RECORD WILL LAST UNTIL AT "
         "LEAST MARCH 2027."),
    ]
    top = 488
    row_h = 156
    gap = 12
    for i, (kicker, headline, body) in enumerate(cards):
        row, col = divmod(i, 2)
        x = MARGIN + col * (COL_W + 20)
        y = top + row * (row_h + gap)
        draw_card(c, x, y, COL_W, row_h, kicker, headline, body)


def draw_footer(c):
    y = 990
    c.hline(MARGIN, y, W - 2 * MARGIN, RULE, 2)
    c.text_center(
        W // 2, y + 10,
        "SOURCES: REUTERS, THE HINDU, WMO  -  STORIES FIRST REPORTED 4 DECEMBER 2026",
        2, GREY)


def build():
    c = Canvas(W, H, PAPER)
    draw_masthead(c)
    draw_lead(c)
    draw_grid(c)
    draw_footer(c)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, build())
    print(f"wrote {path}: {size} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
