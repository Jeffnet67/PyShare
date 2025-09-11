import tkinter as tk
from tkinter import messagebox
import csv
import os

ARQUIVO_CSV = "contatos.csv"

class AgendaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Agenda de Contatos")
        self.root.geometry("420x400")
        self.contato_selecionado = None

        # Criação de widgets
        tk.Label(root, text="Nome:").pack()
        self.entry_nome = tk.Entry(root, width=40)
        self.entry_nome.pack()

        tk.Label(root, text="Telefone:").pack()
        self.entry_telefone = tk.Entry(root, width=40)
        self.entry_telefone.pack()

        tk.Label(root, text="E-mail:").pack()
        self.entry_email = tk.Entry(root, width=40)
        self.entry_email.pack()

        tk.Button(root, text="Adicionar", command=self.adicionar_contato).pack(pady=5)
        tk.Button(root, text="Buscar", command=self.buscar_contato).pack(pady=5)
        tk.Button(root, text="Editar", command=self.editar_contato).pack(pady=5)
        tk.Button(root, text="Remover", command=self.remover_contato).pack(pady=5)

        # Lista de contatos
        self.lista_contatos = tk.Listbox(root, width=60)
        self.lista_contatos.pack(pady=10)
        self.lista_contatos.bind('<<ListboxSelect>>', self.selecionar_contato)

        self.carregar_contatos()

    def carregar_contatos(self):
        self.lista_contatos.delete(0, tk.END)
        if not os.path.exists(ARQUIVO_CSV):
            return
        with open(ARQUIVO_CSV, newline='', encoding="utf-8") as arquivo:
            leitor = csv.reader(arquivo)
            for linha in leitor:
                if linha:
                    self.lista_contatos.insert(tk.END, f"{linha[0]} | {linha[1]} | {linha[2]}")

    def salvar_contatos(self, contatos):
        with open(ARQUIVO_CSV, 'w', newline='', encoding="utf-8") as arquivo:
            escritor = csv.writer(arquivo)
            escritor.writerows(contatos)

    def adicionar_contato(self):
        nome = self.entry_nome.get().strip()
        telefone = self.entry_telefone.get().strip()
        email = self.entry_email.get().strip()
        if not nome:
            messagebox.showwarning("Erro", "O nome é obrigatório.")
            return
        with open(ARQUIVO_CSV, 'a', newline='', encoding="utf-8") as arquivo:
            writer = csv.writer(arquivo)
            writer.writerow([nome, telefone, email])
        self.limpar_entradas()
        self.carregar_contatos()

    def buscar_contato(self):
        nome = self.entry_nome.get().strip().lower()
        self.lista_contatos.delete(0, tk.END)
        with open(ARQUIVO_CSV, newline='', encoding="utf-8") as arquivo:
            leitor = csv.reader(arquivo)
            for linha in leitor:
                if nome in linha[0].lower():
                    self.lista_contatos.insert(tk.END, f"{linha[0]} | {linha[1]} | {linha[2]}")

    def selecionar_contato(self, evento):
        selecionado = self.lista_contatos.curselection()
        if selecionado:
            valor = self.lista_contatos.get(selecionado[0])
            nome, telefone, email = valor.split(" | ")
            self.entry_nome.delete(0, tk.END)
            self.entry_nome.insert(0, nome)
            self.entry_telefone.delete(0, tk.END)
            self.entry_telefone.insert(0, telefone)
            self.entry_email.delete(0, tk.END)
            self.entry_email.insert(0, email)
            self.contato_selecionado = valor

    def editar_contato(self):
        if not self.contato_selecionado:
            messagebox.showwarning("Aviso", "Selecione um contato para editar.")
            return
        novo_nome = self.entry_nome.get().strip()
        novo_telefone = self.entry_telefone.get().strip()
        novo_email = self.entry_email.get().strip()
        contatos = []
        with open(ARQUIVO_CSV, newline='', encoding="utf-8") as arquivo:
            leitor = csv.reader(arquivo)
            for linha in leitor:
                contato_formatado = f"{linha[0]} | {linha[1]} | {linha[2]}"
                if contato_formatado == self.contato_selecionado:
                    contatos.append([novo_nome, novo_telefone, novo_email])
                else:
                    contatos.append(linha)
        self.salvar_contatos(contatos)
        self.limpar_entradas()
        self.carregar_contatos()

    def remover_contato(self):
        if not self.contato_selecionado:
            messagebox.showwarning("Aviso", "Selecione um contato para remover.")
            return
        contatos = []
        with open(ARQUIVO_CSV, newline='', encoding="utf-8") as arquivo:
            leitor = csv.reader(arquivo)
            for linha in leitor:
                contato_formatado = f"{linha[0]} | {linha[1]} | {linha[2]}"
                if contato_formatado != self.contato_selecionado:
                    contatos.append(linha)
        self.salvar_contatos(contatos)
        self.limpar_entradas()
        self.carregar_contatos()

    def limpar_entradas(self):
        self.entry_nome.delete(0, tk.END)
        self.entry_telefone.delete(0, tk.END)
        self.entry_email.delete(0, tk.END)
        self.contato_selecionado = None

# Iniciar aplicação
if __name__ == "__main__":
    root = tk.Tk()
    app = AgendaApp(root)
    root.mainloop()
