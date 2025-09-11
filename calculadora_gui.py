#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calculadora GUI completa em Tkinter
- Operações: +, -, *, /, %, //, **, parênteses
- Funções: sin, cos, tan, sqrt, log (base 10), ln, exp, abs
- Constantes: pi, e
- Memória: MC, MR, M+, M-
- Histórico com reuso (duplo clique)
- Teclado: números, operadores, Enter (=), Backspace (DEL), Esc (C)
- Tema claro/escuro com toggle
- Copiar/colar (Ctrl+C / Ctrl+V)
- Avaliação segura via AST (sem eval direto)
"""
import math
import tkinter as tk
from tkinter import ttk, messagebox
import ast

# ---------------- Avaliador seguro (AST) ----------------

_ALLOWED_FUNCS = {
    'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
    'sqrt': math.sqrt, 'log': lambda x: math.log10(x),
    'ln': math.log, 'exp': math.exp, 'abs': abs
}
_ALLOWED_CONSTS = {'pi': math.pi, 'e': math.e}

_ALLOWED_NODES = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Num, ast.Call, ast.Load,
    ast.Name, ast.Pow, ast.Mult, ast.Div, ast.Add, ast.Sub, ast.Mod, ast.FloorDiv,
    ast.USub, ast.UAdd, ast.Tuple, ast.Constant, ast.Expr
)

def safe_eval(expr: str) -> float:
    """
    Avalia expressão matemática com AST, permitindo operações e funções definidas.
    Lança ValueError em caso de sintaxe ou operação não permitida.
    """
    expr = expr.strip().replace('^', '**')  # aceitar ^ como potência
    try:
        node = ast.parse(expr, mode='eval')
    except SyntaxError as e:
        raise ValueError("Expressão inválida") from e

    def _eval(n):
        if not isinstance(n, _ALLOWED_NODES):
            raise ValueError("Operação não permitida")
        if isinstance(n, ast.Expression):
            return _eval(n.body)
        if isinstance(n, ast.Constant):  # Py3.8+: números, bools, strings
            if isinstance(n.value, (int, float)):
                return n.value
            raise ValueError("Constante inválida")
        if isinstance(n, ast.Num):  # compat
            return n.n
        if isinstance(n, ast.BinOp):
            left, right = _eval(n.left), _eval(n.right)
            if isinstance(n.op, ast.Add):
                return left + right
            if isinstance(n.op, ast.Sub):
                return left - right
            if isinstance(n.op, ast.Mult):
                return left * right
            if isinstance(n.op, ast.Div):
                return left / right
            if isinstance(n.op, ast.FloorDiv):
                return left // right
            if isinstance(n.op, ast.Mod):
                return left % right
            if isinstance(n.op, ast.Pow):
                # proteger expoentes enormes
                if abs(right) > 1e4 or abs(left) > 1e6:
                    raise ValueError("Potência fora de faixa")
                return left ** right
            raise ValueError("Operador não permitido")
        if isinstance(n, ast.UnaryOp):
            operand = _eval(n.operand)
            if isinstance(n.op, ast.UAdd):
                return +operand
            if isinstance(n.op, ast.USub):
                return -operand
            raise ValueError("Operador unário não permitido")
        if isinstance(n, ast.Name):
            if n.id in _ALLOWED_CONSTS:
                return _ALLOWED_CONSTS[n.id]
            raise ValueError(f"Nome não reconhecido: {n.id}")
        if isinstance(n, ast.Call):
            if not isinstance(n.func, ast.Name):
                raise ValueError("Chamada inválida")
            fname = n.func.id
            if fname not in _ALLOWED_FUNCS:
                raise ValueError(f"Função não permitida: {fname}")
            args = [_eval(a) for a in n.args]
            if len(args) != 1:
                raise ValueError(f"{fname} aceita 1 argumento")
            return _ALLOWED_FUNCS[fname](args[0])
        raise ValueError("Expressão não suportada")
    return _eval(node)


# ---------------- Aplicativo Tkinter ----------------

class CalculatorApp(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)
        self.master.title("Calculadora")
        self.master.minsize(420, 520)
        self.pack(fill="both", expand=True)

        self.memory = 0.0
        self.history = []
        self.dark = True

        self._init_style()
        self._build_layout()
        self._bind_keys()

    def _init_style(self):
        self.style = ttk.Style()
        # Tentar tema nativo; fazer fallback
        try:
            self.style.theme_use("clam")
        except:
            pass
        self._apply_theme(dark=True)

    def _apply_theme(self, dark: bool):
        self.dark = dark
        bg = "#111418" if dark else "#f6f7fb"
        fg = "#e8ecf1" if dark else "#1a1d21"
        entrybg = "#161b22" if dark else "#ffffff"
        btnbg = "#1e2430" if dark else "#e9ecf1"
        accent = "#4f46e5" if dark else "#3b82f6"

        self.master.configure(bg=bg)
        self.style.configure("TFrame", background=bg)
        self.style.configure("TLabel", background=bg, foreground=fg)
        self.style.configure("TButton", padding=8)
        self.style.map("TButton",
                       background=[("active", accent)],
                       foreground=[("active", "#ffffff")])
        # Campo de entrada
        self.style.configure("Calc.TEntry", fieldbackground=entrybg, foreground=fg, padding=6)
        # Botões especiais
        self.style.configure("Accent.TButton", padding=8)
        self.style.configure("Op.TButton", padding=8)
        # Listbox usa tk clássico; aplicamos manualmente
        if hasattr(self, "listbox"):
            self.listbox.configure(bg=entrybg, fg=fg, selectbackground=accent, highlightthickness=0)

    def _build_layout(self):
        # Linha topo: Display + toggle tema
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 8))

        self.var = tk.StringVar(value="")
        self.entry = ttk.Entry(top, textvariable=self.var, font=("JetBrains Mono", 18), style="Calc.TEntry")
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.focus_set()

        self.btn_theme = ttk.Button(top, text="🌙/☀️", width=4, command=self.toggle_theme)
        self.btn_theme.pack(side="left", padx=(8, 0))

        # Teclas
        grid = ttk.Frame(self)
        grid.pack(fill="x", pady=4)

        buttons = [
            ("MC", self.mem_clear), ("MR", self.mem_read), ("M+", self.mem_add), ("M-", self.mem_sub),
            ("C", self.clear), ("⌫", self.backspace), ("/", lambda: self.insert("/")), ("*", lambda: self.insert("*")),
            ("7", lambda: self.insert("7")), ("8", lambda: self.insert("8")), ("9", lambda: self.insert("9")), ("-", lambda: self.insert("-")),
            ("4", lambda: self.insert("4")), ("5", lambda: self.insert("5")), ("6", lambda: self.insert("6")), ("+", lambda: self.insert("+")),
            ("1", lambda: self.insert("1")), ("2", lambda: self.insert("2")), ("3", lambda: self.insert("3")), ("=", self.equals),
            ("0", lambda: self.insert("0")), (".", lambda: self.insert(".")), ("(", lambda: self.insert("(")), (")", lambda: self.insert(")")),
            ("%", lambda: self.insert("%")), ("//", lambda: self.insert("//")), ("^", lambda: self.insert("^")), ("**", lambda: self.insert("**")),
        ]

        # Layout 7 col? Melhor 4 colunas e linhas múltiplas; adicionamos uma faixa de funções
        # Grade principal 6 linhas x 4 colunas
        rows = [
            buttons[0:4],
            buttons[4:8],
            buttons[8:12],
            buttons[12:16],
            buttons[16:20],
            buttons[20:24],
            buttons[24:28]
        ]

        for r, row in enumerate(rows):
            for c, (txt, cmd) in enumerate(row):
                style = "TButton"
                if txt in {"+", "-", "*", "/", "%", "//", "^", "**"}:
                    style = "Op.TButton"
                if txt == "=":
                    style = "Accent.TButton"
                b = ttk.Button(grid, text=txt, command=cmd, style=style)
                b.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)
        for i in range(4):
            grid.columnconfigure(i, weight=1)

        # Funções científicas
        funcs = ttk.Frame(self)
        funcs.pack(fill="x", pady=(6, 4))
        for label, token in [("sin", "sin("), ("cos", "cos("), ("tan", "tan("),
                             ("√", "sqrt("), ("log10", "log("), ("ln", "ln("),
                             ("exp", "exp("), ("abs", "abs("), ("π", "pi"), ("e", "e")]:
            btn = ttk.Button(funcs, text=label, command=lambda t=token: self.insert(t))
            btn.pack(side="left", padx=3, pady=3, expand=True, fill="x")

        # Histórico
        hist_frame = ttk.Frame(self)
        hist_frame.pack(fill="both", expand=True, pady=(6, 0))

        ttk.Label(hist_frame, text="Histórico (duplo clique para reutilizar):").pack(anchor="w")
        self.listbox = tk.Listbox(hist_frame, height=8, activestyle="dotbox")
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<Double-1>", self._reuse_history)
        self._apply_theme(self.dark)  # ajustar cores da listbox

        # Rodapé com dicas
        tips = ttk.Label(self, text="Dicas: Enter=resultado • Esc=limpar • Backspace=apagar • Ctrl+C/V=Copiar/Colar • ^=potência")
        tips.pack(anchor="w", pady=(6, 0))

    # --------------- Ações ---------------
    def insert(self, text):
        self.entry.insert("insert", text)

    def clear(self):
        self.var.set("")

    def backspace(self):
        try:
            sel = self.entry.selection_get()
            if sel:
                self.entry.delete("sel.first", "sel.last")
                return
        except tk.TclError:
            pass
        idx = self.entry.index("insert")
        if idx > 0:
            self.entry.delete(idx-1)

    def equals(self, event=None):
        expr = self.var.get()
        if not expr.strip():
            return
        try:
            result = safe_eval(expr)
            # Evitar -0.0 e notação longa
            if isinstance(result, float):
                if abs(result) < 1e-12:
                    result = 0.0
                result_str = f"{result:.12g}"
            else:
                result_str = str(result)
            record = f"{expr} = {result_str}"
            self._add_history(record)
            self.var.set(result_str)
            self.entry.icursor("end")
        except Exception as e:
            messagebox.showerror("Erro", f"{e}")

    def _add_history(self, text):
        self.history.append(text)
        self.listbox.insert("end", text)
        # manter apenas 200 itens
        if len(self.history) > 200:
            self.history.pop(0)
            self.listbox.delete(0)

    def _reuse_history(self, event):
        try:
            idx = self.listbox.curselection()
            if not idx:
                return
            item = self.listbox.get(idx[0])
            # pegar parte antes do " = "
            expr = item.split(" = ")[0]
            self.var.set(expr)
            self.entry.icursor("end")
            self.entry.focus_set()
        except Exception:
            pass

    # Memória
    def mem_clear(self):
        self.memory = 0.0

    def mem_read(self):
        # Inserir valor da memória no cursor
        self.insert(str(self.memory))

    def mem_add(self):
        try:
            v = float(safe_eval(self.var.get()))
            self.memory += v
        except Exception:
            messagebox.showerror("Erro", "Não foi possível somar à memória.")

    def mem_sub(self):
        try:
            v = float(safe_eval(self.var.get()))
            self.memory -= v
        except Exception:
            messagebox.showerror("Erro", "Não foi possível subtrair da memória.")

    # Tema
    def toggle_theme(self):
        self._apply_theme(not self.dark)

    # Teclado
    def _bind_keys(self):
        self.master.bind("<Return>", self.equals)
        self.master.bind("<KP_Enter>", self.equals)
        self.master.bind("<Escape>", lambda e: self.clear())
        self.master.bind("<BackSpace>", lambda e: self.backspace())
        # Copiar/colar
        self.master.bind_all("<Control-c>", self._copy)
        self.master.bind_all("<Control-C>", self._copy)
        self.master.bind_all("<Control-v>", self._paste)
        self.master.bind_all("<Control-V>", self._paste)

    def _copy(self, event=None):
        try:
            self.master.clipboard_clear()
            self.master.clipboard_append(self.var.get())
        except Exception:
            pass

    def _paste(self, event=None):
        try:
            text = self.master.clipboard_get()
            self.insert(text)
        except Exception:
            pass


def main():
    root = tk.Tk()
    app = CalculatorApp(root)
    app.mainloop()

if __name__ == "__main__":
    main()
