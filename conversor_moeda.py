import tkinter as tk
from tkinter import messagebox
import requests

def converter():
    try:
        valor = float(entry_valor.get().replace(",", "."))
        direcao = var_direcao.get()  # "BRLtoUSD" ou "USDtoBRL"
        
        if direcao == "BRLtoUSD":
            de = "BRL"
            para = "USD"
        else:
            de = "USD"
            para = "BRL"

        url = f"https://api.frankfurter.app/latest?amount={valor}&from={de}&to={para}"
        resp = requests.get(url)
        resp.raise_for_status()
        data = resp.json()
        resultado = data["rates"][para]

        entry_resultado.config(state='normal')
        entry_resultado.delete(0, tk.END)
        entry_resultado.insert(0, f"{resultado:.4f}")
        entry_resultado.config(state='readonly')
        label_info.config(text=f"Câmbio: 1 {de} = {resultado/valor:.4f} {para}")
    except ValueError:
        messagebox.showerror("Erro", "Insira um valor numérico válido.")
    except Exception as e:
        messagebox.showerror("Erro", f"Não foi possível converter:\n{e}")

# Interface
app = tk.Tk()
app.title("Conversor de Moedas BRL ↔ USD")
app.geometry("350x220")
app.resizable(False, False)

# Entrada
tk.Label(app, text="Valor:", font=("Arial", 12)).pack(pady=(15,0))
entry_valor = tk.Entry(app, font=("Arial", 12), justify='center')
entry_valor.pack(pady=(0,10))

# Direção
var_direcao = tk.StringVar(value="BRLtoUSD")
frame_radio = tk.Frame(app)
tk.Radiobutton(frame_radio, text="BRL → USD", variable=var_direcao, value="BRLtoUSD").pack(side="left", padx=10)
tk.Radiobutton(frame_radio, text="USD → BRL", variable=var_direcao, value="USDtoBRL").pack(side="left", padx=10)
frame_radio.pack(pady=(0,10))

# Botão
tk.Button(app, text="Converter", command=converter, font=("Arial", 12)).pack(pady=(0,10))

# Resultado
entry_resultado = tk.Entry(app, font=("Arial", 14), justify='center', state='readonly')
entry_resultado.pack(pady=(0,5))
label_info = tk.Label(app, text="", font=("Arial", 10))
label_info.pack()

app.mainloop()
