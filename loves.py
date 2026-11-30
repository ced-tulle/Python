"""
Loves me, loves me not - pixel art daisy in pygame.

Controls:
    SPACE / ENTER / Left click : pluck a petal
    R                          : new flower
    ESC                        : quit

Install:  pip install pygame
Run:      python loves_me_not.py
"""
import math
import random
import sys

import pygame

# ---------- setup ----------
W, H = 160, 120          # low-res "pixel" canvas
SCALE = 5                # window = 800 x 600
pygame.init()
screen = pygame.display.set_mode((W * SCALE, H * SCALE))
pygame.display.set_caption("Loves me, loves me not")
canvas = pygame.Surface((W, H))
clock = pygame.time.Clock()
font = pygame.font.Font(None, 16)   # rendered without antialiasing = pixel look

# ---------- palette ----------
SKY_TOP = (255, 214, 232)
SKY_BOT = (255, 240, 214)
GRASS1 = (84, 168, 92)
GRASS2 = (56, 130, 74)
STEM = (56, 130, 74)
LEAF = (96, 184, 100)
PETAL = (255, 255, 255)
PETAL_SHADE = (236, 226, 240)
PETAL_OUT = (190, 120, 170)
CENTER = (255, 200, 40)
CENTER_DARK = (214, 140, 24)
HEART = (230, 50, 80)
HEART_HI = (255, 130, 150)
SAD = (90, 100, 160)
TEXT_DARK = (90, 40, 80)

HEART_BMP = [
    ".XX.XX.",
    "XXXXXXX",
    "XXXXXXX",
    ".XXXXX.",
    "..XXX..",
    "...X...",
]
BROKEN_BMP = [
    ".XX..XX.",
    "XXXX.XXX",
    "XXX.XXXX",
    ".XXX.XX.",
    "..XX.X..",
    "...X....",
]

FLOWER_X, FLOWER_Y = 80, 44
PETAL_LEN, PETAL_WID = 20, 9
PETAL_DIST = 17


def put(surf, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        surf.set_at((x, y), color)


def draw_bitmap(surf, bmp, x, y, color, hi=None):
    for j, row in enumerate(bmp):
        for i, c in enumerate(row):
            if c == "X":
                put(surf, x + i, y + j, color)
    if hi:
        put(surf, x + 1, y + 1, hi)
        put(surf, x + 2, y + 1, hi)


def draw_petal(surf, cx, cy, ang, length, width, color):
    ca, sa = math.cos(ang), math.sin(ang)
    r = int(length / 2) + 2
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            u = x * ca + y * sa
            v = -x * sa + y * ca
            # slightly egg-shaped: narrower toward the tip
            taper = 1.0 - 0.25 * max(0.0, u / (length / 2))
            if (u / (length / 2)) ** 2 + (v / (width / 2 * taper)) ** 2 <= 1:
                put(surf, int(cx + x), int(cy + y), color)


def draw_petal_full(surf, cx, cy, ang):
    draw_petal(surf, cx, cy, ang, PETAL_LEN + 2, PETAL_WID + 2, PETAL_OUT)
    draw_petal(surf, cx, cy, ang, PETAL_LEN, PETAL_WID, PETAL)
    # tiny shade line down the middle for texture
    ca, sa = math.cos(ang), math.sin(ang)
    for t in range(-5, 6):
        put(surf, int(cx + ca * t), int(cy + sa * t), PETAL_SHADE)


def draw_background(surf):
    for y in range(H):
        t = y / H
        band = int(t * 8) / 8          # banded gradient = retro feel
        col = tuple(int(SKY_TOP[i] + (SKY_BOT[i] - SKY_TOP[i]) * band) for i in range(3))
        pygame.draw.line(surf, col, (0, y), (W, y))
    # dithered stars / sparkles
    rnd = random.Random(7)
    for _ in range(18):
        x, y = rnd.randrange(W), rnd.randrange(60)
        put(surf, x, y, (255, 255, 255))
        if (x + y) % 3 == 0:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                put(surf, x + dx, y + dy, (255, 235, 245))
    # grass
    pygame.draw.rect(surf, GRASS1, (0, 100, W, 20))
    for x in range(0, W, 2):
        h = 2 + (x * 7) % 4
        pygame.draw.line(surf, GRASS2, (x, 100), (x, 100 - h + 2))
        put(surf, x, 100 - h + 1, GRASS1)
    for x in range(0, W, 4):
        put(surf, x + 1, 108 + (x % 3), GRASS2)


def draw_stem_and_leaves(surf, tick):
    sway = int(round(math.sin(tick / 40) * 1))
    for y in range(FLOWER_Y + 10, 102):
        t = (y - FLOWER_Y) / 60
        x = FLOWER_X + int(sway * (1 - t))
        put(surf, x, y, STEM)
        put(surf, x + 1, y, STEM)
    # leaves
    for sign, ly in ((-1, 78), (1, 88)):
        for i in range(14):
            x = FLOWER_X + sign * (3 + i)
            y = ly - int(math.sin(i / 14 * math.pi) * 5) * 1 + (i // 3)
            put(surf, x, y, LEAF)
            put(surf, x, y + 1, LEAF)
            put(surf, x, y + 2, GRASS2)


def draw_center(surf):
    pygame.draw.circle(surf, CENTER_DARK, (FLOWER_X, FLOWER_Y), 8)
    pygame.draw.circle(surf, CENTER, (FLOWER_X, FLOWER_Y), 7)
    for dx, dy in ((-3, -2), (2, -3), (3, 1), (-1, 3), (0, 0), (-4, 2), (4, -1)):
        put(surf, FLOWER_X + dx, FLOWER_Y + dy, CENTER_DARK)
    put(surf, FLOWER_X - 3, FLOWER_Y - 4, (255, 235, 140))


# ---------- game state ----------
class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        n = random.choice([5, 7, 9, 13])        # odd = ends on "loves me"
        if random.random() < 0.4:
            n = random.choice([6, 8, 10])       # sometimes even = "loves me not"
        offset = random.random() * math.tau
        self.petals = [offset + i * math.tau / n for i in range(n)]
        self.plucked = 0
        self.falling = []
        self.label = ""
        self.done = False
        self.tick = 0

    def pluck(self):
        if self.done:
            return
        ang = self.petals.pop(0)
        self.plucked += 1
        cx = FLOWER_X + math.cos(ang) * PETAL_DIST
        cy = FLOWER_Y + math.sin(ang) * PETAL_DIST
        self.falling.append({
            "x": cx, "y": cy, "a": ang,
            "vx": math.cos(ang) * 0.5 + random.uniform(-0.2, 0.2),
            "vy": -0.8, "spin": random.uniform(-0.15, 0.15),
            "phase": random.random() * 6,
        })
        self.label = "LOVES ME" if self.plucked % 2 == 1 else "LOVES ME NOT"
        if not self.petals:
            self.done = True

    def update(self):
        self.tick += 1
        for p in self.falling:
            p["vy"] += 0.06
            p["vy"] = min(p["vy"], 1.1)
            p["x"] += p["vx"] + math.sin(self.tick / 8 + p["phase"]) * 0.4
            p["y"] += p["vy"]
            p["a"] += p["spin"]
        self.falling = [p for p in self.falling if p["y"] < H + 20]

    def draw(self, surf):
        draw_background(surf)
        draw_stem_and_leaves(surf, self.tick)
        for ang in self.petals:
            cx = FLOWER_X + math.cos(ang) * PETAL_DIST
            cy = FLOWER_Y + math.sin(ang) * PETAL_DIST
            draw_petal_full(surf, cx, cy, ang)
        draw_center(surf)
        for p in self.falling:
            draw_petal_full(surf, p["x"], p["y"], p["a"])

        # message area
        if self.label:
            loves = self.label == "LOVES ME"
            color = HEART if loves else SAD
            txt = font.render(self.label, False, color)
            tx = W // 2 - txt.get_width() // 2
            surf.blit(txt, (tx + 1, 103))   # drop shadow
            shadow = font.render(self.label, False, (255, 255, 255))
            surf.blit(shadow, (tx, 102))
            surf.blit(txt, (tx, 101))
            if loves:
                bob = int(math.sin(self.tick / 6) * 1.5)
                draw_bitmap(surf, HEART_BMP, 8, 8 + bob, HEART, HEART_HI)
                draw_bitmap(surf, HEART_BMP, W - 15, 8 - bob, HEART, HEART_HI)
            else:
                draw_bitmap(surf, BROKEN_BMP, 8, 8, SAD)
                draw_bitmap(surf, BROKEN_BMP, W - 16, 8, SAD)
        else:
            hint = font.render("PRESS SPACE", False, TEXT_DARK)
            surf.blit(hint, (W // 2 - hint.get_width() // 2, 105))

        if self.done:
            again = font.render("R = AGAIN", False, TEXT_DARK)
            surf.blit(again, (W - again.get_width() - 3, H - 10))


def main():
    game = Game()
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if e.key in (pygame.K_SPACE, pygame.K_RETURN):
                    game.pluck()
                if e.key == pygame.K_r:
                    game.reset()
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                game.pluck()

        game.update()
        game.draw(canvas)
        pygame.transform.scale(canvas, screen.get_size(), screen)  # nearest-neighbor
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()