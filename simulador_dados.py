import random
import matplotlib.pyplot as plt
import numpy as np

# Função para simular lançamentos de dados
def simular_lancamentos(num_lancamentos, num_dados=1):
    resultados = []
    for _ in range(num_lancamentos):
        # Soma o valor de cada dado lançado
        soma = sum([random.randint(1, 6) for _ in range(num_dados)])
        resultados.append(soma)
    return resultados

# Função para calcular estatísticas
def calcular_estatisticas(resultados):
    estatisticas = {
        'media': np.mean(resultados),
        'mediana': np.median(resultados),
        'moda': max(set(resultados), key=resultados.count),
        'desvio_padrao': np.std(resultados),
        'minimo': min(resultados),
        'maximo': max(resultados)
    }
    return estatisticas

# Função para exibir gráfico
def exibir_grafico(resultados, num_dados):
    # Conta a frequência de cada resultado
    frequencias = {}
    for resultado in resultados:
        if resultado in frequencias:
            frequencias[resultado] += 1
        else:
            frequencias[resultado] = 1

    # Prepara dados para o gráfico
    valores = list(frequencias.keys())
    contagens = list(frequencias.values())
    
    # Cria o gráfico
    plt.figure(figsize=(10, 6))
    plt.bar(valores, contagens, color='skyblue', edgecolor='black')
    plt.title(f'Distribuição de {len(resultados)} lançamentos de {num_dados} dado(s)')
    plt.xlabel('Soma dos dados')
    plt.ylabel('Frequência')
    plt.xticks(range(num_dados, 6*num_dados+1))
    plt.grid(axis='y', alpha=0.75)
    
    # Adiciona valores em cima de cada barra
    for i, v in enumerate(contagens):
        plt.text(valores[i], v + 0.5, str(v), ha='center', va='bottom')
    
    plt.show()

# Programa principal
def main():
    print("=== SIMULADOR DE DADOS ESTATÍSTICOS ===")
    
    # Pede informações ao usuário
    try:
        num_dados = int(input("Quantos dados você quer lançar? (1-5): "))
        num_lancamentos = int(input("Quantos lançamentos? (ex: 100, 1000): "))
    except ValueError:
        print("Por favor, digite um número válido.")
        return
    
    # Executa a simulação
    resultados = simular_lancamentos(num_lancamentos, num_dados)
    
    # Calcula estatísticas
    stats = calcular_estatisticas(resultados)
    
    # Exibe resultados
    print(f"\n--- RESULTADOS DE {num_lancamentos} LANÇAMENTOS ---")
    print(f"Média: {stats['media']:.2f}")
    print(f"Mediana: {stats['mediana']}")
    print(f"Moda: {stats['moda']}")
    print(f"Desvio Padrão: {stats['desvio_padrao']:.2f}")
    print(f"Valor Mínimo: {stats['minimo']}")
    print(f"Valor Máximo: {stats['maximo']}")
    
    # Pergunta se quer ver o gráfico
    ver_grafico = input("\nDeseja ver o gráfico? (s/n): ").lower()
    if ver_grafico == 's':
        exibir_grafico(resultados, num_dados)
    
    print("\nObrigado por usar o Simulador de Dados!")

# Executa o programa
if __name__ == "__main__":
    main()