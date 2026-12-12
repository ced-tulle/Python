import tkinter as tk, random

BG = "#1e1e2e"
MAX_TRIES = 7

root = tk.Tk(); root.title("Guess the Number"); root.config(bg=BG, padx=30, pady=15)

def label(text, size, color="white"):
    w = tk.Label(root, text=text, font=("Arial", size, "bold"), bg=BG, fg=color)
    w.pack(pady=4)
    return w

label("Guess the Number", 20)
label("I'm thinking of a number from 1 to 100", 12, "#a6adc8")
hint = label("", 18)
status = label("", 12)
box = tk.Entry(root, font=("Arial", 24), width=6, justify="center"); box.pack(pady=8)
wins = 0

def show(history):
    status.config(text=f"Tries left: {tries}     Wins: {wins}\nYour guesses: {', '.join(map(str, history)) or '-'}")

def finish(text, color):
    global over
    over = True
    hint.config(text=text, fg=color)
    box.config(state="disabled")

def guess():
    global tries, wins
    if over:
        return
    try:
        n = int(box.get())
    except ValueError:
        hint.config(text="Type a whole number", fg="#f9e2af"); return
    box.delete(0, "end")
    if not 1 <= n <= 100:
        hint.config(text="Only 1 to 100", fg="#f9e2af"); return
    if n in history:
        hint.config(text=f"You already tried {n}", fg="#f9e2af"); return
    history.append(n)
    tries -= 1
    if n == secret:
        wins += 1
        finish(f"Correct! It was {secret}", "#a6e3a1")
    elif tries == 0:
        finish(f"You lose! It was {secret}", "#f38ba8")
    elif n < secret:
        hint.config(text=f"{n} is too LOW ⬆", fg="#89b4fa")
    else:
        hint.config(text=f"{n} is too HIGH ⬇", fg="#fab387")
    show(history)

def reset():
    global secret, tries, history, over
    secret, tries, history, over = random.randint(1, 100), MAX_TRIES, [], False
    box.config(state="normal")
    box.delete(0, "end"); box.focus()
    hint.config(text="Make your first guess", fg="white")
    show(history)

tk.Button(root, text="Guess", font=("Arial", 12), width=12, command=guess).pack(pady=4)
tk.Button(root, text="New Game", font=("Arial", 12), width=12, command=reset).pack(pady=4)
root.bind("<Return>", lambda e: reset() if over else guess())
reset()
root.mainloop()