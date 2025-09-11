import tkinter as tk

# Função que mostra a mensagem
def mostrar_mensagem():
    label.config(text="Hello, World!")

# Função que apaga a mensagem
def apagar_mensagem():
    label.config(text="")

# Criar a janela principal
janela = tk.Tk()
janela.title("Primeiro App com Tkinter")
janela.geometry("300x150")

# Criar o rótulo (label) vazio
label = tk.Label(janela, text="", font=("Arial", 14))
label.pack(pady=20)

# Criar o botão que mostra a mensagem
botao_mostrar = tk.Button(janela, text="Show", command=mostrar_mensagem)
botao_mostrar.pack(pady=5)

# Criar o botão que apaga a mensagem
botao_apagar = tk.Button(janela, text="Erase", command=apagar_mensagem)
botao_apagar.pack(pady=5)

# Iniciar o loop da interface
janela.mainloop()
