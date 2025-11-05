import tkinter as tk
from ui.login_window import LoginWindow
from ui.main_window import MainWindow
from config.settings import settings, save_settings

class App:
    """
    Classe principal da aplicação que gerencia as janelas e o fluxo de login.
    """
    def __init__(self, root):
        self.root = root
        self.root.withdraw()  # Esconde a janela raiz principal
        self.show_login_window()

    def show_login_window(self):
        """Exibe a janela de login."""
        self.login_window = LoginWindow(self.root, self.on_login_success)
        self.login_window.deiconify() # Garante que a janela de login seja visível
        
        # Preenche o nome de usuário se houver um salvo nas configurações
        last_username = settings.get("last_username")
        if last_username:
            self.login_window.username_var.set(last_username)

    def on_login_success(self, token):
        """
        Callback executado quando o login é bem-sucedido.
        Salva o nome de usuário e abre a janela principal.
        """
        self.main_window = MainWindow(self.root, github_token=token)
        
        # Salva o nome de usuário para o próximo login
        # A MainWindow tem o objeto do usuário, então podemos pegar o login de lá.
        if hasattr(self.main_window, 'user') and self.main_window.user:
            settings["last_username"] = self.main_window.user.login
            save_settings(settings)

    def run(self):
        """Inicia o loop principal do Tkinter."""
        self.root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    app.run()
