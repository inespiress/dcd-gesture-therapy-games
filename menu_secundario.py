import tkinter as tk
import os
from jogo import iniciar_jogo
from jogo_com_2_maos import iniciar_jogo_2
from jogo_cores import iniciar_jogo_cores, iniciar_jogo_cores2
from estatisticas import mostrar_estatisticas
from historico import mostrar_historico
from jogo_nivel2 import iniciar_jogo_nivel2
from jogo_com_2_maos_nivel2 import iniciar_jogo2_n2

def abrir_menu_secundario(username, fechar_menu_anterior):
    def jogar_jogo():
        iniciar_jogo(username)

    def jogar_jogo_2():
        iniciar_jogo_2(username)

    def jogar_jogo_cores():
        iniciar_jogo_cores(username)

    def historico():
        mostrar_historico(username)

    def ver_estatisticas():
        mostrar_estatisticas(username)

    def jogar_nivel2():
        pasta = f"resultados/resultados_{username}.txt"
        if not os.path.exists(pasta):
            tk.messagebox.showwarning("🔒 Nível 2 Bloqueado", "Ainda não jogaste nenhum jogo do nível 1!")
            return

        jogos_validos = 0
        with open(pasta, "r") as f:
            for linha in f:
                if "Jogo Apanhar Bola" in linha and "Pontuação:" in linha:
                    try:
                        pontuacao = int(linha.split("Pontuação:")[1].split("|")[0].strip())
                        if pontuacao >= 30:
                            jogos_validos += 1
                    except (ValueError, IndexError):
                        pass

        if jogos_validos >= 3:
            iniciar_jogo_nivel2(username)
        else:
            jogos_em_falta = 3 - jogos_validos
            tk.messagebox.showwarning("🔒 Nível 2 Bloqueado", f"Faltam {jogos_em_falta} jogos com pontuação de pelo menos 30 no nível 1.")

    def jogar_jogo_cores2():
        pasta = f"resultados/resultados_{username}.txt"
        if not os.path.exists(pasta):
            tk.messagebox.showwarning("🔒 Nível 2 Bloqueado", "Ainda não jogaste nenhum jogo do nível 1!")
            return

        jogos_validos = 0
        with open(pasta, "r") as f:
            for linha in f:
                if "Jogo das Cores" in linha and "Pontuação:" in linha:
                    try:
                        pontuacao = int(linha.split("Pontuação:")[1].split("|")[0].strip())
                        if pontuacao >= 20:
                            jogos_validos += 1
                    except (ValueError, IndexError):
                        pass

        if jogos_validos >= 3:
            iniciar_jogo_cores2(username)
        else:
            jogos_em_falta = 3 - jogos_validos
            tk.messagebox.showwarning("🔒 Nível 2 Bloqueado", f"Faltam {jogos_em_falta} jogos com pontuação de pelo menos 20 no nível 1.")

    def jogar_jogo2_n2():
        pasta = f"resultados/resultados_{username}.txt"
        if not os.path.exists(pasta):
            tk.messagebox.showwarning("🔒 Nível 2 Bloqueado", "Ainda não jogaste nenhum jogo do nível 1!")
            return

        jogos_validos = 0
        with open(pasta, "r") as f:
            for linha in f:
                if "Jogo Alternar Braços" in linha and "Pontuação:" in linha:
                    try:
                        pontuacao = int(linha.split("Pontuação:")[1].split("|")[0].strip())
                        if pontuacao >= 30:
                            jogos_validos += 1
                    except (ValueError, IndexError):
                        pass

        if jogos_validos >= 3:
            iniciar_jogo2_n2(username)
        else:
            jogos_em_falta = 3 - jogos_validos
            tk.messagebox.showwarning("🔒 Nível 2 Bloqueado", f"Faltam {jogos_em_falta} jogos com pontuação de pelo menos 30 no nível 1.")

    def logout():
        menu_secundario.destroy()
        fechar_menu_anterior()

    # Configurar o menu secundário
    menu_secundario = tk.Toplevel()
    menu_secundario.title("🎮 Menu Secundário")
    menu_secundario.geometry("600x700")
    menu_secundario.configure(bg="#E6F7FF")

    tk.Label(
        menu_secundario, 
        text=f"🎉 Bem-vindo, {username}!", 
        font=("Helvetica", 16, "bold"), 
        bg="#E6F7FF", 
        fg="#2874A6"
    ).pack(pady=20)

    botoes = [
        ("🎯 Jogo Apanhar Bola", jogar_jogo),
        ("🎯 Jogo Apanhar Bola Nível 2", jogar_nivel2),
        ("💪 Jogo Alternar Braços", jogar_jogo_2),
        ("💪 Jogo Alternar Braços Nível 2", jogar_jogo2_n2),
        ("🎨 Jogo das Cores", jogar_jogo_cores),
        ("🎨 Jogo das Cores Nível 2", jogar_jogo_cores2),
        ("📜 Histórico", historico),
        ("📊 Estatísticas", ver_estatisticas),
        ("❌ Log out", logout),
    ]

    for texto, comando in botoes:
        tk.Button(
            menu_secundario, 
            text=texto, 
            command=comando, 
            font=("Helvetica", 12), 
            bg="#85C1E9", 
            fg="white", 
            width=30, 
            height=2
        ).pack(pady=5)

    menu_secundario.mainloop()
