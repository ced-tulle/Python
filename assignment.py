"""
Assignment Checker - Python GUI (tkinter, no extra installs needed)

Checks every .py file in a chosen folder for:
  1. Syntax errors
  2. Required words/functions (e.g. def calculate, input, for)
  3. Output matching the expected output (optional)
Then gives each file a score out of 100 and lets you export to CSV.

WARNING: the output check RUNS each submitted file. Only use it on code you trust.
"""
import ast
import csv
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


def normalize(text):
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def check_file(path, required, expected, stdin_text, timeout):
    details = []
    result = {"file": path.name, "syntax": "-", "required": "-", "output": "-", "score": 0}
    earned = 0

    weights = {"syntax": 30}
    if required:
        weights["required"] = 30
    if expected.strip():
        weights["output"] = 40
    total = sum(weights.values())

    try:
        code = path.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        result["syntax"] = "ERROR"
        result["details"] = f"Cannot read file: {e}"
        return result

    # 1. Syntax
    syntax_ok = True
    try:
        ast.parse(code)
        result["syntax"] = "PASS"
        earned += weights["syntax"]
        details.append("Syntax: OK")
    except SyntaxError as e:
        syntax_ok = False
        result["syntax"] = "FAIL"
        details.append(f"Syntax error on line {e.lineno}: {e.msg}")

    # 2. Required items
    if required:
        found = [r for r in required if r in code]
        missing = [r for r in required if r not in code]
        earned += weights["required"] * len(found) / len(required)
        result["required"] = f"{len(found)}/{len(required)}"
        details.append("Required found: " + (", ".join(found) or "none"))
        if missing:
            details.append("Required MISSING: " + ", ".join(missing))

    # 3. Output
    if expected.strip():
        if not syntax_ok:
            result["output"] = "SKIP"
            details.append("Output: skipped (syntax error)")
        else:
            try:
                proc = subprocess.run(
                    [sys.executable, str(path)],
                    input=stdin_text, capture_output=True, text=True,
                    timeout=timeout, cwd=str(path.parent),
                )
                actual = proc.stdout
                if normalize(actual) == normalize(expected):
                    result["output"] = "PASS"
                    earned += weights["output"]
                    details.append("Output: matches expected")
                else:
                    result["output"] = "FAIL"
                    details.append("Output: does NOT match")
                    details.append("--- Expected ---\n" + normalize(expected))
                    details.append("--- Got ---\n" + normalize(actual))
                if proc.stderr.strip():
                    details.append("--- Errors ---\n" + proc.stderr.strip())
            except subprocess.TimeoutExpired:
                result["output"] = "TIMEOUT"
                details.append(f"Output: timed out after {timeout}s")
            except Exception as e:
                result["output"] = "ERROR"
                details.append(f"Output: could not run ({e})")

    result["score"] = round(earned / total * 100)
    result["details"] = "\n".join(details)
    return result


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Assignment Checker")
        self.geometry("900x650")
        self.results = {}
        self.folder = tk.StringVar()
        self.timeout = tk.IntVar(value=5)
        self.build_ui()

    def build_ui(self):
        pad = {"padx": 8, "pady": 4}

        top = ttk.Frame(self)
        top.pack(fill="x", **pad)
        ttk.Label(top, text="Submissions folder:").pack(side="left")
        ttk.Entry(top, textvariable=self.folder).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(top, text="Browse...", command=self.browse).pack(side="left")

        cfg = ttk.LabelFrame(self, text="Checking rules")
        cfg.pack(fill="x", **pad)
        cfg.columnconfigure(1, weight=1)
        cfg.columnconfigure(3, weight=1)

        ttk.Label(cfg, text="Required words (comma-separated):").grid(row=0, column=0, sticky="w", **pad)
        self.required_entry = ttk.Entry(cfg)
        self.required_entry.grid(row=0, column=1, columnspan=3, sticky="ew", **pad)

        ttk.Label(cfg, text="Expected output:").grid(row=1, column=0, sticky="nw", **pad)
        self.expected_text = tk.Text(cfg, height=4, width=40)
        self.expected_text.grid(row=1, column=1, sticky="ew", **pad)
        ttk.Label(cfg, text="Test input (stdin):").grid(row=1, column=2, sticky="nw", **pad)
        self.stdin_text = tk.Text(cfg, height=4, width=30)
        self.stdin_text.grid(row=1, column=3, sticky="ew", **pad)

        ttk.Label(cfg, text="Timeout (sec):").grid(row=2, column=0, sticky="w", **pad)
        ttk.Spinbox(cfg, from_=1, to=60, textvariable=self.timeout, width=6).grid(row=2, column=1, sticky="w", **pad)

        btns = ttk.Frame(self)
        btns.pack(fill="x", **pad)
        self.run_btn = ttk.Button(btns, text="Check Assignments", command=self.start_check)
        self.run_btn.pack(side="left")
        ttk.Button(btns, text="Export CSV", command=self.export_csv).pack(side="left", padx=6)
        self.status = ttk.Label(btns, text="Ready")
        self.status.pack(side="right")

        cols = ("file", "syntax", "required", "output", "score")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c, w in zip(cols, (300, 80, 90, 90, 80)):
            self.tree.heading(c, text=c.capitalize())
            self.tree.column(c, width=w, anchor="w" if c == "file" else "center")
        self.tree.pack(fill="both", expand=True, **pad)
        self.tree.bind("<<TreeviewSelect>>", self.show_details)
        self.tree.tag_configure("good", background="#d9f2d9")
        self.tree.tag_configure("mid", background="#fff3cd")
        self.tree.tag_configure("bad", background="#f8d7da")

        ttk.Label(self, text="Details:").pack(anchor="w", padx=8)
        self.details = tk.Text(self, height=10, state="disabled", wrap="word")
        self.details.pack(fill="both", expand=True, **pad)

    def browse(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder.set(folder)

    def start_check(self):
        folder = Path(self.folder.get())
        if not folder.is_dir():
            messagebox.showerror("Error", "Please choose a valid folder.")
            return
        files = sorted(folder.glob("*.py"))
        if not files:
            messagebox.showinfo("No files", "No .py files found in that folder.")
            return

        required = [r.strip() for r in self.required_entry.get().split(",") if r.strip()]
        expected = self.expected_text.get("1.0", "end")
        stdin_text = self.stdin_text.get("1.0", "end").rstrip("\n")
        if stdin_text:
            stdin_text += "\n"
        timeout = max(1, self.timeout.get())

        self.tree.delete(*self.tree.get_children())
        self.results.clear()
        self.run_btn.config(state="disabled")

        def worker():
            for i, f in enumerate(files, 1):
                res = check_file(f, required, expected, stdin_text, timeout)
                self.after(0, self.add_row, res, i, len(files))
            self.after(0, self.finish)

        threading.Thread(target=worker, daemon=True).start()

    def add_row(self, res, i, n):
        tag = "good" if res["score"] >= 75 else "mid" if res["score"] >= 50 else "bad"
        iid = self.tree.insert("", "end", tags=(tag,), values=(
            res["file"], res["syntax"], res["required"], res["output"], res["score"]))
        self.results[iid] = res
        self.status.config(text=f"Checking {i}/{n}...")

    def finish(self):
        self.run_btn.config(state="normal")
        self.status.config(text=f"Done - {len(self.results)} file(s) checked")

    def show_details(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        self.details.config(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("end", self.results[sel[0]].get("details", ""))
        self.details.config(state="disabled")

    def export_csv(self):
        if not self.results:
            messagebox.showinfo("Nothing to export", "Run a check first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["File", "Syntax", "Required", "Output", "Score"])
            for r in self.results.values():
                w.writerow([r["file"], r["syntax"], r["required"], r["output"], r["score"]])
        messagebox.showinfo("Saved", f"Exported to {path}")


if __name__ == "__main__":
    App().mainloop()