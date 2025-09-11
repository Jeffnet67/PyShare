import tkinter as tk
from tkinter import messagebox, filedialog
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

historico_resultados = []

def calcular_imc(peso, altura):
    return peso / (altura ** 2)

def classificar_imc(imc):
    if imc < 18.5:
        return "Abaixo do peso"
    elif 18.5 <= imc < 25:
        return "Peso normal"
    elif 25 <= imc < 30:
        return "Sobrepeso"
    elif 30 <= imc < 35:
        return "Obesidade grau I"
    elif 35 <= imc < 40:
        return "Obesidade grau II (severa)"
    else:
        return "Obesidade grau III (mórbida)"

def calcular_peso_ideal(altura):
    peso_min = 18.5 * (altura ** 2)
    peso_max = 24.9 * (altura ** 2)
    return peso_min, peso_max

def dar_dica(classificacao):
    dicas = {
        "Abaixo do peso": "Tente consumir mais calorias saudáveis e procure um nutricionista.",
        "Peso normal": "Parabéns! Mantenha hábitos saudáveis com boa alimentação e atividade física.",
        "Sobrepeso": "Considere reduzir calorias, aumentar a atividade física e consultar um profissional.",
        "Obesidade grau I": "É importante começar a mudar a dieta e buscar orientação médica.",
        "Obesidade grau II (severa)": "Procure ajuda médica urgente e acompanhe com nutricionista.",
        "Obesidade grau III (mórbida)": "Risco muito elevado. É vital procurar acompanhamento especializado."
    }
    return dicas.get(classificacao, "Consulte um profissional de saúde.")

def executar_calculo():
    try:
        peso = float(entry_peso.get())
        altura = float(entry_altura.get())
        imc = calcular_imc(peso, altura)
        classificacao = classificar_imc(imc)
        peso_min, peso_max = calcular_peso_ideal(altura)
        dica = dar_dica(classificacao)

        resultado = (
            f"Peso: {peso} kg\n"
            f"Altura: {altura} m\n"
            f"IMC: {imc:.2f}\n"
            f"Classificação: {classificacao}\n"
            f"Peso ideal: entre {peso_min:.1f} kg e {peso_max:.1f} kg\n"
            f"Dica: {dica}\n"
            "-------------------------------------\n"
        )

        # Mostra na interface
        text_resultado.config(state='normal')
        text_resultado.delete("1.0", tk.END)
        text_resultado.insert(tk.END, resultado)
        text_resultado.config(state='disabled')

        # Adiciona ao histórico
        historico_resultados.append(resultado)

    except ValueError:
        messagebox.showerror("Erro", "Por favor, insira valores numéricos válidos.")

def salvar_em_txt():
    with open("historico_imc.txt", "w", encoding="utf-8") as file:
        for item in historico_resultados:
            file.write(item)
    messagebox.showinfo("Salvo", "Histórico salvo como TXT com sucesso!")

def salvar_em_pdf():
    file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
    if not file_path:
        return
    c = canvas.Canvas(file_path, pagesize=letter)
    width, height = letter
    y = height - 40
    for item in historico_resultados:
        for line in item.split('\n'):
            c.drawString(40, y, line)
            y -= 14
            if y < 50:
                c.showPage()
                y = height - 40
    c.save()
    messagebox.showinfo("Salvo", f"Histórico salvo como PDF: {file_path}")

# Interface gráfica
janela = tk.Tk()
janela.title("Calculadora de IMC" "-" "Jefferson de Oliveira")
janela.geometry("450x500")
janela.resizable(False, False)

# Peso
tk.Label(janela, text="Peso (kg):").pack(pady=5)
entry_peso = tk.Entry(janela)
entry_peso.pack()

# Altura
tk.Label(janela, text="Altura (m):").pack(pady=5)
entry_altura = tk.Entry(janela)
entry_altura.pack()

# Botão calcular
btn_calcular = tk.Button(janela, text="Calcular IMC", command=executar_calculo)
btn_calcular.pack(pady=15)

# Resultado
text_resultado = tk.Text(janela, height=12, width=60, state='disabled', wrap='word')
text_resultado.pack(padx=10)

# Botões de salvar
frame_botoes = tk.Frame(janela)
frame_botoes.pack(pady=10)

btn_txt = tk.Button(frame_botoes, text="Salvar como TXT", command=salvar_em_txt)
btn_txt.pack(side='left', padx=10)

btn_pdf = tk.Button(frame_botoes, text="Salvar como PDF", command=salvar_em_pdf)
btn_pdf.pack(side='left', padx=10)

# Rodar aplicação
janela.mainloop()
