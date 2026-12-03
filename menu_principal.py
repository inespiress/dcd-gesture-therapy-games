import tkinter as tk
from tkinter import messagebox
import os
from menu_secundario import abrir_menu_secundario

FICHEIRO_DADOS = "dados.txt"

# Função para verificar se o ficheiro existe
def verificar_ficheiro():
    if not os.path.exists(FICHEIRO_DADOS):
        with open(FICHEIRO_DADOS, "w") as f:
            pass  # Cria o ficheiro vazio

# Função para verificar se o nome de utilizador já existe
def utilizador_existe(username):
    if not os.path.exists(FICHEIRO_DADOS):
        return False
    with open(FICHEIRO_DADOS, "r") as f:
        linhas = f.readlines()
    for linha in linhas:
        utilizador, _ = linha.strip().split(":")
        if username == utilizador:
            return True
    return False

# Função para iniciar sessão
def iniciar_sessao():
    def autenticar():
        username = username_entry.get()
        password = password_entry.get()
        
        with open(FICHEIRO_DADOS, "r") as f:
            linhas = f.readlines()
        
        for linha in linhas:
            utilizador, passe = linha.strip().split(":")
            if username == utilizador and password == passe:
                messagebox.showinfo("✅ Sessão Iniciada", f"Bem-vindo, {username}! 🎉")
                login_window.destroy()
                abrir_menu_secundario(username, lambda: root.deiconify())
                return
        
        messagebox.showwarning("❌ Erro", "Nome de utilizador ou palavra-passe inválidos. Tenta novamente!")

    login_window = tk.Toplevel(root)
    login_window.title("🔑 Iniciar Sessão")
    login_window.geometry("400x300")
    login_window.configure(bg="#E6F7FF")
    
    tk.Label(login_window, text="👤 Nome de utilizador:", font=("Helvetica", 12), bg="#E6F7FF").pack(pady=10)
    username_entry = tk.Entry(login_window, font=("Helvetica", 12), width=25)
    username_entry.pack(pady=5)
    
    tk.Label(login_window, text="🔒 Palavra-passe:", font=("Helvetica", 12), bg="#E6F7FF").pack(pady=10)
    password_entry = tk.Entry(login_window, show="*", font=("Helvetica", 12), width=25)
    password_entry.pack(pady=5)
    
    tk.Button(
        login_window, 
        text="Entrar", 
        command=autenticar, 
        font=("Helvetica", 12), 
        bg="#85C1E9", 
        fg="white", 
        width=20, 
        height=2
    ).pack(pady=20)

# Função para criar conta
def criar_conta():
    def registar():
        username = username_entry.get()
        password = password_entry.get()
        
        if not username or not password:
            messagebox.showwarning("❌ Erro", "Por favor, preenche todos os campos!")
            return

        if utilizador_existe(username):
            messagebox.showwarning("❌ Erro", "O nome de utilizador já existe. Escolhe outro.")
            return
        
        with open(FICHEIRO_DADOS, "a") as f:
            f.write(f"{username}:{password}\n")
        messagebox.showinfo("✅ Sucesso", f"Conta criada com sucesso! 🎉 Bem-vindo, {username}!")
        register_window.destroy()
    
    register_window = tk.Toplevel(root)
    register_window.title("📝 Criar Conta")
    register_window.geometry("400x300")
    register_window.configure(bg="#E6F7FF")
    
    tk.Label(register_window, text="👤 Escolhe um nome de utilizador:", font=("Helvetica", 12), bg="#E6F7FF").pack(pady=10)
    username_entry = tk.Entry(register_window, font=("Helvetica", 12), width=25)
    username_entry.pack(pady=5)
    
    tk.Label(register_window, text="🔒 Cria uma palavra-passe:", font=("Helvetica", 12), bg="#E6F7FF").pack(pady=10)
    password_entry = tk.Entry(register_window, show="*", font=("Helvetica", 12), width=25)
    password_entry.pack(pady=5)
    
    tk.Button(
        register_window, 
        text="Registar", 
        command=registar, 
        font=("Helvetica", 12), 
        bg="#85C1E9", 
        fg="white", 
        width=20, 
        height=2
    ).pack(pady=20)

# Interface principal
verificar_ficheiro()

root = tk.Tk()
root.title("🏠 Menu Principal")
root.geometry("400x400")
root.configure(bg="#F9EBEA")

tk.Label(
    root, 
    text="🎮 Bem-vindo ao Jogo!", 
    font=("Helvetica", 18, "bold"), 
    bg="#F9EBEA", 
    fg="#D35400"
).pack(pady=20)

tk.Button(
    root, 
    text="🔑 Iniciar Sessão", 
    command=iniciar_sessao, 
    font=("Helvetica", 12), 
    bg="#85C1E9", 
    fg="white", 
    width=25, 
    height=2
).pack(pady=10)

tk.Button(
    root, 
    text="📝 Criar Conta", 
    command=criar_conta, 
    font=("Helvetica", 12), 
    bg="#85C1E9", 
    fg="white", 
    width=25, 
    height=2
).pack(pady=10)

tk.Button(
    root, 
    text="❌ Sair", 
    command=root.destroy, 
    font=("Helvetica", 12), 
    bg="#E74C3C", 
    fg="white", 
    width=25, 
    height=2
).pack(pady=10)

root.mainloop()
