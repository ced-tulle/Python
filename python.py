import tkinter as tk, random

S, N = 22, 20          # cell size, cells per side
W = S * N
BG = "#1e1e2e"

root = tk.Tk(); root.title("Snake"); root.config(bg=BG, padx=15, pady=10)
info = tk.Label(root, font=("Arial", 14, "bold"), bg=BG, fg="white"); info.pack(pady=(0, 6))
cv = tk.Canvas(root, width=W, height=W, bg="#11111b", highlightthickness=2); cv.pack()
best, job = 0, None

def new_food():
    free = [(x, y) for x in range(N) for y in range(N) if (x, y) not in snake]
    return random.choice(free) if free else None

def reset():
    global snake, way, moved, food, score, alive, job
    if job:
        root.after_cancel(job)
    snake = [(10, 10), (9, 10), (8, 10)]
    way = moved = (1, 0)
    food, score, alive = new_food(), 0, True
    draw()
    job = root.after(500, step)

def block(x, y, color, shape="rect"):
    make = cv.create_oval if shape == "oval" else cv.create_rectangle
    make(x*S+2, y*S+2, x*S+S, y*S+S, fill=color, outline="")

def draw():
    cv.delete("all")
    if food:
        block(*food, "#f38ba8", "oval")
    for i, (x, y) in enumerate(snake):
        block(x, y, "#f9e2af" if i == 0 else "#a6e3a1")
    info.config(text=f"Score: {score}     Best: {best}")

def end(text):
    global alive
    alive = False
    cv.create_text(W/2, W/2, text=f"{text}\nScore: {score}\nPress SPACE to restart",
                   fill="white", font=("Arial", 20, "bold"), justify="center")

def step():
    global food, score, best, moved, job
    moved = way
    head = (snake[0][0] + way[0], snake[0][1] + way[1])
    eating = head == food
    body = snake if eating else snake[:-1]
    if not (0 <= head[0] < N and 0 <= head[1] < N) or head in body:
        end("GAME OVER")
        return
    snake.insert(0, head)
    if eating:
        score += 1
        best = max(best, score)
        food = new_food()
    else:
        snake.pop()
    draw()
    if not food:
        end("YOU WIN!")
        return
    job = root.after(max(60, 140 - score*3), step)   # gets faster

def key(e):
    global way
    d = {"Up": (0, -1), "Down": (0, 1), "Left": (-1, 0), "Right": (1, 0)}.get(e.keysym)
    if d and d != (-moved[0], -moved[1]):            # no turning backwards
        way = d
    if e.keysym == "space" and not alive:
        reset()

root.bind("<Key>", key)
reset()
root.mainloop()