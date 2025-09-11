#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyShare LAN – GUI para enviar/receber ARQUIVOS e PASTAS na rede local (Linux Mint)

• Enviar: seleciona arquivos e/ou pastas (pastas são zipadas automaticamente, incluindo a raiz)
• Receber: servidor HTTP embutido com página web para upload (PC/celular)
• Descoberta de rede: varredura /24, identifica receptores PyShare na porta alvo
• Segurança: PIN opcional para upload, sanitização de nomes, prevenção de path traversal
• Qualidade de UX: progresso em MB/GB, taxa (MB/s) e ETA (tempo restante)

Autor: Você | Licença: MIT
"""

from __future__ import annotations

import os
import re
import sys
import time
import math
import queue
import shutil
import socket
import zipfile
import urllib.parse
import http.client
import tempfile
import threading
import subprocess
import ipaddress
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# =========================
# Helpers (formatação)
# =========================

def format_bytes(n: float) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while n >= 1024 and i < len(units) - 1:
        n /= 1024.0
        i += 1
    return f"{n:.2f} {units[i]}"


def format_rate(bps: float) -> str:
    return f"{format_bytes(bps)}/s"


def format_eta(seconds: float | None) -> str:
    if seconds is None or math.isinf(seconds) or seconds < 0:
        return "--:--"
    m, s = divmod(int(seconds + 0.5), 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


# =========================
# Utilidades de rede
# =========================

def get_local_ip() -> str:
    """Obtém o IP local pela rota padrão; fallback para métodos clássicos."""
    try:
        out = subprocess.check_output(["ip", "route", "get", "1.1.1.1"], text=True)
        m = re.search(r"src\s+(\d+\.\d+\.\d+\.\d+)", out)
        if m:
            return m.group(1)
    except Exception:
        pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        pass
    try:
        hostname = socket.gethostname()
        ip = socket.gethostbyname(hostname)
        if ip.startswith("127."):
            ips = socket.gethostbyname_ex(hostname)[2]
            for cand in ips:
                if not cand.startswith("127."):
                    return cand
        return ip
    except Exception:
        return "127.0.0.1"


def guess_network_cidr(local_ip: str) -> ipaddress.IPv4Network:
    try:
        return ipaddress.ip_network(local_ip + "/24", strict=False)
    except Exception:
        return ipaddress.ip_network("127.0.0.0/24", strict=False)


def is_port_open(ip: str, port: int, timeout: float = 0.3) -> bool:
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return True
    except Exception:
        return False


# =========================
# Servidor de Recepção
# =========================

HTML_INDEX = """<!doctype html>
<html lang=\"pt-br\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>PyShare Receiver</title>
  <style>
    body { font-family: system-ui, Arial, sans-serif; margin: 2rem; }
    .card { border: 1px solid #ddd; border-radius: 12px; padding: 16px; max-width: 720px; }
    .row { margin: 8px 0; }
    #log { white-space: pre-wrap; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; background: #f7f7f7; padding: 8px; border-radius: 8px; height: 220px; overflow:auto; }
    input[type=file] { padding: 8px; }
    button { padding: 10px 16px; border: 1px solid #ccc; border-radius: 10px; cursor: pointer; }
    progress { width: 100%; height: 16px; }
  </style>
</head>
<body>
  <div class=\"card\">
    <h2>PyShare – Recepção de Arquivos</h2>
    <div class=\"row\">Selecione arquivos ou uma <b>pasta</b> (navegadores compatíveis) para enviar para este computador.</div>
    <div class=\"row\">
      <input type=\"file\" id=\"fileInput\" multiple webkitdirectory directory />
    </div>
    <div class=\"row\"><button id=\"btnSend\">Enviar</button></div>
    <div class=\"row\"><progress id=\"prog\" value=\"0\" max=\"100\"></progress></div>
    <div class=\"row\"><div id=\"log\"></div></div>
  </div>
<script>
  const token = "__TOKEN__"; // substituído pelo servidor se houver PIN
  function log(msg){ const el = document.getElementById('log'); el.textContent += msg + "\n"; el.scrollTop = el.scrollHeight; }
  async function sendFile(file){
    return new Promise(async (resolve, reject) => {
      try {
        const fname = file.webkitRelativePath || file.name;
        const url = `/upload?name=${encodeURIComponent(fname)}${token ? `&token=${encodeURIComponent(token)}` : ''}`;
        const resp = await fetch(url, { method: 'PUT', headers: { 'Content-Length': file.size }, body: file });
        if(!resp.ok){ throw new Error(`HTTP ${resp.status}`); }
        resolve();
      } catch(e){ reject(e); }
    });
  }
  document.getElementById('btnSend').addEventListener('click', async () => {
    const files = document.getElementById('fileInput').files;
    if(!files || files.length === 0){ log('Selecione ao menos um arquivo.'); return; }
    let sent = 0; const total = Array.from(files).reduce((s,f)=>s+f.size,0);
    document.getElementById('prog').value = 0;
    for (const f of files){
      log(`Enviando: ${f.name} (${f.size} bytes)`);
      try{
        await sendFile(f);
        log(`OK: ${f.name}`);
        sent += f.size;
        document.getElementById('prog').value = Math.round(100 * sent / total);
      }catch(e){
        log(`FALHA: ${f.name} :: ${e}`);
      }
    }
    log('Concluído.');
  });
</script>
</body>
</html>
"""


def sanitize_filename(name: str) -> str:
    # Normaliza e remove diretórios
    name = name.replace("\\", "/").split("/")[-1]
    name = re.sub(r"[^A-Za-z0-9._\- ]+", "_", name)
    return name or "arquivo"


class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True


class UploadHandler(BaseHTTPRequestHandler):
    server_version = "PyShareHTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stdout.write("[HTTP] " + fmt % args + "\n")

    def _send(self, code=200, ctype="text/plain; charset=utf-8", body: bytes = b""):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/hello":
            self._send(200, "text/plain; charset=utf-8", b"OK")
            return
        if parsed.path == "/":
            token = getattr(self.server, "token", "") or ""
            html = HTML_INDEX.replace("__TOKEN__", token)
            self._send(200, "text/html; charset=utf-8", html.encode("utf-8"))
            return
        self._send(404, body=b"Not found")

    def do_PUT(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path != "/upload":
            self._send(404, body=b"Not found")
            return

        params = urllib.parse.parse_qs(parsed.query or "")
        raw_name = (params.get("name") or [""])[0]
        name = sanitize_filename(raw_name)
        token_q = (params.get("token") or [""])[0]
        token_sv = getattr(self.server, "token", "") or ""
        if token_sv and token_q != token_sv:
            self._send(401, body=b"Unauthorized")
            return

        length = int(self.headers.get('Content-Length', '0'))
        if length <= 0:
            self._send(400, body=b"Missing Content-Length or empty body")
            return

        dest_dir = getattr(self.server, "dest_dir", os.getcwd())
        os.makedirs(dest_dir, exist_ok=True)
        # Se veio webkitRelativePath, recria hierarquia em subpastas
        dest_path = os.path.join(dest_dir, raw_name) if "/" in raw_name or "\\" in raw_name else os.path.join(dest_dir, name)
        dest_dir_for_file = os.path.dirname(dest_path)
        os.makedirs(dest_dir_for_file, exist_ok=True)

        app_log = getattr(self.server, 'app_log', None)

        start_t = time.time()
        last_log_t = start_t
        recvd = 0
        tmp_fd, tmp_path = tempfile.mkstemp(prefix="pyshare_", dir=dest_dir_for_file)
        try:
            with os.fdopen(tmp_fd, "wb") as f:
                remaining = length
                while remaining > 0:
                    chunk = self.rfile.read(min(64 * 1024, remaining))
                    if not chunk:
                        break
                    f.write(chunk)
                    blen = len(chunk)
                    remaining -= blen
                    recvd += blen

                    now = time.time()
                    if app_log and (now - last_log_t) >= 0.5:
                        elapsed = now - start_t
                        avg_rate = recvd / max(1e-6, elapsed)
                        eta = (length - recvd) / avg_rate if avg_rate > 0 else None
                        pct = 100.0 * recvd / max(1, length)
                        app_log(
                            f"RX {name}: {format_bytes(recvd)} / {format_bytes(length)} ({pct:.1f}%) | "
                            f"Vel.: {format_rate(avg_rate)} | ETA: {format_eta(eta)}"
                        )
                        last_log_t = now

            # move para o destino final
            if os.path.exists(dest_path):
                try:
                    os.remove(dest_path)
                except Exception:
                    pass
            os.replace(tmp_path, dest_path)
        except Exception as e:
            try:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except Exception:
                pass
            self._send(500, body=f"Write error: {e}".encode("utf-8"))
            return

        # Auto-extrair .zip, se configurado
        auto_extract = bool(getattr(self.server, "auto_extract", False))
        keep_zip = bool(getattr(self.server, "keep_zip", True))
        extract_to_subdir = bool(getattr(self.server, "extract_to_subdir", True))
        if auto_extract and dest_path.lower().endswith('.zip'):
            try:
                target_dir = dest_dir_for_file
                if extract_to_subdir:
                    base = os.path.splitext(os.path.basename(dest_path))[0]
                    target_dir = os.path.join(dest_dir_for_file, base)
                    os.makedirs(target_dir, exist_ok=True)
                with zipfile.ZipFile(dest_path, 'r') as zf:
                    zf.extractall(target_dir)
                if not keep_zip:
                    os.remove(dest_path)
            except Exception as e:
                self._send(500, body=f"Zip extract error: {e}".encode("utf-8"))
                return

        # log final consolidado
        if app_log:
            elapsed = max(1e-6, time.time() - start_t)
            avg_rate = recvd / elapsed
            app_log(
                f"RX {name}: concluído — {format_bytes(recvd)} em {format_eta(elapsed)} (média {format_rate(avg_rate)})"
            )

        self._send(200, body=b"OK")


# =========================
# Cliente de Envio
# =========================

def send_file_http_put(file_path: str, host: str, port: int, token: str = "",
                       progress_cb=None, timeout: float = 5.0) -> tuple[bool, str]:
    file_size = os.path.getsize(file_path)
    file_name = os.path.basename(file_path)
    name_q = urllib.parse.quote(file_name)
    token_q = f"&token={urllib.parse.quote(token)}" if token else ""
    url_path = f"/upload?name={name_q}{token_q}"

    conn = None
    try:
        conn = http.client.HTTPConnection(host, port, timeout=timeout)
        conn.putrequest("PUT", url_path)
        conn.putheader("Content-Length", str(file_size))
        conn.endheaders()
        sent = 0
        with open(file_path, "rb") as f:
            while True:
                chunk = f.read(64 * 1024)
                if not chunk:
                    break
                conn.send(chunk)
                sent += len(chunk)
                if progress_cb:
                    try:
                        progress_cb(sent, file_size)
                    except Exception:
                        pass
        resp = conn.getresponse()
        data = resp.read()
        if resp.status != 200:
            return False, f"HTTP {resp.status}: {data.decode(errors='ignore')}"
        return True, "OK"
    except Exception as e:
        return False, str(e)
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass


def zip_directory(dir_path: str) -> str:
    """Compacta uma pasta em .zip (inclui a raiz) e retorna o caminho do .zip."""
    dir_path = os.path.abspath(dir_path)
    top = os.path.basename(dir_path.rstrip(os.sep))
    tmp_dir = tempfile.mkdtemp(prefix="pyshare_zip_")
    zip_base = os.path.join(tmp_dir, top)
    parent = os.path.dirname(dir_path)
    zip_path = shutil.make_archive(zip_base, 'zip', root_dir=parent, base_dir=top)
    return zip_path


# =========================
# GUI Tkinter
# =========================

class PyShareApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PyShare LAN – Enviar/Receber na Rede Local")
        self.geometry("980x720")
        self.minsize(900, 640)

        self.style = ttk.Style(self)
        try:
            self.style.theme_use('clam')
        except Exception:
            pass

        nb = ttk.Notebook(self)
        nb.pack(fill=tk.BOTH, expand=True)

        self.tab_send = ttk.Frame(nb)
        self.tab_recv = ttk.Frame(nb)
        nb.add(self.tab_send, text="Enviar")
        nb.add(self.tab_recv, text="Receber")

        self._build_send_tab()
        self._build_recv_tab()

        self.server_thread = None
        self.httpd = None
        self.stop_event = threading.Event()

        # log queue
        self.log_q = queue.Queue()
        self.after(120, self._drain_logs)

    # --------- Logging ---------
    def log(self, msg: str):
        ts = time.strftime("%H:%M:%S")
        self.log_q.put(f"[{ts}] {msg}")

    def _drain_logs(self):
        try:
            while True:
                msg = self.log_q.get_nowait()
                self.txt_log.configure(state='normal')
                self.txt_log.insert('end', msg + "\n")
                self.txt_log.see('end')
                self.txt_log.configure(state='disabled')
        except queue.Empty:
            pass
        self.after(180, self._drain_logs)

    # --------- Tab Receber ---------
    def _build_recv_tab(self):
        frm = ttk.Frame(self.tab_recv, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        # Destino
        ttk.Label(frm, text="Pasta de destino dos arquivos recebidos:").grid(row=0, column=0, sticky='w')
        self.var_dest = tk.StringVar(value=os.path.expanduser("~/Downloads/PyShare"))
        ttk.Entry(frm, textvariable=self.var_dest, width=68).grid(row=1, column=0, sticky='we', padx=(0,8))
        ttk.Button(frm, text="Escolher…", command=self._choose_dest).grid(row=1, column=1, sticky='w')

        # Porta + PIN
        ttk.Label(frm, text="Porta do servidor:").grid(row=2, column=0, sticky='w', pady=(12,0))
        self.var_port = tk.IntVar(value=9843)
        ttk.Entry(frm, textvariable=self.var_port, width=12).grid(row=3, column=0, sticky='w')

        ttk.Label(frm, text="PIN (opcional – protege os uploads):").grid(row=2, column=1, sticky='w', pady=(12,0))
        self.var_token = tk.StringVar(value="")
        ttk.Entry(frm, textvariable=self.var_token, width=20, show='*').grid(row=3, column=1, sticky='w')

        # Opções zip
        self.var_auto_extract = tk.BooleanVar(value=True)
        self.var_keep_zip = tk.BooleanVar(value=True)
        self.var_extract_subdir = tk.BooleanVar(value=True)
        ttk.Checkbutton(frm, text="Auto-extrair .zip recebidos", variable=self.var_auto_extract).grid(row=4, column=0, sticky='w', pady=(8,0))
        ttk.Checkbutton(frm, text="Manter arquivo .zip após extração", variable=self.var_keep_zip).grid(row=4, column=1, sticky='w', pady=(8,0))
        ttk.Checkbutton(frm, text="Extrair para subpasta (nome do zip)", variable=self.var_extract_subdir).grid(row=4, column=2, sticky='w', pady=(8,0))

        # Botões servidor
        ttk.Button(frm, text="Iniciar Servidor", command=self.start_server).grid(row=5, column=0, sticky='w', pady=(12,0))
        ttk.Button(frm, text="Parar Servidor", command=self.stop_server).grid(row=5, column=1, sticky='w', pady=(12,0))

        # Endereços
        self.lbl_urls = ttk.Label(frm, text="URLs: –")
        self.lbl_urls.grid(row=6, column=0, columnspan=3, sticky='w', pady=(12,0))

        # Log
        ttk.Separator(frm, orient=tk.HORIZONTAL).grid(row=7, column=0, columnspan=3, sticky='we', pady=(12,8))
        ttk.Label(frm, text="Logs:").grid(row=8, column=0, sticky='w')
        self.txt_log = tk.Text(frm, height=16, state='disabled')
        self.txt_log.grid(row=9, column=0, columnspan=3, sticky='nsew')

        frm.rowconfigure(9, weight=1)
        frm.columnconfigure(0, weight=1)

    def _choose_dest(self):
        d = filedialog.askdirectory(initialdir=self.var_dest.get() or os.path.expanduser("~"))
        if d:
            self.var_dest.set(d)

    def _server_thread(self):
        port = int(self.var_port.get())
        dest_dir = self.var_dest.get().strip() or os.path.expanduser("~/Downloads/PyShare")
        token = self.var_token.get().strip()
        auto_extract = bool(self.var_auto_extract.get())
        keep_zip = bool(self.var_keep_zip.get())
        extract_to_subdir = bool(self.var_extract_subdir.get())

        class _Handler(UploadHandler):
            pass
        try:
            self.httpd = ThreadedHTTPServer(("0.0.0.0", port), _Handler)
            self.httpd.dest_dir = dest_dir
            self.httpd.token = token
            self.httpd.auto_extract = auto_extract
            self.httpd.keep_zip = keep_zip
            self.httpd.extract_to_subdir = extract_to_subdir
            self.httpd.app_log = self.log
        except OSError as e:
            self.log(f"Falha ao iniciar servidor: {e}")
            self.httpd = None
            return

        local_ip = get_local_ip()
        self.log(f"Servidor iniciado em {local_ip}:{port} → destino: {dest_dir}")
        self._update_urls_label(local_ip, port, token)

        try:
            while not self.stop_event.is_set():
                self.httpd.handle_request()
        except Exception as e:
            self.log(f"Servidor interrompido: {e}")
        finally:
            try:
                self.httpd.server_close()
            except Exception:
                pass
            self.httpd = None
            self.log("Servidor parado.")
            self._update_urls_label(None, None, None)

    def _update_urls_label(self, ip, port, token):
        if ip and port:
            token_hint = f"?token={token}" if token else ""
            txt = f"URLs: http://{ip}:{port}/  | Upload API: http://{ip}:{port}/upload{token_hint}"
        else:
            txt = "URLs: –"
        self.lbl_urls.configure(text=txt)

    def start_server(self):
        if self.server_thread and self.server_thread.is_alive():
            messagebox.showinfo("Servidor", "O servidor já está em execução.")
            return
        self.stop_event.clear()
        self.server_thread = threading.Thread(target=self._server_thread, daemon=True)
        self.server_thread.start()

    def stop_server(self):
        if self.httpd is None:
            self.log("Servidor não está em execução.")
            return
        self.stop_event.set()
        try:
            sock = socket.create_connection(("127.0.0.1", int(self.var_port.get())), timeout=0.2)
            sock.sendall(b"GET /hello HTTP/1.1\r\nHost: localhost\r\n\r\n")
            sock.close()
        except Exception:
            pass

    # --------- Tab Enviar ---------
    def _build_send_tab(self):
        frm = ttk.Frame(self.tab_send, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        # Seleção de arquivos/pastas
        ttk.Button(frm, text="Adicionar arquivos…", command=self._add_files).grid(row=0, column=0, sticky='w')
        ttk.Button(frm, text="Adicionar pasta… (será .zip)", command=self._add_dir).grid(row=0, column=1, sticky='w', padx=(8,0))
        ttk.Button(frm, text="Remover seleção", command=self._remove_selected).grid(row=0, column=2, sticky='w', padx=(8,0))
        ttk.Button(frm, text="Limpar lista", command=self._clear_list).grid(row=0, column=3, sticky='w', padx=(8,0))

        self.lst = tk.Listbox(frm, height=12, selectmode=tk.EXTENDED)
        self.lst.grid(row=1, column=0, columnspan=4, sticky='nsew', pady=(8,8))
        frm.rowconfigure(1, weight=1)
        frm.columnconfigure(0, weight=1)

        # Destino (host/porta/token)
        ttk.Label(frm, text="Host de destino (IP ou hostname):").grid(row=2, column=0, sticky='w')
        self.var_host = tk.StringVar(value="")
        ttk.Entry(frm, textvariable=self.var_host, width=30).grid(row=3, column=0, sticky='we')

        ttk.Label(frm, text="Porta:").grid(row=2, column=1, sticky='w')
        self.var_dport = tk.IntVar(value=9843)
        ttk.Entry(frm, textvariable=self.var_dport, width=10).grid(row=3, column=1, sticky='w')

        ttk.Label(frm, text="PIN (se definido no receptor):").grid(row=2, column=2, sticky='w')
        self.var_dtoken = tk.StringVar(value="")
        ttk.Entry(frm, textvariable=self.var_dtoken, width=20, show='*').grid(row=3, column=2, sticky='w')

        ttk.Button(frm, text="Enviar agora", command=self._send_now).grid(row=3, column=3, sticky='e')

        # Scanner de rede
        ttk.Separator(frm, orient=tk.HORIZONTAL).grid(row=4, column=0, columnspan=4, sticky='we', pady=(12,8))
        ttk.Label(frm, text="Descoberta de dispositivos na rede (/24):").grid(row=5, column=0, sticky='w')
        ttk.Button(frm, text="Escanear rede", command=self._scan_network).grid(row=5, column=3, sticky='e')

        self.tree = ttk.Treeview(frm, columns=("ip","kind","open"), show='headings', height=8)
        self.tree.heading("ip", text="Endereço IP")
        self.tree.heading("kind", text="Tipo")
        self.tree.heading("open", text="Serviços")
        self.tree.column("ip", width=160)
        self.tree.column("kind", width=200)
        self.tree.column("open", width=320)
        self.tree.grid(row=6, column=0, columnspan=4, sticky='nsew')
        self.tree.bind('<Double-1>', self._pick_host_from_tree)
        frm.rowconfigure(6, weight=1)

        # Progresso global
        ttk.Label(frm, text="Progresso do envio (lote):").grid(row=7, column=0, sticky='w', pady=(8,0))
        self.var_prog = tk.DoubleVar(value=0.0)
        self.prog = ttk.Progressbar(frm, maximum=100.0, variable=self.var_prog)
        self.prog.grid(row=8, column=0, columnspan=4, sticky='we')

    def _add_files(self):
        paths = filedialog.askopenfilenames(title="Escolha arquivos")
        for p in paths:
            if p and os.path.isfile(p):
                self.lst.insert('end', p)

    def _add_dir(self):
        d = filedialog.askdirectory(title="Escolha uma pasta para enviar (será .zip)")
        if d and os.path.isdir(d):
            self.lst.insert('end', d)

    def _remove_selected(self):
        sel = list(self.lst.curselection())
        sel.reverse()
        for i in sel:
            self.lst.delete(i)

    def _clear_list(self):
        self.lst.delete(0, 'end')

    def _pick_host_from_tree(self, event):
        item = self.tree.focus()
        if not item:
            return
        vals = self.tree.item(item, 'values')
        if not vals:
            return
        ip = vals[0]
        self.var_host.set(ip)
        open_s = vals[2]
        m = re.search(r"PyShare:(\d+)", open_s or "")
        if m:
            self.var_dport.set(int(m.group(1)))

    def _scan_network(self):
        self.tree.delete(*self.tree.get_children())
        t = threading.Thread(target=self._scan_worker, daemon=True)
        t.start()

    def _scan_worker(self):
        local_ip = get_local_ip()
        net = guess_network_cidr(local_ip)
        self.log(f"Escaneando {net} a partir de {local_ip}…")
        ips = [str(ip) for ip in net.hosts()]
        if len(ips) > 254:
            ips = ips[:254]
        try:
            ips.remove(local_ip)
        except ValueError:
            pass

        def probe(ip):
            kind = "Host ativo?"
            open_ports = []
            # PyShare
            if is_port_open(ip, int(self.var_dport.get())):
                try:
                    conn = http.client.HTTPConnection(ip, int(self.var_dport.get()), timeout=0.5)
                    conn.request("GET", "/hello")
                    resp = conn.getresponse()
                    if resp.status == 200 and (resp.read() or b"")[:2] == b"OK":
                        kind = "PyShare Receiver"
                        open_ports.append(f"PyShare:{self.var_dport.get()}")
                    conn.close()
                except Exception:
                    open_ports.append(f"{self.var_dport.get()}")
            # SSH
            if is_port_open(ip, 22):
                open_ports.append("SSH:22")
                if kind == "Host ativo?":
                    kind = "Possível Linux/Unix (SSH)"
            # Ping
            alive = False
            try:
                res = subprocess.run(["ping", "-c", "1", "-W", "1", ip], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                alive = (res.returncode == 0)
            except Exception:
                pass
            if alive and kind == "Host ativo?":
                kind = "Ativo (ping)"
            return ip, kind, ", ".join(open_ports)

        out_q = queue.Queue()
        def worker(qips):
            while True:
                try:
                    ip = qips.get_nowait()
                except queue.Empty:
                    break
                try:
                    out_q.put(probe(ip))
                except Exception:
                    pass
                finally:
                    qips.task_done()

        qips = queue.Queue()
        for ip in ips:
            qips.put(ip)
        threads = []
        for _ in range(min(64, len(ips))):
            t = threading.Thread(target=worker, args=(qips,), daemon=True)
            t.start()
            threads.append(t)
        qips.join()

        results = []
        try:
            while True:
                results.append(out_q.get_nowait())
        except queue.Empty:
            pass

        def sort_key(tup):
            ip, kind, _ = tup
            prio = 0 if kind.startswith("PyShare") else (1 if kind.startswith("Possível") else 2)
            return (prio, ipaddress.ip_address(ip))
        results.sort(key=sort_key)

        for ip, kind, opens in results:
            self.tree.insert('', 'end', values=(ip, kind, opens))
        self.log(f"Scan finalizado: {len(results)} hosts verificados.")

    def _send_now(self):
        host = self.var_host.get().strip()
        if not host:
            messagebox.showwarning("Destino", "Informe o host/IP de destino ou selecione na tabela.")
            return
        try:
            port = int(self.var_dport.get())
        except ValueError:
            messagebox.showwarning("Destino", "Porta inválida.")
            return
        token = self.var_dtoken.get().strip()
        items = list(self.lst.get(0, 'end'))
        if not items:
            messagebox.showwarning("Envio", "Adicione arquivos ou pastas à lista.")
            return

        t = threading.Thread(target=self._send_worker, args=(items, host, port, token), daemon=True)
        t.start()

    def _send_worker(self, items, host, port, token):
        temp_paths = []
        try:
            total_bytes = 0
            plan = []  # (display_name, path_to_send)
            for p in items:
                if os.path.isdir(p):
                    self.log(f"Compactando pasta: {p}")
                    try:
                        zp = zip_directory(p)
                        temp_paths.append(zp)
                        plan.append((os.path.basename(p) + ".zip", zp))
                        total_bytes += os.path.getsize(zp)
                    except Exception as e:
                        self.log(f"Falha ao compactar '{p}': {e}")
                elif os.path.isfile(p):
                    plan.append((os.path.basename(p), p))
                    total_bytes += os.path.getsize(p)
                else:
                    self.log(f"Ignorando item inválido: {p}")
            if not plan:
                self.log("Nada para enviar.")
                return

            sent_total = 0
            self.var_prog.set(0.0)
            overall_start = time.time()

            for disp_name, path in plan:
                size = os.path.getsize(path)
                self.log(f"Enviando {disp_name} ({format_bytes(size)}) para {host}:{port}…")
                file_start = time.time()
                last_t = file_start
                last_bytes = 0
                last_log_t = file_start

                def on_prog(sent_bytes, total):
                    nonlocal last_t, last_bytes, last_log_t
                    now = time.time()
                    dt = max(1e-6, now - last_t)
                    ds = max(0, sent_bytes - last_bytes)
                    inst_rate = ds / dt

                    overall_sent = sent_total + sent_bytes
                    remaining = max(0, total_bytes - overall_sent)
                    elapsed = now - overall_start
                    avg_rate = (overall_sent) / max(1e-6, elapsed)
                    eta = remaining / avg_rate if avg_rate > 0 else None

                    pct = 100.0 * overall_sent / max(1, total_bytes)
                    self.var_prog.set(pct)

                    if (now - last_log_t) >= 0.7:
                        self.log(
                            f"TX: {format_bytes(overall_sent)} / {format_bytes(total_bytes)} ({pct:.1f}%) | "
                            f"Vel.: {format_rate(inst_rate)} (média {format_rate(avg_rate)}) | ETA: {format_eta(eta)}"
                        )
                        last_log_t = now

                    last_t, last_bytes = now, sent_bytes

                ok, msg = send_file_http_put(path, host, port, token, progress_cb=on_prog)
                if ok:
                    self.log(f"OK: {disp_name}")
                    sent_total += size
                    self.var_prog.set(100.0 * sent_total / max(1, total_bytes))
                else:
                    self.log(f"FALHA: {disp_name} :: {msg}")

            if sent_total == total_bytes:
                elapsed = max(1e-6, time.time() - overall_start)
                self.log(
                    f"Envio concluído — {format_bytes(sent_total)} em {format_eta(elapsed)} (média {format_rate(sent_total/elapsed)})"
                )
            else:
                self.log("Envio finalizado com falhas em alguns itens.")
        finally:
            for tp in temp_paths:
                try:
                    d = os.path.dirname(tp)
                    if os.path.exists(tp):
                        os.remove(tp)
                    if os.path.isdir(d) and not os.listdir(d):
                        os.rmdir(d)
                except Exception:
                    pass


def main():
    app = PyShareApp()
    app.mainloop()


if __name__ == '__main__':
    main()