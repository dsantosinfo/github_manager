"""
Widgets customizados para a interface principal do GitHub Manager.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import threading
from git_operations.repo_manager import clone_or_pull, open_directory
from git_operations.commit_handler import get_status # commit_and_push will be used in a dialog

class RepoListWidget(ttk.Frame):
    """Widget que exibe a lista de repositórios do usuário."""
    def __init__(self, parent, github_client):
        super().__init__(parent, padding="10")
        self.github_client = github_client
        self.repo_map = {}  # Mapeia o ID do item da Treeview para o objeto do repositório
        
        self.create_widgets()
        self.load_repos()

    def create_widgets(self):
        # TODO: Adicionar filtros (público/privado, etc.)
        
        columns = ("name", "last_update", "private")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")
        
        self.tree.heading("name", text="Nome do Repositório")
        self.tree.heading("last_update", text="Última Atualização")
        self.tree.heading("private", text="Visibilidade")
        
        self.tree.column("name", width=300)
        self.tree.column("last_update", width=150)
        self.tree.column("private", width=100)
        
        self.tree.pack(fill=tk.BOTH, expand=True)

    def load_repos(self):
        """Busca e exibe os repositórios do usuário."""
        self.tree.delete(*self.tree.get_children())
        self.repo_map.clear()
        try:
            repos = self.github_client.get_repos(sort="pushed")
            for repo in repos:
                visibility = "Privado" if repo.private else "Público"
                item_id = self.tree.insert("", tk.END, values=(repo.name, repo.pushed_at.strftime('%Y-%m-%d %H:%M'), visibility))
                self.repo_map[item_id] = repo
        except Exception as e:
            messagebox.showerror("Erro de API", f"Erro ao carregar repositórios: {e}")

    def get_selected_repo(self):
        """Retorna o objeto do repositório selecionado na lista."""
        selection = self.tree.selection()
        if not selection:
            return None
        
        selected_item_id = selection[0]
        return self.repo_map.get(selected_item_id)


class ActionPanel(ttk.Frame):
    """Painel com botões de ação para o repositório selecionado."""
    def __init__(self, parent, log_viewer, repo_list_widget):
        super().__init__(parent, padding="10")
        self.log_viewer = log_viewer
        self.repo_list_widget = repo_list_widget
        self.create_widgets()

    def create_widgets(self):
        ttk.Button(self, text="Clonar/Atualizar", command=self.run_clone_or_pull).pack(fill=tk.X, pady=5)
        ttk.Button(self, text="Abrir Diretório", command=self.run_open_directory).pack(fill=tk.X, pady=5)
        ttk.Button(self, text="Verificar Alterações", command=self.run_check_status).pack(fill=tk.X, pady=5)
        # O botão de commit abrirá um dialog, então a lógica é mais complexa.
        # Por enquanto, vamos focar na verificação de status.

    def _execute_in_thread(self, target, *args):
        """Executa uma função em uma thread separada para não bloquear a GUI."""
        thread = threading.Thread(target=target, args=args)
        thread.daemon = True
        thread.start()

    def run_clone_or_pull(self):
        repo = self.repo_list_widget.get_selected_repo()
        if not repo:
            messagebox.showwarning("Nenhum Repositório", "Por favor, selecione um repositório da lista.")
            return

        self.log_viewer.add_log(f"Iniciando 'clone/pull' para '{repo.name}' em segundo plano...")
        
        # A função que será executada na thread
        def task():
            result = clone_or_pull(repo.clone_url, repo.name)
            # Usa 'after' para agendar a atualização da GUI a partir da thread principal
            self.log_viewer.after(0, self.log_viewer.add_log, result)

        self._execute_in_thread(task)

    def run_open_directory(self):
        repo = self.repo_list_widget.get_selected_repo()
        if not repo:
            messagebox.showwarning("Nenhum Repositório", "Por favor, selecione um repositório da lista.")
            return
        
        result = open_directory(repo.name)
        self.log_viewer.add_log(result)

    def run_check_status(self):
        repo = self.repo_list_widget.get_selected_repo()
        if not repo:
            messagebox.showwarning("Nenhum Repositório", "Por favor, selecione um repositório da lista.")
            return

        self.log_viewer.add_log(f"Verificando status de '{repo.name}'...")
        
        def task():
            files, error = get_status(repo.name)
            if error:
                self.log_viewer.after(0, self.log_viewer.add_log, f"Erro: {error}")
            elif not files:
                self.log_viewer.after(0, self.log_viewer.add_log, f"Nenhuma alteração encontrada em '{repo.name}'.")
            else:
                log_message = f"Alterações encontradas em '{repo.name}':\n" + "\n".join(f"  - {file}" for file in files)
                self.log_viewer.after(0, self.log_viewer.add_log, log_message)
        
        self._execute_in_thread(task)


class LogViewer(ttk.Frame):
    """Widget para exibir logs de operações."""
    def __init__(self, parent):
        super().__init__(parent, padding="5")
        self.create_widgets()

    def create_widgets(self):
        self.log_text = tk.Text(self, height=8, state="disabled", wrap="word", bg="#f0f0f0")
        
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.log_text.yview)
        self.log_text.config(yscrollcommand=scrollbar.set)
        
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def add_log(self, message):
        """Adiciona uma mensagem ao log (thread-safe usando after)."""
        def append():
            self.log_text.config(state="normal")
            self.log_text.insert(tk.END, message + "\n\n")
            self.log_text.config(state="disabled")
            self.log_text.see(tk.END)
        
        # Garante que a atualização da GUI ocorra na thread principal
        self.after(0, append)