import math

# Funções das operações
def adicao(a, b):
    return a + b

def subtracao(a, b):
    return a - b

def multiplicacao(a, b):
    return a * b

def divisao(a, b):
    if b != 0:
        return a / b
    else:
        return "Erro: divisão por zero!"

def raiz_quadrada(a):
    if a >= 0:
        return math.sqrt(a)
    else:
        return "Erro: número negativo!"

def raiz_cubica(a):
    # Raiz cúbica funciona com números negativos também
    return a ** (1/3)

# Programa principal
while True:
    print("\n=== CALCULADORA ===")
    print("1 - Adição")
    print("2 - Subtração")
    print("3 - Multiplicação")
    print("4 - Divisão")
    print("5 - Raiz Quadrada")
    print("6 - Raiz Cúbica")
    print("0 - Sair")

    opcao = input("Escolha a operação: ")

    if opcao == "0":
        print("Saindo...")
        break

    if opcao in ["1", "2", "3", "4"]:
        num1 = float(input("Digite o primeiro número: "))
        num2 = float(input("Digite o segundo número: "))

        if opcao == "1":
            print("Resultado:", adicao(num1, num2))
        elif opcao == "2":
            print("Resultado:", subtracao(num1, num2))
        elif opcao == "3":
            print("Resultado:", multiplicacao(num1, num2))
        elif opcao == "4":
            print("Resultado:", divisao(num1, num2))

    elif opcao == "5":
        num = float(input("Digite um número: "))
        print("Resultado:", raiz_quadrada(num))

    elif opcao == "6":
        num = float(input("Digite um número: "))
        print("Resultado:", raiz_cubica(num))

    else:
        print("Opção inválida!")
