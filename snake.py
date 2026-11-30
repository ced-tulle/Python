"""Snake game - built with tkinter (included with Python, no install needed).

Controls:
    Arrow keys / WASD : move
    P                 : pause / resume
    R or Space        : restart after game over
"""

import random
import tkinter as tk

CELL = 20
COLS = 30
ROWS = 20
WIDTH = COLS * CELL
HEIGHT = ROWS * CELL
START_DELAY = 150   # ms per move at start
MIN_DELAY = 60      # fastest speed

BG = "#1e1e2e"
GRID = "#262637"
SNAKE_HEAD = "#a6e3a1"
SNAKE_BODY = "#74c69d"
FOOD = "#f38ba8"
TEXT = "#cdd6f4"


class SnakeGame:
    def __init__(self, root):
        self.root = root
        root.title("Snake")
        root.resizable(False, False)

        self.score_var = tk.StringVar()
        tk.Label(root, textvariable=self.score_var, font=("Consolas", 14),
                 bg=BG, fg=TEXT).pack(fill="x")

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT,
                                bg=BG, highlightthickness=0)
        self.canvas.pack()

        self.high_score = 0
        root.bind("<Key>", self.on_key)
        self.reset()

    def reset(self):
        cx, cy = COLS // 2, ROWS // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.delay = START_DELAY
        self.paused = False
        self.game_over = False
        self.place_food()
        self.update_score()
        self.tick()

    def place_food(self):
        free = [(x, y) for x in range(COLS) for y in range(ROWS)
                if (x, y) not in self.snake]
        self.food = random.choice(free) if free else None

    def update_score(self):
        self.score_var.set(f"Score: {self.score}    High score: {self.high_score}")

    def on_key(self, event):
        key = event.keysym.lower()
        moves = {
            "up": (0, -1), "w": (0, -1),
            "down": (0, 1), "s": (0, 1),
            "left": (-1, 0), "a": (-1, 0),
            "right": (1, 0), "d": (1, 0),
        }
        if key in moves and not self.game_over:
            dx, dy = moves[key]
            # Can't reverse directly into yourself
            if (dx, dy) != (-self.direction[0], -self.direction[1]):
                self.next_direction = (dx, dy)
        elif key == "p" and not self.game_over:
            self.paused = not self.paused
            if not self.paused:
                self.tick()
            else:
                self.draw()
        elif key in ("r", "space") and self.game_over:
            self.reset()

    def tick(self):
        if self.game_over or self.paused:
            return

        self.direction = self.next_direction
        hx, hy = self.snake[0]
        new_head = (hx + self.direction[0], hy + self.direction[1])

        # Wall or self collision
        hit_wall = not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS)
        hit_self = new_head in self.snake[:-1]
        if hit_wall or hit_self:
            self.game_over = True
            self.high_score = max(self.high_score, self.score)
            self.update_score()
            self.draw()
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 10
            self.delay = max(MIN_DELAY, self.delay - 4)
            self.update_score()
            self.place_food()
        else:
            self.snake.pop()

        self.draw()
        self.root.after(self.delay, self.tick)

    def draw(self):
        c = self.canvas
        c.delete("all")

        # Subtle grid
        for x in range(0, WIDTH, CELL):
            c.create_line(x, 0, x, HEIGHT, fill=GRID)
        for y in range(0, HEIGHT, CELL):
            c.create_line(0, y, WIDTH, y, fill=GRID)

        # Food
        if self.food:
            fx, fy = self.food
            c.create_oval(fx * CELL + 3, fy * CELL + 3,
                          (fx + 1) * CELL - 3, (fy + 1) * CELL - 3,
                          fill=FOOD, outline="")

        # Snake
        for i, (x, y) in enumerate(self.snake):
            color = SNAKE_HEAD if i == 0 else SNAKE_BODY
            c.create_rectangle(x * CELL + 1, y * CELL + 1,
                               (x + 1) * CELL - 1, (y + 1) * CELL - 1,
                               fill=color, outline="")

        if self.paused:
            self.overlay("PAUSED", "Press P to resume")
        elif self.game_over:
            self.overlay("GAME OVER", f"Score: {self.score}  -  Press R or Space to restart")

    def overlay(self, title, subtitle):
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 15, text=title,
                                fill=TEXT, font=("Consolas", 32, "bold"))
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 25, text=subtitle,
                                fill=TEXT, font=("Consolas", 14))


if __name__ == "__main__":
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()