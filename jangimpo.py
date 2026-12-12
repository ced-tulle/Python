import tkinter as tk, random

ICONS = {"Rock": "✊", "Paper": "✋", "Scissors": "✌"}
BEATS = {"Rock": "Scissors", "Paper": "Rock", "Scissors": "Paper"}
BG, TILE = "#1e1e2e", "#313244"

root = tk.Tk(); root.title("Rock Paper Scissors"); root.config(bg=BG, padx=20, pady=10)

def label(text, size, color="white"):
    w = tk.Label(root, text=text, font=("Arial", size, "bold"), bg=BG, fg=color)
    w.pack(pady=4)
    return w

label("Rock  Paper  Scissors", 18)
board = label("", 13, "#a6adc8")
arena = label("❔   vs   ❔", 40, "#f9e2af")
detail = label("", 12)
result = label("", 20)
score = {"You": 0, "Computer": 0, "Draw": 0}

def show_score():
    board.config(text="   |   ".join(f"{k}: {v}" for k, v in score.items()))

def play(you):
    cpu = random.choice(list(ICONS))
    if you == cpu:
        winner, text, color = "Draw", "It's a draw!", "#f9e2af"
    elif BEATS[you] == cpu:
        winner, text, color = "You", "You win!", "#a6e3a1"
    else:
        winner, text, color = "Computer", "Computer wins!", "#f38ba8"
    score[winner] += 1
    arena.config(text=f"{ICONS[you]}   vs   {ICONS[cpu]}")
    detail.config(text=f"You: {you}     Computer: {cpu}")
    result.config(text=text, fg=color)
    show_score()

def reset():
    for k in score:
        score[k] = 0
    arena.config(text="❔   vs   ❔")
    detail.config(text="Click your move (or press R, P, S)")
    result.config(text="")
    show_score()

row = tk.Frame(root, bg=BG); row.pack(pady=10)
for name, icon in ICONS.items():
    # Label instead of Button so the colors also show on macOS
    btn = tk.Label(row, text=f"{icon}\n{name}", font=("Arial", 16), width=8, pady=10,
                   bg=TILE, fg="white", cursor="hand2")
    btn.pack(side="left", padx=5)
    btn.bind("<Button-1>", lambda e, n=name: play(n))
    root.bind(name[0].lower(), lambda e, n=name: play(n))

tk.Button(root, text="Reset Score", command=reset).pack(pady=6)
reset()
root.mainloop()