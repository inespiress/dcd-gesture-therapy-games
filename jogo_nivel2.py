import cv2
import mediapipe as mp
import random
import time
import os
import pygame  # Biblioteca para som
from datetime import datetime  # Para obter data e hora
from analisa_jogo_nivel2 import analisar_percurso  # Importar a função de análise

def iniciar_jogo_nivel2(username):
    # Inicializar pygame para som
    pygame.mixer.init()

    # Criar ficheiro de resultados, se necessário
    pasta = f"resultados/resultados_{username}.txt"
    if not os.path.exists(pasta):
        with open(pasta, "w") as f:
            f.write("Histórico de Pontuações:\n")

    # Nome do jogo
    nome_jogo = "Jogo Apanhar Bola Nível 2"

    # Sons
    som_ponto = "blimp.wav"
    som_erro = "error.wav"

    # Pré-carregar os sons
    try:
        som_verde = pygame.mixer.Sound(som_ponto)
        som_vermelho = pygame.mixer.Sound(som_erro)
    except pygame.error as e:
        print(f"Erro ao carregar os sons: {e}")
        som_verde = None
        som_vermelho = None

    # Inicializar MediaPipe
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1, min_detection_confidence=0.5)
    mp_drawing = mp.solutions.drawing_utils

    # Configuração inicial
    alvo_verde = {'x': random.randint(100, 500), 'y': random.randint(100, 400), 'radius': 30, 'color': (0, 255, 0)}
    alvo_vermelho = {'x': random.randint(100, 500), 'y': random.randint(100, 400), 'radius': 30, 'color': (0, 0, 255)}
    pontuacao = 0
    vidas = 3
    tempo_inicial = time.time()
    duracao_jogo = 60  # Duração do jogo em segundos

    # Lista para guardar o percurso da mão
    percurso = []

    def reposicionar_alvo_vermelho():
        for _ in range(100):  # Máximo de 100 tentativas
            novo_x = random.randint(100, largura - 100)
            novo_y = random.randint(100, altura - 100)
            distancia = ((novo_x - alvo_verde['x']) ** 2 + (novo_y - alvo_verde['y']) ** 2) ** 0.5
            if distancia > alvo_verde['radius'] * 10:  # Distância mínima entre os alvos
                return novo_x, novo_y
        # Retornar posição aleatória se falhar
        return random.randint(100, largura - 100), random.randint(100, altura - 100)

    # Inicializar câmara
    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Espelhar a imagem para facilitar a interação
        frame = cv2.flip(frame, 1)
        altura, largura, _ = frame.shape

        # Converter para RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Processar a imagem com MediaPipe
        resultados = hands.process(rgb_frame)

        # Desenhar alvos
        cv2.circle(frame, (alvo_verde['x'], alvo_verde['y']), alvo_verde['radius'], alvo_verde['color'], -1)
        cv2.circle(frame, (alvo_vermelho['x'], alvo_vermelho['y']), alvo_vermelho['radius'], alvo_vermelho['color'], -1)

        # Detetar mãos
        if resultados.multi_hand_landmarks:
            for hand_landmarks in resultados.multi_hand_landmarks:
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Coordenadas do dedo indicador
                x_dedo = int(hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP].x * largura)
                y_dedo = int(hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP].y * altura)

                # Adicionar as coordenadas ao percurso
                percurso.append((x_dedo, y_dedo))

                # Verificar se "tocou" no alvo verde
                if ((x_dedo - alvo_verde['x']) ** 2 + (y_dedo - alvo_verde['y']) ** 2) ** 0.5 < alvo_verde['radius']:
                    pontuacao += 1
                    alvo_verde['x'] = random.randint(100, largura - 100)
                    alvo_verde['y'] = random.randint(100, altura - 100)
                    alvo_vermelho['x'], alvo_vermelho['y'] = reposicionar_alvo_vermelho()
                    if som_verde:
                        som_verde.stop()
                        som_verde.play()

                # Verificar se "tocou" no alvo vermelho
                if ((x_dedo - alvo_vermelho['x']) ** 2 + (y_dedo - alvo_vermelho['y']) ** 2) ** 0.5 < alvo_vermelho['radius']:
                    vidas -= 1
                    alvo_vermelho['x'], alvo_vermelho['y'] = reposicionar_alvo_vermelho()
                    alvo_verde['x'] = random.randint(100, largura - 100)
                    alvo_verde['y'] = random.randint(100, altura - 100)
                    if som_vermelho:
                        som_vermelho.stop()
                        som_vermelho.play()

        # Mostrar pontuação, vidas e tempo
        tempo_restante = max(0, duracao_jogo - int(time.time() - tempo_inicial))
        cv2.putText(frame, f"Pontuacao: {pontuacao}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.putText(frame, f"Vidas: {vidas}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.putText(frame, f"Tempo: {tempo_restante}s", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

        # Mostrar frame
        cv2.imshow("Jogo do Dedo Nível 2", frame)

        # Terminar jogo se vidas forem 0 ou tempo acabar
        if cv2.waitKey(1) & 0xFF == ord('q') or vidas <= 0 or tempo_restante <= 0:
            break

    # Guardar percurso num ficheiro único
    pasta_percursos = "percursos"
    if not os.path.exists(pasta_percursos):
        os.makedirs(pasta_percursos)  # Cria a pasta se não existir

    # Adicionar data, hora e tipo de jogo ao nome do ficheiro
    data_hora_atual = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    percurso_ficheiro = os.path.join(
        pasta_percursos,
        f"percurso_{username}_Jogo_Apanhar_Bola_Nivel2_{data_hora_atual}.txt"
    )
    with open(percurso_ficheiro, "w") as f:
        for x, y in percurso:
            f.write(f"{x},{y}\n")

    print(f"Percurso guardado em {percurso_ficheiro}")

    # Guardar pontuação, data, hora e nome do jogo
    with open(pasta, "a") as f:
        data_hora = time.strftime('%Y-%m-%d %H:%M:%S')
        f.write(f"Pontuação: {pontuacao} | Jogo: {nome_jogo} | Data: {data_hora}\n")

    # Encerrar
    cap.release()
    cv2.destroyAllWindows()

    print(f"Jogo terminado! Pontuação: {pontuacao}. Vidas restantes: {vidas}. Resultados guardados em {pasta}.")

    # Chamar análise do percurso
    analisar_percurso(percurso_ficheiro)
