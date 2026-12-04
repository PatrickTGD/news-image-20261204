#!/usr/bin/env python3
"""Dec 4, 2026 world news in one image.

Draws a 1024x1024 newspaper-style front page with the verified news of
Friday, December 4, 2026. Pure standard library: the text is rendered with
an embedded 5x7 bitmap font and the PNG is encoded by hand (zlib + struct),
so the program needs no network, no installed packages and no fonts on disk.
Every fact is baked into the code below; running the program twice writes
byte-identical output.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters ('#' = ink).
FONT = {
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
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    'q': ("00000", "00000", "01101", "10011", "01111", "00001", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
}

# Fallback glyph (solid block) for any character not in the font.
_UNKNOWN = ("11111", "11111", "11111", "11111", "11111", "11111", "11111")

# ------------------------------------------------------------- palette ----
PAPER = (247, 243, 234)   # newsprint cream
WHITE = (255, 255, 255)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
RED = (178, 32, 44)
GOLD = (198, 158, 74)
GREY = (96, 96, 96)
PANEL = (255, 255, 255)
PANEL_LINE = (22, 35, 63)
LIGHT_RED = (232, 120, 120)

W, H = 1024, 1024


class Canvas:
    """An RGB pixel buffer with tiny drawing helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color, t=2):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def text(self, x, y, s, scale, color):
        """Draw text at (x, y); returns the pixel width drawn."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch, _UNKNOWN)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx - x - scale  # width without trailing gap

    def text_width(self, s, scale):
        return max(0, len(s) * 6 * scale - scale)

    def text_centered(self, cx, y, s, scale, color):
        w = self.text_width(s, scale)
        self.text(cx - w // 2, y, s, scale, color)
        return w


def wrap(text, scale, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    char_w = 6 * scale
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if len(trial) * char_w - scale <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, text, scale, color, max_w, line_gap=4):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    line_h = 7 * scale + line_gap
    for line in wrap(text, scale, max_w):
        cv.text(x, y, line, scale, color)
        y += line_h
    return y


def png_bytes(cv):
    """Encode the canvas as a deterministic PNG (no ancillary chunks)."""
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', comp) + chunk(b'IEND', b''))

# ------------------------------------------------------------ content -----
# All facts below were verified against published reports on Dec 4, 2026:
# market closes (Dow 50,760.79 / S&P 500 7,297.07 / Nasdaq 24,186.78),
# BLS November jobs report, CoinDesk / BeInCrypto on Bitcoin, Semafor and
# the Wall Street Journal on Nvidia and OpenAI, AP on the Strait of Hormuz
# tankers and the Sarov nuclear-centre fire, and the FTSE 100 record.

LEAD = {
    "kicker": "MARKETS  |  WALL STREET",
    "headline": "STOCKS SLIDE AS AI FEARS SPREAD",
    "body": ("A tech-led sell-off hit Wall Street on Friday. Chip stocks "
             "fell 6.4% after Nvidia slid about 8% on a report it may miss "
             "its quarterly filing deadline, and OpenAI trailed its revenue "
             "target. All three major indexes closed lower."),
    "bars": [("DOW", "50,760.79", -0.77),
             ("S&P 500", "7,297.07", -1.47),
             ("NASDAQ", "24,186.78", -2.37)],
}

PANELS = [
    {
        "kicker": "JOBS",
        "headline": "US JOBS FALL",
        "body": ("Employers cut 6,000 jobs in November, vs 90,000 "
                 "expected. Jobless rate 4.0%. The Fed decides rates "
                 "Dec 8-9."),
        "stat": "-6,000 jobs",
    },
    {
        "kicker": "CRYPTO",
        "headline": "BITCOIN UNDER $50,000",
        "body": ("Bitcoin fell below $50,000, first time since August "
                 "2024, on quantum-computer fears. About 60% below its "
                 "Oct 2025 peak near $126,000."),
        "stat": "about -60% from peak",
    },
    {
        "kicker": "TECH",
        "headline": "NVIDIA SLIDES ~8%",
        "body": ("Nvidia may miss its Dec 4 deadline to file its 10-Q, "
                 "Semafor says. OpenAI revenue is about $50B, ~20% below "
                 "its target."),
        "stat": "NVDA about -8%",
    },
    {
        "kicker": "MIDDLE EAST",
        "headline": "TANKERS HIT IN HORMUZ",
        "body": ("Iran says three oil tankers struck mines in the Strait of "
                 "Hormuz overnight. Brent crude fell about 3% on the day."),
        "stat": "3 tankers hit",
    },
    {
        "kicker": "RUSSIA",
        "headline": "BLAST AT NUCLEAR CENTRE",
        "body": ("Five people were killed in a fire at Russia's Federal "
                 "Nuclear Centre in Sarov. Officials say radiation is "
                 "normal."),
        "stat": "5 killed",
    },
    {
        "kicker": "ALSO TODAY",
        "headline": "LONDON HITS A RECORD",
        "body": ("FTSE 100 closed above 11,000 for the first time. "
                 "Houthis hit a Saudi base; Kyiv mourned 13 civilians "
                 "killed in two days."),
        "stat": "FTSE over 11,000",
    },
]

FOOTER = ("Sources: BLS jobs report; Reuters; Semafor; Wall Street Journal; "
          "AP; CoinDesk. All figures as reported on Dec 4, 2026.")


# ------------------------------------------------------------- drawing ----
def draw_header(cv):
    cv.text_centered(512, 26, "THE DAY IN ONE PICTURE", 5, NAVY)
    cv.fill_rect(28, 96, 968, 3, RED)
    cv.text_centered(512, 112, "FRIDAY, DECEMBER 4, 2026", 3, RED)


def draw_lead(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, NAVY)
    cv.text(x + 22, y + 18, LEAD["kicker"], 2, GOLD)
    cv.text(x + 22, y + 44, LEAD["headline"], 4, WHITE)
    draw_para(cv, x + 22, y + 96, LEAD["body"], 2, (225, 228, 235),
              w - 44, line_gap=5)
    # Bar chart of the day's index drops (bottom of the panel).
    chart_y = y + h - 92
    cv.text(x + 22, chart_y - 4, "FRIDAY'S CLOSES", 2, GOLD)
    bar_x = x + 262
    bar_max = 430
    for i, (name, level, pct) in enumerate(LEAD["bars"]):
        by = chart_y + 22 + i * 22
        cv.text(x + 22, by, name, 2, WHITE)
        cv.text(x + 118, by, level, 2, WHITE)
        blen = int(bar_max * abs(pct) / 2.37)
        cv.fill_rect(bar_x, by + 2, blen, 10, RED)
        cv.text(bar_x + blen + 8, by, "%.2f%%" % pct, 2, LIGHT_RED)


def draw_panel(cv, x, y, w, h, panel):
    cv.fill_rect(x, y, w, h, PANEL)
    cv.rect(x, y, w, h, PANEL_LINE, 2)
    cv.fill_rect(x, y, w, 5, RED)
    cv.text(x + 14, y + 16, panel["kicker"], 2, RED)
    # Headline, wrapped at scale 3.
    hy = y + 40
    for line in wrap(panel["headline"], 3, w - 28):
        cv.text(x + 14, hy, line, 3, NAVY)
        hy += 7 * 3 + 4
    by = draw_para(cv, x + 14, hy + 6, panel["body"], 2, INK,
                   w - 28, line_gap=5)
    # Big stat line pinned to the bottom of the panel.
    cv.fill_rect(x + 14, y + h - 40, w - 28, 2, GOLD)
    cv.text(x + 14, y + h - 30, panel["stat"], 2, RED)


def draw_page():
    cv = Canvas(W, H, PAPER)
    draw_header(cv)
    draw_lead(cv, 28, 152, 968, 252)
    # Two rows of three panels.
    pw, ph, gap = 312, 260, 16
    for row in range(2):
        for col in range(3):
            i = row * 3 + col
            draw_panel(cv, 28 + col * (pw + gap), 420 + row * (ph + gap),
                       pw, ph, PANELS[i])
    fy = 968
    for line in wrap(FOOTER, 2, 968):
        cv.text_centered(512, fy, line, 2, GREY)
        fy += 7 * 2 + 4
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw_page())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
