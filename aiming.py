import tkinter as tk, random, time

W, H, ROUND = 800, 500, 30
LEVELS = {"Easy": (35, 2.0), "Medium": (25, 1.4), "Hard": (16, 0.9)}   # radius, seconds on screen
BG = "#1e1e2e"

root = tk.Tk(); root.title("Aim Trainer"); root.config(bg=BG, padx=12, pady=8); root.resizable(False, False)
top = tk.Frame(root, bg=BG); top.pack(pady=(0, 6))
level = tk.StringVar(value="Medium")
for name in LEVELS:
    tk.Radiobutton(top, text=name, value=name, variable=level, indicatoron=False, width=8).pack(side="left", padx=2)
info = tk.Label(root, font=("Arial", 13, "bold"), bg=BG, fg="white"); info.pack()
cv = tk.Canvas(root, width=W, height=H, bg="#11111b", cursor="crosshair", highlightthickness=0); cv.pack(pady=6)

running, target, best = False, None, {name: 0 for name in LEVELS}

def message(text):
    cv.delete("all")
    cv.create_text(W/2, H/2, text=text, fill="white", font=("Arial", 20, "bold"), justify="center")

def new_target():
    global target, born
    r = LEVELS[mode][0]
    x, y = random.randint(r+5, W-r-5), random.randint(r+5, H-r-5)
    target, born = (x, y, r), time.time()
    cv.delete("all")
    for size, color in ((1, "#f38ba8"), (0.66, "white"), (0.33, "#f38ba8")):
        s = r * size
        cv.create_oval(x-s, y-s, x+s, y+s, fill=color, outline="")

def click(e):
    global hits, shots, score
    if not running:
        start()
        return
    shots += 1
    x, y, r = target
    distance = ((e.x - x)**2 + (e.y - y)**2) ** 0.5
    if distance <= r:
        hits += 1
        score += 100 if distance <= r/3 else 50          # bullseye bonus
        times.append(time.time() - born)
        new_target()

def stats():
    accuracy = hits / shots * 100 if shots else 0
    reaction = sum(times) / len(times) * 1000 if times else 0
    return accuracy, reaction

def loop():
    global running, missed
    if not running:
        return
    now = time.time()
    left = ROUND - (now - started)
    if left <= 0:
        running = False
        accuracy, reaction = stats()
        best[mode] = max(best[mode], score)
        info.config(text=f"Best ({mode}): {best[mode]}")
        message(f"TIME'S UP!\n\nScore: {score}\nHits: {hits}   Expired: {missed}\n"
                f"Accuracy: {accuracy:.0f}%\nAverage time per hit: {reaction:.0f} ms\n\nClick to play again")
        cv.unbind("<Button-1>")          # so extra shots don't skip the results
        root.after(1500, unlock)
        return
    if now - born > LEVELS[mode][1]:
        missed += 1
        new_target()
    info.config(text=f"Score: {score}   Hits: {hits}   Accuracy: {stats()[0]:.0f}%   Time: {left:.0f}s")
    root.after(20, loop)

def unlock():
    cv.bind("<Button-1>", click)

def start():
    global running, mode, hits, shots, score, missed, times, started
    mode = level.get()
    hits = shots = score = missed = 0
    times, started, running = [], time.time(), True
    new_target()
    loop()

cv.bind("<Button-1>", click)
message("AIM TRAINER\n\nChoose a level above\nthen click here to start")
info.config(text="Hit the targets before they disappear")
root.mainloop()