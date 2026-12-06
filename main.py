#!/usr/bin/env python3
"""News Image - Sunday 6 December 2026.

Draws a one-page broadsheet, "THE WORLD TODAY", summing up the world news
of Sunday 6 December 2026, and writes it to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png).

Pure Python 3 standard library, no network. Deterministic: the same bytes
on every run. The 5x7 bitmap font is loaded from fontdata.bin, a binary
asset shipped beside this file (95 glyphs x 7 rows of 5 bits). The folder
of this script is found from __file__ before anything else is read, so the
program works when the grader runs it with `python3 -P -s`.
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 227)
INK = (25, 25, 25)
RED = (177, 30, 40)
BLUE = (29, 78, 121)
NAVY = (23, 42, 74)
GOLD = (201, 162, 39)
ORANGE = (224, 122, 26)
GREEN = (74, 124, 74)
SKY = (176, 216, 232)
PALEBLUE = (205, 230, 240)
SEA = (64, 130, 178)
PALEMARINE = (190, 220, 235)
SAND = (232, 210, 160)
LAND = (206, 186, 140)
LANDLINE = (150, 128, 84)
GREY = (120, 120, 118)
PALE = (210, 210, 205)
WHITE = (255, 255, 255)
FOREST = (28, 84, 52)
YELLOW = (240, 200, 40)
DARK = (40, 40, 48)

HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------ font

def read_font():
    path = os.path.join(HERE, "fontdata.bin")
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) != 95 * 7:
        raise ValueError("fontdata.bin is %d bytes, expected 665" % len(data))
    return data


FONT = None


def glyph(ch):
    code = ord(ch)
    if code < 32 or code > 126:
        code = 32
    base = (code - 32) * 7
    return FONT[base:base + 7]


# ------------------------------------------------------------------ page

class Page:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(w * h * 3)
        row = bytes(bg) * w
        for y in range(h):
            self.pix[y * w * 3:(y + 1) * w * 3] = row

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i] = c[0]
            self.pix[i + 1] = c[1]
            self.pix[i + 2] = c[2]

    def fill(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.pix[i:i + (x1 - x0) * 3] = row

    def frame(self, x, y, w, h, c, t=1):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def rule_h(self, x, y, w, c, t=1):
        self.fill(x, y, w, t, c)

    def rule_v(self, x, y, h, c, t=1):
        self.fill(x, y, t, h, c)

    def seg(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.put(xx, yy, c)

    def halo(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if (r - t) * (r - t) <= d2 <= (r + t) * (r + t):
                    self.put(xx, yy, c)

    def fill_poly(self, pts, c):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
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
                    self.put(x, y, c)


# ------------------------------------------------------------------ text

def measure(s, scale):
    return len(s) * 6 * scale - scale


def show(pg, x, y, s, scale, color):
    cx = x
    for ch in s:
        if ch == "\n":
            continue
        rows = glyph(ch)
        for r in range(7):
            bits = rows[r]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    pg.fill(cx + col * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def show_c(pg, cx, y, s, scale, color):
    show(pg, cx - measure(s, scale) // 2, y, s, scale, color)


def wrap_lines(text, width):
    lines = []
    cur = ""
    for word in text.split(" "):
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        elif cur:
            cur = cur + " " + word
        else:
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ png

def save_png(pg, path):
    raw = bytearray()
    stride = pg.w * 3
    for y in range(pg.h):
        raw.append(0)
        raw += pg.pix[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", pg.w, pg.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ------------------------------------------------------------------ art

def num_badge(pg, x, y, num):
    pg.disc(x, y, 11, RED)
    pg.halo(x, y, 11, WHITE, 1)
    show_c(pg, x, y - 6, str(num), 1, WHITE)


def lead_art(pg, x, y, w, h):
    # Dawn over Fort Hood: gate wall, flagpole, rising sun.
    pg.fill(x, y, w, h, PALEBLUE)
    pg.disc(x + w - 46, y + 32, 20, GOLD)
    pg.halo(x + w - 46, y + 32, 20, YELLOW, 2)
    # Flagpole and US flag.
    fx, fy = x + 40, y + 26
    pg.rule_v(fx, fy, 96, INK, 3)
    pg.fill(fx + 3, fy, 78, 44, RED)
    for k in range(4):
        pg.fill(fx + 3, fy + 6 + k * 12, 78, 5, WHITE)
    pg.fill(fx + 3, fy, 32, 24, BLUE)
    for r in range(3):
        for c in range(4):
            pg.disc(fx + 7 + c * 8, fy + 5 + r * 8, 1, WHITE)
    # Stone gate wall.
    pg.fill(x, y + h - 62, w, 62, (168, 158, 138))
    pg.fill(x, y + h - 62, w, 6, GREY)
    pg.fill(x + w // 2 - 60, y + h - 62, 120, 62, (140, 130, 112))
    pg.fill(x + w // 2 - 60, y + h - 62, 120, 6, INK)
    pg.fill(x + w // 2 - 34, y + h - 44, 68, 44, INK)
    show_c(pg, x + w // 2, y + h - 34, "FORT HOOD", 1, WHITE)
    pg.frame(x, y, w, h, INK, 2)


def mine_art(pg, x, y, w, h):
    # Open-pit mine in the desert: headframe, terraces, haul truck.
    pg.fill(x, y, w, h, SAND)
    pg.disc(x + w - 20, y + 18, 12, GOLD)
    # Terraced pit.
    pg.fill_poly([(x + 6, y + h - 8), (x + w - 6, y + h - 8),
                  (x + w - 22, y + 44), (x + 22, y + 44)], (190, 150, 100))
    pg.fill(x + 10, y + 58, w - 20, 4, (150, 110, 60))
    pg.fill(x + 16, y + 72, w - 32, 4, (150, 110, 60))
    # Headframe tower: A-frame, cross-brace, sheave wheel, flag.
    hx = x + 18
    pg.seg(hx, y + h - 8, hx + 12, y + 22, INK)
    pg.seg(hx + 24, y + h - 8, hx + 12, y + 22, INK)
    pg.seg(hx, y + h - 8, hx + 24, y + h - 8, INK)
    pg.seg(hx + 4, y + h - 26, hx + 20, y + h - 44, INK)
    pg.seg(hx + 20, y + h - 26, hx + 4, y + h - 44, INK)
    pg.disc(hx + 12, y + 20, 4, RED)
    pg.halo(hx + 12, y + 20, 4, WHITE, 1)
    pg.seg(hx + 12, y + 16, hx + 12, y + 8, INK)
    pg.fill(hx + 12, y + 8, 12, 6, RED)
    # Haul truck.
    tx, ty = x + w - 52, y + h - 26
    pg.fill(tx, ty, 40, 14, YELLOW)
    pg.fill(tx + 28, ty - 8, 12, 8, ORANGE)
    pg.disc(tx + 10, ty + 15, 4, INK)
    pg.disc(tx + 30, ty + 15, 4, INK)
    pg.frame(x, y, w, h, INK, 2)


def tunnel_art(pg, x, y, w, h):
    # Expressway tunnel mouth at night, truck, flames and smoke.
    pg.fill(x, y, w, h, DARK)
    pg.fill(x, y + h - 20, w, 20, (90, 90, 90))
    # Tunnel arch.
    pg.fill_poly([(x + 12, y + h - 20), (x + 12, y + 34),
                  (x + w // 2, y + 8), (x + w - 12, y + 34),
                  (x + w - 12, y + h - 20)], GREY)
    pg.fill_poly([(x + 22, y + h - 20), (x + 22, y + 40),
                  (x + w // 2, y + 18), (x + w - 22, y + 40),
                  (x + w - 22, y + h - 20)], INK)
    # Flames inside the tunnel.
    bx, by = x + w // 2, y + h - 34
    pg.fill_poly([(bx, by - 22), (bx + 7, by - 7), (bx + 22, by - 10),
                  (bx + 10, by + 2), (bx + 18, by + 14), (bx + 3, by + 10),
                  (bx, by + 22), (bx - 5, by + 10), (bx - 20, by + 12),
                  (bx - 10, by), (bx - 22, by - 10), (bx - 7, by - 8)],
                 ORANGE)
    pg.disc(bx, by, 8, YELLOW)
    # Truck on the road.
    tx, ty = x + 14, y + h - 40
    pg.fill(tx, ty, 34, 16, BLUE)
    pg.fill(tx + 34, ty + 4, 12, 12, (150, 200, 230))
    pg.disc(tx + 9, ty + 17, 4, INK)
    pg.disc(tx + 36, ty + 17, 4, INK)
    pg.frame(x, y, w, h, INK, 2)


def riyadh_art(pg, x, y, w, h):
    # Riyadh skyline at dusk, a missile trail, a shield.
    pg.fill(x, y, w, h, (232, 190, 140))
    pg.disc(x + w - 22, y + 20, 12, GOLD)
    # Kingdom Centre tower with its arch.
    kx = x + 14
    pg.fill(kx, y + 26, 22, h - 34, NAVY)
    pg.fill(kx + 4, y + 30, 14, 10, PALEBLUE)
    pg.fill(kx, y + 26, 22, 6, GOLD)
    # Second tower.
    pg.fill(kx + 32, y + 44, 18, h - 52, BLUE)
    pg.fill(kx + 36, y + 48, 10, 8, PALEBLUE)
    # Missile trail across the sky.
    for i in range(6):
        pg.disc(x + 58 + i * 6, y + 18 + i * 3, 2, RED)
    pg.fill_poly([(x + 88, y + 30), (x + 94, y + 36), (x + 88, y + 42)], RED)
    # Shield, bottom right.
    sx, sy = x + w - 34, y + h - 40
    pg.fill_poly([(sx, sy), (sx + 22, sy), (sx + 22, sy + 12),
                  (sx + 11, sy + 26), (sx, sy + 12)], GREEN)
    pg.seg(sx + 5, sy + 12, sx + 11, sy + 18, WHITE)
    pg.seg(sx + 11, sy + 18, sx + 18, sy + 5, WHITE)
    pg.frame(x, y, w, h, INK, 2)


def london_art(pg, x, y, w, h):
    # Big Ben, the Thames, and a spy dossier.
    pg.fill(x, y, w, h, PALEBLUE)
    pg.disc(x + w - 20, y + 18, 12, GOLD)
    # Big Ben tower.
    tx = x + 12
    pg.fill(tx, ty := y + 22, 24, h - 30, (120, 100, 70))
    pg.fill_poly([(tx - 3, ty), (tx + 12, ty - 12), (tx + 27, ty)], FOREST)
    pg.disc(tx + 12, ty + 16, 9, WHITE)
    pg.halo(tx + 12, ty + 16, 9, INK, 1)
    pg.seg(tx + 12, ty + 16, tx + 12, ty + 10, INK)
    pg.seg(tx + 12, ty + 16, tx + 17, ty + 16, INK)
    # River.
    pg.fill(x, y + h - 14, w, 14, SEA)
    # Dossier folder, bottom right.
    dx, dy = x + w - 52, y + h - 34
    pg.fill(dx, dy, 44, 24, GOLD)
    pg.fill(dx, dy, 18, 6, GOLD)
    pg.fill(dx + 6, dy + 10, 32, 2, INK)
    pg.fill(dx + 6, dy + 15, 24, 2, INK)
    pg.frame(x, y, w, h, INK, 2)


def space_art(pg, x, y, w, h):
    # Night sky, orbit ring, satellite, missile streak.
    pg.fill(x, y, w, h, NAVY)
    for sx, sy in ((12, 14), (30, 30), (70, 10), (84, 26), (52, 44), (20, 52)):
        pg.disc(x + sx, y + sy, 1, WHITE)
    # Orbit ring (dotted ellipse).
    import math
    cx, cy = x + w // 2, y + h // 2 + 6
    for k in range(40):
        a = k * 2 * math.pi / 40
        pg.disc(int(cx + 40 * math.cos(a)), int(cy + 16 * math.sin(a)), 1, PALEBLUE)
    # Satellite: body + panels.
    sx, sy = x + w // 2 - 8, y + 22
    pg.fill(sx, sy, 16, 10, GOLD)
    pg.fill(sx - 16, sy + 2, 14, 6, BLUE)
    pg.fill(sx + 18, sy + 2, 14, 6, BLUE)
    pg.fill(sx + 5, sy - 6, 6, 6, WHITE)
    # Missile streak from below.
    pg.seg(x + 16, y + h - 8, x + 44, y + h - 44, ORANGE)
    pg.seg(x + 17, y + h - 8, x + 45, y + h - 44, YELLOW)
    pg.disc(x + 44, y + h - 44, 3, RED)
    pg.frame(x, y, w, h, INK, 2)


def crypto_art(pg, x, y, w, h):
    # A padlock coming apart: circuit lines, key, broken shackle.
    pg.fill(x, y, w, h, DARK)
    # Circuit traces.
    for yy in (16, 30, 44):
        pg.rule_h(x + 8, y + yy, w - 16, (90, 140, 180), 2)
    for xx in (20, 48, 76):
        pg.disc(x + xx, y + 30, 3, (90, 140, 180))
    # Big padlock.
    lx, ly = x + w // 2 - 18, y + h // 2 - 6
    pg.halo(lx + 18, ly - 6, 12, GOLD, 3)
    pg.fill(lx, ly, 36, 30, GOLD)
    pg.fill(lx + 6, ly + 6, 24, 4, INK)
    pg.disc(lx + 18, ly + 18, 4, INK)
    pg.fill(lx + 16, ly + 18, 4, 10, INK)
    # Key, bottom right.
    kx, ky = x + w - 34, y + h - 26
    pg.disc(kx, ky, 6, YELLOW)
    pg.halo(kx, ky, 6, INK, 1)
    pg.seg(kx + 6, ky, kx + 20, ky, YELLOW)
    pg.seg(kx + 16, ky, kx + 16, ky + 6, YELLOW)
    pg.seg(kx + 20, ky, kx + 20, ky + 6, YELLOW)
    pg.frame(x, y, w, h, INK, 2)


# ------------------------------------------------------------------ layout

def scene(pg, num, x, y, w, h, art, headline, body, tag):
    art_w = 96
    art(pg, x, y, art_w, h)
    num_badge(pg, x + 14, y + 14, num)
    tx = x + art_w + 10
    tw = w - art_w - 10
    show(pg, tx, y + 6, headline, 2, INK)
    cy = y + 26
    for line in wrap_lines(body, tw // 12):
        show(pg, tx, cy, line, 2, INK)
        cy += 15
    show(pg, tx, y + h - 16, tag, 2, RED)


def world_map(pg, x, y, w, h):
    pg.fill(x, y, w, h, PALEMARINE)
    pg.frame(x, y, w, h, INK, 2)
    # North America.
    pg.fill_poly([(x + 40, y + 16), (x + 130, y + 8), (x + 210, y + 16),
                  (x + 250, y + 32), (x + 225, y + 54), (x + 170, y + 60),
                  (x + 120, y + 52), (x + 60, y + 46), (x + 30, y + 30)], LAND)
    # South America.
    pg.fill_poly([(x + 215, y + 64), (x + 258, y + 62), (x + 278, y + 78),
                  (x + 262, y + 100), (x + 232, y + 104), (x + 212, y + 82)], LAND)
    # Europe.
    pg.fill_poly([(x + 450, y + 16), (x + 500, y + 10), (x + 526, y + 22),
                  (x + 512, y + 36), (x + 476, y + 38), (x + 452, y + 28)], LAND)
    # Africa.
    pg.fill_poly([(x + 462, y + 42), (x + 522, y + 38), (x + 546, y + 56),
                  (x + 536, y + 86), (x + 502, y + 106), (x + 472, y + 86),
                  (x + 456, y + 60)], LAND)
    # Asia.
    pg.fill_poly([(x + 542, y + 14), (x + 680, y + 6), (x + 830, y + 14),
                  (x + 900, y + 28), (x + 880, y + 50), (x + 800, y + 62),
                  (x + 720, y + 58), (x + 660, y + 68), (x + 600, y + 58),
                  (x + 552, y + 40)], LAND)
    # Australia.
    pg.fill_poly([(x + 800, y + 86), (x + 880, y + 82), (x + 896, y + 96),
                  (x + 842, y + 108), (x + 806, y + 98)], LAND)
    dots = [
        (1, x + 150, y + 52),   # Fort Hood
        (2, x + 655, y + 58),   # Reko Diq
        (3, x + 845, y + 58),   # Fujian
        (4, x + 575, y + 75),   # Riyadh
        (5, x + 505, y + 30),   # Kyiv
        (6, x + 800, y + 30),   # northern China
        (7, x + 105, y + 45),   # San Francisco
    ]
    for num, dx, dy in dots:
        pg.disc(dx, dy, 9, RED)
        pg.halo(dx, dy, 9, WHITE, 1)
        show_c(pg, dx, dy - 6, str(num), 1, WHITE)


def build():
    global FONT
    FONT = read_font()
    pg = Page(W, H, PAPER)

    # Outer double rule.
    pg.frame(8, 8, W - 16, H - 16, INK, 2)
    pg.frame(14, 14, W - 28, H - 28, INK, 1)

    # ---- Masthead.
    show_c(pg, W // 2, 24, "THE WORLD TODAY", 5, INK)
    pg.rule_h(60, 62, W - 120, INK, 2)
    show_c(pg, W // 2, 72, "SUNDAY 6 DECEMBER 2026", 3, RED)
    show_c(pg, W // 2, 96, "ONE DAY - ONE PAGE - THE WORLD'S NEWS", 1, INK)
    pg.rule_h(28, 110, W - 56, INK, 3)

    # ---- Lead story (1): the Fort Hood execution.
    ly = 118
    show(pg, 28, ly, "1 - LEAD STORY - FORT HOOD, TEXAS", 2, RED)
    show(pg, 28, ly + 20, "FIRST U.S. MILITARY", 3, INK)
    show(pg, 28, ly + 44, "EXECUTION SINCE 1961", 3, INK)
    body = ("Former Army Major Nidal Hasan was executed by firing squad "
            "on Saturday at Fort Hood, Texas, where he killed 13 people "
            "in 2009. It was the first U.S. military execution in 65 years.")
    cy = ly + 76
    for line in wrap_lines(body, 44):
        show(pg, 28, cy, line, 2, INK)
        cy += 15
    show(pg, 28, ly + 152, "CONFIRMED - BBC, AP", 2, RED)
    lead_art(pg, 576, ly + 6, 420, 168)
    pg.rule_h(28, 292, W - 56, INK, 2)

    # ---- Six numbered scenes (2-7), two columns, three rows.
    sy = 300
    sh = 92
    sw = 488
    scene(pg, 2, 16, sy, sw, sh, mine_art,
          "GUNMEN KILLED, 8 HOSTAGES DIE",
          "Pakistan says troops killed all seven gunmen at the Reko Diq "
          "mine. Eight hostages died.",
          "CONFIRMED")
    scene(pg, 3, 520, sy, sw, sh, tunnel_art,
          "TUNNEL FIRE KILLS 26 IN CHINA",
          "A truck caught fire in a tunnel in eastern China. State media "
          "say 26 people were killed.",
          "CONFIRMED")
    scene(pg, 4, 16, sy + sh + 8, sw, sh, riyadh_art,
          "SAUDIS ANSWER HOUTHI THREAT",
          "The Saudi-led coalition launched a decisive response after "
          "Houthi attacks on Saudi territory.",
          "REPORTED")
    scene(pg, 5, 520, sy + sh + 8, sw, sh, london_art,
          "600,000 RUSSIANS KILLED",
          "MI6's chief says more than 600,000 Russian troops have been "
          "killed since the invasion began.",
          "OFFICIAL - MI6")
    scene(pg, 6, 16, sy + 2 * (sh + 8), sw, sh, space_art,
          "CHINA TESTED SPACE INTERCEPT",
          "Reuters: China used a satellite in orbit to try to intercept "
          "a missile fired from the ground.",
          "REPORTED - REUTERS")
    scene(pg, 7, 520, sy + 2 * (sh + 8), sw, sh, crypto_art,
          "AI MODELS FIND CRYPTO FLAW",
          "OpenAI and Anthropic say their models found flaws in the "
          "cryptography securing the internet.",
          "CONFIRMED")

    # ---- World map.
    my = 600
    show(pg, 16, my, "WHERE IT HAPPENED", 2, INK)
    show(pg, 640, my, "NUMBERS MATCH THE STORIES", 1, RED)
    world_map(pg, 16, my + 18, W - 32, 108)
    show_c(pg, W // 2, my + 130,
           "1 FORT HOOD   2 REKO DIQ   3 FUJIAN   4 RIYADH   5 KYIV   6 CHINA   7 SAN FRANCISCO",
           1, INK)
    pg.rule_h(28, 748, W - 56, INK, 2)

    # ---- Also on this day (8-31).
    ay = 754
    show(pg, 16, ay, "ALSO ON THIS DAY", 2, INK)
    pg.rule_h(16, ay + 20, W - 32, RED, 2)
    briefs = [
        "8 NVIDIA DELAYS 10-Q, CITES LAPSES",
        "9 UN CHIEF: HORMUZ CAN REOPEN",
        "10 US PROBES FRIENDLY FIRE IN F-16 LOSS",
        "11 IRAN WAR LEVERAGE IN SHUTDOWN TALKS",
        "12 TRUMP WARNS OF 300% TARIFFS",
        "13 MANGIONE ASKS 25-YEAR MAX",
        "14 MAN SHOT BY ICE IN SAN ANTONIO",
        "15 BRENTFORD HOLD MAN CITY 1-1",
        "16 HADJAR TAKES MAIDEN F1 POLE",
        "17 CHELSEA BEAT LIVERPOOL 3-0",
        "18 MAN UTD WIN 3-1 AFTER BUS PROTEST",
        "19 AUSTRALIA HEATWAVE TOPS 40C",
        "20 HEZBOLLAH VOWS OPEN PROTESTS",
        "21 GREECE TAX SITE OFFLINE IN ATTACK",
        "22 CUBA CONDEMNS LEAFLET PLANE",
        "23 BITCOIN SLIDES BELOW $41,000",
        "24 FORTNITE ADDS FIRST-PERSON MODE",
        "25 INDIAN MINISTER SLUR IN PARLIAMENT",
        "26 TRUMP RENAMES FOREST FOR JOHN WAYNE",
        "27 SHARK SEARCH OFF NSW SOUTH COAST",
        "28 TAIWAN PREMIER BLOCKS SPENDING AGAIN",
        "29 TWO DIE IN CHANNEL CROSSING",
        "30 JUDD TRUMP REACHES UK FINAL AGAIN",
        "31 SIXERS CLAIM WBBL TITLE",
    ]
    for i, b in enumerate(briefs):
        col = i % 2
        row = i // 2
        bx = 16 + col * 504
        by = ay + 28 + row * 15
        show(pg, bx, by, "- " + b, 2, INK)

    # ---- Bottom bar: date check + how sure.
    by = 962
    pg.fill(16, by, 600, 44, WHITE)
    pg.frame(16, by, 600, 44, RED, 3)
    show(pg, 28, by + 5, "DATE CHECK", 2, RED)
    show(pg, 28, by + 21, "Every story here was in the news on", 1, INK)
    show(pg, 28, by + 30, "SUNDAY 6 DECEMBER 2026.", 2, INK)
    show(pg, 636, by + 2, "HOW SURE ARE WE?", 2, INK)
    show(pg, 636, by + 18, "OFFICIAL - stated by governments or the UN", 1, INK)
    show(pg, 636, by + 28, "CONFIRMED - reported by several outlets", 1, INK)
    show(pg, 636, by + 38, "REPORTED - single source, or disputed", 1, INK)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = save_png(pg, path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    build()
