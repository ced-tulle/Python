import tkinter as tk, random

N, MINES = 9, 10                      # board size and number of mines
BG, HIDDEN, OPEN = "#1e1e2e", "#7287fd", "#eff1f5"
NUM_COLORS = ["", "#1e66f5", "#40a02b", "#d20f39", "#8839ef", "#fe640b", "#179299", "black", "gray"]

root = tk.Tk(); root.title("Minesweeper"); root.config(bg=BG, padx=12, pady=8)
status = tk.Label(root, font=("Arial", 13, "bold"), bg=BG, fg="white"); status.grid(row=0, column=0, columnspan=N, pady=6)
timer = None

def near(i):
    r, c = divmod(i, N)
    return [y*N+x for y in range(max(0, r-1), min(N, r+2))
                  for x in range(max(0, c-1), min(N, c+2)) if y*N+x != i]

def show_status(text=None):
    status.config(text=text or f"Mines left: {MINES - len(flags)}     Time: {seconds}s")

def tick():
    global seconds, timer
    seconds += 1
    show_status()
    timer = root.after(1000, tick)

def finish(text):
    global over, timer
    over = True
    if timer:
        root.after_cancel(timer)
        timer = None
    show_status(text)

def reveal(i):
    global mines, timer
    if over or i in shown or i in flags:
        return
    if not mines:                      # first click never hits a mine
        safe = [i] + near(i)
        mines = set(random.sample([j for j in range(N*N) if j not in safe], MINES))
        timer = root.after(1000, tick)
    if i in mines:
        for m in mines:
            cells[m].config(text="💣", bg="#f38ba8", fg="black")
        cells[i].config(bg="#d20f39")
        finish("BOOM! You lose")
        return
    stack = [i]
    while stack:                       # open empty areas automatically
        j = stack.pop()
        if j in shown or j in flags:
            continue
        shown.add(j)
        count = sum(k in mines for k in near(j))
        cells[j].config(text=count or "", bg=OPEN, fg=NUM_COLORS[count] or "black")
        if not count:
            stack.extend(near(j))
    if len(shown) == N*N - MINES:
        finish(f"You win! Time: {seconds}s")

def flag(i):
    if over or i in shown:
        return
    flags.symmetric_difference_update({i})
    cells[i].config(text="🚩" if i in flags else "", fg="white")
    show_status()

def reset():
    global mines, shown, flags, over, seconds, timer
    if timer:
        root.after_cancel(timer)
    mines, shown, flags, over, seconds, timer = set(), set(), set(), False, 0, None
    for c in cells:
        c.config(text="", bg=HIDDEN)
    show_status()

cells = []
for i in range(N*N):
    frame = tk.Frame(root, width=40, height=40)
    frame.grid(row=i//N+1, column=i%N, padx=1, pady=1)
    frame.pack_propagate(False)
    cell = tk.Label(frame, font=("Arial", 15, "bold"), cursor="hand2")
    cell.pack(fill="both", expand=True)
    cell.bind("<Button-1>", lambda e, i=i: reveal(i))
    right = "<Button-2>" if root.tk.call("tk", "windowingsystem") == "aqua" else "<Button-3>"
    cell.bind(right, lambda e, i=i: flag(i))
    cells.append(cell)

tk.Button(root, text="New Game", font=("Arial", 12), command=reset).grid(row=N+1, column=0, columnspan=N, pady=10)
reset()
root.mainloop()