"""
Gerencia operações de repositório Git, como clonar e atualizar.
"""
import os
import subprocess
import sys
from config.settings import settings

def get_local_path(repo_name):
    """Retorna o caminho local para um dado repositório."""
    base_dir = settings.get("repos_base_dir")
    return os.path.join(base_dir, repo_name)

def clone_or_pull(repo_url, repo_name):
    """
    Clona um repositório se ele não existir localmente, ou faz 'pull' se já existir.

    Args:
        repo_url (str): A URL do repositório para clonar.
        repo_name (str): O nome do repositório, usado para o nome do diretório local.

    Returns:
        str: A saída (stdout + stderr) do comando git.
    """
    local_path = get_local_path(repo_name)
    base_dir = settings.get("repos_base_dir")
    
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)

    if os.path.exists(local_path):
        command = ["git", "-C", local_path, "pull"]
        operation = "pull"
    else:
        command = ["git", "clone", repo_url, local_path]
        operation = "clone"
        
    try:
        # Usamos text=True para decodificar stdout/stderr como texto
        # capture_output=True para capturar a saída
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False # Não levanta exceção em caso de erro, vamos tratar pelo returncode
        )
        
        if result.returncode == 0:
            return f"Operação de '{operation}' bem-sucedida para o repositório '{repo_name}'.\n{result.stdout}"
        else:
            return f"Erro na operação de '{operation}' para o repositório '{repo_name}'.\n{result.stderr}"
            
    except FileNotFoundError:
        return "Erro: O comando 'git' não foi encontrado. Verifique se o Git está instalado e no PATH do sistema."
    except Exception as e:
        return f"Ocorreu um erro inesperado: {str(e)}"

def open_directory(repo_name):
    """
    Abre o diretório local do repositório no explorador de arquivos do sistema.

    Args:
        repo_name (str): O nome do repositório.

    Returns:
        str: Uma mensagem indicando sucesso ou falha.
    """
    local_path = get_local_path(repo_name)
    
    if not os.path.exists(local_path):
        return f"Diretório não encontrado para o repositório '{repo_name}'. Clone o repositório primeiro."

    try:
        if sys.platform == "win32":
            os.startfile(local_path)
        elif sys.platform == "darwin": # macOS
            subprocess.run(["open", local_path])
        else: # linux
            subprocess.run(["xdg-open", local_path])
        return f"Abrindo diretório: {local_path}"
    except Exception as e:
        return f"Não foi possível abrir o diretório: {str(e)}"