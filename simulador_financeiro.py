import matplotlib.pyplot as plt

# Função para calcular juros compostos
def calcular_juros_compostos():
    print("\n=== CALCULADORA DE JUROS COMPOSTOS ===")
    
    try:
        principal = float(input("Quanto você vai investir inicialmente? R$ "))
        taxa_anual = float(input("Qual a taxa de juros anual? (%) "))
        tempo = int(input("Por quantos anos? "))
        aporte_mensal = float(input("Quanto você vai aportar por mês? R$ "))
    except ValueError:
        print("Por favor, digite valores numéricos válidos.")
        return
    
    taxa_mensal = taxa_anual / 12 / 100
    meses = tempo * 12
    saldo = principal
    historico = [saldo]
    
    print(f"\nEvolução do investimento em {tempo} anos:")
    print("-" * 50)
    print(f"{'Ano':<5} {'Saldo':<15} {'Juros':<15}")
    print("-" * 50)
    
    for mes in range(1, meses + 1):
        juros_mes = saldo * taxa_mensal
        saldo += juros_mes + aporte_mensal
        historico.append(saldo)
        
        if mes % 12 == 0:
            ano = mes // 12
            print(f"{ano:<5} R$ {saldo:<12.2f} R$ {juros_mes*12:<12.2f}")
    
    total_investido = principal + (aporte_mensal * meses)
    juros_total = saldo - total_investido
    
    print("-" * 50)
    print(f"Total investido: R$ {total_investido:.2f}")
    print(f"Juros acumulados: R$ {juros_total:.2f}")
    print(f"Valor final: R$ {saldo:.2f}")
    
    # Gráfico
    anos = list(range(0, tempo + 1))
    valores_anuais = historico[::12]
    
    plt.figure(figsize=(10, 6))
    plt.plot(anos, valores_anuais, 'b-', marker='o')
    plt.title('Evolução do Investimento com Juros Compostos')
    plt.xlabel('Anos')
    plt.ylabel('Valor (R$)')
    plt.grid(True)
    plt.show()

# Função para simular diferentes investimentos
def comparar_investimentos():
    print("\n=== COMPARADOR DE INVESTIMENTOS ===")
    
    try:
        valor_inicial = float(input("Valor inicial para investir: R$ "))
        tempo = int(input("Por quantos anos? "))
    except ValueError:
        print("Por favor, digite valores numéricos válidos.")
        return
    
    investimentos = [
        {"nome": "Poupança", "taxa": 0.05},
        {"nome": "CDB", "taxa": 0.10},
        {"nome": "Tesouro Direto", "taxa": 0.12},
        {"nome": "Ações", "taxa": 0.15}
    ]
    
    resultados = {}
    
    for investimento in investimentos:
        taxa_mensal = investimento["taxa"] / 12
        meses = tempo * 12
        saldo = valor_inicial
        
        for _ in range(meses):
            juros_mes = saldo * taxa_mensal
            saldo += juros_mes
        
        resultados[investimento["nome"]] = saldo
    
    # Exibir resultados
    print(f"\nResultados após {tempo} anos:")
    print("-" * 50)
    for nome, valor in resultados.items():
        print(f"{nome:<15} R$ {valor:>10.2f}")
    
    # Gráfico de comparação
    nomes = list(resultados.keys())
    valores = list(resultados.values())
    
    plt.figure(figsize=(10, 6))
    bars = plt.bar(nomes, valores, color=['lightblue', 'lightgreen', 'lightcoral', 'gold'])
    plt.title('Comparação de Investimentos')
    plt.ylabel('Valor Final (R$)')
    
    # Adicionar valores nas barras
    for bar, valor in zip(bars, valores):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05, 
                f'R$ {valor:.2f}', ha='center', va='bottom')
    
    plt.show()

# Função para planejamento de metas
def planejamento_metas():
    print("\n=== PLANEJADOR DE METAS FINANCEIRAS ===")
    
    try:
        meta = float(input("Qual o valor da sua meta? R$ "))
        tempo = int(input("Em quantos meses você quer alcançar? "))
        renda_mensal = float(input("Qual sua renda mensal? R$ "))
        despesas_fixas = float(input("Quanto você gasta por mês? R$ "))
    except ValueError:
        print("Por favor, digite valores numéricos válidos.")
        return
    
    disponivel_mensal = renda_mensal - despesas_fixas
    poupanca_necessaria = meta / tempo
    
    print(f"\nAnálise da sua meta:")
    print("-" * 40)
    print(f"Valor disponível mensal: R$ {disponivel_mensal:.2f}")
    print(f"Necessário poupar por mês: R$ {poupanca_necessaria:.2f}")
    
    if poupanca_necessaria <= disponivel_mensal:
        print("✅ Parabéns! Sua meta é alcançável.")
        percentual = (poupanca_necessaria / renda_mensal) * 100
        print(f"Você precisará poupar {percentual:.1f}% da sua renda.")
    else:
        print("❌ Sua meta não é alcançável com os valores atuais.")
        deficit = poupanca_necessaria - disponivel_mensal
        print(f"Faltam R$ {deficit:.2f} por mês.")
        
        # Sugestões
        print("\nSugestões:")
        print(f"1. Aumentar sua renda em R$ {deficit:.2f} por mês")
        print(f"2. Reduzir despesas em R$ {deficit:.2f} por mês")
        print(f"3. Aumentar o prazo para {round(meta / disponivel_mensal)} meses")

# Função para análise de orçamento
def analise_orcamento():
    print("\n=== ANALISADOR DE ORÇAMENTO PESSOAL ===")
    
    try:
        renda = float(input("Qual sua renda mensal? R$ "))
        print("\nAgora digite seus gastos mensais por categoria:")
        moradia = float(input("Moradia (aluguel, condomínio): R$ "))
        alimentacao = float(input("Alimentação: R$ "))
        transporte = float(input("Transporte: R$ "))
        educacao = float(input("Educação: R$ "))
        saude = float(input("Saúde: R$ "))
        lazer = float(input("Lazer: R$ "))
        outros = float(input("Outros: R$ "))
    except ValueError:
        print("Por favor, digite valores numéricos válidos.")
        return
    
    total_gastos = moradia + alimentacao + transporte + educacao + saude + lazer + outros
    saldo = renda - total_gastos
    
    # Recomendações de especialistas
    recomendacoes = {
        "Moradia": {"ideal": 0.30, "valor": moradia/renda},
        "Alimentação": {"ideal": 0.15, "valor": alimentacao/renda},
        "Transporte": {"ideal": 0.15, "valor": transporte/renda},
        "Educação": {"ideal": 0.10, "valor": educacao/renda},
        "Saúde": {"ideal": 0.10, "valor": saude/renda},
        "Lazer": {"ideal": 0.10, "valor": lazer/renda},
        "Outros": {"ideal": 0.10, "valor": outros/renda}
    }
    
    print(f"\nResumo do seu orçamento:")
    print("-" * 50)
    print(f"Renda mensal: R$ {renda:.2f}")
    print(f"Total de gastos: R$ {total_gastos:.2f}")
    print(f"Saldo disponível: R$ {saldo:.2f}")
    
    if saldo >= 0:
        print("✅ Seu orçamento está equilibrado!")
    else:
        print("❌ Atenção! Você está gastando mais do que ganha.")
    
    print("\nAnálise por categoria (em % da renda):")
    for categoria, dados in recomendacoes.items():
        status = "✅ Dentro do ideal" if dados["valor"] <= dados["ideal"] else "❌ Acima do ideal"
        print(f"{categoria:<12} {dados['valor']*100:5.1f}% (ideal: {dados['ideal']*100:2.0f}%) - {status}")
    
    # Gráfico de pizza
    categorias = list(recomendacoes.keys())
    valores = [moradia, alimentacao, transporte, educacao, saude, lazer, outros]
    cores = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#c2c2f0', '#ffb3e6', '#c4e17f']
    
    plt.figure(figsize=(10, 8))
    plt.pie(valores, labels=categorias, autopct='%1.1f%%', colors=cores, startangle=90)
    plt.title('Distribuição de Gastos por Categoria')
    plt.axis('equal')
    plt.show()

# Menu principal
def main():
    print("💵 SIMULADOR FINANCEIRO PESSOAL")
    print("=" * 40)
    
    while True:
        print("\nEscolha uma opção:")
        print("1. Calculadora de Juros Compostos")
        print("2. Comparador de Investimentos")
        print("3. Planejador de Metas Financeiras")
        print("4. Análise de Orçamento Pessoal")
        print("5. Sair")
        
        opcao = input("\nDigite sua opção (1-5): ")
        
        if opcao == "1":
            calcular_juros_compostos()
        elif opcao == "2":
            comparar_investimentos()
        elif opcao == "3":
            planejamento_metas()
        elif opcao == "4":
            analise_orcamento()
        elif opcao == "5":
            print("Obrigado por usar o Simulador Financeiro! 💰")
            break
        else:
            print("Opção inválida. Tente novamente.")

# Executa o programa
if __name__ == "__main__":
    main()