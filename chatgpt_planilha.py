"""Aplicativo Tkinter para conversar com o ChatGPT sobre dados de planilhas.

Este módulo cria uma interface gráfica que permite:
1. Informar a chave de API da OpenAI (opcionalmente via variável de ambiente).
2. Carregar arquivos CSV ou Excel para análise.
3. Visualizar um resumo dos dados carregados.
4. Enviar perguntas para o ChatGPT com o contexto da planilha.

Requer as dependências ``pandas`` e ``openai`` instaladas.
"""

from __future__ import annotations

import os
import threading
import tkinter as tk
from dataclasses import dataclass
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

import openai
import pandas as pd


@dataclass
class DatasetContext:
    """Representa informações resumidas do ``DataFrame`` carregado."""

    preview: str
    summary: str
    metadata: str

    def as_prompt_snippet(self) -> str:
        """Concatena os elementos do contexto em um texto único."""

        parts = [self.metadata, "Pré-visualização:", self.preview, "Resumo estatístico:", self.summary]
        return "\n".join(parts)


class ChatGPTPlanilhaApp:
    """Aplicativo principal para interação com o ChatGPT sobre planilhas."""

    def __init__(self, master: tk.Tk) -> None:
        self.master = master
        self.master.title("ChatGPT Analista de Planilhas")
        self.master.geometry("960x640")

        self.dataset: pd.DataFrame | None = None
        self.context: DatasetContext | None = None
        self.conversation_history: list[dict[str, str]] = []

        self.api_key_var = tk.StringVar(value=os.getenv("OPENAI_API_KEY", ""))
        self.model_var = tk.StringVar(value="gpt-3.5-turbo")

        self._build_layout()

    # ------------------------------------------------------------------
    # Construção da interface
    # ------------------------------------------------------------------
    def _build_layout(self) -> None:
        """Define todos os elementos da interface Tkinter."""

        # Área superior com controles gerais
        controls_frame = ttk.Frame(self.master, padding=10)
        controls_frame.pack(fill=tk.X)

        ttk.Label(controls_frame, text="Chave da API:").grid(row=0, column=0, sticky=tk.W)
        api_entry = ttk.Entry(controls_frame, textvariable=self.api_key_var, show="•", width=40)
        api_entry.grid(row=0, column=1, sticky=tk.W, padx=(4, 10))

        ttk.Label(controls_frame, text="Modelo:").grid(row=0, column=2, sticky=tk.W)
        model_combobox = ttk.Combobox(
            controls_frame,
            textvariable=self.model_var,
            values=("gpt-3.5-turbo", "gpt-4-turbo", "gpt-4o-mini"),
            width=18,
            state="readonly",
        )
        model_combobox.grid(row=0, column=3, sticky=tk.W, padx=(4, 10))

        carregar_button = ttk.Button(controls_frame, text="Carregar planilha", command=self.carregar_planilha)
        carregar_button.grid(row=0, column=4, sticky=tk.W)

        controls_frame.columnconfigure(5, weight=1)

        # Área para exibir contexto da planilha
        context_frame = ttk.LabelFrame(self.master, text="Contexto da planilha", padding=10)
        context_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.context_text = ScrolledText(context_frame, height=12)
        self.context_text.pack(fill=tk.BOTH, expand=True)
        self.context_text.insert(tk.END, "Carregue uma planilha para visualizar um resumo aqui.\n")
        self.context_text.configure(state=tk.DISABLED)

        # Área de chat
        chat_frame = ttk.LabelFrame(self.master, text="Conversa com o ChatGPT", padding=10)
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.chat_history_text = ScrolledText(chat_frame, height=12)
        self.chat_history_text.pack(fill=tk.BOTH, expand=True)
        self.chat_history_text.configure(state=tk.DISABLED)

        message_frame = ttk.Frame(chat_frame)
        message_frame.pack(fill=tk.X, pady=(6, 0))

        self.message_var = tk.StringVar()
        message_entry = ttk.Entry(message_frame, textvariable=self.message_var)
        message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        message_entry.bind("<Return>", lambda event: self.enviar_mensagem())

        self.send_button = ttk.Button(message_frame, text="Enviar", command=self.enviar_mensagem)
        self.send_button.pack(side=tk.LEFT, padx=(6, 0))

    # ------------------------------------------------------------------
    # Manipulação de dados e contexto
    # ------------------------------------------------------------------
    def carregar_planilha(self) -> None:
        """Solicita ao usuário um arquivo de planilha e o carrega como ``DataFrame``."""

        caminho = filedialog.askopenfilename(
            title="Selecione um arquivo de planilha",
            filetypes=(
                ("Planilhas Excel", "*.xlsx *.xls"),
                ("Arquivos CSV", "*.csv"),
                ("Todos os arquivos", "*.*"),
            ),
        )

        if not caminho:
            return

        try:
            if caminho.lower().endswith(".csv"):
                df = pd.read_csv(caminho)
            else:
                df = pd.read_excel(caminho)
        except Exception as exc:  # pylint: disable=broad-exception-caught
            messagebox.showerror("Erro ao carregar planilha", f"Não foi possível ler o arquivo:\n{exc}")
            return

        self.dataset = df
        self.context = self._gerar_contexto(df, caminho)
        self._atualizar_contexto_ui()

        # Atualiza a mensagem inicial do sistema com os dados carregados
        contexto_texto = self.context.as_prompt_snippet() if self.context else ""
        self.conversation_history = [
            {
                "role": "system",
                "content": (
                    "Você é um assistente de dados que responde em português. "
                    "Use o contexto da planilha fornecido a seguir para ajudar o usuário em suas análises.\n\n"
                    f"{contexto_texto}"
                ),
            }
        ]

        self._adicionar_chat("Sistema", "Planilha carregada e pronta para análise.")

    def _gerar_contexto(self, df: pd.DataFrame, caminho: str) -> DatasetContext:
        """Cria um ``DatasetContext`` com informações relevantes da planilha."""

        preview = df.head(8).to_markdown(index=False)

        try:
            summary_df = df.describe(include="all", datetime_is_numeric=True).transpose()
            summary = summary_df.to_markdown()
        except Exception:  # pylint: disable=broad-exception-caught
            summary = "Não foi possível gerar resumo estatístico para essa planilha."

        metadata = (
            "Informações gerais:\n"
            f"- Arquivo: {os.path.basename(caminho)}\n"
            f"- Linhas: {len(df)}\n"
            f"- Colunas: {', '.join(df.columns.astype(str).tolist())}"
        )

        return DatasetContext(preview=preview, summary=summary, metadata=metadata)

    def _atualizar_contexto_ui(self) -> None:
        """Exibe o resumo atual do ``DataFrame`` na interface."""

        self.context_text.configure(state=tk.NORMAL)
        self.context_text.delete("1.0", tk.END)

        if not self.context:
            self.context_text.insert(tk.END, "Nenhuma planilha carregada.\n")
        else:
            self.context_text.insert(tk.END, self.context.metadata + "\n\n")
            self.context_text.insert(tk.END, self.context.preview + "\n\n")
            self.context_text.insert(tk.END, self.context.summary + "\n")

        self.context_text.configure(state=tk.DISABLED)

    # ------------------------------------------------------------------
    # Interação com o ChatGPT
    # ------------------------------------------------------------------
    def enviar_mensagem(self) -> None:
        """Lê a mensagem digitada e inicia o envio para a API da OpenAI."""

        mensagem = self.message_var.get().strip()
        if not mensagem:
            return

        self.message_var.set("")
        self._adicionar_chat("Você", mensagem)

        if not self.conversation_history:
            self.conversation_history = [
                {
                    "role": "system",
                    "content": (
                        "Você é um assistente de dados que responde em português. "
                        "Caso não exista planilha carregada, informe ao usuário e oriente-o a carregar uma."
                    ),
                }
            ]

        self.conversation_history.append({"role": "user", "content": mensagem})

        self._bloquear_envio()
        thread = threading.Thread(target=self._consultar_chatgpt, daemon=True)
        thread.start()

    def _consultar_chatgpt(self) -> None:
        """Realiza a chamada à API da OpenAI em uma thread separada."""

        try:
            resposta = self._executar_chamada_openai()
        except Exception as exc:  # pylint: disable=broad-exception-caught
            self.master.after(0, lambda: self._tratar_erro_api(exc))
            return

        self.master.after(0, lambda: self._processar_resposta(resposta))

    def _executar_chamada_openai(self) -> str:
        """Envia ``conversation_history`` para o modelo selecionado e retorna o texto."""

        api_key = (self.api_key_var.get() or os.getenv("OPENAI_API_KEY", "")).strip()
        if not api_key:
            raise RuntimeError(
                "Informe a chave de API no campo apropriado ou defina a variável OPENAI_API_KEY."
            )

        openai.api_key = api_key
        response = openai.ChatCompletion.create(model=self.model_var.get(), messages=self.conversation_history)
        message = response["choices"][0]["message"]["content"].strip()
        return message

    def _processar_resposta(self, resposta: str) -> None:
        """Atualiza a conversa com a resposta recebida da API."""

        self.conversation_history.append({"role": "assistant", "content": resposta})
        self._adicionar_chat("ChatGPT", resposta)
        self._liberar_envio()

    def _tratar_erro_api(self, exc: Exception) -> None:
        """Exibe mensagens de erro amigáveis ao usuário."""

        messagebox.showerror("Erro ao consultar o ChatGPT", str(exc))
        self._liberar_envio()

    def _bloquear_envio(self) -> None:
        """Desabilita o botão de envio enquanto aguarda a resposta da API."""

        self.send_button.configure(state=tk.DISABLED)

    def _liberar_envio(self) -> None:
        """Reabilita o botão de envio."""

        self.send_button.configure(state=tk.NORMAL)

    # ------------------------------------------------------------------
    # Utilidades
    # ------------------------------------------------------------------
    def _adicionar_chat(self, autor: str, mensagem: str) -> None:
        """Mostra uma nova mensagem no histórico de conversa."""

        self.chat_history_text.configure(state=tk.NORMAL)
        self.chat_history_text.insert(tk.END, f"{autor}: {mensagem}\n\n")
        self.chat_history_text.configure(state=tk.DISABLED)
        self.chat_history_text.see(tk.END)


def main() -> None:
    """Ponto de entrada para execução do aplicativo."""

    root = tk.Tk()
    app = ChatGPTPlanilhaApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
