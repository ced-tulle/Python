"""
The Whole Life of a Flower, in pixel art.
Seed -> Sprout -> Seedling -> Growing -> Bud -> Bloom -> Full Bloom -> Wilting -> Seeds -> (repeat)

Run:  python flower_life.py
Keys: SPACE = pause/resume    R = restart    ESC = quit
Needs only Python 3 with tkinter (included in the standard installer).
"""
import math
import random
import tkinter as tk

# ---------- Settings ----------
W, H = 48, 48          # pixel grid size
S = 12                 # screen pixels per art pixel
GY = 38                # first ground row
CX = 24                # flower x position
DELAY = 90             # ms per frame

SKY = "#9bd8f5"
STAGES = [             # (name, number of frames)
    ("1. Seed", 22),
    ("2. Sprout", 26),
    ("3. Seedling", 30),
    ("4. Growing", 40),
    ("5. Bud", 30),
    ("6. Blooming", 34),
    ("7. Full bloom", 44),
    ("8. Wilting", 36),
    ("9. Seeds for the next life", 36),
]

# ---------- Colours ----------
def rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))

def hexc(t):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v))) for v in t)

def lerp(a, b, t):
    a, b = rgb(a), rgb(b)
    return hexc([a[i] + (b[i] - a[i]) * t for i in range(3)])

GREEN, DGREEN, LGREEN = "#3fa34d", "#2d7a3a", "#7bd36b"
PINK, LPINK, DPINK = "#f06292", "#f8a5c2", "#c2185b"
YELLOW, BROWN = "#ffd54f", "#7b4a1e"
DRY, DRYDARK = "#a1887f", "#5d4037"

# ---------- Static background ----------
random.seed(7)
SOIL = {}
for y in range(GY, H):
    for x in range(W):
        if y == GY:
            SOIL[(x, y)] = random.choice([GREEN, DGREEN, LGREEN])
        else:
            SOIL[(x, y)] = random.choice(["#6d4c2f", "#5e3f27", "#7a5535", "#553822"])
CLOUDS = [(5, 6), (33, 9)]
CLOUD_SHAPE = [(1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2)]
PETAL_FALL = [(-6, -1, 0.0), (5, 0, 0.1), (-3, 3, 0.2), (7, 2, 0.05), (1, -4, 0.15)]


class Garden:
    def __init__(self, root):
        self.root = root
        root.title("The Life of a Flower - Pixel Art")
        root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=W * S, height=H * S, bg=SKY,
                                highlightthickness=0)
        self.canvas.pack()
        self.frame = 0
        self.paused = False
        self.total = sum(n for _, n in STAGES)
        root.bind("<space>", lambda e: self.toggle())
        root.bind("r", lambda e: setattr(self, "frame", 0))
        root.bind("<Escape>", lambda e: root.destroy())
        self.tick()

    def toggle(self):
        self.paused = not self.paused

    def tick(self):
        if not self.paused:
            self.draw(self.frame)
            self.frame = (self.frame + 1) % self.total
        self.root.after(DELAY, self.tick)

    # ----- locate stage and progress (0..1) -----
    def stage_of(self, f):
        for i, (name, n) in enumerate(STAGES):
            if f < n:
                return i, f / max(1, n - 1)
            f -= n
        return len(STAGES) - 1, 1.0

    # ----- drawing -----
    def draw(self, f):
        pix = {}

        def put(x, y, c):
            x, y = int(round(x)), int(round(y))
            if 0 <= x < W and 0 <= y < H:
                pix[(x, y)] = c

        stage, p = self.stage_of(f)

        # sun
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d = math.hypot(dx, dy)
                if d <= 3:
                    put(40 + dx, 6 + dy, "#ffe082" if d > 2 else "#fff176")
        # clouds (drift slowly)
        for cx0, cy0 in CLOUDS:
            ox = (cx0 + f // 6) % (W + 8) - 6
            for sx, sy in CLOUD_SHAPE:
                put(ox + sx, cy0 + sy, "#ffffff")
        # ground
        for pos, c in SOIL.items():
            pix[pos] = c

        # ---- stem height & droop per stage ----
        heights = [0, 2 + 4 * p, 6 + 4 * p, 10 + 12 * p, 22, 22, 22, 22, 22]
        h = int(heights[stage])
        droop = 6 * p if stage == 7 else (6 if stage == 8 else 0)
        sway = round(math.sin(f / 6.0) * 0.6) if stage in (2, 3, 4, 5, 6) else 0

        stem_c = GREEN
        if stage == 7:
            stem_c = lerp(GREEN, DRY, p)
        elif stage == 8:
            stem_c = DRY
        leaf_c = stem_c if stage < 7 else lerp(GREEN, "#a1887f", 1 if stage == 8 else p)

        # ---- seed ----
        if stage == 0:
            sy = GY - 8 + p * 11
            for dx, dy in [(0, 0), (1, 0), (0, 1), (1, 1)]:
                put(CX + dx - 1, sy + dy, BROWN if dy else DRYDARK)
        elif stage == 1:
            for dx, dy in [(0, 0), (1, 0), (0, 1), (1, 1)]:
                put(CX + dx - 1, GY + 3 + dy, BROWN)
            # tiny roots
            for i in range(int(p * 5)):
                put(CX, GY + 5 + i, "#e0c9a6")
                if i > 1:
                    put(CX - 1 + (i % 2) * 2, GY + 5 + i, "#e0c9a6")

        # ---- stem ----
        def stem_x(i):
            lean = droop * ((i / max(1, h)) ** 2) if h else 0
            return CX + sway * (i / 22) + lean

        for i in range(h):
            x = stem_x(i)
            put(x, GY - 1 - i, stem_c)
            if stage >= 3 and i % 3 == 0:
                put(x + 1, GY - 1 - i, DGREEN if stage < 7 else DRYDARK)
        top_x, top_y = (stem_x(h), GY - 1 - h) if h else (CX, GY - 1)

        # ---- leaves ----
        if stage == 1 and h >= 3:   # cotyledons
            for s in (-1, 1):
                for i in range(1, 3):
                    put(top_x + s * i, top_y + 1 - (i // 2), LGREEN)
        if stage >= 2:
            for ly, side in [(5, -1), (9, 1), (14, -1), (17, 1)]:
                if h > ly + 1:
                    size = min(5, (h - ly) // 2 + 1)
                    droopy = 1 if stage >= 7 else 0
                    for i in range(1, size + 1):
                        lx = stem_x(ly) + side * i
                        lyy = GY - 1 - ly - (i // 2) + (droopy * i // 2 * 2)
                        put(lx, lyy, leaf_c)
                        put(lx, lyy + 1, DGREEN if stage < 7 else DRYDARK)
                        if 1 < i < size:
                            put(lx, lyy - 1, leaf_c)

        # ---- flower head ----
        tx, ty = top_x, top_y - 1
        if stage == 3 and h > 16:
            put(tx, ty, LGREEN)
            put(tx, ty - 1, LGREEN)
        elif stage == 4:
            self.bud(put, tx, ty, p)
        elif stage == 5:
            self.flower(put, tx, ty, 2 + p * 5, PINK, LPINK)
        elif stage == 6:
            r = 7 + (0.6 if (f // 5) % 2 else 0)
            self.flower(put, tx, ty, r, PINK, LPINK)
            self.butterfly(put, f, p)
        elif stage == 7:
            r = 7 - 4 * p
            pc = lerp(PINK, DRY, p)
            lc = lerp(LPINK, "#c8b6a6", p)
            self.flower(put, tx, ty, max(2, r), pc, lc, center=lerp(YELLOW, DRYDARK, p))
            for ox, oy, delay in PETAL_FALL:         # falling petals
                q = max(0.0, (p - delay) / (1 - delay))
                if 0 < q:
                    px = tx + ox + math.sin(q * 6 + ox) * 2
                    py = ty + oy + q * (GY - 1 - (ty + oy))
                    put(px, py, lerp(LPINK, DRY, q))
                    put(px + 1, py, lerp(PINK, DRY, q))
        elif stage == 8:
            for dx, dy in [(-1, 0), (0, 0), (1, 0), (0, -1), (0, 1), (-1, 1), (1, 1)]:
                put(tx + dx, ty + dy, DRYDARK)
            put(tx, ty, "#3e2723")
            # petals that already fell
            for ox, oy, _ in PETAL_FALL:
                put(CX + ox * 1.5, GY - 1, DRY)
            # seeds drop into the soil
            for k, ox in enumerate([-2, 1, 3]):
                q = min(1.0, max(0.0, (p - k * 0.15) / 0.55))
                sy = ty + 1 + q * (GY + 2 - (ty + 1))
                put(tx + ox * (1 + q), sy, BROWN)
                put(tx + ox * (1 + q) + 1, sy, BROWN)

        self.render(pix, STAGES[stage][0])

    # ----- parts -----
    def bud(self, put, tx, ty, p):
        for dy in range(-3, 2):
            w = 1 if dy in (-3, 1) else 2
            for dx in range(-w + 1, w):
                put(tx + dx, ty + dy, GREEN if dy > -3 else DGREEN)
        for dx in range(-2, 3):         # sepals
            put(tx + dx, ty + 2, DGREEN)
        if p > 0.5:                      # petal tip peeks out
            put(tx, ty - 3, PINK)
            put(tx, ty - 2, LPINK)
        if p > 0.85:
            put(tx - 1, ty - 2, PINK)
            put(tx + 1, ty - 2, PINK)

    def flower(self, put, tx, ty, R, petal, light, center=YELLOW):
        Ri = int(math.ceil(R)) + 1
        cr = max(1.2, R * 0.32)
        for dy in range(-Ri, Ri + 1):
            for dx in range(-Ri, Ri + 1):
                d = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                lim = R * (0.70 + 0.30 * abs(math.cos(4 * ang)))
                if d <= lim:
                    if d <= cr:
                        c = center if (dx + dy) % 3 else "#f9a825"
                    elif d > lim * 0.78:
                        c = light
                    else:
                        c = petal
                    put(tx + dx, ty + dy, c)
        for dx in range(-1, 2):          # little base under the head
            put(tx + dx, ty + Ri, DGREEN)

    def butterfly(self, put, f, p):
        bx = 6 + p * 34
        by = 16 + math.sin(f / 3.0) * 3
        flap = (f // 2) % 2
        wing = "#ffb74d"
        put(bx, by, "#212121")
        put(bx, by + 1, "#212121")
        for s in (-1, 1):
            put(bx + s, by - 1, wing)
            put(bx + s * 2, by - 1 - flap, wing)
            put(bx + s, by, wing)
            put(bx + s * 2, by + flap, "#ff8f00")

    # ----- paint -----
    def render(self, pix, label):
        c = self.canvas
        c.delete("all")
        for (x, y), col in pix.items():
            c.create_rectangle(x * S, y * S, x * S + S, y * S + S,
                               fill=col, outline="")
        c.create_text(W * S // 2 + 2, 22, text=label, fill="#000000",
                      font=("Courier", 18, "bold"))
        c.create_text(W * S // 2, 20, text=label, fill="#ffffff",
                      font=("Courier", 18, "bold"))
        c.create_text(W * S // 2, H * S - 10,
                      text="SPACE pause  |  R restart  |  ESC quit",
                      fill="#d7ccc8", font=("Courier", 10))


if __name__ == "__main__":
    root = tk.Tk()
    Garden(root)
    root.mainloop()