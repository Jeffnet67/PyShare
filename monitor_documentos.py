#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Backup de mão única (one-way) com interface gráfica (Tkinter) usando watchdog.
- Monitora PASTA_ORIGEM e copia/atualiza para PASTA_DESTINO.
- Nunca remove nada do destino.
- Sincronização inicial sob demanda.
- Start/Stop do monitoramento.
- Log em tempo real na UI, com salvamento opcional.

Dependências:
    pip install watchdog

Compatível com Python 3.10+.

Empacotamento (resumo):
    # Requisitos mínimos
    pip install watchdog
    # Rodar
    python3 backup_monitor_gui.py

Dica AppImage (Linux): use PyInstaller
    pyinstaller -F -w --name "BackupMonitor" backup_monitor_gui.py
    # Depois, empacote o binário gerado em AppImage com ferramentas como appimagetool.
"""
from __future__ import annotations

import os
import sys
import time
import json
import shutil
import threading
from pathlib import Path
from queue import Queue, Empty

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler, FileSystemEvent
except Exception as e:
    print("Erro: watchdog não encontrado. Instale com: pip install watchdog")
    raise

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# ---------------- Configurações padrão ----------------
DEFAULT_ORIGEM = Path("/~/Documentos").resolve()
DEFAULT_DESTINO = Path("/~/Backup_Documentos").resolve()
CONFIG_DIR = Path.home()/".config"/"backup_monitor_gui"
CONFIG_FILE = CONFIG_DIR/"settings.json"

# ---------------- Utilidades de backup ----------------
class BackupCore:
    def __init__(self, origem: Path, destino: Path, log_cb):
        self.PASTA_ORIGEM = origem
        self.PASTA_DESTINO = destino
        self._observer: Observer | None = None
        self._running = False
        self._lock = threading.RLock()
        self.log = log_cb  # callable(str)

    # ---- helpers ----
    def destino_de(self, src: Path) -> Path:
        rel = src.resolve().relative_to(self.PASTA_ORIGEM)
        return self.PASTA_DESTINO / rel

    def garantir_montagem_destino(self) -> bool:
        try:
            self.PASTA_DESTINO.mkdir(parents=True, exist_ok=True)
            if not os.access(self.PASTA_DESTINO, os.W_OK):
                self.log(f"❌ Sem permissão de escrita em: {self.PASTA_DESTINO}")
                return False
            return True
        except Exception as e:
            self.log(f"❌ Erro ao acessar destino: {e}")
            return False

    def copiar_arquivo(self, src: Path):
        try:
            if not src.is_file():
                return
            dst = self.destino_de(src)
            dst.parent.mkdir(parents=True, exist_ok=True)
            s_stat = src.stat()
            d_stat = dst.stat() if dst.exists() else None
            needs_copy = (
                (not dst.exists()) or
                (d_stat and (s_stat.st_mtime > d_stat.st_mtime + 1e-6 or s_stat.st_size != d_stat.st_size))
            )
            if needs_copy:
                shutil.copy2(src, dst)
                self.log(f"📄 Copiado/atualizado: {src.relative_to(self.PASTA_ORIGEM)}")
        except Exception as e:
            self.log(f"Erro ao copiar arquivo '{src}': {e}")

    def criar_pasta(self, src: Path):
        try:
            dst = self.destino_de(src)
            dst.mkdir(parents=True, exist_ok=True)
            self.log(f"📁 Pasta garantida: {src.relative_to(self.PASTA_ORIGEM)}")
        except Exception as e:
            self.log(f"Erro ao criar pasta '{src}': {e}")

    def sync_inicial(self):
        if not self.PASTA_ORIGEM.exists():
            self.log(f"❌ Pasta de origem não existe: {self.PASTA_ORIGEM}")
            return
        if not self.garantir_montagem_destino():
            return
        self.log("🔁 Sincronização inicial (somente adiciona/atualiza)...")
        for root, dirs, files in os.walk(self.PASTA_ORIGEM):
            root_path = Path(root)
            rel_dir = root_path.relative_to(self.PASTA_ORIGEM)
            (self.PASTA_DESTINO / rel_dir).mkdir(parents=True, exist_ok=True)
            for f in files:
                self.copiar_arquivo(root_path / f)
        self.log("✅ Sincronização inicial concluída.")

    # ---- watchdog ----
    def start(self):
        with self._lock:
            if self._running:
                return
            if not self.PASTA_ORIGEM.exists():
                self.log(f"❌ Pasta de origem não existe: {self.PASTA_ORIGEM}")
                return
            if not self.garantir_montagem_destino():
                return
            handler = self._make_handler()
            self._observer = Observer()
            self._observer.schedule(handler, str(self.PASTA_ORIGEM), recursive=True)
            self._observer.start()
            self._running = True
            self.log(f"👀 Monitorando '{self.PASTA_ORIGEM}' -> '{self.PASTA_DESTINO}' (sem deleções no destino).")

    def stop(self):
        with self._lock:
            if self._observer is not None:
                self._observer.stop()
                self._observer.join(timeout=5)
                self._observer = None
            self._running = False
            self.log("🛑 Monitoramento parado.")

    def is_running(self) -> bool:
        return self._running

    def _make_handler(self):
        core = self
        class OneWayBackupHandler(FileSystemEventHandler):
            def on_created(self, event: FileSystemEvent):
                src = Path(event.src_path)
                if event.is_directory:
                    core.criar_pasta(src)
                else:
                    time.sleep(0.1)
                    core.copiar_arquivo(src)

            def on_modified(self, event: FileSystemEvent):
                if event.is_directory:
                    return
                src = Path(event.src_path)
                time.sleep(0.1)
                core.copiar_arquivo(src)

            def on_moved(self, event):
                dst_path = Path(event.dest_path)
                if event.is_directory:
                    core.criar_pasta(dst_path)
                else:
                    time.sleep(0.1)
                    core.copiar_arquivo(dst_path)

            def on_deleted(self, event):
                # Nunca removemos no destino
                pass
        return OneWayBackupHandler()

# ---------------- Interface Gráfica ----------------
class BackupGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Backup Monitor – One-way")
        self.geometry("880x560")
        self.minsize(780, 500)

        self.queue: Queue[str] = Queue()
        self.core = BackupCore(DEFAULT_ORIGEM, DEFAULT_DESTINO, self._log)

        # Estado
        self.var_origem = tk.StringVar(value=str(DEFAULT_ORIGEM))
        self.var_destino = tk.StringVar(value=str(DEFAULT_DESTINO))
        self.var_status = tk.StringVar(value="Pronto.")

        self._load_settings()
        self._build_ui()
        self._poll_queue()

        # Ctrl+S salva log
        self.bind_all("<Control-s>", lambda e: self._save_log())
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ---- Persistência ----
    def _load_settings(self):
        try:
            if CONFIG_FILE.exists():
                data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
                self.var_origem.set(data.get("origem", self.var_origem.get()))
                self.var_destino.set(data.get("destino", self.var_destino.get()))
        except Exception:
            pass

    def _save_settings(self):
        try:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            CONFIG_FILE.write_text(json.dumps({
                "origem": self.var_origem.get(),
                "destino": self.var_destino.get(),
            }, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            messagebox.showwarning("Config", f"Não foi possível salvar configurações: {e}")

    # ---- UI ----
    def _build_ui(self):
        pad = {"padx": 8, "pady": 6}

        frm_top = ttk.Frame(self)
        frm_top.pack(fill=tk.X, **pad)

        # Origem
        ttk.Label(frm_top, text="Origem:").grid(row=0, column=0, sticky=tk.W)
        ent_origem = ttk.Entry(frm_top, textvariable=self.var_origem)
        ent_origem.grid(row=0, column=1, sticky=tk.EW, padx=(6, 6))
        btn_origem = ttk.Button(frm_top, text="Selecionar…", command=self._escolher_origem)
        btn_origem.grid(row=0, column=2, sticky=tk.W)

        # Destino
        ttk.Label(frm_top, text="Destino:").grid(row=1, column=0, sticky=tk.W)
        ent_dest = ttk.Entry(frm_top, textvariable=self.var_destino)
        ent_dest.grid(row=1, column=1, sticky=tk.EW, padx=(6, 6))
        btn_dest = ttk.Button(frm_top, text="Selecionar…", command=self._escolher_destino)
        btn_dest.grid(row=1, column=2, sticky=tk.W)

        frm_top.columnconfigure(1, weight=1)

        # Ações
        frm_actions = ttk.Frame(self)
        frm_actions.pack(fill=tk.X, **pad)
        self.btn_sync = ttk.Button(frm_actions, text="Sincronizar agora", command=self._sync_async)
        self.btn_start = ttk.Button(frm_actions, text="Iniciar monitoramento", command=self._start)
        self.btn_stop = ttk.Button(frm_actions, text="Parar", command=self._stop, state=tk.DISABLED)
        self.btn_clear = ttk.Button(frm_actions, text="Limpar log", command=self._clear_log)
        self.btn_save = ttk.Button(frm_actions, text="Salvar log", command=self._save_log)
        self.btn_open_dest = ttk.Button(frm_actions, text="Abrir destino", command=self._abrir_destino)

        for i, w in enumerate([self.btn_sync, self.btn_start, self.btn_stop, self.btn_clear, self.btn_save, self.btn_open_dest]):
            w.grid(row=0, column=i, padx=(0 if i == 0 else 6, 0))

        # Log
        frm_log = ttk.Frame(self)
        frm_log.pack(fill=tk.BOTH, expand=True, **pad)
        self.txt = tk.Text(frm_log, wrap=tk.NONE, height=18)
        self.txt.configure(state=tk.DISABLED)
        yscroll = ttk.Scrollbar(frm_log, orient=tk.VERTICAL, command=self.txt.yview)
        xscroll = ttk.Scrollbar(frm_log, orient=tk.HORIZONTAL, command=self.txt.xview)
        self.txt.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)

        self.txt.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        frm_log.rowconfigure(0, weight=1)
        frm_log.columnconfigure(0, weight=1)

        # Status bar
        frm_status = ttk.Frame(self)
        frm_status.pack(fill=tk.X)
        ttk.Label(frm_status, textvariable=self.var_status, anchor=tk.W).pack(fill=tk.X, padx=8, pady=4)

    # ---- Handlers ----
    def _escolher_origem(self):
        path = filedialog.askdirectory(title="Escolher pasta de origem")
        if path:
            self.var_origem.set(path)
            self._save_settings()

    def _escolher_destino(self):
        path = filedialog.askdirectory(title="Escolher pasta de destino")
        if path:
            self.var_destino.set(path)
            self._save_settings()

    def _append_log(self, text: str):
        self.txt.configure(state=tk.NORMAL)
        self.txt.insert(tk.END, text + "\n")
        self.txt.see(tk.END)
        self.txt.configure(state=tk.DISABLED)

    def _log(self, text: str):
        # Recebe logs do núcleo (threads de watchdog)
        self.queue.put(text)

    def _poll_queue(self):
        try:
            while True:
                msg = self.queue.get_nowait()
                self._append_log(msg)
                self.var_status.set(msg)
        except Empty:
            pass
        self.after(100, self._poll_queue)

    def _sync_async(self):
        self._disable_actions(True)
        def run():
            try:
                self._update_core_paths()
                self.core.sync_inicial()
            finally:
                self._disable_actions(False)
        threading.Thread(target=run, daemon=True).start()

    def _start(self):
        self._update_core_paths()
        self.core.start()
        self.btn_start.configure(state=tk.DISABLED)
        self.btn_stop.configure(state=tk.NORMAL)

    def _stop(self):
        self.core.stop()
        self.btn_start.configure(state=tk.NORMAL)
        self.btn_stop.configure(state=tk.DISABLED)

    def _disable_actions(self, busy: bool):
        widgets = [self.btn_sync, self.btn_start, self.btn_stop, self.btn_clear, self.btn_save, self.btn_open_dest]
        for w in widgets:
            w.configure(state=tk.DISABLED if busy else (tk.DISABLED if (w is self.btn_stop and not self.core.is_running()) else tk.NORMAL))
        self.var_status.set("Processando…" if busy else "Pronto.")

    def _clear_log(self):
        self.txt.configure(state=tk.NORMAL)
        self.txt.delete("1.0", tk.END)
        self.txt.configure(state=tk.DISABLED)

    def _save_log(self):
        path = filedialog.asksaveasfilename(defaultextension=".log", filetypes=[("Arquivos de log", "*.log"), ("Texto", "*.txt"), ("Todos", "*.*")])
        if not path:
            return
        try:
            content = self.txt.get("1.0", tk.END)
            Path(path).write_text(content, encoding="utf-8")
            self.var_status.set(f"Log salvo em: {path}")
        except Exception as e:
            messagebox.showerror("Salvar log", f"Erro ao salvar log: {e}")

    def _abrir_destino(self):
        dest = Path(self.var_destino.get())
        try:
            if sys.platform.startswith("linux"):
                os.system(f'xdg-open "{dest}"')
            elif sys.platform == "win32":
                os.startfile(str(dest))  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                os.system(f'open "{dest}"')
        except Exception as e:
            messagebox.showwarning("Abrir destino", f"Não foi possível abrir: {e}")

    def _update_core_paths(self):
        self.core.PASTA_ORIGEM = Path(self.var_origem.get()).resolve()
        self.core.PASTA_DESTINO = Path(self.var_destino.get()).resolve()
        # guarda
        self._save_settings()

    def _on_close(self):
        try:
            if self.core.is_running():
                self.core.stop()
        finally:
            self.destroy()


def main():
    app = BackupGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
