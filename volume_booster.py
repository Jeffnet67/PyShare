#!/usr/bin/env python3
import subprocess
import sys
import shutil
import re
import tkinter as tk
from tkinter import messagebox

APP_NAME = "VolumeBooster-Jefferson"
MAX_PERCENT = 120  # upper cap; change to 300 if you really want, but it's risky

def check_pactl():
    pactl_path = shutil.which("pactl")
    if not pactl_path:
        messagebox.showerror(APP_NAME, "pactl não encontrado. Instale o PulseAudio/PipeWire e o pacote 'pulseaudio-utils' ou 'pipewire-pulse'.")
        sys.exit(1)
    return pactl_path

def run(cmd):
    try:
        return subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True)
    except subprocess.CalledProcessError as e:
        return e.output

def get_default_sink():
    info = run(["pactl", "info"])
    for line in info.splitlines():
        if "Default Sink" in line or "Destino padrão" in line:
            return line.split(":",1)[1].strip()
    # fallback: first listed sink
    sinks = list_sinks()
    return sinks[0] if sinks else None

def list_sinks():
    out = run(["pactl", "list", "short", "sinks"])
    sinks = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            sinks.append(parts[1])
    return sinks

def get_volume_percent(sink):
    out = run(["pactl", "list", "sinks"])
    # Find the block for our sink, then parse 'Volume: front-left: ... /  75% / ...'
    current_sink = None
    block_lines = []
    for line in out.splitlines():
        if line.startswith("Sink #"):
            current_sink = None
            block_lines = [line]
        else:
            block_lines.append(line)
        if "Name: " in line:
            name = line.split("Name:",1)[1].strip()
            if name == sink:
                current_sink = sink
        if current_sink and "Volume:" in line:
            # capture the first percentage in the line
            m = re.search(r"(\d+)%", line)
            if m:
                try:
                    return int(m.group(1))
                except:
                    pass
    # fallback using pactl get-sink-volume
    out2 = run(["pactl", "get-sink-volume", sink])
    m2 = re.search(r"(\d+)%", out2)
    return int(m2.group(1)) if m2 else 100

def set_volume_percent(sink, percent):
    pct = max(0, min(MAX_PERCENT, int(percent)))
    run(["pactl", "set-sink-volume", sink, f"{pct}%"])

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME + " (Linux)")
        self.geometry("800x400")
        self.resizable(False, False)

        check_pactl()
        self.sinks = list_sinks()
        if not self.sinks:
            messagebox.showerror(APP_NAME, "Nenhum dispositivo de saída (sink) encontrado.")
            self.destroy()
            return
        self.default_sink = get_default_sink() or self.sinks[0]

        # Header
        tk.Label(self, text="Amplificador de Volume do Sistema", font=("Segoe UI", 12, "bold")).pack(pady=(12,4))
        self.sink_var = tk.StringVar(value=self.default_sink)
        sink_frame = tk.Frame(self)
        sink_frame.pack(pady=(0,8))
        tk.Label(sink_frame, text="Dispositivo de saída:").pack(side=tk.LEFT, padx=(0,6))
        self.sink_menu = tk.OptionMenu(sink_frame, self.sink_var, *self.sinks, command=self.on_sink_change)
        self.sink_menu.config(width=36)
        self.sink_menu.pack(side=tk.LEFT)

        # Slider
        current = get_volume_percent(self.default_sink)
        self.var = tk.IntVar(value=current)
        self.scale = tk.Scale(self, from_=0, to=MAX_PERCENT, orient=tk.HORIZONTAL, length=360,
                              label=f"Nível de volume (0–{MAX_PERCENT}%)", variable=self.var, command=self.on_slide)
        self.scale.pack(pady=(6,6))

        # Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=(4,2))
       ##tk.Button(btn_frame, text="Boost (120%)", command=lambda: self.apply(150)).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text="Safe (100%)", command=lambda: self.apply(100)).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text="Máximo (120%)", command=lambda: self.apply(MAX_PERCENT)).pack(side=tk.LEFT, padx=6)

        # Tips
        tips = ("Avisos de governança de áudio:\n"
                "• Acima de 100% pode distorcer e danificar caixas/teclas. Use com moderação.\n"
                "• Sugestão: ajuste apps individuais primeiro; use 120–150% apenas quando necessário.\n"
                "• PipeWire/PulseAudio permitem >100%; este app só facilita a gestão.")
        tk.Label(self, text=tips, justify=tk.LEFT, fg="#444").pack(padx=12, pady=(8,0), anchor="w")

        self.after(800, self.refresh_readout)

    def on_sink_change(self, _value=None):
        self.refresh_readout()

    def refresh_readout(self):
        try:
            vol = get_volume_percent(self.sink_var.get())
            self.var.set(vol)
        finally:
            self.after(1500, self.refresh_readout)

    def on_slide(self, _evt=None):
        self.apply(self.var.get())

    def apply(self, val):
        set_volume_percent(self.sink_var.get(), int(val))
        self.var.set(int(val))

if __name__ == "__main__":
    App().mainloop()
