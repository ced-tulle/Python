import tkinter as tk, random

W, H, PH, WIN = 700, 420, 80, 5     # court width/height, paddle height, winning score

root = tk.Tk(); root.title("Pong"); root.resizable(False, False)
cv = tk.Canvas(root, width=W, height=H, bg="#11111b", highlightthickness=0); cv.pack()
keys = set()

def press(e):
    k = e.keysym.lower()
    keys.add(k)
    if k == "space":
        space()

root.bind("<KeyPress>", press)
root.bind("<KeyRelease>", lambda e: keys.discard(e.keysym.lower()))
root.bind("<FocusOut>", lambda e: keys.clear())

def serve(direction):
    global x, y, dx, dy, wait
    x, y, wait = W/2, H/2, 50            # short pause before the ball moves
    dx, dy = 5 * direction, random.choice([-4, -3, 3, 4])

def reset():
    global left, right, a, b, state
    left = right = (H - PH) / 2
    a = b = 0
    state = "ready"
    serve(random.choice([-1, 1]))

def space():
    global state
    if state == "over":
        reset()
    state = "paused" if state == "play" else "play"

def move(p, up, down):
    return max(0, min(H - PH, p + 7 * ((down in keys) - (up in keys))))

def bounce(paddle, direction):
    global dx, dy
    dx = direction * min(abs(dx) * 1.07, 13)            # faster each hit
    dy = (y - (paddle + PH/2)) / (PH/2) * 6             # angle depends on where it hits

def update():
    global x, y, dy, left, right, a, b, wait, state
    left = move(left, "w", "s")
    right = move(right, "up", "down")
    if wait:
        wait -= 1
        return
    x += dx; y += dy
    if y <= 8:
        y, dy = 8, abs(dy)
    elif y >= H - 8:
        y, dy = H - 8, -abs(dy)
    if dx < 0 and 28 <= x <= 43 and left - 8 <= y <= left + PH + 8:
        bounce(left, 1)
    elif dx > 0 and W - 43 <= x <= W - 28 and right - 8 <= y <= right + PH + 8:
        bounce(right, -1)
    if x < -8:
        b += 1; serve(-1)
    elif x > W + 8:
        a += 1; serve(1)
    if max(a, b) >= WIN:
        state = "over"

def text(t, ty, size, color="white"):
    cv.create_text(W/2, ty, text=t, fill=color, font=("Arial", size, "bold"))

def loop():
    if state == "play":
        update()
    cv.delete("all")
    cv.create_line(W/2, 0, W/2, H, fill="#45475a", dash=(8, 8), width=3)
    cv.create_rectangle(20, left, 35, left + PH, fill="#89b4fa", outline="")
    cv.create_rectangle(W-35, right, W-20, right + PH, fill="#f38ba8", outline="")
    if state != "over":
        cv.create_oval(x-8, y-8, x+8, y+8, fill="#f9e2af", outline="")
    text(f"{a}      {b}", 40, 32)
    if state == "ready":
        text("Press SPACE to start", H/2 + 60, 18)
        text("Left: W / S          Right: Up / Down", H - 30, 12, "#a6adc8")
    elif state == "paused":
        text("PAUSED - press SPACE", H/2 + 60, 18)
    elif state == "over":
        text(f"{'LEFT' if a > b else 'RIGHT'} PLAYER WINS!", H/2, 28, "#a6e3a1")
        text("Press SPACE to play again", H/2 + 50, 16)
    root.after(16, loop)

reset()
root.focus_force()
loop()
root.mainloop()