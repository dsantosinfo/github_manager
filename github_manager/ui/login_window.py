import tkinter as tk
from tkinter import ttk
from auth.github_auth import authenticate, AuthenticationError
from auth.session import save_credentials, load_credential_by_username

class LoginWindow(tk.Toplevel):
    def __init__(self, parent, on_success):
        super().__init__(parent)
        self.title("Login - GitHub Manager")
        self.geometry("400x250")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.on_success = on_success
        self.username_var = tk.StringVar()
        self.token_var = tk.StringVar()
        self.remember_me_var = tk.BooleanVar()

        self.create_widgets()
        self.username_entry.focus_set()

        # A chamada a seguir pode bloquear a UI se o keyring estiver lento.
        # Desativado temporariamente para depuração.
        # self.username_var.trace_add("write", self._try_load_token)

    def create_widgets(self):
        frame = ttk.Frame(self, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="GitHub Username:").pack(pady=5)
        self.username_entry = ttk.Entry(frame, textvariable=self.username_var)
        self.username_entry.pack(fill=tk.X)

        ttk.Label(frame, text="Personal Access Token (PAT):").pack(pady=5)
        self.token_entry = ttk.Entry(frame, textvariable=self.token_var, show="*")
        self.token_entry.pack(fill=tk.X)

        self.remember_me_check = ttk.Checkbutton(frame, text="Lembrar credenciais", variable=self.remember_me_var)
        self.remember_me_check.pack(pady=10)

        self.error_label = ttk.Label(frame, text="", foreground="red")
        self.error_label.pack()

        login_button = ttk.Button(frame, text="Login", command=self._perform_login)
        login_button.pack(pady=10)
        self.bind("<Return>", lambda event: self._perform_login())

    def _try_load_token(self, *args):
        username = self.username_var.get()
        if username:
            token = load_credential_by_username(username)
            if token:
                self.token_var.set(token)
                self.remember_me_var.set(True)

    def _perform_login(self):
        username = self.username_var.get()
        token = self.token_var.get()

        if not username or not token:
            self.error_label.config(text="Usuário e token são obrigatórios.")
            return

        self.error_label.config(text="Autenticando...")
        self.update_idletasks()

        try:
            if authenticate(username, token):
                if self.remember_me_var.get():
                    save_credentials(username, token)
                
                # Passa o token para a proxima janela
                self.on_success(token)
                self.destroy()
        except AuthenticationError as e:
            self.error_label.config(text=str(e))
