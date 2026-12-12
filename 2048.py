import tkinter as tk, random

COLORS = {0: "#cdc1b4", 2: "#eee4da", 4: "#ede0c8", 8: "#f2b179", 16: "#f59563", 32: "#f67c5f",
          64: "#f65e3b", 128: "#edcf72", 256: "#edcc61", 512: "#edc850", 1024: "#edc53f", 2048: "#edc22e"}
BG = "#bbada0"

root = tk.Tk(); root.title("2048"); root.config(bg=BG, padx=12, pady=8); root.resizable(False, False)
info = tk.Label(root, font=("Arial", 15, "bold"), bg=BG, fg="white"); info.grid(row=0, column=0, columnspan=4, pady=4)
msg = tk.Label(root, font=("Arial", 12, "bold"), bg=BG, fg="#4a3f35"); msg.grid(row=1, column=0, columnspan=4)

tiles = []
for i in range(16):
    frame = tk.Frame(root, width=90, height=90)
    frame.grid(row=i//4+2, column=i%4, padx=4, pady=4)
    frame.pack_propagate(False)
    tile = tk.Label(frame, font=("Arial", 24, "bold"))
    tile.pack(fill="both", expand=True)
    tiles.append(tile)

LINES = {"Left": [[r*4+c for c in range(4)] for r in range(4)],
         "Up":   [[r*4+c for r in range(4)] for c in range(4)]}
LINES["Right"] = [line[::-1] for line in LINES["Left"]]
LINES["Down"] = [line[::-1] for line in LINES["Up"]]
best = 0

def slide(line):
    """Move numbers to the front and merge equal pairs once."""
    nums, out, gained = [n for n in line if n], [], 0
    while nums:
        n = nums.pop(0)
        if nums and nums[0] == n:
            n += nums.pop(0)
            gained += n
        out.append(n)
    return out + [0] * (4 - len(out)), gained

def add_tile():
    empty = [i for i in range(16) if not board[i]]
    board[random.choice(empty)] = 4 if random.random() < 0.1 else 2

def can_move():
    return any(slide([board[i] for i in line])[0] != [board[i] for i in line]
               for lines in LINES.values() for line in lines)

def draw():
    for tile, n in zip(tiles, board):
        tile.config(text=n or "", bg=COLORS.get(n, "#3c3a32"),
                    fg="#776e65" if n <= 4 else "white")
    info.config(text=f"Score: {score}     Best: {best}")
    if not can_move():
        msg.config(text="GAME OVER! Click New Game")
    elif max(board) >= 2048:
        msg.config(text="You made 2048! Keep going")
    else:
        msg.config(text="Use the arrow keys")

def key(e):
    global score, best
    old = board[:]
    for line in LINES.get(e.keysym, []):
        values, gained = slide([board[i] for i in line])
        score += gained
        for i, n in zip(line, values):
            board[i] = n
    if board != old:
        best = max(best, score)
        add_tile()
        draw()

def reset():
    global board, score
    board, score = [0] * 16, 0
    add_tile(); add_tile(); draw()

root.bind("<Key>", key)
tk.Button(root, text="New Game", font=("Arial", 12), command=reset).grid(row=6, column=0, columnspan=4, pady=8)
reset()
root.focus_force()
root.mainloop()