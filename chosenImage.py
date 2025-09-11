import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from pathlib import Path
import os
import random
import shutil


class AppEscolhaImagens:
    def __init__(self, master):
        self.master = master
        self.master.title("Escolher 3 Imagens Aleatórias")
        self.master.geometry("850x500")

        # Caminho da pasta Downloads e destino
        self.pasta_downloads = Path.home() / "Downloads"
        self.pasta_destino = self.pasta_downloads / "ChosenImages"

        # Lista de imagens e escolhidas
        self.imagens = []
        self.escolhidas = []

        # Frame de controle
        frame_controles = tk.Frame(master)
        frame_controles.pack(pady=10)

        self.btn_escolher = tk.Button(frame_controles, text="Escolher 3 Aleatórias", command=self.escolher_imagens)
        self.btn_escolher.pack(side=tk.LEFT, padx=5)

        self.btn_salvar = tk.Button(frame_controles, text="Salvar Escolhidas", command=self.salvar_imagens, state=tk.DISABLED)
        self.btn_salvar.pack(side=tk.LEFT, padx=5)

        # Frame para imagens
        self.frame_imagens = tk.Frame(master)
        self.frame_imagens.pack(pady=10)

        self.labels = []
        for i in range(3):
            lbl = tk.Label(self.frame_imagens, text=f"Imagem {i+1}", width=200, height=200, bg="#ddd", relief=tk.SOLID)
            lbl.grid(row=0, column=i, padx=10)
            self.labels.append(lbl)

        # Carrega imagens ao iniciar
        self.carregar_imagens()

    def carregar_imagens(self):
        """Busca apenas imagens na pasta Downloads"""
        self.imagens = []
        if not self.pasta_downloads.exists():
            messagebox.showerror("Erro", f"A pasta {self.pasta_downloads} não foi encontrada!")
            return

        for arquivo in os.listdir(self.pasta_downloads):
            if arquivo.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp")):
                self.imagens.append(os.path.join(self.pasta_downloads, arquivo))

        if len(self.imagens) < 3:
            messagebox.showwarning("Aviso", f"Não há imagens suficientes na pasta {self.pasta_downloads}!")
        else:
            messagebox.showinfo("Sucesso", f"{len(self.imagens)} imagens encontradas em {self.pasta_downloads}!")

    def escolher_imagens(self):
        """Escolhe 3 imagens aleatórias"""
        if len(self.imagens) < 3:
            messagebox.showwarning("Aviso", "Não há imagens suficientes em Downloads!")
            return

        self.escolhidas = random.sample(self.imagens, 3)
        for i, img_path in enumerate(self.escolhidas):
            img = Image.open(img_path)
            img.thumbnail((200, 200))
            img_tk = ImageTk.PhotoImage(img)
            self.labels[i].config(image=img_tk, text="")
            self.labels[i].image = img_tk

        self.btn_salvar.config(state=tk.NORMAL)

    def salvar_imagens(self):
        """Salva as imagens escolhidas na pasta ChosenImages"""
        if not self.escolhidas:
            messagebox.showwarning("Aviso", "Nenhuma imagem escolhida!")
            return

        if not self.pasta_destino.exists():
            self.pasta_destino.mkdir(parents=True)

        try:
            for img_path in self.escolhidas:
                nome_arquivo = os.path.basename(img_path)
                destino = self.pasta_destino / nome_arquivo
                shutil.copy(img_path, destino)
            messagebox.showinfo("Sucesso", f"3 imagens salvas em:\n{self.pasta_destino}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar imagens:\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AppEscolhaImagens(root)
    root.mainloop()
