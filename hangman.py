import tkinter as tk, random, string

WORDS = {
    "Animal": ["ELEPHANT", "GIRAFFE", "DOLPHIN", "PENGUIN", "KANGAROO", "CARABAO"],
    "Fruit": ["MANGO", "PINEAPPLE", "BANANA", "WATERMELON", "PAPAYA", "COCONUT"],
    "Computer": ["KEYBOARD", "MONITOR", "PYTHON", "VARIABLE", "FUNCTION", "INTERNET"],
}
BG, FG = "#1e1e2e", "white"
PARTS = [("oval", 180, 50, 220, 90), ("line", 200, 90, 200, 150), ("line", 200, 105, 170, 130),
         ("line", 200, 105, 230, 130), ("line", 200, 150, 175, 190), ("line", 200, 150, 225, 190)]

root = tk.Tk(); root.title("Hangman"); root.config(bg=BG, padx=20, pady=10)
info = tk.Label(root, font=("Arial", 13), bg=BG, fg=FG); info.pack()
cv = tk.Canvas(root, width=300, height=215, bg=BG, highlightthickness=0); cv.pack()
word_lbl = tk.Label(root, font=("Courier", 26, "bold"), bg=BG, fg="#f9e2af"); word_lbl.pack(pady=6)
msg = tk.Label(root, font=("Arial", 14), bg=BG, fg=FG); msg.pack()
wins = losses = 0

def draw():
    cv.delete("all")
    for line in [(40,205,140,205), (80,205,80,20), (80,20,200,20), (200,20,200,50)]:
        cv.create_line(*line, width=5, fill="#a6adc8")
    for kind, *xy in PARTS[:wrong]:
        color = {"outline": "#f38ba8"} if kind == "oval" else {"fill": "#f38ba8"}
        getattr(cv, "create_" + kind)(*xy, width=4, **color)
    word_lbl.config(text=" ".join(c if c in used else "_" for c in word))
    info.config(text=f"Category: {category}   |   Wins: {wins}   Losses: {losses}")

def guess(c):
    global wrong, over, wins, losses
    if over or c in used:
        return
    used.add(c)
    buttons[c].config(state="disabled")
    if c in word:
        msg.config(text="Correct!")
    else:
        wrong += 1
        msg.config(text=f"Wrong! Lives left: {len(PARTS) - wrong}")
    if set(word) <= used:
        over, wins = True, wins + 1
        msg.config(text="YOU WIN! Press Enter to play again")
    elif wrong == len(PARTS):
        over, losses = True, losses + 1
        msg.config(text="YOU LOSE! Press Enter to play again")
    draw()
    if over:
        word_lbl.config(text=" ".join(word))

def reset(event=None):
    global word, category, used, wrong, over
    category = random.choice(list(WORDS))
    word, used, wrong, over = random.choice(WORDS[category]), set(), 0, False
    for b in buttons.values():
        b.config(state="normal")
    msg.config(text="Click or type a letter")
    draw()

def typed(e):
    c = e.char.upper()
    if c in buttons:
        guess(c)

pad = tk.Frame(root, bg=BG); pad.pack(pady=8)
buttons = {}
for i, c in enumerate(string.ascii_uppercase):
    buttons[c] = tk.Button(pad, text=c, width=3, font=("Arial", 11, "bold"), command=lambda c=c: guess(c))
    buttons[c].grid(row=i//9, column=i%9, padx=1, pady=1)
tk.Button(root, text="New Game", command=reset).pack(pady=6)
root.bind("<Key>", typed)
root.bind("<Return>", reset)
reset(); root.mainloop()