# Planejamento e Recursos do GitHub Manager

Este documento detalha a arquitetura, funcionalidades e planejamento técnico da aplicação GitHub Manager, conforme solicitado.

---

### **1. Arquitetura da Aplicação**
```mermaid
graph TD
    A[App Principal] --> B[Tela de Login]
    A --> C[Tela Principal]
    C --> D[Gerenciador de Repos]
    C --> E[Interface Git]
    D --> F[Lista de Repositórios]
    E --> G[Controle de Commits]
    E --> H[Atualização/Clone]
```

---

### **2. Estrutura de Arquivos**
```
github_manager/
├── main.py              # Ponto de entrada
├── auth/
│   ├── __init__.py
│   ├── github_auth.py   # Autenticação com GitHub
│   └── session.py       # Gerenciamento de sessão
├── ui/
│   ├── __init__.py
│   ├── login_window.py  # Tela de login
│   ├── main_window.py   # Tela principal
│   └── widgets.py       # Componentes reutilizáveis
├── git_operations/
│   ├── __init__.py
│   ├── repo_manager.py  # Operações com repositórios
│   └── commit_handler.py # Controle de commits
├── config/
│   ├── __init__.py
│   └── settings.py      # Configurações (diretório base, etc.)
└── utils/
    ├── __init__.py
    └── helpers.py       # Funções utilitárias
```

---

### **3. Funcionalidades Detalhadas**

#### **3.1. Tela de Login**
- **Campos**:
  - Username (GitHub)
  - Personal Access Token (PAT)
  - Checkbox "Lembrar credenciais"
- **Validações**:
  - Testar conexão com API do GitHub
  - Verificar permissões do token (repo, user)
- **Armazenamento Seguro**:
  - Usar `keyring` para salvar credenciais
  - Criptografar dados sensíveis

#### **3.2. Tela Principal**
- **Seções**:
  1. **Lista de Repositórios**:
     - Buscar repositórios via API do GitHub
     - Exibir: nome, última atualização, status local
     - Filtros: públicos/privados, ordenação
  
  2. **Ações por Repositório**:
     - Botão "Clonar/Atualizar"
     - Botão "Abrir Diretório"
     - Botão "Fazer Commit"
  
  3. **Área de Log**:
     - Exibir saída dos comandos git
     - Histórico de operações

#### **3.3. Fluxo de Trabalho Git**
- **Clonar/Atualizar**:
  ```python
  def clone_or_pull(repo_url, local_path):
      if os.path.exists(local_path):
          subprocess.run(["git", "-C", local_path, "pull"])
      else:
          subprocess.run(["git", "clone", repo_url, local_path])
  ```

- **Fazer Commit**:
  1. Janela modal com:
     - Lista de arquivos modificados (com checkboxes)
     - Campo para mensagem do commit
     - Opções: "Commit e Push" / "Apenas Commit"
  
  2. Execução:
     ```python
     def commit_changes(repo_path, files, message, push=False):
         subprocess.run(["git", "-C", repo_path, "add"] + files)
         subprocess.run(["git", "-C", repo_path, "commit", "-m", message])
         if push:
             subprocess.run(["git", "-C", repo_path, "push"])
     ```

---

### **4. Tecnologias e Bibliotecas**
| Componente       | Biblioteca          | Finalidade                          |
|------------------|---------------------|-------------------------------------|
| GUI              | Tkinter             | Interface gráfica nativa            |
| Autenticação     | PyGithub            | Integração com API do GitHub        |
| Operações Git    | GitPython           | Abstração de comandos git           |
| Armazenamento    | Keyring             | Credenciais seguras                 |
| Processos        | Subprocess          | Executar comandos do sistema        |
| Threading        | threading           | Operações assíncronas               |

---

### **5. Fluxo de Operações**
```mermaid
sequenceDiagram
    participant U as Usuário
    participant A as App
    participant G as GitHub
    participant L as Sistema Local

    U->>A: Insere credenciais
    A->>G: Valida token
    G-->>A: Retorna dados do usuário
    A->>U: Exibe lista de repositórios

    U->>A: Seleciona repositório + "Atualizar"
    A->>L: Executa git pull
    L-->>A: Retorna status
    A->>U: Exibe logs

    U->>A: Seleciona "Fazer Commit"
    A->>L: Executa git status
    L-->>A: Lista arquivos modificados
    U->>A: Seleciona arquivos + mensagem
    A->>L: Executa git commit/push
    L-->>A: Retorna resultado
```

---

### **6. Segurança**
1. **Credenciais**:
   - Nunca armazenar tokens em texto plano
   - Usar `keyring` com criptografia do sistema operacional
   - Opção para revogar tokens via GitHub

2. **Comandos Git**:
   - Validar caminhos para evitar injeção de comandos
   - Usar `subprocess.run` com `shell=False`
   - Limitar operações ao diretório do repositório

3. **Permissões**:
   - Solicitar apenas escopos necessários do token:
     ```python
     scopes = ["repo", "user"]
     ```

---

### **7. Protótipo de Interface**
```python
# main_window.py
class MainWindow(tk.Tk):
    def __init__(self, github_token):
        super().__init__()
        self.title("GitHub Manager")
        self.geometry("900x600")
        
        # Componentes principais
        self.repo_list = RepoListWidget(self)
        self.action_panel = ActionPanel(self)
        self.log_viewer = LogViewer(self)
        
        # Layout
        self.repo_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.action_panel.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_viewer.pack(side=tk.BOTTOM, fill=tk.X)
```

---

### **8. Tratamento de Erros Comuns**
| Erro                          | Solução Proposta                          |
|-------------------------------|-------------------------------------------|
| Token inválido                | Reautenticar com mensagem clara           |
| Conflito no merge             | Interface para resolução manual           |
| Falha de rede                 | Sistema de retry com backoff exponencial  |
| Permissões insuficientes      | Verificar escopos do token                |
| Repositório não encontrado    | Oferecer opção para clonar novamente      |

---

### **9. Melhorias Futuras**
1. **Integração com SSH**:
   - Suporte a chaves SSH alternativas
   - Gerenciador de agentes SSH

2. **Branch Management**:
   - Interface para criar/alternar branches
   - Visualização de merge conflicts

3. **Notificações**:
   - Alertas para atualizações de repos
   - Notificações de push/commit bem-sucedidos

4. **Histórico Visual**:
   - Gráfico de commits
   - Comparação entre branches

---

### **10. Exemplo de Uso**
1. **Login Inicial**:
   ```python
   # auth/github_auth.py
   def authenticate(username, token):
       g = Github(token)
       user = g.get_user()
       if user.login == username:
           return True
       raise AuthenticationError("Credenciais inválidas")
   ```

2. **Atualização de Repositório**:
   ```python
   # git_operations/repo_manager.py
   def update_repository(repo_path):
       try:
           repo = Repo(repo_path)
           origin = repo.remote(name='origin')
           origin.pull()
           return "Repositório atualizado com sucesso!"
       except Exception as e:
           return f"Erro: {str(e)}"
   ```

3. **Commit Interativo**:
   ```python
   # ui/widgets.py
   class CommitDialog(tk.Toplevel):
       def __init__(self, parent, repo_path):
           super().__init__(parent)
           self.repo_path = repo_path
           self.file_list = self.get_modified_files()
           # ... (interface com checkboxes e campo de mensagem)
   ```
