"""
Crush Confession - Python GUI (tkinter, no extra installs needed)

- Nasa taas: "CRUSH MOKO?"
- Dalawang button sa baba: "Oo" at "Hindi"
- Kapag pinindot (o nilapitan) ang "Hindi", lilipat ito ng pwesto
- Kapag pinindot ang "Oo", lalabas ang "SABI NA EH TANGINA!"
"""
import random
import tkinter as tk

W, H = 520, 620
BG = "#ffd6e7"
EMOJI_FONT = "Segoe UI Emoji"

FLOATERS = ["💖", "💕", "💗", "💘", "💝", "🌸", "✨", "🌷"]
TEASES = [
    "Ay, mali ka ng pinindot 😜",
    "Ang bilis niya 🏃‍♂️💨",
    "Hindi mo ako mahuhuli! 😝",
    "Sure ka bang 'Hindi'? 🥺",
    "Sige, subukan mo pa 😏",
    "Si 'Oo' na lang kasi 💕",
    "Pagod na ako kakatakbo 😮‍💨",
    "Ayaw ng 'Hindi' sa'yo 🙈",
]


class ConfessionApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("💘 Crush Confession 💘")
        self.geometry(f"{W}x{H}")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, width=W, height=H, bg=BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.floaters = []
        self.widgets = []
        self.tries = 0
        self.hint_id = None
        self.no_btn = None
        self.no_win = None
        self.yes_btn = None

        self.spawn_floaters(22, slow=True)
        self.show_question()
        self.animate()

    # ---------- Decorations ----------
    def spawn_floaters(self, count, slow=True):
        for _ in range(count):
            x = random.randint(10, W - 10)
            y = random.randint(0, H)
            size = random.randint(14, 30)
            item = self.canvas.create_text(
                x, y, text=random.choice(FLOATERS), font=(EMOJI_FONT, size))
            speed = random.uniform(0.6, 1.8) if slow else random.uniform(2.5, 6)
            self.floaters.append({"id": item, "speed": speed, "phase": random.random() * 6})
            self.canvas.tag_lower(item)

    def animate(self):
        for f in self.floaters:
            f["phase"] += 0.08
            self.canvas.move(f["id"], 0.6 * random.choice([-1, 1]) * 0.3 + 0.5 * (1 if f["phase"] % 2 < 1 else -1) * 0.2,
                             -f["speed"])
            x, y = self.canvas.coords(f["id"])
            if y < -30:
                self.canvas.coords(f["id"], random.randint(10, W - 10), H + 30)
        self.after(40, self.animate)

    def rounded(self, x1, y1, x2, y2, r, **kw):
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
               x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return self.canvas.create_polygon(pts, smooth=True, **kw)

    # ---------- Screens ----------
    def clear_ui(self):
        self.canvas.delete("ui")
        for w in self.widgets:
            w.destroy()
        self.widgets.clear()
        if self.no_win is not None:
            self.no_win.destroy()
            self.no_win = None

    def show_question(self):
        self.clear_ui()
        self.tries = 0

        self.rounded(30, 40, W - 30, H - 40, 40, fill="#fff5f9", outline="#ff6fa5",
                     width=4, tags="ui")
        self.canvas.create_text(W // 2, 105, text="💌", font=(EMOJI_FONT, 48), tags="ui")
        self.canvas.create_text(W // 2, 200, text="CRUSH MOKO?",
                                font=("Segoe UI Black", 38, "bold"), fill="#e6006e", tags="ui")
        self.canvas.create_text(W // 2, 255, text="💖  Sagutin mo nang tapat  💖",
                                font=(EMOJI_FONT, 15), fill="#b04a78", tags="ui")
        self.canvas.create_text(W // 2, 320, text="🥺👉👈", font=(EMOJI_FONT, 36), tags="ui")
        self.hint_id = self.canvas.create_text(
            W // 2, 385, text="", font=(EMOJI_FONT, 13, "italic"), fill="#e6006e", tags="ui")

        yes = tk.Button(self, text="Oo 💚", font=(EMOJI_FONT, 18, "bold"), bg="#4cd97b",
                        fg="white", activebackground="#2fbf63", activeforeground="white",
                        relief="flat", bd=0, cursor="hand2", width=7, command=self.say_yes)
        yes.place(x=95, y=455)

        self.yes_btn = yes
        self.widgets.append(yes)
        self.update_idletasks()
        self.create_no_window(self.winfo_rootx() + 300, self.winfo_rooty() + 455)

    def create_no_window(self, x, y):
        """Ang 'Hindi' ay hiwalay na borderless window, kaya pwede siya sa buong screen."""
        if self.no_win is not None:
            self.no_win.destroy()
        win = tk.Toplevel(self)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        btn = tk.Button(win, text="Hindi 💔", font=(EMOJI_FONT, 18, "bold"),
                        bg="#ff5c7a", fg="white", activebackground="#e03e5e",
                        activeforeground="white", relief="flat", bd=0,
                        cursor="hand2", width=7, command=self.dodge)
        btn.pack()
        btn.bind("<Enter>", self.dodge)
        win.geometry(f"+{x}+{y}")
        self.no_win = win
        self.no_btn = btn

    def dodge(self, _event=None):
        """Lilipat ang 'Hindi' kahit saan sa buong screen (hindi sa ibabaw ng 'Oo')."""
        self.tries += 1
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.no_win.update_idletasks()
        bw, bh = self.no_win.winfo_reqwidth(), self.no_win.winfo_reqheight()
        yx, yy = self.yes_btn.winfo_rootx(), self.yes_btn.winfo_rooty()
        yw, yh = self.yes_btn.winfo_width(), self.yes_btn.winfo_height()
        cur_x, cur_y = self.no_win.winfo_x(), self.no_win.winfo_y()
        x, y = cur_x, cur_y
        for _ in range(100):
            x = random.randint(10, max(10, sw - bw - 10))
            y = random.randint(10, max(10, sh - bh - 70))  # iwas taskbar
            overlaps_yes = (x < yx + yw + 40 and x + bw > yx - 40 and
                            y < yy + yh + 40 and y + bh > yy - 40)
            far_enough = abs(x - cur_x) + abs(y - cur_y) > 300
            if not overlaps_yes and far_enough:
                break
        self.no_win.geometry(f"+{x}+{y}")
        self.canvas.itemconfig(self.hint_id, text=random.choice(TEASES))
        return "break"

    def say_yes(self):
        self.clear_ui()
        self.spawn_floaters(35, slow=False)

        self.rounded(30, 40, W - 30, H - 40, 40, fill="#fff5f9", outline="#ff6fa5",
                     width=4, tags="ui")
        self.canvas.create_text(W // 2, 120, text="🥰🎉💖🎉🥰", font=(EMOJI_FONT, 40), tags="ui")
        self.canvas.create_text(W // 2, 270, text="SABI NA EH\nTANGINA!",
                                font=("Segoe UI Black", 40, "bold"), fill="#e6006e",
                                justify="center", tags="ui")
        self.canvas.create_text(W // 2, 400, text="💘😭💘", font=(EMOJI_FONT, 44), tags="ui")

        again = tk.Button(self, text="Ulitin 🔄", font=(EMOJI_FONT, 14, "bold"), bg="#ff8fb8",
                          fg="white", activebackground="#ff6fa5", activeforeground="white",
                          relief="flat", bd=0, cursor="hand2", command=self.show_question)
        again.place(x=205, y=520)
        self.widgets.append(again)


if __name__ == "__main__":
    ConfessionApp().mainloop()