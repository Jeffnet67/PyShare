import pygame
import random
import time
import sys

# Inicializa o Pygame
pygame.init()

# Configurações do jogo
LARGURA, ALTURA = 800, 600
TAMANHO_CARTA = 100
ESPACAMENTO = 10
LINHAS, COLUNAS = 4, 6
TOTAL_CARTAS = LINHAS * COLUNAS

# Cores
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
AZUL = (0, 0, 255)
VERMELHO = (255, 0, 0)
VERDE = (0, 255, 0)
AMARELO = (255, 255, 0)
ROXO = (128, 0, 128)
LARANJA = (255, 165, 0)
ROSA = (255, 192, 203)
CIANO = (0, 255, 255)
MARROM = (165, 42, 42)
CINZA = (128, 128, 128)
DOURADO = (255, 215, 0)

# Lista de cores para os pares (precisamos de TOTAL_CARTAS/2 pares)
CORES = [AZUL, VERMELHO, VERDE, AMARELO, ROXO, LARANJA, ROSA, CIANO, MARROM, CINZA, DOURADO, AZUL]
CORES = CORES[:TOTAL_CARTAS//2] * 2  # Duplica para formar pares
random.shuffle(CORES)  # Embaralha as cores

# Configura a tela
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Jogo da Memória")
fonte = pygame.font.SysFont('Arial', 36)
fonte_pequena = pygame.font.SysFont('Arial', 24)

# Estado do jogo
cartas_viradas = []  # Lista de cartas viradas no momento
pares_encontrados = []  # Lista de pares já encontrados
jogadas = 0
inicio_tempo = time.time()
jogo_ativo = True

# Função para desenhar uma carta
def desenhar_carta(linha, coluna, virada=False):
    x = coluna * (TAMANHO_CARTA + ESPACAMENTO) + ESPACAMENTO
    y = linha * (TAMANHO_CARTA + ESPACAMENTO) + ESPACAMENTO + 80  # Espaço para o painel de informações
    
    indice = linha * COLUNAS + coluna
    
    if (linha, coluna) in pares_encontrados:
        # Carta já foi encontrada - mostra a cor
        pygame.draw.rect(tela, CORES[indice], (x, y, TAMANHO_CARTA, TAMANHO_CARTA))
        pygame.draw.rect(tela, BRANCO, (x, y, TAMANHO_CARTA, TAMANHO_CARTA), 2)
    elif virada or (linha, coluna) in cartas_viradas:
        # Carta virada - mostra a cor
        pygame.draw.rect(tela, CORES[indice], (x, y, TAMANHO_CARTA, TAMANHO_CARTA))
        pygame.draw.rect(tela, BRANCO, (x, y, TAMANHO_CARTA, TAMANHO_CARTA), 2)
    else:
        # Carta não virada - mostra o verso
        pygame.draw.rect(tela, BRANCO, (x, y, TAMANHO_CARTA, TAMANHO_CARTA))
        pygame.draw.rect(tela, AZUL, (x, y, TAMANHO_CARTA, TAMANHO_CARTA), 2)
        # Desenha um padrão no verso da carta
        pygame.draw.rect(tela, AZUL, (x + 20, y + 20, TAMANHO_CARTA - 40, TAMANHO_CARTA - 40), 2)
        pygame.draw.circle(tela, AZUL, (x + TAMANHO_CARTA//2, y + TAMANHO_CARTA//2), 15, 2)

# Função para verificar se o clique foi em uma carta
def obter_carta_clicada(pos):
    x, y = pos
    # Ajusta a coordenada y para considerar o painel de informações
    y_ajustado = y - 80
    
    if y_ajustado < 0:
        return None
    
    coluna = x // (TAMANHO_CARTA + ESPACAMENTO)
    linha = y_ajustado // (TAMANHO_CARTA + ESPACAMENTO)
    
    if linha < LINHAS and coluna < COLUNAS:
        return (linha, coluna)
    return None

# Função para verificar se duas cartas formam um par
def verificar_par():
    global jogadas, cartas_viradas, pares_encontrados
    
    if len(cartas_viradas) == 2:
        jogadas += 1
        linha1, coluna1 = cartas_viradas[0]
        linha2, coluna2 = cartas_viradas[1]
        
        indice1 = linha1 * COLUNAS + coluna1
        indice2 = linha2 * COLUNAS + coluna2
        
        if CORES[indice1] == CORES[indice2]:
            # Par encontrado!
            pares_encontrados.extend(cartas_viradas)
            cartas_viradas = []
            
            # Verifica se o jogo terminou
            if len(pares_encontrados) == TOTAL_CARTAS:
                return True
        else:
            # Não é um par, aguarda um momento e vira as cartas de volta
            pygame.display.flip()
            pygame.time.wait(800)  # Pausa para o jogador ver as cartas
            cartas_viradas = []
    
    return False

# Função para desenhar o painel de informações
def desenhar_painel_informacoes():
    # Desenha o fundo do painel
    pygame.draw.rect(tela, (200, 200, 200), (0, 0, LARGURA, 80))
    pygame.draw.line(tela, PRETO, (0, 80), (LARGURA, 80), 2)
    
    # Calcula o tempo decorrido
    tempo_decorrido = int(time.time() - inicio_tempo)
    minutos = tempo_decorrido // 60
    segundos = tempo_decorrido % 60
    
    # Exibe as informações
    texto_jogadas = fonte_pequena.render(f"Jogadas: {jogadas}", True, PRETO)
    texto_tempo = fonte_pequena.render(f"Tempo: {minutos:02d}:{segundos:02d}", True, PRETO)
    texto_pares = fonte_pequena.render(f"Pares: {len(pares_encontrados)//2}/{TOTAL_CARTAS//2}", True, PRETO)
    
    tela.blit(texto_jogadas, (20, 20))
    tela.blit(texto_tempo, (20, 50))
    tela.blit(texto_pares, (LARGURA - 150, 20))
    
    # Botão de reiniciar
    pygame.draw.rect(tela, VERDE, (LARGURA - 150, 45, 130, 30))
    texto_reiniciar = fonte_pequena.render("Reiniciar", True, PRETO)
    tela.blit(texto_reiniciar, (LARGURA - 140, 50))

# Função para reiniciar o jogo
def reiniciar_jogo():
    global cartas_viradas, pares_encontrados, jogadas, inicio_tempo, CORES
    
    # Embaralha as cores novamente
    random.shuffle(CORES)
    
    # Reseta o estado do jogo
    cartas_viradas = []
    pares_encontrados = []
    jogadas = 0
    inicio_tempo = time.time()

# Função para verificar se o clique foi no botão de reiniciar
def clique_botao_reiniciar(pos):
    x, y = pos
    return LARGURA - 150 <= x <= LARGURA - 20 and 45 <= y <= 75

# Função para mostrar tela de fim de jogo
def mostrar_vitoria():
    # Desenha um overlay semi-transparente
    overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))  # Preto semi-transparente
    tela.blit(overlay, (0, 0))
    
    # Mensagem de vitória
    texto_vitoria = fonte.render("Parabéns! Você venceu!", True, DOURADO)
    texto_jogadas = fonte_pequena.render(f"Total de jogadas: {jogadas}", True, BRANCO)
    
    tempo_decorrido = int(time.time() - inicio_tempo)
    minutos = tempo_decorrido // 60
    segundos = tempo_decorrido % 60
    texto_tempo = fonte_pequena.render(f"Tempo total: {minutos:02d}:{segundos:02d}", True, BRANCO)
    
    tela.blit(texto_vitoria, (LARGURA//2 - texto_vitoria.get_width()//2, ALTURA//2 - 50))
    tela.blit(texto_jogadas, (LARGURA//2 - texto_jogadas.get_width()//2, ALTURA//2))
    tela.blit(texto_tempo, (LARGURA//2 - texto_tempo.get_width()//2, ALTURA//2 + 40))
    
    # Botão para jogar novamente
    pygame.draw.rect(tela, VERDE, (LARGURA//2 - 75, ALTURA//2 + 80, 150, 40))
    texto_novamente = fonte_pequena.render("Jogar Novamente", True, PRETO)
    tela.blit(texto_novamente, (LARGURA//2 - texto_novamente.get_width()//2, ALTURA//2 + 90))

# Loop principal do jogo
relogio = pygame.time.Clock()
jogo_terminado = False

while True:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:  # Clique esquerdo
            pos = pygame.mouse.get_pos()
            
            if clique_botao_reiniciar(pos):
                reiniciar_jogo()
                jogo_terminado = False
            elif jogo_terminado:
                # Verifica se clicou no botão "Jogar Novamente"
                if LARGURA//2 - 75 <= pos[0] <= LARGURA//2 + 75 and ALTURA//2 + 80 <= pos[1] <= ALTURA//2 + 120:
                    reiniciar_jogo()
                    jogo_terminado = False
            else:
                carta = obter_carta_clicada(pos)
                if carta and carta not in pares_encontrados and carta not in cartas_viradas and len(cartas_viradas) < 2:
                    cartas_viradas.append(carta)
                    if len(cartas_viradas) == 2:
                        jogo_terminado = verificar_par()
    
    # Desenha o fundo
    tela.fill((50, 50, 50))  # Cinza escuro
    
    # Desenha o painel de informações
    desenhar_painel_informacoes()
    
    # Desenha as cartas
    for linha in range(LINHAS):
        for coluna in range(COLUNAS):
            desenhar_carta(linha, coluna)
    
    # Mostra tela de vitória se o jogo terminou
    if jogo_terminado:
        mostrar_vitoria()
    
    # Atualiza a tela
    pygame.display.flip()
    relogio.tick(30)  # 30 FPS