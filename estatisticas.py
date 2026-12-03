import tkinter as tk
from tkinter import Toplevel
import os
from collections import defaultdict
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


def mostrar_estatisticas(username):
    pasta = f"resultados/resultados_{username}.txt"

    if not os.path.exists(pasta):
        tk.messagebox.showwarning("Sem Dados", "❌ Não há dados para exibir.")
        return

    # Função auxiliar para processar dados de um jogo específico
    def processar_dados(jogo_nome):
        pontuacoes_por_dia = defaultdict(list)
        with open(pasta, "r") as f:
            for linha in f:
                #if "Pontuação" in linha and f"Jogo: {jogo_nome}" in linha:
                if "Pontuação" in linha and linha.split("|")[1].strip() == f"Jogo: {jogo_nome}":
                    try:
                        pontuacao = int(linha.split("Pontuação:")[1].split("|")[0].strip())
                        data = linha.split("Data:")[1].strip().split(" ")[0]
                        pontuacoes_por_dia[data].append(pontuacao)
                    except (ValueError, IndexError) as e:
                        print(f"Erro ao processar linha: {linha} - {e}")
        dias = sorted(pontuacoes_por_dia.keys())
        medias = [sum(pontuacoes_por_dia[dia]) / len(pontuacoes_por_dia[dia]) for dia in dias]
        return dias, medias

    # Processar dados para todos os jogos
    dados_jogos = {
        "🎯 Jogo Apanhar Bola": processar_dados("Jogo Apanhar Bola"),
        "🎯 Jogo Apanhar Bola Nível 2": processar_dados("Jogo Apanhar Bola Nível 2"),
        "💪 Jogo Alternar Braços": processar_dados("Jogo Alternar Braços"),
        "💪 Jogo Alternar Braços Nível 2": processar_dados("Jogo Alternar Braços Nível 2"),
        "🎨 Jogo das Cores": processar_dados("Jogo das Cores"),
        "🎨 Jogo das Cores Nível 2": processar_dados("Jogo das Cores Nível 2"),
    }

    # Função para criar e mostrar o gráfico de um jogo específico
    def mostrar_grafico(jogo_nome, dias, medias):
        if not medias:
            tk.messagebox.showinfo("Sem Dados", f"❌ Não há pontuações suficientes para o {jogo_nome}.")
            return

        # Criar uma nova janela para o gráfico
        estatisticas_window = Toplevel()
        estatisticas_window.title(f"📊 Progresso de {username} - {jogo_nome}")
        estatisticas_window.geometry("900x700")
        estatisticas_window.configure(bg="#f0f8ff")

        # Criar o gráfico
        fig, ax = plt.subplots(figsize=(9, 6))
        ax.set_facecolor("#f9f9f9")
        ax.plot(
            dias,
            medias,
            marker='o',
            markersize=10,
            linestyle='-',
            color='#4CAF50',
            label=f"{jogo_nome} 📈",
        )

        # Adicionar detalhes
        for i, txt in enumerate(medias):
            ax.annotate(f"{txt:.1f}", (i, medias[i]), fontsize=10, color="darkgreen", weight="bold")

        ax.set_title(f"Progresso - {jogo_nome} 🌟", fontsize=18, color="#4CAF50")
        ax.set_xlabel("Dias 🗓️", fontsize=14, color="#4682b4")
        ax.set_ylabel("Média de Pontuações 🏆", fontsize=14, color="#4682b4")
        ax.grid(True, linestyle='--', alpha=0.6, color='gray')
        ax.legend(fontsize=12, loc="upper left")
        ax.tick_params(axis='x', rotation=45, labelsize=10)
        ax.tick_params(axis='y', labelsize=10)

        # Integrar o gráfico na janela Tkinter
        canvas = FigureCanvasTkAgg(fig, master=estatisticas_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Botão para fechar a janela
        tk.Button(
            estatisticas_window,
            text="Fechar",
            command=estatisticas_window.destroy,
            font=("Helvetica", 12),
            bg="#4CAF50",
            fg="white",
            width=20,
        ).pack(pady=10)

    # Criar janela principal com botões para cada jogo
    menu_window = tk.Tk()
    menu_window.title(f"📈 Estatísticas de {username}")
    menu_window.geometry("450x500")
    menu_window.configure(bg="#E6F7FF")

    tk.Label(
        menu_window,
        text="📊 Seleciona um jogo",
        font=("Helvetica", 16, "bold"),
        fg="#ff4500",
        bg="#E6F7FF",
    ).pack(pady=20)

    # Criar um botão para cada jogo
    for jogo_nome, (dias, medias) in dados_jogos.items():
        tk.Button(
            menu_window,
            text=jogo_nome,
            command=lambda jogo=jogo_nome, d=dias, m=medias: mostrar_grafico(jogo, d, m),
            font=("Helvetica", 12),
            width=35,
            bg="#85C1E9",
            fg="white",
        ).pack(pady=5)

    # Botão para fechar o menu
    tk.Button(
        menu_window,
        text="❌ Sair",
        command=menu_window.destroy,
        font=("Helvetica", 12),
        width=35,
        bg="#ff6347",
        fg="white",
    ).pack(pady=10)

    menu_window.mainloop()
