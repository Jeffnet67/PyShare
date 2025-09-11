import tkinter as tk
from tkinter import messagebox
import string
import random
import pyperclip

def gerar_senha():
    try:
        comprimento = int(entry_tamanho.get())
        if comprimento < 4:
            raise ValueError("A senha deve ter pelo menos 4 caracteres.")

        caracteres = string.ascii_letters + string.digits + string.punctuation
        senha = ''.join(random.choices(caracteres, k=comprimento))

        entry_resultado.delete(0, tk.END)
        entry_resultado.insert(0, senha)

    except ValueError:
        messagebox.showerror("Erro", "Digite um número válido maior que 3.")

def copiar_para_area_transferencia():
    senha = entry_resultado.get()
    if senha:
        pyperclip.copy(senha)
        messagebox.showinfo("Copiado", "Senha copiada para a área de transferência!")
    else:
        messagebox.showwarning("Atenção", "Gere uma senha antes de copiar.")

# Interface gráfica
janela = tk.Tk()
janela.title("Gerador de Senhas Fortes")
janela.geometry("400x250")
janela.resizable(False, False)

# Título
tk.Label(janela, text="Escolha o tamanho da senha:", font=("Arial", 12)).pack(pady=10)

# Entrada de tamanho
entry_tamanho = tk.Entry(janela, justify='center', font=("Arial", 12))
entry_tamanho.pack()

# Botão gerar
btn_gerar = tk.Button(janela, text="Gerar Senha", command=gerar_senha, font=("Arial", 12))
btn_gerar.pack(pady=10)

# Resultado da senha
entry_resultado = tk.Entry(janela, justify='center', font=("Arial", 14), width=30)
entry_resultado.pack(pady=5)

# Botão copiar
btn_copiar = tk.Button(janela, text="Copiar Senha", command=copiar_para_area_transferencia)
btn_copiar.pack(pady=10)

janela.mainloop()
