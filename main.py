#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

Pure-stdlib renderer: bytearray canvas, own shape primitives, a tiny
5x7 bitmap font and a hand-rolled PNG encoder (zlib + struct).
Deterministic. Writes /output/entry.png at exactly 1024x1024.

The gag: a birthday cake with one huge bite gone, a trail of pink
frosting pawprints across the floor, and at the end of the trail a
cat sitting primly with a halo, eyes shut, holding a NOT ME sign --
with pink frosting on its nose, whisker and raised paw.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def tri(ax, ay, bx, by, cx, cy, c):
    minx, maxx = min(ax, bx, cx), max(ax, bx, cx)
    miny, maxy = min(ay, by, cy), max(ay, by, cy)
    d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if d == 0:
        return
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            w1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
            w2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
            if w1 >= 0 and w2 >= 0 and w1 + w2 <= 1:
                put(x, y, c)


def line(x0, y0, x1, y1, c, w=4):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i // n
        y = y0 + (y1 - y0) * i // n
        circle(x, y, w // 2, c)


def arc(cx, cy, r, a0, a1, c, w=5):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), w // 2, c)


FONT = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    " ": ["00000"] * 7,
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
}


def text(s, cx, cy, scale, c):
    tw = len(s) * 6 * scale - scale
    x = cx - tw // 2
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, cy + gy * scale,
                         x + (gx + 1) * scale, cy + (gy + 1) * scale, c)
        x += 6 * scale


# palette
WALL = (255, 243, 214)
WALL2 = (255, 228, 178)
FLOOR = (196, 138, 92)
FLOOR2 = (176, 118, 74)
DARK = (58, 44, 40)
PINK = (244, 114, 182)
PINK_D = (219, 39, 119)
CREAM = (255, 251, 235)
CHOC = (120, 72, 44)
CAT = (249, 168, 60)
CAT_D = (217, 119, 6)
WHITE = (255, 255, 255)
GOLD = (250, 204, 21)
RED = (220, 38, 38)
TEAL = (45, 212, 191)
PURPLE = (167, 139, 250)


def pawprint(cx, cy, s, c, flip=1):
    ellipse(cx, cy + s // 3, int(s * 0.62), int(s * 0.5), c)
    for dx, dy in ((-0.75, -0.45), (-0.28, -0.72), (0.28, -0.72), (0.75, -0.45)):
        ellipse(cx + int(dx * s * flip), cy + int(dy * s),
                int(s * 0.26), int(s * 0.34), c)


def candle(x, y, c):
    rect(x - 9, y, x + 9, y + 74, c)
    rect(x - 9, y + 18, x + 9, y + 30, WHITE)
    rect(x - 9, y + 44, x + 9, y + 56, WHITE)
    ellipse(x, y - 22, 11, 22, (251, 146, 60))
    ellipse(x, y - 16, 5, 11, GOLD)


def draw():
    # room
    rect(0, 0, W, 700, WALL)
    rect(0, 700, W, H, FLOOR)
    for i in range(6):
        rect(0, 700 + i * 56, W, 706 + i * 56, FLOOR2)
    rect(0, 688, W, 702, WALL2)
    # bunting
    cols = [PINK, TEAL, GOLD, PURPLE, RED]
    for i in range(9):
        x = 40 + i * 112
        y = 66 + int(26 * math.sin(i * 0.9))
        tri(x, y, x + 84, y + 8, x + 42, y + 92, cols[i % 5])
    line(0, 58, W, 92, DARK, 4)
    # window right
    rect(806, 150, 976, 380, (186, 230, 253))
    rect(806, 150, 976, 166, WHITE)
    rect(806, 364, 976, 380, WHITE)
    rect(806, 150, 822, 380, WHITE)
    rect(960, 150, 976, 380, WHITE)
    rect(883, 150, 899, 380, WHITE)
    circle(930, 205, 30, GOLD)

    # table left
    rect(56, 596, 520, 630, CHOC)
    rect(84, 630, 116, 856, (96, 56, 34))
    rect(456, 630, 488, 856, (96, 56, 34))
    # tablecloth
    rect(56, 596, 520, 668, WHITE)
    for i in range(8):
        tri(56 + i * 58, 668, 114 + i * 58, 668, 85 + i * 58, 700, WHITE)
    rect(56, 596, 520, 612, PINK)

    # cake stand + cake
    ellipse(288, 600, 218, 26, (203, 213, 225))
    rect(272, 560, 304, 596, (148, 163, 184))
    # bottom layer
    rect(118, 452, 458, 566, PINK)
    rect(118, 452, 458, 486, CREAM)
    for i in range(9):
        x = 138 + i * 38
        ellipse(x, 492 + (i % 3) * 10, 17, 26, CREAM)
    # top layer
    rect(168, 348, 408, 452, (251, 207, 232))
    rect(168, 348, 408, 380, CREAM)
    for i in range(7):
        x = 188 + i * 34
        ellipse(x, 386 + (i % 2) * 10, 15, 22, CREAM)
    # cherries
    for x in (205, 265, 325, 380):
        circle(x, 340, 17, RED)
        circle(x - 5, 334, 5, WHITE)
    candle(225, 258, TEAL)
    candle(288, 246, PINK_D)
    candle(351, 258, PURPLE)
    # THE BITE: scalloped chunk carved out of the right side
    for cx, cy, r in ((452, 380, 58), (430, 440, 66), (458, 500, 60),
                      (414, 392, 40), (420, 492, 42)):
        circle(cx, cy, r, WALL)
    # bite inner crumb edge: thin scalloped rim only
    for cx, cy, r in ((452, 380, 58), (430, 440, 66), (458, 500, 60)):
        arc(cx, cy, r - 4, 1.9, 4.4, (196, 128, 72), 12)
    # crumbs falling
    for x, y, r in ((470, 560, 10), (500, 610, 8), (452, 640, 7), (520, 668, 6)):
        circle(x, y, r, PINK)

    # frosting pawprint trail: table -> floor -> cat
    pawprint(478, 640, 30, PINK_D)
    pawprint(430, 716, 34, PINK_D)
    pawprint(512, 776, 36, PINK_D, -1)
    pawprint(596, 830, 38, PINK_D)
    pawprint(676, 884, 40, PINK_D, -1)

    # ---- THE CAT (right, sitting primly) ----
    cx = 770
    # tail curled around, tip dipped in pink
    arc(cx + 96, 872, 118, -0.4, 2.5, CAT, 44)
    circle(cx + 196, 806, 30, PINK)
    # body
    ellipse(cx, 800, 138, 158, CAT)
    ellipse(cx, 836, 82, 104, CREAM)
    # stripes
    for i, dy in enumerate((-96, -58, -20)):
        arc(cx - 108, 800 + dy, 42, 2.6, 3.7, CAT_D, 13)
        arc(cx + 108, 800 + dy, 42, -0.55, 0.55, CAT_D, 13)
    # feet
    ellipse(cx - 84, 946, 56, 30, CAT)
    ellipse(cx + 84, 946, 56, 30, CAT)
    for dx in (-104, -84, -64, 64, 84, 104):
        line(cx + dx, 928, cx + dx, 952, CAT_D, 5)
    # pink pawprint on the floor right beside the cat
    pawprint(cx - 150, 952, 34, PINK_D)
    # head
    circle(cx, 540, 128, CAT)
    # ears
    tri(cx - 112, 486, cx - 128, 368, cx - 30, 440, CAT)
    tri(cx + 112, 486, cx + 128, 368, cx + 30, 440, CAT)
    tri(cx - 98, 466, cx - 108, 398, cx - 48, 438, PINK)
    tri(cx + 98, 466, cx + 108, 398, cx + 48, 438, PINK)
    # forehead stripes
    for dx in (-38, 0, 38):
        line(cx + dx, 428, cx + dx, 472, CAT_D, 11)
    # muzzle
    ellipse(cx, 592, 66, 46, CREAM)
    # eyes shut, serene arcs
    arc(cx - 52, 528, 30, 0.25, math.pi - 0.25, DARK, 9)
    arc(cx + 52, 528, 30, 0.25, math.pi - 0.25, DARK, 9)
    # brows raised innocently
    arc(cx - 52, 492, 26, math.pi + 0.5, 2 * math.pi - 0.5, CAT_D, 7)
    arc(cx + 52, 492, 26, math.pi + 0.5, 2 * math.pi - 0.5, CAT_D, 7)
    # nose with pink frosting blob on it
    tri(cx - 14, 570, cx + 14, 570, cx, 590, PINK_D)
    circle(cx + 12, 566, 15, PINK)
    circle(cx + 24, 578, 9, PINK)
    # tiny smug mouth
    arc(cx - 14, 598, 15, 0.3, 2.2, DARK, 6)
    arc(cx + 14, 598, 15, 0.9, 2.85, DARK, 6)
    # whiskers, one carrying a frosting drip
    for sgn in (-1, 1):
        for dy, tilt in ((-8, -14), (8, 0), (24, 14)):
            line(cx + sgn * 58, 578 + dy, cx + sgn * 168, 578 + dy + tilt,
                 (120, 113, 108), 5)
    circle(cx - 150, 574, 13, PINK)
    ellipse(cx - 150, 596, 8, 16, PINK)
    # blush
    ellipse(cx - 92, 584, 24, 14, (253, 186, 200))
    ellipse(cx + 92, 584, 24, 14, (253, 186, 200))
    # halo
    ellipse(cx, 356, 86, 24, GOLD)
    ellipse(cx, 356, 62, 13, WALL)
    for dx, dy in ((-118, 330), (118, 330), (-96, 386), (96, 386)):
        tri(cx + dx, dy - 16, cx + dx + 7, dy, cx + dx, dy + 16, GOLD)
        tri(cx + dx - 16, dy, cx + dx, dy + 7, cx + dx + 16, dy, GOLD)
    # raised paw, dipped pink, waving innocence
    line(cx - 118, 760, cx - 196, 640, CAT, 52)
    circle(cx - 202, 626, 40, CAT)
    ellipse(cx - 202, 634, 26, 22, PINK)
    for dx, dy in ((-30, -22), (0, -34), (30, -22)):
        circle(cx - 202 + dx, 626 + dy, 13, PINK)
    # other paw holding the sign
    rect(cx + 96, 684, cx + 232, 806, WHITE)
    rect(cx + 96, 684, cx + 232, 698, DARK)
    rect(cx + 96, 792, cx + 232, 806, DARK)
    rect(cx + 96, 684, cx + 110, 806, DARK)
    rect(cx + 218, 684, cx + 232, 806, DARK)
    text("NOT", cx + 164, 706, 6, DARK)
    text("ME!", cx + 164, 752, 6, PINK_D)
    circle(cx + 104, 812, 28, CAT)
    ellipse(cx + 104, 818, 16, 13, PINK)


def save_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = save_png(os.path.join(out_dir, "entry.png"))
    print(f"entry.png {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
