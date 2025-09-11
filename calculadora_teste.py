# Define uma função chamada "calcular" que recebe dois números (n1 e n2) e uma operação (op)
def calcular(n1, n2, op):
    # Se a operação for soma
    if op == '+':
        # Retorna a soma de n1 com n2
        return n1 + n2
    # Se a operação for subtração
    elif op == '-':
        # Retorna a subtração de n1 menos n2
        return n1 - n2
    # Se a operação for multiplicação
    elif op == '*':
        # Retorna a multiplicação de n1 por n2
        return n1 * n2
    # Se a operação for divisão
    elif op == '/':
        # Antes de dividir, verifica se o segundo número é zero (não pode dividir por zero)
        if n2 == 0:
            # Se for zero, devolve uma mensagem de erro
            return "Erro: divisão por zero!"
        # Se não for zero, faz a divisão normalmente
        return n1 / n2
    # Se a operação não for nenhuma das anteriores
    else:
        # Informa que a operação é inválida
        return "Operação inválida!"

# Mostra um título na tela para o usuário saber que é a calculadora
print("=== Minha Calculadora ===")

# Usa try/except para tentar rodar o código e, se o usuário digitar algo errado, tratar o erro
try:
    # Pede o primeiro número ao usuário; input() lê como texto
    a = float(input("Digite o primeiro número: "))
    # Converte o texto para número decimal (float) e guarda na variável 'a'

    # Pede o segundo número ao usuário
    b = float(input("Digite o segundo número: "))
    # Converte o texto para número decimal (float) e guarda na variável 'b'

    # Pede qual operação o usuário quer fazer: +, -, * ou /
    operacao = input("Escolha a operação (+, -, *, /): ")
    # Guarda a operação digitada na variável 'operacao' (aqui não precisa converter, é texto mesmo)

    # Chama a função 'calcular' passando os dois números e a operação escolhida
    resultado = calcular(a, b, operacao)
    # Guarda o que a função devolver (o resultado ou uma mensagem de erro) na variável 'resultado'

    # Mostra o resultado final na tela
    print("Resultado:", resultado)

# Se o usuário digitar algo que não é número (ex.: letras), acontece um ValueError
except ValueError:
    # Este aviso aparece para explicar o erro de digitação
    print("Erro: você digitou algo que não é número.")
