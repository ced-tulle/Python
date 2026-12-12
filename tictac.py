import tkinter as tk, random

WINS = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
BG, TILE = "#1e1e2e", "#313244"

root = tk.Tk(); root.title("Tic Tac Toe"); root.config(bg=BG, padx=15, pady=10)
status = tk.Label(root, font=("Arial", 18, "bold"), bg=BG, fg="white"); status.grid(row=0, column=0, columnspan=3)
board_lbl = tk.Label(root, font=("Arial", 12), bg=BG, fg="#a6adc8"); board_lbl.grid(row=1, column=0, columnspan=3, pady=5)
score = {"You": 0, "Computer": 0, "Draw": 0}
board, over, job = [""] * 9, False, None

def line_of(mark):
    return next((w for w in WINS if all(board[i] == mark for i in w)), None)

def free():
    return [i for i in range(9) if not board[i]]

def computer_choice():
    for mark in ("O", "X"):              # try to win, then block you
        for i in free():
            board[i] = mark
            found = line_of(mark)
            board[i] = ""
            if found:
                return i
    if 4 in free() and random.random() < 0.8:
        return 4
    return random.choice(free())

def mark_cell(i, mark):
    global over
    board[i] = mark
    cells[i].config(text=mark, fg="#89b4fa" if mark == "X" else "#f38ba8")
    win = line_of(mark)
    if win:
        for j in win:
            cells[j].config(bg="#a6e3a1")
        finish("You" if mark == "X" else "Computer", "You win!" if mark == "X" else "Computer wins!")
    elif not free():
        finish("Draw", "It's a draw!")

def finish(who, text):
    global over
    over = True
    score[who] += 1
    status.config(text=text)
    show_score()

def show_score():
    board_lbl.config(text="   |   ".join(f"{k}: {v}" for k, v in score.items()))

def click(i):
    global job
    if over or job or board[i]:
        return
    mark_cell(i, "X")
    if not over:
        status.config(text="Computer is thinking...")
        job = root.after(400, computer_turn)

def computer_turn():
    global job
    job = None
    mark_cell(computer_choice(), "O")
    if not over:
        status.config(text="Your turn (X)")

def reset():
    global board, over, job
    if job:
        root.after_cancel(job)
    board, over, job = [""] * 9, False, None
    for c in cells:
        c.config(text="", bg=TILE)
    status.config(text="Your turn (X)")
    show_score()

cells = []
for i in range(9):
    frame = tk.Frame(root, width=100, height=100)
    frame.grid(row=i//3+2, column=i%3, padx=3, pady=3)
    frame.pack_propagate(False)
    # Label instead of Button so the colors also show on macOS
    cell = tk.Label(frame, font=("Arial", 40, "bold"), bg=TILE, cursor="hand2")
    cell.pack(fill="both", expand=True)
    cell.bind("<Button-1>", lambda e, i=i: click(i))
    cells.append(cell)

tk.Button(root, text="New Game", font=("Arial", 12), command=reset).grid(row=5, column=0, columnspan=3, pady=10)
reset()
root.mainloop()