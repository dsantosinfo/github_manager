"""
Gerencia o carregamento e salvamento das configurações da aplicação.
"""
import os
import json

# Define o caminho para o arquivo de configuração
CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".github_manager")
CONFIG_FILE = os.path.join(CONFIG_DIR, "settings.json")

# Define as configurações padrão
DEFAULT_SETTINGS = {
    "repos_base_dir": os.path.join(os.path.expanduser("~"), "GitHubManagerRepos"),
    "last_username": ""
}

def load_settings():
    """
    Carrega as configurações do arquivo JSON.
    Se o arquivo não existir, retorna as configurações padrão.
    """
    if not os.path.exists(CONFIG_FILE):
        return DEFAULT_SETTINGS
    
    try:
        with open(CONFIG_FILE, 'r') as f:
            user_settings = json.load(f)
        
        # Mescla as configurações do usuário com as padrão para garantir
        # que todas as chaves existam.
        settings = DEFAULT_SETTINGS.copy()
        settings.update(user_settings)
        return settings
    except (json.JSONDecodeError, IOError):
        return DEFAULT_SETTINGS

def save_settings(settings):
    """
    Salva o dicionário de configurações no arquivo JSON.
    """
    try:
        # Garante que o diretório de configuração exista
        os.makedirs(CONFIG_DIR, exist_ok=True)
        
        with open(CONFIG_FILE, 'w') as f:
            json.dump(settings, f, indent=4)
    except IOError as e:
        print(f"Erro ao salvar as configurações: {e}")

# Carrega as configurações na inicialização do módulo para que possam ser importadas
# diretamente por outros módulos.
settings = load_settings()
