import cv2
import mediapipe as mp
import random
import time
import os
import pygame  # Biblioteca para som
#from playsound import playsound  # Para tocar som

def iniciar_jogo2_n2(username):
    
    # Criar ficheiro de resultados, se necessário
    pasta = f"resultados/resultados_{username}.txt"
    if not os.path.exists(pasta):
        with open(pasta, "w") as f:
            f.write("Histórico de Pontuações:\n")

    # Nome do jogo
    nome_jogo = "Jogo Alternar Braços Nível 2"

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
        
    # Inicializar MediaPipe
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(static_image_mode=False, max_num_hands=2, min_detection_confidence=0.5)
    mp_drawing = mp.solutions.drawing_utils

   # Configuração inicial
    alvo = {'x': random.randint(350, 600), 'y': random.randint(100, 400), 'radius': 30, 'cor': (0, 0, 255)}
    lado_atual = random.choice(["direita", "esquerda"])  # Começa com um lado aleatório
    pontuacao = 0
    tempo_inicial = time.time()
    duracao_jogo = 60  # Duração do jogo em segundos
    
    # Inicializar câmara
    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Espelhar a imagem para facilitar a interação
        frame = cv2.flip(frame, 1)
        altura, largura, _ = frame.shape
        
        # Divisão do frame
        linha_divisoria = largura // 2

        # Converter para RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Processar a imagem com MediaPipe
        resultados = hands.process(rgb_frame)
        
        # Ajustar o tamanho do alvo dinamicamente
        if pontuacao > 0 and pontuacao % 3 == 0:  # A cada 3 pontos, o alvo diminui
            alvo['radius'] = max(10, alvo['radius'] - 2)
        elif pontuacao % 5 == 0:  # A cada 5 pontos, o alvo aumenta
            alvo['radius'] = min(50, alvo['radius'] + 2)


        # Desenhar o alvo
        cv2.circle(frame, (alvo['x'], alvo['y']), alvo['radius'], alvo['cor'], -1)

        # Divisão visual do ecrã
        cv2.line(frame, (linha_divisoria, 0), (linha_divisoria, altura), (255, 255, 255), 2)

        # Detetar mãos
        if resultados.multi_hand_landmarks and resultados.multi_handedness:
            for idx, hand_landmarks in enumerate(resultados.multi_hand_landmarks):
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Verificar a mão (esquerda ou direita)
                hand_label = resultados.multi_handedness[idx].classification[0].label
                
                # Coordenadas do dedo indicador
                x_dedo = int(hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP].x * largura)
                y_dedo = int(hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP].y * altura)

                # Desenhar ponto do dedo indicador
                cv2.circle(frame, (x_dedo, y_dedo), 10, (255, 0, 0), -1)
                # Verificar se "tocou" no alvo e se está na metade incorreta
                if ((x_dedo - alvo['x']) ** 2 + (y_dedo - alvo['y']) ** 2) ** 0.5 < alvo['radius']:
                    if (lado_atual == "direita" and hand_label == "Left" and x_dedo > linha_divisoria) or \
                       (lado_atual == "esquerda" and hand_label == "Right" and x_dedo < linha_divisoria):
                        pontuacao -= 1
                        # Tocar som perder
                        if som_incorreto: 
                            som_incorreto.stop()  # Parar o som anterior
                            som_incorreto.play()  # Tocar o novo som
                         # Alternar o lado do alvo
                        if lado_atual == "direita":
                             lado_atual = "esquerda"
                             alvo = {
                                 'x': random.randint(50, linha_divisoria - 50),
                                 'y': random.randint(100, altura - 100),
                                 'radius': 30,
                                 'cor': (0, 255, 0)
                             }
                        else:
                             lado_atual = "direita"
                             alvo = {
                                 'x': random.randint(linha_divisoria + 50, largura - 50),
                                 'y': random.randint(100, altura - 100),
                                 'radius': 30,
                                 'cor': (0, 0, 255)}
                # Verificar se "tocou" no alvo e se está na metade correta
                if ((x_dedo - alvo['x']) ** 2 + (y_dedo - alvo['y']) ** 2) ** 0.5 < alvo['radius']:
                    if (lado_atual == "direita" and hand_label == "Right" and x_dedo > linha_divisoria) or \
                       (lado_atual == "esquerda" and hand_label == "Left" and x_dedo < linha_divisoria):
                        pontuacao += 1
                        # Tocar som ao ganhar um ponto
                        if som_correto:
                            som_correto.stop()
                            som_correto.play()
                        # Escolher lado aleatório para o próximo alvo
                        lado_atual = random.choice(["direita", "esquerda"])
                        if lado_atual == "direita":
                          alvo = {
                              'x': random.randint(linha_divisoria + 50, largura - 50),
                              'y': random.randint(100, altura - 100),
                              'radius': alvo['radius'],
                              'cor': (0, 0, 255)
                          }
                        else:
                          alvo = {
                              'x': random.randint(50, linha_divisoria - 50),
                              'y': random.randint(100, altura - 100),
                              'radius': alvo['radius'],
                              'cor': (0, 255, 0)
                          }

                    

        # Mostrar pontuação e tempo
        tempo_restante = max(0, duracao_jogo - int(time.time() - tempo_inicial))
        cv2.putText(frame, f"Pontuacao: {pontuacao}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.putText(frame, f"Tempo: {tempo_restante}s", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

        # Mostrar frame
        cv2.imshow("Jogo - Toque no Alvo", frame)

        # Terminar jogo após o tempo ou pressionando 'q'
        if cv2.waitKey(1) & 0xFF == ord('q') or tempo_restante <= 0:
            break

    # Guardar pontuação, data, hora e nome do jogo
    with open(pasta, "a") as f:
        data_hora = time.strftime('%Y-%m-%d %H:%M:%S')
        f.write(f"Pontuação: {pontuacao} | Jogo: {nome_jogo} | Data: {data_hora}\n")

    # Encerrar
    cap.release()
    cv2.destroyAllWindows()

    print(f"Jogo terminado! Pontuação: {pontuacao}. Resultados guardados em {pasta}.")

