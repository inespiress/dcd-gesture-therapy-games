import cv2
import mediapipe as mp
import random
import time
import os
import pygame
from analisa_jogo_nivel2 import analisar_percurso

# Função para iniciar o jogo
def iniciar_jogo_cores(username):
    # Inicializar pygame para som
    pygame.mixer.init()

    # Criar ficheiro de resultados, se necessário
    pasta = f"resultados/resultados_{username}.txt"
    if not os.path.exists(pasta):
        with open(pasta, "w") as f:
            f.write("Histórico de Pontuações:\n")

    # Nome do jogo
    nome_jogo = "Jogo das Cores"

    # Sons
    som_ponto = "blimp.wav" 
    som_erro = "error.wav"   # Som ao errar
    
    # Pré-carregar o som
    try:
        som_correto = pygame.mixer.Sound(som_ponto)
        som_incorreto = pygame.mixer.Sound(som_erro)
    except pygame.error as e:
        print(f"Erro ao carregar os sons: {e}")
        som_correto = None
        som_incorreto = None
        
    # Configurações iniciais
    cores = [(0, 0, 255), (0, 255, 0), (255, 0, 0)]  # Vermelho, Verde, Azul
    nomes_cores = ["vermelha", "verde", "azul"]
    largura_tela, altura_tela = 640, 480
    duracao_jogo = 60  # Duração do jogo em segundos

    # Inicializar MediaPipe
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1, min_detection_confidence=0.5)
    mp_drawing = mp.solutions.drawing_utils

    # Lista para guardar o percurso da mão
    percurso = []

    # Inicializar câmara
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Erro ao acessar a câmara.")
        return

    # Configurar posições fixas das bolas coloridas no topo do ecrã
    posicoes_bolas = [
        (int(largura_tela * (i + 1) / (len(cores) + 1)), 50) for i in range(len(cores))
    ]
    cor_alvo = random.choice(cores)  # Escolher cor inicial
    nome_cor_alvo = nomes_cores[cores.index(cor_alvo)]

    # Configurar bola branca controlada pelo jogador no fundo do ecrã
    bola_branca_pos = [largura_tela // 2, altura_tela - 50]
    bola_branca_raio = 20

    pontuacao = 0
    tempo_inicial = time.time()
    arrastando = False  # Indica se a bola branca está sendo arrastada

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Espelhar a imagem para facilitar a interação
        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (largura_tela, altura_tela))
        altura, largura, _ = frame.shape

        # Converter para RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Processar a imagem com MediaPipe
        resultados = hands.process(rgb_frame)

        # Desenhar as bolas coloridas
        for posicao, cor in zip(posicoes_bolas, cores):
            cv2.circle(frame, posicao, 30, cor, -1)

        # Desenhar bola branca
        cv2.circle(frame, tuple(bola_branca_pos), bola_branca_raio, (255, 255, 255), -1)

        # Mensagem do alvo
        cv2.putText(frame, f"Arraste para a bola {nome_cor_alvo}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Detetar mãos
        if resultados.multi_hand_landmarks:
            for hand_landmarks in resultados.multi_hand_landmarks:
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Coordenadas do dedo indicador
                x_dedo = int(hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP].x * largura)
                y_dedo = int(hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP].y * altura)
                # Adicionar as coordenadas ao percurso
                percurso.append((x_dedo, y_dedo))
                # Verificar proximidade do dedo com a bola branca
                distancia = ((x_dedo - bola_branca_pos[0]) ** 2 + (y_dedo - bola_branca_pos[1]) ** 2) ** 0.5
                if distancia < bola_branca_raio:
                    arrastando = True

                # Atualizar posição da bola branca apenas se estiver sendo arrastada
                if arrastando:
                    bola_branca_pos[0] = x_dedo
                    bola_branca_pos[1] = y_dedo
                else:
                    arrastando = False

        # Verificar colisão com as bolas coloridas
        for i, posicao in enumerate(posicoes_bolas):
            if ((bola_branca_pos[0] - posicao[0]) ** 2 + (bola_branca_pos[1] - posicao[1]) ** 2) ** 0.5 < 30:
                if cores[i] == cor_alvo:
                    pontuacao += 1
                    if som_correto:
                        som_correto.stop()
                        som_correto.play()
                    cor_alvo = random.choice(cores)
                    nome_cor_alvo = nomes_cores[cores.index(cor_alvo)]
                    bola_branca_pos = [largura_tela // 2, altura_tela - 50]  # Resetar posição da bola branca
                    arrastando = False  # Parar o arraste
            # Atingiu uma bola de cor diferente do alvo
            if ((bola_branca_pos[0] - posicao[0]) ** 2 + (bola_branca_pos[1] - posicao[1]) ** 2) ** 0.5 < 30:
                    if cores[i] != cor_alvo:
                        pontuacao -= 1
                    if som_incorreto:
                        som_incorreto.stop()
                        som_incorreto.play()
                    bola_branca_pos = [largura_tela // 2, altura_tela - 50]  # Resetar posição da bola branca
                    arrastando = False  # Parar o arraste
        # Mostrar pontuação e tempo
        tempo_restante = max(0, duracao_jogo - int(time.time() - tempo_inicial))
        cv2.putText(frame, f"Pontuacao: {pontuacao}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(frame, f"Tempo: {tempo_restante}s", (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Mostrar frame
        cv2.imshow("Jogo - Arraste para o Alvo", frame)

        # Terminar jogo após o tempo ou pressionando 'q'
        if cv2.waitKey(1) & 0xFF == ord('q') or tempo_restante <= 0:
            break

    # Encerrar
    cap.release()
    cv2.destroyAllWindows()
    # Guardar percurso num ficheiro único
    pasta_percursos = "percursos"
    if not os.path.exists(pasta_percursos):
        os.makedirs(pasta_percursos)  # Cria a pasta se não existir

    # Adicionar data, hora e tipo de jogo ao nome do ficheiro
    data_hora_atual = time.strftime("%Y-%m-%d_%H-%M-%S")
    percurso_ficheiro = os.path.join(
        pasta_percursos,
        f"percurso_{username}_Jogo_Apanhar_Bola_{data_hora_atual}.txt"
    )
    with open(percurso_ficheiro, "w") as f:
        for x, y in percurso:
            f.write(f"{x},{y}\n")

    print(f"Percurso guardado em {percurso_ficheiro}")
    # Guardar pontuação no ficheiro
    with open(pasta, "a") as f:
        data_hora = time.strftime('%Y-%m-%d %H:%M:%S')
        f.write(f"Pontuação: {pontuacao} | Jogo: {nome_jogo} | Data: {data_hora}\n")

    # Mostrar pontuação final
    print(f"Jogo terminado! Pontuação final: {pontuacao}. Resultados guardados em {pasta}.")
    # Chamar análise do percurso
    analisar_percurso(percurso_ficheiro)
######################################################################################################################
# Função para iniciar o jogo
def iniciar_jogo_cores2(username):
    # Inicializar pygame para som
    pygame.mixer.init()

    # Criar ficheiro de resultados, se necessário
    pasta = f"resultados_{username}.txt"
    if not os.path.exists(pasta):
        with open(pasta, "w") as f:
            f.write("Histórico de Pontuações:\n")

    # Nome do jogo
    nome_jogo = "Jogo das Cores Nível 2"

    # Sons
    som_ponto = "blimp.wav" 
    som_erro = "error.wav"   # Som ao errar
    
    # Pré-carregar o som
    try:
        som_correto = pygame.mixer.Sound(som_ponto)
        som_incorreto = pygame.mixer.Sound(som_erro)
    except pygame.error as e:
        print(f"Erro ao carregar os sons: {e}")
        som_correto = None
        som_incorreto = None
    # Configurações iniciais
    cores_nivel_2 = [(0, 0, 255), (0, 255, 0), (255, 0, 0), (255, 20, 147), (0, 255, 255)]  
    nomes_cores_nivel_2 = ["vermelha", "verde", "azul", "roxo", "amarelo"]

    largura_tela, altura_tela = 640, 480
    duracao_jogo = 60  # Duração do jogo em segundos

    # Inicializar MediaPipe
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1, min_detection_confidence=0.5)
    mp_drawing = mp.solutions.drawing_utils
    
    # Lista para guardar o percurso da mão
    percurso = []
    
    # Inicializar câmara
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Erro ao acessar a câmara.")
        return

    # Configurar posições fixas das bolas coloridas no topo do ecrã
    posicoes_bolas = [
        (int(largura_tela * (i + 1) / (len(cores_nivel_2) + 1)), 50) for i in range(len(cores_nivel_2))
    ]
    cor_alvo = random.choice(cores_nivel_2)  # Escolher cor inicial
    nome_cor_alvo = nomes_cores_nivel_2[cores_nivel_2.index(cor_alvo)]

    # Configurar bola branca controlada pelo jogador no fundo do ecrã
    bola_branca_pos = [largura_tela // 2, altura_tela - 50]
    bola_branca_raio = 20

    pontuacao = 0
    tempo_inicial = time.time()
    arrastando = False  # Indica se a bola branca está sendo arrastada

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Espelhar a imagem para facilitar a interação
        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (largura_tela, altura_tela))
        altura, largura, _ = frame.shape

        # Converter para RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Processar a imagem com MediaPipe
        resultados = hands.process(rgb_frame)

        # Desenhar as bolas coloridas
        for posicao, cor in zip(posicoes_bolas, cores_nivel_2):
            cv2.circle(frame, posicao, 30, cor, -1)

        # Desenhar bola branca
        cv2.circle(frame, tuple(bola_branca_pos), bola_branca_raio, (255, 255, 255), -1)

        # Mensagem do alvo
        cv2.putText(frame, f"Arraste para a bola {nome_cor_alvo}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Detetar mãos
        if resultados.multi_hand_landmarks:
            for hand_landmarks in resultados.multi_hand_landmarks:
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Coordenadas do dedo indicador
                x_dedo = int(hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP].x * largura)
                y_dedo = int(hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP].y * altura)
                # Adicionar as coordenadas ao percurso
                percurso.append((x_dedo, y_dedo))
                # Verificar proximidade do dedo com a bola branca
                distancia = ((x_dedo - bola_branca_pos[0]) ** 2 + (y_dedo - bola_branca_pos[1]) ** 2) ** 0.5
                if distancia < bola_branca_raio:
                    arrastando = True

                # Atualizar posição da bola branca apenas se estiver sendo arrastada
                if arrastando:
                    bola_branca_pos[0] = x_dedo
                    bola_branca_pos[1] = y_dedo
                else:
                    arrastando = False

         # Verificar colisão com as bolas coloridas
        for i, posicao in enumerate(posicoes_bolas):
             if ((bola_branca_pos[0] - posicao[0]) ** 2 + (bola_branca_pos[1] - posicao[1]) ** 2) ** 0.5 < 30:
                 if cores_nivel_2[i] == cor_alvo:
                     pontuacao += 1
                     if som_correto:
                         som_correto.stop()
                         som_correto.play()
                     cor_alvo = random.choice(cores_nivel_2)
                     nome_cor_alvo = nomes_cores_nivel_2[cores_nivel_2.index(cor_alvo)]
                     bola_branca_pos = [largura_tela // 2, altura_tela - 50]  # Resetar posição da bola branca
                     arrastando = False  # Parar o arraste
             # Atingiu uma bola de cor diferente do alvo
             if ((bola_branca_pos[0] - posicao[0]) ** 2 + (bola_branca_pos[1] - posicao[1]) ** 2) ** 0.5 < 30:
                     if cores_nivel_2[i] != cor_alvo:
                         pontuacao -= 1
                     if som_incorreto:
                         som_incorreto.stop()
                         som_incorreto.play()
                     bola_branca_pos = [largura_tela // 2, altura_tela - 50]  # Resetar posição da bola branca
                     arrastando = False  # Parar o arraste

        # Mostrar pontuação e tempo
        tempo_restante = max(0, duracao_jogo - int(time.time() - tempo_inicial))
        cv2.putText(frame, f"Pontuacao: {pontuacao}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(frame, f"Tempo: {tempo_restante}s", (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Mostrar frame
        cv2.imshow("Jogo - Arraste para o Alvo", frame)

        # Terminar jogo após o tempo ou pressionando 'q'
        if cv2.waitKey(1) & 0xFF == ord('q') or tempo_restante <= 0:
            break

    # Encerrar
    cap.release()
    cv2.destroyAllWindows()
    
    # Guardar percurso num ficheiro único
    pasta_percursos = "percursos"
    if not os.path.exists(pasta_percursos):
        os.makedirs(pasta_percursos)  # Cria a pasta se não existir

    # Adicionar data, hora e tipo de jogo ao nome do ficheiro
    data_hora_atual = time.strftime("%Y-%m-%d_%H-%M-%S")
    percurso_ficheiro = os.path.join(
        pasta_percursos,
        f"percurso_{username}_Jogo_Apanhar_Bola_{data_hora_atual}.txt"
    )
    with open(percurso_ficheiro, "w") as f:
        for x, y in percurso:
            f.write(f"{x},{y}\n")

    print(f"Percurso guardado em {percurso_ficheiro}")
    
    # Guardar pontuação no ficheiro
    with open(pasta, "a") as f:
        data_hora = time.strftime('%Y-%m-%d %H:%M:%S')
        f.write(f"Pontuação: {pontuacao} | Jogo: {nome_jogo} | Data: {data_hora}\n")

    # Mostrar pontuação final
    print(f"Jogo terminado! Pontuação final: {pontuacao}. Resultados guardados em {pasta}.")
    # Chamar análise do percurso
    analisar_percurso(percurso_ficheiro)