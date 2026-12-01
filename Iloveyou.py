"""
Calculator - Python GUI (tkinter, no extra installs needed)

Supports + - x / with decimals, %, +/- , backspace, clear,
keyboard input, and a small history list.
Uses a safe expression evaluator (no eval()).
"""
import ast
import operator
import re
import tkinter as tk
from tkinter import ttk

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_eval(expr):
    """Evaluate a basic arithmetic expression without using eval()."""
    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.left), walk(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.operand))
        raise ValueError("Invalid expression")

    return walk(ast.parse(expr, mode="eval"))


def format_number(value):
    if isinstance(value, float):
        if value.is_integer() and abs(value) < 1e15:
            return str(int(value))
        return f"{value:.10g}"
    return str(value)


class Calculator(tk.Tk):
    BUTTONS = [
        ["C", "⌫", "%", "÷"],
        ["7", "8", "9", "×"],
        ["4", "5", "6", "−"],
        ["1", "2", "3", "+"],
        ["±", "0", ".", "="],
    ]

    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.resizable(False, False)
        self.expr = ""
        self.just_evaluated = False
        self.history = []

        self.build_ui()
        self.bind_keys()

    # ---------- UI ----------
    def build_ui(self):
        style = ttk.Style(self)
        style.configure("Calc.TButton", font=("Segoe UI", 16), padding=10)

        main = ttk.Frame(self, padding=10)
        main.grid(row=0, column=0)

        # Display
        self.expr_var = tk.StringVar()
        self.result_var = tk.StringVar(value="0")
        ttk.Label(main, textvariable=self.expr_var, anchor="e",
                  font=("Segoe UI", 11), foreground="#666").grid(
            row=0, column=0, columnspan=4, sticky="ew")
        ttk.Label(main, textvariable=self.result_var, anchor="e",
                  font=("Segoe UI", 32, "bold")).grid(
            row=1, column=0, columnspan=4, sticky="ew", pady=(0, 8))

        # Buttons
        for r, row in enumerate(self.BUTTONS, start=2):
            for c, label in enumerate(row):
                btn = ttk.Button(main, text=label, style="Calc.TButton", width=4,
                                 command=lambda l=label: self.press(l))
                btn.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")

        # History
        hist = ttk.LabelFrame(main, text="History")
        hist.grid(row=2, column=4, rowspan=5, padx=(10, 0), sticky="ns")
        self.hist_list = tk.Listbox(hist, width=24, height=14)
        self.hist_list.pack(side="top", fill="both", expand=True, padx=4, pady=4)
        self.hist_list.bind("<Double-Button-1>", self.reuse_history)
        ttk.Button(hist, text="Clear history",
                   command=lambda: (self.hist_list.delete(0, "end"), self.history.clear())
                   ).pack(pady=(0, 4))

    def bind_keys(self):
        self.bind("<Key>", self.on_key)
        self.bind("<Return>", lambda e: self.press("="))
        self.bind("<KP_Enter>", lambda e: self.press("="))
        self.bind("<BackSpace>", lambda e: self.press("⌫"))
        self.bind("<Escape>", lambda e: self.press("C"))

    def on_key(self, event):
        mapping = {"*": "×", "/": "÷", "-": "−", "+": "+", ".": ".", "%": "%"}
        ch = event.char
        if ch.isdigit():
            self.press(ch)
        elif ch in mapping:
            self.press(mapping[ch])

    # ---------- Logic ----------
    def press(self, key):
        if key == "C":
            self.expr = ""
            self.expr_var.set("")
            self.result_var.set("0")
            self.just_evaluated = False
            return
        if key == "⌫":
            self.expr = self.expr[:-1]
            self.refresh()
            return
        if key == "=":
            self.evaluate()
            return
        if key == "±":
            self.toggle_sign()
            return
        if key == "%":
            self.percent()
            return

        operators = "+−×÷"
        if self.just_evaluated:
            # Start fresh on a digit, continue from the result on an operator
            if key not in operators:
                self.expr = ""
            self.just_evaluated = False

        if key in operators:
            if not self.expr:
                if key == "−":
                    self.expr = "−"
                    self.refresh()
                return
            if self.expr[-1] in operators:
                self.expr = self.expr[:-1]  # replace previous operator
        elif key == ".":
            current = re.split(r"[+−×÷]", self.expr)[-1]
            if "." in current:
                return
            if current == "":
                key = "0."

        self.expr += key
        self.refresh()

    def refresh(self):
        self.expr_var.set("")
        self.result_var.set(self.expr or "0")

    def to_python(self, expr):
        return expr.replace("×", "*").replace("÷", "/").replace("−", "-")

    def evaluate(self):
        if not self.expr:
            return
        expr = self.expr
        if expr[-1] in "+−×÷":
            expr = expr[:-1]
        try:
            result = format_number(safe_eval(self.to_python(expr)))
        except ZeroDivisionError:
            self.result_var.set("Cannot divide by 0")
            self.expr = ""
            self.just_evaluated = False
            return
        except Exception:
            self.result_var.set("Error")
            self.expr = ""
            self.just_evaluated = False
            return

        self.expr_var.set(f"{expr} = {result}")
        self.result_var.set("I love you ❤")
        entry = f"{expr} = {result}"
        self.history.append(result)
        self.hist_list.insert("end", entry)
        self.hist_list.see("end")
        self.expr = result.replace("-", "−")
        self.just_evaluated = True

    def toggle_sign(self):
        m = re.search(r"(−?)(\d+\.?\d*)$", self.expr)
        if not m:
            return
        start = m.start()
        if m.group(1):
            self.expr = self.expr[:start] + m.group(2)
        else:
            self.expr = self.expr[:start] + "−" + m.group(2)
        self.just_evaluated = False
        self.refresh()

    def percent(self):
        m = re.search(r"(\d+\.?\d*)$", self.expr)
        if not m:
            return
        value = float(m.group(1)) / 100
        self.expr = self.expr[:m.start()] + format_number(value)
        self.just_evaluated = False
        self.refresh()

    def reuse_history(self, _event):
        sel = self.hist_list.curselection()
        if sel:
            self.expr = self.history[sel[0]].replace("-", "−")
            self.just_evaluated = True
            self.refresh()


if __name__ == "__main__":
    Calculator().mainloop()