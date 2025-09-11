#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Radar de Velocidade (Velocímetro Gráfico) em Tkinter
# - Correção anti-recursão (Scale/Spinbox)
# - Clique/arraste no mostrador para definir velocidade

import math
import random
import tkinter as tk
from tkinter import ttk, messagebox

MAX_SPEED = 220
MIN_SPEED = 0
SWEEP_DEG = 240
START_DEG = -120
FPS = 60
NEEDLE_EASING = 0.12

RANGES = [
    (0, 60, "#1db954"),
    (60, 120, "#ffd166"),
    (120, 160, "#f79e3d"),
    (160, MAX_SPEED, "#ef476f"),
]

BG = "#0f1115"
FG = "#e6e6e6"
ACCENT = "#8ab4f8"
RIM = "#2a2f3a"


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def speed_to_angle(speed):
    speed = clamp(speed, MIN_SPEED, MAX_SPEED)
    frac = (speed - MIN_SPEED) / (MAX_SPEED - MIN_SPEED)
    deg = START_DEG + frac * SWEEP_DEG
    return math.radians(deg)


class SpeedRadarApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Radar de Velocidade – Tkinter")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.current_speed = 0.0
        self.target_speed = 0.0
        self.demo_running = False
        self._updating = False  # anti-recursão

        self.container = ttk.Frame(self.root)
        self.container.grid(row=0, column=0, padx=10, pady=10)
        self._style()

        self.size = 440
        self.cx = self.cy = self.size // 2
        self.radius = 180

        self.canvas = tk.Canvas(self.container, width=self.size, height=self.size, bg=BG, highlightthickness=0)
        self.canvas.grid(row=0, column=0, columnspan=3)
        # Clique/arraste no mostrador para definir a velocidade
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<B1-Motion>", self._on_canvas_click)

        self.value_var = tk.StringVar(value="0")
        self.zone_var = tk.StringVar(value="—")

        ttk.Label(self.container, textvariable=self.value_var, font=("Helvetica", 28, "bold"), anchor="center").grid(
            row=1, column=0, columnspan=3, pady=(8, 2)
        )
        ttk.Label(self.container, textvariable=self.zone_var, font=("Helvetica", 11), anchor="center").grid(
            row=2, column=0, columnspan=3, pady=(0, 10)
        )

        self.scale = ttk.Scale(self.container, from_=MIN_SPEED, to=MAX_SPEED, orient="horizontal", command=self._on_scale)
        self.scale.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(4, 6))

        self.spin = ttk.Spinbox(self.container, from_=MIN_SPEED, to=MAX_SPEED, width=6, command=self._on_spin)
        self.spin.insert(0, "0")
        self.spin.grid(row=4, column=0, sticky="w", padx=(0, 6))

        self.btn_demo = ttk.Button(self.container, text="Iniciar Demo", command=self.toggle_demo)
        self.btn_demo.grid(row=4, column=1, pady=4)

        self.btn_reset = ttk.Button(self.container, text="Resetar", command=self.reset)
        self.btn_reset.grid(row=4, column=2, sticky="e")

        self._draw_static()

        self.needle_id = None
        self.center_cap_id = None
        self._draw_needle(0.0)

        self._update_loop()

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(".", background=BG, foreground=FG)
        style.configure("TLabel", background=BG, foreground=FG)
        style.configure("TButton", padding=8)
        style.map("TButton", background=[("active", "#1f2633")], foreground=[("active", FG)])
        style.configure("TScale", background=BG)
        style.configure("TSpinbox", fieldbackground="#11141a", foreground=FG)

    def _on_scale(self, value):
        if self._updating:
            return
        try:
            v = float(value)
        except ValueError:
            return
        self.set_speed(v)

    def _on_spin(self):
        if self._updating:
            return
        try:
            v = float(self.spin.get())
        except ValueError:
            messagebox.showwarning("Valor inválido", f"Informe um número entre {MIN_SPEED} e {MAX_SPEED}.")
            return
        self.set_speed(v)

    def set_speed(self, v):
        v = clamp(v, MIN_SPEED, MAX_SPEED)
        self.target_speed = v
        self._updating = True
        try:
            try:
                self.scale.set(v)
            except tk.TclError:
                pass
            self.spin.delete(0, tk.END)
            self.spin.insert(0, str(int(v)))
        finally:
            self._updating = False

    def toggle_demo(self):
        self.demo_running = not self.demo_running
        self.btn_demo.config(text="Parar Demo" if self.demo_running else "Iniciar Demo")
        if self.demo_running:
            self._demo_tick()

    def reset(self):
        self.demo_running = False
        self.btn_demo.config(text="Iniciar Demo")
        self.set_speed(0)

    def _demo_tick(self):
        if not self.demo_running:
            return
        step = random.choice([5, 8, 12, 15])
        sign = random.choice([-1, 1])
        new_target = clamp(self.target_speed + sign * step, MIN_SPEED, MAX_SPEED)
        self.set_speed(new_target)
        self.root.after(random.randint(350, 900), self._demo_tick)

    def _draw_static(self):
        self.canvas.create_oval(self.cx - self.radius - 24, self.cy - self.radius - 24,
                                self.cx + self.radius + 24, self.cy + self.radius + 24,
                                outline="#1b1f28", width=18)
        self.canvas.create_oval(self.cx - self.radius - 5, self.cy - self.radius - 5,
                                self.cx + self.radius + 5, self.cy + self.radius + 5,
                                outline=RIM, width=10)
        inner_r = self.radius - 22
        outer_r = self.radius - 6
        self.inner_r = inner_r
        self.outer_r = outer_r
        segments = 140
        for i in range(segments + 1):
            frac = i / segments
            speed = MIN_SPEED + frac * (MAX_SPEED - MIN_SPEED)
            ang = speed_to_angle(speed)
            color = self._color_for_speed(speed)
            x1 = self.cx + inner_r * math.cos(ang)
            y1 = self.cy - inner_r * math.sin(ang)
            x2 = self.cx + outer_r * math.cos(ang)
            y2 = self.cy - outer_r * math.sin(ang)
            self.canvas.create_line(x1, y1, x2, y2, fill=color, width=6, capstyle=tk.ROUND)
        long_r1 = self.radius - 30
        long_r2 = self.radius - 4
        short_r1 = self.radius - 28
        short_r2 = self.radius - 14
        for spd in range(MIN_SPEED, MAX_SPEED + 1, 10):
            ang = speed_to_angle(spd)
            if spd % 20 == 0:
                r1, r2 = long_r1, long_r2
                width = 3
            else:
                r1, r2 = short_r1, short_r2
                width = 2
            x1 = self.cx + r1 * math.cos(ang)
            y1 = self.cy - r1 * math.sin(ang)
            x2 = self.cx + r2 * math.cos(ang)
            y2 = self.cy - r2 * math.sin(ang)
            self.canvas.create_line(x1, y1, x2, y2, fill="#c7c7c7", width=width)
        num_r = self.radius - 54
        for spd in range(MIN_SPEED, MAX_SPEED + 1, 20):
            ang = speed_to_angle(spd)
            x = self.cx + num_r * math.cos(ang)
            y = self.cy - num_r * math.sin(ang)
            self.canvas.create_text(x, y, text=str(spd), fill=FG, font=("Helvetica", 12, "bold"))
        self.canvas.create_text(self.cx, self.cy + 40, text="km/h", fill=ACCENT, font=("Helvetica", 13, "bold"))
        self._draw_value_box()

    def _draw_value_box(self):
        box_w, box_h = 120, 42
        x1, y1 = self.cx - box_w // 2, self.cy + 66
        x2, y2 = self.cx + box_w // 2, self.cy + 66 + box_h
        self.canvas.create_rectangle(x1+2, y1+2, x2+2, y2+2, outline="", fill="#0a0c10")
        self.canvas.create_rectangle(x1, y1, x2, y2, outline="#2b3240", fill="#10141b", width=2)

    def _draw_needle(self, speed):
        if self.needle_id is not None:
            self.canvas.delete(self.needle_id)
        if self.center_cap_id is not None:
            self.canvas.delete(self.center_cap_id)
        ang = speed_to_angle(speed)
        tip_r = self.radius - 26
        tail_r = 40
        x_tip = self.cx + tip_r * math.cos(ang)
        y_tip = self.cy - tip_r * math.sin(ang)
        x_tail = self.cx - tail_r * math.cos(ang)
        y_tail = self.cy + tail_r * math.sin(ang)
        self.needle_id = self.canvas.create_line(x_tail, y_tail, x_tip, y_tip, fill="#f5f5f5", width=4, capstyle=tk.ROUND)
        self.center_cap_id = self.canvas.create_oval(self.cx-8, self.cy-8, self.cx+8, self.cy+8,
                                                     outline="#2b3240", fill=ACCENT, width=2)

    def _color_for_speed(self, speed):
        for lo, hi, color in RANGES:
            if lo <= speed <= hi:
                return color
        return "#ffffff"

    def _update_loop(self):
        delta = self.target_speed - self.current_speed
        if abs(delta) < 0.05:
            self.current_speed = self.target_speed
        else:
            self.current_speed += delta * NEEDLE_EASING
        self._draw_needle(self.current_speed)
        self.value_var.set(f"{int(round(self.current_speed)):d}")
        self._update_zone_label(self.current_speed)
        self.root.after(int(1000 / FPS), self._update_loop)

    def _update_zone_label(self, speed):
        color = self._color_for_speed(speed)
        if color == "#ef476f":
            zone = "Zona Crítica"
        elif color == "#f79e3d":
            zone = "Atenção Elevada"
        elif color == "#ffd166":
            zone = "Atenção"
        else:
            zone = "Seguro"
        self.zone_var.set(zone)

    # ------------------------ Interação por clique -------------------------
    def _on_canvas_click(self, event):
        dx = event.x - self.cx
        dy = self.cy - event.y  # inverter eixo Y do canvas
        r = math.hypot(dx, dy)
        margin = 22
        inner_r = getattr(self, "inner_r", self.radius - 22)
        outer_r = getattr(self, "outer_r", self.radius - 6)
        if r < (inner_r - margin) or r > (outer_r + margin):
            return
        deg = math.degrees(math.atan2(dy, dx))
        start = START_DEG
        end = START_DEG + SWEEP_DEG
        frac = (deg - start) / (end - start)
        if frac < 0 or frac > 1:
            return
        speed = MIN_SPEED + frac * (MAX_SPEED - MIN_SPEED)
        self.set_speed(speed)


def main():
    root = tk.Tk()
    app = SpeedRadarApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()