import tkinter as tk
from tkinter import messagebox
import random

palavras = [
    "banana", "computador", "python", "elefante", "girassol",
    "cachorro", "teclado", "janela", "internet", "guitarra"
]

class JogoDaForca:
    def __init__(self, root):
        self.root = root
        self.root.title("Jogo da Forca")
        self.root.geometry("450x520")
        self.root.resizable(False, False)
        self.criar_interface()
        self.iniciar_novo_jogo()

    def criar_interface(self):
        # Canvas para desenhar a forca
        self.canvas = tk.Canvas(self.root, width=200, height=250, bg="white")
        self.canvas.pack(pady=5)

        # Palavra oculta
        self.label_palavra = tk.Label(self.root, font=("Courier", 20))
        self.label_palavra.pack(pady=10)

        # Entrada de letra
        self.label_info = tk.Label(self.root, text="Digite uma letra:")
        self.label_info.pack()

        self.entry_letra = tk.Entry(self.root, font=("Arial", 14), justify='center', width=3)
        self.entry_letra.pack()

        self.btn_tentar = tk.Button(self.root, text="Tentar", command=self.tentar_letra)
        self.btn_tentar.pack(pady=10)

        # Informações
        self.label_erros = tk.Label(self.root, fg="red")
        self.label_erros.pack()

        self.label_tentativas = tk.Label(self.root)
        self.label_tentativas.pack()

        # Botão para jogar novamente (só aparece depois)
        self.btn_reiniciar = tk.Button(self.root, text="Novamente", command=self.iniciar_novo_jogo)

    def iniciar_novo_jogo(self):
        self.palavra = random.choice(palavras).lower()
        self.palavra_oculta = ["_"] * len(self.palavra)
        self.letras_erradas = []
        self.tentativas = 6

        self.label_palavra.config(text=" ".join(self.palavra_oculta))
        self.label_erros.config(text="Letras erradas: ")
        self.label_tentativas.config(text=f"Tentativas restantes: {self.tentativas}")
        self.entry_letra.delete(0, tk.END)
        self.entry_letra.config(state='normal')
        self.btn_tentar.config(state='normal')
        self.canvas.delete("all")
        self.desenhar_base()
        self.btn_reiniciar.pack_forget()  # Esconde botão

    def tentar_letra(self):
        letra = self.entry_letra.get().lower()
        self.entry_letra.delete(0, tk.END)

        if not letra.isalpha() or len(letra) != 1:
            messagebox.showwarning("Aviso", "Digite apenas uma letra.")
            return

        if letra in self.palavra:
            for i in range(len(self.palavra)):
                if self.palavra[i] == letra:
                    self.palavra_oculta[i] = letra
        else:
            if letra not in self.letras_erradas:
                self.letras_erradas.append(letra)
                self.tentativas -= 1
                self.atualizar_desenho()

        self.label_palavra.config(text=" ".join(self.palavra_oculta))
        self.label_erros.config(text=f"Letras erradas: {', '.join(self.letras_erradas)}")
        self.label_tentativas.config(text=f"Tentativas restantes: {self.tentativas}")

        if "_" not in self.palavra_oculta:
            messagebox.showinfo("Vitória", f"Parabéns! Você acertou: {self.palavra}")
            self.encerrar_jogo()
        elif self.tentativas == 0:
            messagebox.showerror("Derrota", f"Você perdeu! A palavra era: {self.palavra}")
            self.encerrar_jogo()

    def encerrar_jogo(self):
        self.entry_letra.config(state='disabled')
        self.btn_tentar.config(state='disabled')
        self.btn_reiniciar.pack(pady=15)  # Agora aparece

    def desenhar_base(self):
        self.canvas.create_line(20, 230, 180, 230, width=4)  # base
        self.canvas.create_line(50, 230, 50, 30, width=4)     # poste
        self.canvas.create_line(50, 30, 130, 30, width=4)     # viga
        self.canvas.create_line(130, 30, 130, 60, width=4)    # corda

    def atualizar_desenho(self):
        partes = 6 - self.tentativas
        if partes >= 1:
            self.canvas.create_oval(110, 60, 150, 100, width=2)       # cabeça
        if partes >= 2:
            self.canvas.create_line(130, 100, 130, 160, width=2)      # tronco
        if partes >= 3:
            self.canvas.create_line(130, 110, 110, 140, width=2)      # braço esquerdo
        if partes >= 4:
            self.canvas.create_line(130, 110, 150, 140, width=2)      # braço direito
        if partes >= 5:
            self.canvas.create_line(130, 160, 110, 200, width=2)      # perna esquerda
        if partes >= 6:
            self.canvas.create_line(130, 160, 150, 200, width=2)      # perna direita

# Rodar o jogo
if __name__ == "__main__":
    root = tk.Tk()
    app = JogoDaForca(root)
    root.mainloop()
