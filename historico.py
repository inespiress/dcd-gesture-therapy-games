import tkinter as tk
from tkinter import Toplevel
import os
from collections import defaultdict

def mostrar_historico(username):
    pasta = f"resultados/resultados_{username}.txt"

    if not os.path.exists(pasta):
        tk.messagebox.showwarning("📂 Histórico Vazio", "Ainda não tens jogos registados! 🎮")
        return

    # Organizar dados por jogo
    historico_por_jogo = defaultdict(list)
    with open(pasta, "r") as f:
        for linha in f:
            if "Pontuação:" in linha and "Jogo:" in linha:
                try:
                    # Extrair dados do histórico
                    pontuacao = linha.split("Pontuação:")[1].split("|")[0].strip()
                    jogo = linha.split("Jogo:")[1].split("|")[0].strip()
                    data_hora = linha.split("Data:")[1].strip()
                    historico_por_jogo[jogo].append(f"⭐ Pontuação: {pontuacao} | 🕒 Data: {data_hora}")
                except (IndexError, ValueError):
                    print(f"Erro ao processar linha: {linha}")

    # Criar janela para exibir o histórico
    historico_window = Toplevel()
    historico_window.title(f"📜 Histórico de {username}")
    historico_window.geometry("700x500")
    historico_window.configure(bg="#f7f7f7")

    # Adicionar secções para cada jogo
    canvas = tk.Canvas(historico_window, bg="#f7f7f7", highlightthickness=0)
    scrollbar = tk.Scrollbar(historico_window, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#f7f7f7")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="n")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    for jogo, entradas in historico_por_jogo.items():
        # Cabeçalho de cada jogo
        secao_frame = tk.Frame(scrollable_frame, bg="#d9f1ff", pady=5, padx=5, bd=1, relief="solid")
        secao_frame.pack(fill="x", pady=10, padx=5)
        tk.Label(
            secao_frame,
            text=f"🎮 {jogo}",
            font=("Helvetica", 16, "bold"),
            bg="#d9f1ff",
            fg="#034efc",
            justify="center",
            anchor="center"
        ).pack()

        for entrada in entradas:
            # Detalhes de cada entrada
            entrada_label = tk.Label(
                scrollable_frame,
                text=entrada,
                font=("Helvetica", 12),
                bg="#f7f7f7",
                justify="center",
                anchor="center"
            )
            entrada_label.pack(fill="x", padx=15, pady=2)

    # Botão para fechar a janela
    close_button = tk.Button(
        historico_window,
        text="❌ Fechar",
        command=historico_window.destroy,
        bg="#034efc",
        fg="white",
        font=("Helvetica", 12),
        bd=0,
        width=15
    )
    close_button.pack(pady=10)
