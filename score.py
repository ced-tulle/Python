import tkinter as tk
from tkinter import messagebox


def check_score():
    try:
        score = float(entry_score.get())
        total = float(entry_total.get())
        passing_percent = float(entry_passing.get())
    except ValueError:
        messagebox.showerror("Invalid Input", "Please enter numbers only.")
        return

    if total <= 0:
        messagebox.showerror("Invalid Input", "Total items must be greater than 0.")
        return
    if score < 0 or score > total:
        messagebox.showerror("Invalid Input", f"Score must be between 0 and {total:g}.")
        return

    percentage = (score / total) * 100
    passing_score = (passing_percent / 100) * total

    if percentage >= passing_percent:
        result_label.config(text="PASSED", fg="green")
    else:
        result_label.config(text="FAILED", fg="red")

    detail_label.config(
        text=f"Your percentage: {percentage:.2f}%\n"
             f"Passing score: {passing_score:g} / {total:g} ({passing_percent:g}%)"
    )


def clear_fields():
    entry_score.delete(0, tk.END)
    result_label.config(text="")
    detail_label.config(text="")
    entry_score.focus()


root = tk.Tk()
root.title("Passing Score Checker")
root.geometry("360x380")
root.resizable(False, False)

tk.Label(root, text="Passing Score Checker", font=("Arial", 16, "bold")).pack(pady=15)

frame = tk.Frame(root)
frame.pack(pady=5)

tk.Label(frame, text="Your Score:", font=("Arial", 11)).grid(row=0, column=0, sticky="e", padx=5, pady=5)
entry_score = tk.Entry(frame, width=12, font=("Arial", 11))
entry_score.grid(row=0, column=1, pady=5)

tk.Label(frame, text="Total Items:", font=("Arial", 11)).grid(row=1, column=0, sticky="e", padx=5, pady=5)
entry_total = tk.Entry(frame, width=12, font=("Arial", 11))
entry_total.insert(0, "100")
entry_total.grid(row=1, column=1, pady=5)

tk.Label(frame, text="Passing %:", font=("Arial", 11)).grid(row=2, column=0, sticky="e", padx=5, pady=5)
entry_passing = tk.Entry(frame, width=12, font=("Arial", 11))
entry_passing.insert(0, "75")
entry_passing.grid(row=2, column=1, pady=5)

btn_frame = tk.Frame(root)
btn_frame.pack(pady=15)
tk.Button(btn_frame, text="Check", width=10, command=check_score).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Clear", width=10, command=clear_fields).grid(row=0, column=1, padx=5)

result_label = tk.Label(root, text="", font=("Arial", 24, "bold"))
result_label.pack(pady=5)

detail_label = tk.Label(root, text="", font=("Arial", 11))
detail_label.pack(pady=5)

root.bind("<Return>", lambda event: check_score())
entry_score.focus()

root.mainloop()