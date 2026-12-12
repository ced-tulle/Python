import tkinter as tk, random

SYMBOLS = ["★", "♥", "♦", "♣", "♠", "☀", "☂", "♫"]
COLORS = ["#d20f39", "#e64553", "#fe640b", "#40a02b", "#1e66f5", "#df8e1d", "#8839ef", "#179299"]
BG, BACK = "#1e1e2e", "#585b70"

root = tk.Tk(); root.title("Memory Match"); root.config(bg=BG, padx=15, pady=10)
status = tk.Label(root, font=("Arial", 14, "bold"), bg=BG, fg="white"); status.grid(row=0, column=0, columnspan=4, pady=6)
job, timer, best = None, None, None

def show_status():
    record = f"{best} moves" if best else "-"
    status.config(text=f"Moves: {moves}   Time: {seconds}s   Best: {record}")

def tick():
    global seconds, timer
    seconds += 1
    show_status()
    timer = root.after(1000, tick)

def flip(i):
    global moves, pairs, job, timer, best
    if job or i in opened or i in matched:
        return
    if timer is None:                    # clock starts on the first click
        timer = root.after(1000, tick)
    symbol = values[i]
    cards[i].config(text=symbol, fg=COLORS[SYMBOLS.index(symbol)], bg="white")
    opened.append(i)
    if len(opened) < 2:
        return
    moves += 1
    a, b = opened
    if values[a] == values[b]:
        pairs += 1
        matched.update(opened)
        for j in opened:
            cards[j].config(bg="#a6e3a1")
        opened.clear()
    else:
        job = root.after(800, hide)
    show_status()
    if pairs == len(SYMBOLS):
        root.after_cancel(timer)
        best = min(best or moves, moves)
        status.config(text=f"You win! {moves} moves, {seconds} seconds")

def hide():
    global job
    for i in opened:
        cards[i].config(text="?", fg="white", bg=BACK)
    opened.clear()
    job = None

def reset():
    global values, opened, matched, moves, pairs, seconds, job, timer
    for pending in (job, timer):
        if pending:
            root.after_cancel(pending)
    job = timer = None
    values = SYMBOLS * 2; random.shuffle(values)
    opened, matched, moves, pairs, seconds = [], set(), 0, 0, 0
    for c in cards:
        c.config(text="?", fg="white", bg=BACK)
    show_status()

cards = []
for i in range(16):
    frame = tk.Frame(root, width=85, height=85)
    frame.grid(row=i//4+1, column=i%4, padx=3, pady=3)
    frame.pack_propagate(False)
    # Label instead of Button so the colors also show on macOS
    card = tk.Label(frame, font=("Arial", 30, "bold"), cursor="hand2")
    card.pack(fill="both", expand=True)
    card.bind("<Button-1>", lambda e, i=i: flip(i))
    cards.append(card)

tk.Button(root, text="New Game", font=("Arial", 12), command=reset).grid(row=5, column=0, columnspan=4, pady=10)
reset()
root.mainloop()