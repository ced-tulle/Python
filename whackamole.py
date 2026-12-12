import tkinter as tk, random

BG, GRASS = "#2f7d32", "#8bc34a"
GAME_SECONDS = 30

root = tk.Tk(); root.title("Whack-a-Mole"); root.config(bg=BG, padx=15, pady=10); root.resizable(False, False)
tk.Label(root, text="WHACK-A-MOLE", font=("Arial", 20, "bold"), bg=BG, fg="white").grid(row=0, column=0, columnspan=3)
info = tk.Label(root, font=("Arial", 13, "bold"), bg=BG, fg="white"); info.grid(row=1, column=0, columnspan=3, pady=6)
score = best = time_left = misses = 0
mole, mole_job = None, None

def show(text=None):
    info.config(text=text or f"Score: {score}   Time: {time_left}s   Best: {best}")

def draw(i, look="empty"):
    c = holes[i]
    c.delete("all")
    c.create_oval(10, 70, 100, 100, fill="#4e342e", outline="")             # hole
    if look == "empty":
        return
    body = "#8d6e63" if look == "mole" else "#ffca28"
    c.create_oval(28, 25, 82, 95, fill=body, outline="")                    # head
    for x in (43, 67):
        if look == "mole":
            c.create_oval(x-4, 44, x+4, 52, fill="black")                   # eyes
        else:
            c.create_text(x, 48, text="x", font=("Arial", 14, "bold"))
    c.create_oval(47, 56, 63, 68, fill="#f48fb1", outline="")               # nose

def new_mole():
    global mole, mole_job
    if mole_job:
        root.after_cancel(mole_job)
    if mole is not None:
        draw(mole)
    mole = random.choice([i for i in range(9) if i != mole])
    draw(mole, "mole")
    mole_job = root.after(max(500, 1000 - score*20), new_mole)              # gets faster

def whack(i):
    global score, mole, mole_job
    if not time_left or i != mole:
        return
    score += 1
    draw(i, "hit")
    mole = None
    show()
    root.after_cancel(mole_job)
    mole_job = root.after(250, lambda: (draw(i), new_mole()))

def tick():
    global time_left, mole, mole_job, best
    time_left -= 1
    if time_left:
        show()
        root.after(1000, tick)
        return
    root.after_cancel(mole_job)
    mole, mole_job = None, None
    for i in range(9):
        draw(i)
    best = max(best, score)
    show(f"Time's up! Score: {score}   Best: {best}")
    start_btn.config(state="normal", text="Play Again")

def start():
    global score, time_left
    score, time_left = 0, GAME_SECONDS
    start_btn.config(state="disabled")
    show(); new_mole()
    root.after(1000, tick)

holes = []
for i in range(9):
    c = tk.Canvas(root, width=110, height=110, bg=GRASS, highlightthickness=0, cursor="hand2")
    c.grid(row=i//3+2, column=i%3, padx=4, pady=4)
    c.bind("<Button-1>", lambda e, i=i: whack(i))
    holes.append(c)
    draw(i)

start_btn = tk.Button(root, text="Start", font=("Arial", 13), width=12, command=start)
start_btn.grid(row=5, column=0, columnspan=3, pady=10)
show("Click Start to play")
root.mainloop()