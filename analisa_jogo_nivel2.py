import math
import tkinter as tk
import os

def analisar_percurso(ficheiro_percurso):
    if not os.path.exists(ficheiro_percurso):
        print("Ficheiro de percurso não encontrado.")
        return

    # Ler percurso do ficheiro
    percurso = []
    with open(ficheiro_percurso, "r") as f:
        for linha in f:
            x, y = map(int, linha.strip().split(","))
            percurso.append((x, y))

    # Garantir que há dados suficientes
    if len(percurso) < 2:
        print("Dados insuficientes para análise.")
        return

    # Analisar dados
    dist_total = 0
    mudancas_direcao = 0
    velocidades = []
    ultimo_x, ultimo_y = percurso[0]

    for x, y in percurso[1:]:
        # Calcular distância
        dist = math.sqrt((x - ultimo_x) ** 2 + (y - ultimo_y) ** 2)
        dist_total += dist

        # Calcular mudanças de direção
        if velocidades:
            delta_x = x - ultimo_x
            delta_y = y - ultimo_y
            angulo = math.degrees(math.atan2(delta_y, delta_x))
            if abs(velocidades[-1] - angulo) > 45:
                mudancas_direcao += 1
            velocidades.append(angulo)
        else:
            velocidades.append(0)

        ultimo_x, ultimo_y = x, y

    # Velocidade média
    tempo_total = len(percurso) / 30  # Assume 30 frames por segundo
    vel_media = dist_total / tempo_total

    # Gerar feedback
    feedback = []
    if vel_media < 10:
        feedback.append("Movimento lento. Tenta ser mais rápido e constante.")
    elif vel_media > 50:
        feedback.append("Movimento rápido e eficiente. Continua assim!")
    else:
        feedback.append("Boa velocidade. Tenta manter a consistência.")

    # Ajustar proporção para considerar movimento irregular
    proporcao_irregularidade = mudancas_direcao / len(percurso)
    if proporcao_irregularidade > 0.25:  # Aumentado o limite para 20% de mudanças bruscas
        feedback.append("Movimento irregular. Tenta movimentos mais suaves.")
    else:
        feedback.append("Movimento suave e controlado. Bom trabalho!")

    # Mostrar feedback numa janela
    janela_feedback = tk.Tk()
    janela_feedback.title("Análise do Movimento")
    janela_feedback.geometry("400x300")

    tk.Label(janela_feedback, text="Análise do Percurso", font=("Helvetica", 16, "bold")).pack(pady=10)
    tk.Label(janela_feedback, text=f"Distância Total: {dist_total:.2f} px", font=("Helvetica", 12)).pack(pady=5)
    tk.Label(janela_feedback, text=f"Velocidade Média: {vel_media:.2f} px/s", font=("Helvetica", 12)).pack(pady=5)
    tk.Label(janela_feedback, text=f"Mudanças de Direção: {mudancas_direcao}", font=("Helvetica", 12)).pack(pady=5)

    tk.Label(janela_feedback, text="Feedback:", font=("Helvetica", 14, "bold")).pack(pady=10)
    for item in feedback:
        tk.Label(janela_feedback, text=f"- {item}", font=("Helvetica", 12), wraplength=400, justify="left").pack(pady=2)

    tk.Button(janela_feedback, text="Fechar", command=janela_feedback.destroy).pack(pady=10)

    janela_feedback.mainloop()
