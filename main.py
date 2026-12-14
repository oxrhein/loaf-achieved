"""Draw a flour-dusted kitchen robot proudly hoisting its first sourdough.

Pure standard library: shapes are rasterised by hand at twice the final
resolution, box-downsampled for smooth edges, and encoded as a PNG.
"""

import math
import os
import struct
import zlib
from pathlib import Path

SIZE = 1024
SS = 2
W = SIZE * SS
pixels = bytearray(W * W * 3)


def put(x, y, colour, alpha=1.0):
    if 0 <= x < W and 0 <= y < W:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            pixels[i:i + 3] = bytes(colour)
        else:
            for c in range(3):
                pixels[i + c] = int(pixels[i + c] * (1 - alpha) + colour[c] * alpha)


def span(y, x0, x1, colour, alpha=1.0):
    if 0 <= y < W:
        lo, hi = max(0, x0), min(W - 1, x1)
        if lo > hi:
            return
        if alpha >= 1.0:
            start = (y * W + lo) * 3
            pixels[start:(y * W + hi + 1) * 3] = bytes(colour) * (hi - lo + 1)
        else:
            for x in range(lo, hi + 1):
                put(x, y, colour, alpha)


def rect(x0, y0, x1, y1, colour, alpha=1.0):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        span(y, int(x0 * SS), int(x1 * SS), colour, alpha)


def ellipse(cx, cy, rx, ry, colour, alpha=1.0, tilt=0.0):
    cos_t, sin_t = math.cos(tilt), math.sin(tilt)
    reach = math.hypot(rx, ry)
    a = cos_t ** 2 / rx ** 2 + sin_t ** 2 / ry ** 2
    for yy in range(int((cy - reach) * SS), int((cy + reach) * SS) + 1):
        y = yy / SS - cy
        b = 2 * y * cos_t * sin_t * (1 / rx ** 2 - 1 / ry ** 2)
        c = y ** 2 * (sin_t ** 2 / rx ** 2 + cos_t ** 2 / ry ** 2) - 1
        disc = b * b - 4 * a * c
        if disc >= 0:
            root = math.sqrt(disc)
            span(yy, int((cx + (-b - root) / (2 * a)) * SS),
                 int((cx + (-b + root) / (2 * a)) * SS), colour, alpha)


def circle(cx, cy, r, colour, alpha=1.0):
    ellipse(cx, cy, r, r, colour, alpha)


def rounded(x0, y0, x1, y1, r, colour, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, colour, alpha)
    rect(x0, y0 + r, x1, y1 - r, colour, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, colour, alpha)


def capsule(x0, y0, x1, y1, width, colour, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, colour, alpha)


def polygon(points, colour, alpha=1.0):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            if (ay <= y < by) or (by <= y < ay):
                nodes.append(ax + (y - ay) / (by - ay) * (bx - ax))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            span(yy, int(a * SS), int(b * SS), colour, alpha)


CREAM = (252, 238, 214)
WALL = (250, 226, 190)
TEAL = (43, 138, 140)
TEAL_DARK = (30, 102, 108)
MINT = (196, 232, 219)
INK = (43, 48, 58)
WHITE = (255, 253, 248)
WOOD = (176, 116, 72)
WOOD_DARK = (140, 86, 52)
CRUST = (201, 128, 58)
CRUST_DARK = (164, 94, 42)
PINK = (244, 164, 150)
GOLD = (246, 190, 84)


def kitchen():
    for y in range(SIZE):
        t = y / SIZE
        colour = tuple(int(WALL[c] + (CREAM[c] - WALL[c]) * t) for c in range(3))
        rect(0, y, SIZE, y + 1, colour)
    # window with morning light, left
    rounded(70, 90, 320, 430, 90, (255, 246, 220))
    rounded(92, 112, 298, 408, 72, (186, 222, 226))
    circle(238, 190, 42, GOLD)
    ellipse(160, 356, 72, 44, (150, 196, 170))
    ellipse(252, 372, 58, 36, (128, 182, 152))
    rect(188, 112, 202, 408, WHITE)
    rect(92, 252, 298, 266, WHITE)
    # shelf with jars, right
    rect(716, 486, 972, 506, WOOD)
    for x, h, c in ((738, 86, (232, 150, 110)), (812, 112, (244, 205, 140)),
                    (892, 78, (170, 205, 190))):
        rounded(x, 486 - h, x + 56, 486, 12, c)
        rect(x + 6, 478 - h, x + 50, 488 - h, WOOD_DARK)
        ellipse(x + 28, 450 - h // 3, 16, 11, WHITE, 0.55)
    # bunting
    capsule(40, 46, 984, 30, 5, WOOD_DARK)
    flag_colours = [(232, 120, 105), GOLD, TEAL, PINK, (150, 196, 170)]
    for i in range(9):
        x = 90 + i * 100
        polygon([(x, 44), (x + 56, 42), (x + 28, 108)], flag_colours[i % 5])
    # counter
    rect(0, 820, SIZE, SIZE, WOOD)
    rect(0, 820, SIZE, 842, WOOD_DARK)
    for x in range(60, SIZE, 170):
        rect(x, 850, x + 8, SIZE, WOOD_DARK, 0.35)
    ellipse(512, 905, 300, 42, (90, 52, 34), 0.30)


def loaf_and_board():
    # board, tilted as if the loaf is winning
    polygon([(252, 300), (782, 238), (800, 282), (270, 348)], WOOD)
    polygon([(270, 348), (800, 282), (800, 300), (270, 366)], WOOD_DARK)
    # the lopsided loaf: one proud dome, one sagging shoulder
    ellipse(505, 225, 238, 118, CRUST, tilt=-0.10)
    ellipse(660, 262, 130, 82, CRUST, tilt=0.22)
    ellipse(478, 190, 190, 82, (222, 158, 82), tilt=-0.10)
    ellipse(700, 300, 74, 40, CRUST_DARK, 0.85, tilt=0.35)
    # scoring slashes
    for x, y in ((392, 178), (492, 158), (592, 150)):
        capsule(x - 38, y + 16, x + 38, y - 18, 17, (250, 226, 182))
    # flour dusting on the crust
    for x, y, r in ((360, 230, 26), (540, 205, 20), (650, 225, 24), (455, 255, 16)):
        ellipse(x, y, r, r * 0.45, WHITE, 0.75)
    # sparkles of triumph
    for x, y, s in ((215, 180, 26), (828, 150, 32), (760, 330, 20), (250, 390, 18)):
        polygon([(x, y - s), (x + s * 0.28, y - s * 0.28), (x + s, y),
                 (x + s * 0.28, y + s * 0.28), (x, y + s),
                 (x - s * 0.28, y + s * 0.28), (x - s, y),
                 (x - s * 0.28, y - s * 0.28)], GOLD)


def robot():
    # raised arms first, so the board rests on the hands
    capsule(392, 640, 300, 360, 56, TEAL_DARK)
    capsule(632, 640, 742, 320, 56, TEAL_DARK)
    circle(296, 348, 42, MINT)
    circle(746, 308, 42, MINT)
    for fx, fy in ((272, 322), (298, 314), (322, 330), (722, 282), (750, 274), (772, 292)):
        circle(fx, fy, 13, MINT)
    # feet and body
    ellipse(438, 892, 66, 26, TEAL_DARK)
    ellipse(590, 892, 66, 26, TEAL_DARK)
    rounded(372, 596, 652, 884, 92, TEAL)
    rounded(372, 596, 652, 660, 60, (70, 164, 164))
    # apron, thoroughly floured
    polygon([(438, 640), (586, 640), (626, 852), (398, 852)], WHITE)
    rect(438, 640, 586, 664, (240, 226, 200))
    rounded(472, 756, 552, 824, 16, (243, 231, 210))
    capsule(438, 648, 392, 612, 14, PINK)
    capsule(586, 648, 632, 612, 14, PINK)
    for x, y, r in ((462, 706, 30), (566, 730, 24), (505, 800, 20), (430, 812, 16)):
        ellipse(x, y, r, r * 0.55, (255, 255, 255), 0.9)
    circle(512, 700, 17, (232, 120, 105))
    # neck and head
    rect(486, 560, 538, 612, TEAL_DARK)
    capsule(512, 392, 512, 338, 14, TEAL_DARK)
    circle(512, 326, 24, GOLD)
    ellipse(500, 312, 20, 11, WHITE, 0.9)
    rounded(356, 388, 668, 596, 84, MINT)
    rounded(388, 418, 636, 566, 62, (255, 248, 232))
    circle(356, 492, 34, TEAL)
    circle(668, 492, 34, TEAL)
    circle(356, 492, 16, GOLD)
    circle(668, 492, 16, GOLD)
    # one glowing eye wide with pride, the other squinting
    circle(462, 486, 37, INK)
    circle(462, 486, 27, (255, 196, 92))
    circle(462, 486, 13, INK)
    circle(472, 474, 7, WHITE)
    capsule(534, 482, 588, 470, 13, INK)
    capsule(538, 502, 584, 502, 9, INK)
    # proud little open smile and cheeks
    ellipse(512, 536, 30, 20, INK)
    ellipse(512, 528, 30, 15, (255, 248, 232))
    ellipse(512, 544, 16, 9, (232, 120, 105))
    ellipse(424, 532, 30, 17, PINK, 0.8)
    ellipse(600, 532, 30, 17, PINK, 0.8)
    # flour all over the face and head
    for x, y, r in ((410, 430, 34), (620, 440, 26), (512, 404, 30),
                    (398, 540, 20), (640, 548, 18), (560, 424, 16)):
        ellipse(x, y, r, r * 0.5, WHITE, 0.92)
    # drifting flour motes
    for x, y, r in ((300, 470, 9), (724, 470, 11), (660, 560, 8),
                    (348, 590, 8), (770, 620, 9), (262, 650, 10)):
        circle(x, y, r, WHITE, 0.75)


def downsample():
    out = bytearray(SIZE * SIZE * 3)
    for y in range(SIZE):
        for x in range(SIZE):
            base = ((y * SS) * W + x * SS) * 3
            for c in range(3):
                total = (pixels[base + c] + pixels[base + 3 + c]
                         + pixels[base + W * 3 + c] + pixels[base + W * 3 + 3 + c])
                out[(y * SIZE + x) * 3 + c] = total // 4
    return bytes(out)


def write_png(path, raw):
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    scanlines = b"".join(
        b"\x00" + raw[y * SIZE * 3:(y + 1) * SIZE * 3] for y in range(SIZE))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(scanlines, 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)


def main():
    kitchen()
    robot()
    loaf_and_board()
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    write_png(folder / "entry.png", downsample())


if __name__ == "__main__":
    main()
