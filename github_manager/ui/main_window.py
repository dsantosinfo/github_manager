import tkinter as tk
from github import Github
from ui.widgets import RepoListWidget, ActionPanel, LogViewer

class MainWindow(tk.Toplevel):
    """
    A janela principal da aplicação GitHub Manager.
    """
    def __init__(self, parent, github_token):
        super().__init__(parent)
        self.title("GitHub Manager")
        self.protocol("WM_DELETE_WINDOW", self.master.destroy)
        self.geometry("900x600")

        try:
            self.github_client = Github(github_token)
            self.user = self.github_client.get_user()
            self.title(f"GitHub Manager - {self.user.login}")
        except Exception as e:
            # Em um app real, mostraríamos um erro e talvez voltássemos ao login
            print(f"Erro ao inicializar o cliente GitHub: {e}")
            self.destroy()
            return

        self.create_widgets()

    def create_widgets(self):
        """Cria e organiza os widgets principais da janela."""
        
        # Layout principal com PanedWindow para redimensionamento
        main_pane = tk.PanedWindow(self, orient=tk.VERTICAL, sashrelief=tk.RAISED)
        main_pane.pack(fill=tk.BOTH, expand=True)

        top_pane = tk.PanedWindow(main_pane, orient=tk.HORIZONTAL, sashrelief=tk.RAISED)
        main_pane.add(top_pane, stretch="always")

        # Componentes principais
        # O LogViewer precisa ser criado primeiro para ser passado ao ActionPanel
        self.log_viewer = LogViewer(main_pane)
        
        self.repo_list = RepoListWidget(top_pane, self.github_client)
        self.action_panel = ActionPanel(top_pane, self.log_viewer, self.repo_list)

        # Layout
        top_pane.add(self.repo_list, stretch="always")
        top_pane.add(self.action_panel)
        top_pane.paneconfig(self.action_panel, minsize=150) # Tamanho mínimo para o painel de ação

        main_pane.add(self.log_viewer)
        main_pane.paneconfig(self.log_viewer, minsize=100) # Tamanho mínimo para o log
