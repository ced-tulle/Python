#!/usr/bin/env python3
"""ASCII na kamay at hardin sa terminal. Walang kailangang i-install.

Run:   python ascii_hand_garden.py
Stop:  Ctrl+C
"""
import math
import os
import random
import sys
import time

W, H, FPS = 60, 53, 15
RAMP = " .:-=+*#%@"
LOOP = 18.0   # segundo bago umulit

SKIN = [52, 88, 95, 131, 137, 173, 180, 223]
GLOW = [52, 52, 88]

# (x1, y1, x2, y2, kapal1, kapal2); ang y ay doble ng row
HAND = [
    (3, 112, 15, 76, 8.0, 5.5),     # braso
    (16, 74, 22, 60, 8.0, 9.0),     # palad
    (22, 60, 23, 46, 9.0, 6.0),
    (22, 48, 29, 22, 4.5, 2.2),     # hintuturo
    (24, 52, 29, 39, 4.0, 3.2),     # nakatiklop na daliri
    (29, 39, 36, 41, 3.2, 2.6),
    (36, 41, 36, 48, 2.6, 2.0),
    (22, 68, 33, 63, 6.0, 4.0),     # hinlalaki
    (33, 63, 43, 52, 4.0, 2.0),
]

random.seed(7)
# (x, taas ng tangkay, simula ng tubo, kulay, laki)
FLOWERS = [(x, random.randint(14, 46), random.uniform(1, 8),
            random.choice([197, 205, 213, 220, 141, 209]),
            random.uniform(2.5, 4.5))
           for x in (33, 39, 45, 50, 55, 58, 42, 52, 8)]


def seg_dist(px, py, x1, y1, x2, y2, r1, r2):
    dx, dy = x2 - x1, y2 - y1
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - x1 - dx * t, py - y1 - dy * t) - (r1 + (r2 - r1) * t)


def put(buf, x, y, ch, color):
    col, row = int(round(x)), int(round(y / 2))
    if 0 <= col < W and 0 <= row < H:
        buf[row][col] = (ch, color)


def draw_hand(buf, t):
    sway = math.sin(t * 1.3) * 1.5
    for row in range(H):
        for col in range(W):
            y = row * 2
            x = col - sway * max(0, (100 - y) / 80)
            d = min(seg_dist(x, y, *s) for s in HAND)
            if d < 0:
                light = 0.45 + min(-d, 4) / 10 + 0.18 * math.sin(x * 0.2 - y * 0.05)
                light = max(0.0, min(0.99, light))
                ch = RAMP[4 + int(light * 6)]
                buf[row][col] = (ch, SKIN[int(light * len(SKIN))])
            elif d < 5:
                level = 2 - int(d / 1.8)
                buf[row][col] = (RAMP[max(1, level + 1)], GLOW[max(0, level)])


def draw_garden(buf, t):
    # damo
    for x in range(W):
        height = (3 + (x * 7) % 6) * min(1.0, t / 3)
        for i in range(int(height)):
            bend = math.sin(t * 2 + x) * i / 5
            put(buf, x + bend, 104 - i * 2, "|" if i else "w", 22 + 6 * (x % 3))

    for x, tall, start, color, size in FLOWERS:
        grow = max(0.0, min(1.0, (t - start) / 4))
        if grow == 0:
            continue
        top_x, top_y = x, 104
        for i in range(int(tall * grow)):
            top_x = x + math.sin(i * 0.15 + t + x) * i / 20
            top_y = 104 - i
            put(buf, top_x, top_y, "|", 28)
            if i % 12 == 8:
                put(buf, top_x + (1 if i % 24 > 12 else -1), top_y, "~", 34)

        bloom = max(0.0, min(1.0, (t - start - 3.5) / 3))
        r = size * bloom
        for k in range(36):
            a = k / 36 * math.tau
            edge = r * (0.65 + 0.35 * abs(math.cos(a * 2.5 + t * 0.3)))
            for f in (0.5, 1.0):
                put(buf, top_x + math.cos(a) * edge * f,
                    top_y + math.sin(a) * edge * f * 1.6,
                    "@" if f < 1 else "*", color)
        put(buf, top_x, top_y, "O" if bloom else "o", 226 if bloom else 70)


def draw_petals(buf, t):
    # mga kumikinang na lumilipad mula sa dulo ng daliri
    if t < 5:
        return
    for i in range(30):
        age = (t * 0.35 + i / 30) % 1
        x = 30 + age * (10 + (i % 7) * 4) + math.sin(t * 2 + i) * 2
        y = 20 - age * 18 + math.sin(i * 1.7) * 12 * age
        put(buf, x, y, "*" if i % 3 == 0 else ".", [218, 225, 229][i % 3])


def render(t):
    buf = [[(" ", 0)] * W for _ in range(H)]
    draw_garden(buf, t)
    draw_hand(buf, t)
    draw_petals(buf, t)
    lines = []
    for row in buf:
        out, last = [], None
        for ch, color in row:
            if ch != " " and color != last:
                out.append(f"\x1b[38;5;{color}m")
                last = color
            out.append(ch)
        lines.append("".join(out))
    return "\n".join(lines)


def main():
    os.system("")  # para gumana ang kulay sa Windows
    sys.stdout.write("\x1b[?25l\x1b[2J\x1b[48;5;16m")
    start = time.time()
    try:
        while True:
            tick = time.time()
            sys.stdout.write("\x1b[H" + render((tick - start) % LOOP))
            sys.stdout.flush()
            time.sleep(max(0, 1 / FPS - (time.time() - tick)))
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[0m\x1b[?25h\n")


if __name__ == "__main__":
    main()