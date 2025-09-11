import tkinter as tk
import random

def jogar_dado():
    numero = random.randint(1, 6)  # número aleatório de 1 a 6
    label_resultado.config(text=str(numero))

# Janela principal
janela = tk.Tk()
janela.title("Dado Randômico")
janela.geometry("300x200")

# Título
label_titulo = tk.Label(janela, text="Jogue o Dado!", font=("Arial", 16))
label_titulo.pack(pady=10)

# Resultado
label_resultado = tk.Label(janela, text="0", font=("Arial", 50))
label_resultado.pack(pady=10)

# Botão
botao_jogar = tk.Button(janela, text="Jogar", command=jogar_dado, font=("Arial", 14))
botao_jogar.pack(pady=10)

janela.mainloop()
