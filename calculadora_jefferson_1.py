#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# Calculadora "Jefferson" — Feita para durar
# Agora o VISOR mostra toda a sequência digitada (expressão completa).
#
import math
import re
import tkinter as tk

APP_TITLE = "Jefferson — Calculadora (Expressão no visor)"
PRIMARY_BG = "#f4f1ec"
PANEL_BG   = "#ffffff"
BORDER     = "#d0cbc4"
TEXT       = "#1f1f1f"
OP_BG      = "#ffe9cc"
MEM_BG     = "#e7efff"
WARN_BG    = "#ffd9d9"

SYMBOL_TO_OP = {"×": "*", "÷": "/", "−": "-"}

class JeffersonCalc(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.configure(bg=PRIMARY_BG)
        self.resizable(False, False)

        self.memory = 0.0
        self.expr = ""          # expressão como o usuário digita
        self.just_eq = False    # se o último botão foi "="

        outer = tk.Frame(self, bg=PRIMARY_BG)
        outer.grid(padx=14, pady=14)

        self.panel = tk.Frame(outer, bg=PANEL_BG, bd=0, highlightthickness=0)
        self.panel.grid(row=0, column=0, sticky="nsew")

        header = RoundedHeader(self.panel, text="Jefferson")
        header.grid(row=0, column=0, padx=10, pady=(10,8), sticky="ew")

        self.display_var = tk.StringVar(value="0")
        display = tk.Entry(
            self.panel, textvariable=self.display_var,
            font=("JetBrains Mono", 20, "bold"),
            justify="right", bd=0, relief="flat",
            disabledbackground="#f7f7f7", disabledforeground=TEXT
        )
        display.configure(state="disabled")
        display.grid(row=1, column=0, padx=12, pady=(0,10), sticky="ew")

        grid = tk.Frame(self.panel, bg=PANEL_BG)
        grid.grid(row=2, column=0, padx=8, pady=(0,6))

        left_layout = [
            ["MR", "M-", "M+", "√"],
            ["AC", "C", "±", ""],
            ["7", "8", "9", ""],
            ["4", "5", "6", ""],
            ["1", "2", "3", ""],
            ["0", ".", "=", ""],
        ]
        right_column = ["OFF", "%", "÷", "×", "−", "+"]

        for r, row in enumerate(left_layout):
            for c, label in enumerate(row):
                if not label:
                    tk.Label(grid, text="", bg=PANEL_BG, width=4).grid(row=r, column=c, padx=4, pady=4)
                    continue
                tk.Button(
                    grid, text=label, command=self.make_callback(label),
                    font=("Inter", 14, "bold"),
                    bg=self.style_for(label)["bg"],
                    fg=self.style_for(label)["fg"],
                    activebackground=self.style_for(label)["abg"],
                    bd=0, relief="flat", padx=16, pady=14, cursor="hand2"
                ).grid(row=r, column=c, padx=4, pady=4, sticky="nsew")

        for r, label in enumerate(right_column):
            tk.Button(
                grid, text=label, command=self.make_callback(label),
                font=("Inter", 14, "bold"),
                bg=self.style_for(label)["bg"],
                fg=self.style_for(label)["fg"],
                activebackground=self.style_for(label)["abg"],
                bd=0, relief="flat", padx=16, pady=14, cursor="hand2"
            ).grid(row=r, column=5, padx=(10,4), pady=4, sticky="nsew")

        tagline = tk.Label(self.panel, text="FEITA PARA DURAR", bg=PANEL_BG, fg="#777",
                           font=("Inter", 10, "bold"))
        tagline.grid(row=3, column=0, pady=(4,10))

        self.bind_all("<Key>", self.keypress)
        self.update_display()

    # ---------- Display ----------
    def update_display(self):
        self.display_var.set(self.expr if self.expr else "0")

    # ---------- Helpers ----------
    def append_char(self, ch):
        if self.just_eq and ch.isdigit():
            # Inicia nova expressão se usuário começar por número após "="
            self.expr = ""
        self.just_eq = False
        self.expr += ch
        self.update_display()

    def append_operator(self, op_symbol):
        if not self.expr:
            if op_symbol in "+−":
                self.expr = op_symbol  # permite iniciar com sinal
            else:
                return
        else:
            # evita operadores duplicados seguidos (substitui último)
            if self.expr.rstrip()[-1] in "+−×÷*/":
                self.expr = self.expr.rstrip()[:-1] + op_symbol
            else:
                self.expr += op_symbol
        self.just_eq = False
        self.update_display()

    def clear_all(self):
        self.expr = ""
        self.just_eq = False
        self.update_display()

    def clear_entry(self):
        # remove o último "token" (número ou operador)
        if not self.expr:
            return
        if self.expr[-1].isdigit() or self.expr[-1] == ".":
            # apaga até encontrar operador
            while self.expr and (self.expr[-1].isdigit() or self.expr[-1] == "."):
                self.expr = self.expr[:-1]
        else:
            # remove operador final
            self.expr = self.expr[:-1]
        self.update_display()

    def toggle_sign(self):
        # encontra o último número e alterna sinal
        m = list(re.finditer(r'(-?\d+(?:\.\d+)?)', self.expr))
        if not m:
            return
        start, end = m[-1].span()
        num = m[-1].group(0)
        if num.startswith('-'):
            new = num[1:]
        else:
            new = '-' + num
        self.expr = self.expr[:start] + new + self.expr[end:]
        self.update_display()

    def percent(self):
        # substitui o último número por ele/100
        m = list(re.finditer(r'(-?\d+(?:\.\d+)?)', self.expr))
        if not m:
            return
        start, end = m[-1].span()
        try:
            val = float(m[-1].group(0)) / 100.0
            new = self.format_float(val)
            self.expr = self.expr[:start] + new + self.expr[end:]
            self.update_display()
        except Exception:
            self.flash_error()

    def sqrt(self):
        # aplica sqrt ao último número
        m = list(re.finditer(r'(-?\d+(?:\.\d+)?)', self.expr))
        if not m:
            return
        start, end = m[-1].span()
        try:
            val = float(m[-1].group(0))
            if val < 0:
                raise ValueError
            new = self.format_float(math.sqrt(val))
            self.expr = self.expr[:start] + new + self.expr[end:]
            self.update_display()
        except Exception:
            self.flash_error()

    def equals(self):
        # remove operador final, se houver
        exp = self.expr.rstrip()
        if not exp:
            return
        if exp[-1] in "+−×÷*/":
            exp = exp[:-1]
        try:
            val = self.safe_eval(exp)
            self.expr = self.format_float(val)
            self.just_eq = True
            self.update_display()
        except Exception:
            self.flash_error()

    # ---------- Memory ----------
    def mem_recall(self):
        s = self.format_float(self.memory)
        # se terminar com número, concatena; se terminar com operador, apenas adiciona
        if self.expr and (self.expr[-1].isdigit() or self.expr[-1] == "."):
            self.expr += s  # cola direto
        else:
            self.expr += s
        self.update_display()

    def mem_add(self):
        try:
            self.memory += float(self.current_number() or "0")
        except Exception:
            pass

    def mem_sub(self):
        try:
            self.memory -= float(self.current_number() or "0")
        except Exception:
            pass

    # ---------- Parsing / Eval ----------
    def current_number(self):
        m = list(re.finditer(r'(-?\d+(?:\.\d+)?)', self.expr))
        return m[-1].group(0) if m else ""

    @staticmethod
    def format_float(v):
        return f"{v:.12g}"

    def safe_eval(self, exp):
        # troca símbolos por operadores Python
        for k, v in SYMBOL_TO_OP.items():
            exp = exp.replace(k, v)
        # apenas dígitos, operadores, ponto e sinal
        if not re.fullmatch(r'[0-9\.\+\-\*/ ]+', exp):
            raise ValueError("Expressão inválida")
        # evita coisas como '++', '**', '//' etc (mantém somente * e / simples)
        exp = re.sub(r'\s+', '', exp)
        exp = re.sub(r'\+\+', '+', exp)
        exp = re.sub(r'--', '-', exp)
        exp = re.sub(r'\*/|/\*|//|\*\*', '', exp)
        return eval(exp, {"__builtins__": {}}, {})

    # ---------- Styling / Keys ----------
    def flash_error(self):
        def to_warn():
            self.panel.configure(bg=WARN_BG)
            self.after(150, to_norm)
        def to_norm():
            self.panel.configure(bg=PANEL_BG)
        to_warn()

    def make_callback(self, label):
        if label.isdigit():
            return lambda l=label: self.append_char(l)
        if label == ".":
            return self.push_dot
        if label in ("+", "−", "×", "÷"):
            return lambda l=label: self.append_operator(l)
        if label == "=":
            return self.equals
        if label == "±":
            return self.toggle_sign
        if label == "C":
            return self.clear_entry
        if label == "AC":
            return self.clear_all
        if label == "√":
            return self.sqrt
        if label == "%":
            return self.percent
        if label == "OFF":
            return self.destroy
        if label == "MR":
            return self.mem_recall
        if label == "M+":
            return self.mem_add
        if label == "M-":
            return self.mem_sub
        return lambda: None

    def push_dot(self):
        # garante apenas um ponto no número corrente
        num = self.current_number()
        if "." in num:
            return
        if not self.expr or not (self.expr[-1].isdigit()):
            # inicia número com "0."
            self.expr += "0."
        else:
            self.expr += "."
        self.update_display()

    def style_for(self, label):
        base = {"bg": "#efefef", "abg": "#e5e5e5", "fg": TEXT}
        if label in ("+", "−", "×", "÷", "="):
            base = {"bg": OP_BG, "abg": "#ffdcb2", "fg": "#6b3a00"}
        if label in ("MR", "M-", "M+", "√", "%"):
            base = {"bg": MEM_BG, "abg": "#d7e5ff", "fg": "#103a8c"}
        if label in ("AC", "C", "OFF"):
            base = {"bg": "#ffeaea" if label=="OFF" else "#fff1d6",
                    "abg": "#ffdcdc" if label=="OFF" else "#ffebbf",
                    "fg": "#8a0000" if label=="OFF" else "#7a5200"}
        return base

    def keypress(self, event):
        k = event.keysym
        ch = event.char
        if ch.isdigit():
            self.append_char(ch); return
        if ch == ".":
            self.push_dot(); return
        if k in ("plus", "KP_Add"):
            self.append_operator("+"); return
        if k in ("minus", "KP_Subtract"):
            self.append_operator("−"); return
        if k in ("asterisk", "KP_Multiply"):
            self.append_operator("×"); return
        if k in ("slash", "KP_Divide"):
            self.append_operator("÷"); return
        if k in ("Return", "KP_Enter", "equal"):
            self.equals(); return
        if k in ("Escape",):
            self.clear_all(); return
        if k in ("BackSpace",):
            self.clear_entry(); return

class RoundedHeader(tk.Canvas):
    def __init__(self, master, text="Jefferson", **kwargs):
        super().__init__(master, width=360, height=54, bg=master['bg'],
                         bd=0, highlightthickness=0, **kwargs)
        w, h, r = 360, 54, 18
        x0, y0, x1, y1 = 2, 2, w-2, h-2
        self.rounded_rect(x0, y0, x1, y1, r, fill="#eef2ff", outline=BORDER)
        self.create_text((w//2, h//2), text=text, font=("Inter", 16, "bold"),
                         fill="#1a237e")

    def rounded_rect(self, x1, y1, x2, y2, r=18, **kwargs):
        points = [
            x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2,
            x2-r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

if __name__ == "__main__":
    app = JeffersonCalc()
    app.mainloop()
