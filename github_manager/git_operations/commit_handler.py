"""
Lida com operações de commit do Git, como verificar status e enviar alterações.
"""
import os
import subprocess
from .repo_manager import get_local_path

def get_status(repo_name):
    """
    Obtém o status do repositório, listando arquivos modificados, novos, etc.
    Usa o formato 'porcelain' para facilitar o parsing.

    Args:
        repo_name (str): O nome do repositório.

    Returns:
        tuple[list[str], str]: Uma tupla contendo a lista de arquivos alterados
                               e uma string de erro, se houver.
    """
    local_path = get_local_path(repo_name)
    if not os.path.exists(local_path):
        return None, f"Diretório do repositório '{repo_name}' não encontrado."

    try:
        result = subprocess.run(
            ["git", "-C", local_path, "status", "--porcelain"],
            capture_output=True, text=True, check=True
        )
        
        files = []
        for line in result.stdout.strip().split('\n'):
            if line:
                # O formato porcelain é "XY CAMINHO". Ex: " M arquivo.py"
                # Pegamos apenas o caminho do arquivo.
                parts = line.strip().split(maxsplit=1)
                if len(parts) == 2:
                    files.append(parts[1])
        
        return files, None
    except subprocess.CalledProcessError as e:
        return None, f"Erro ao obter status do Git: {e.stderr}"
    except Exception as e:
        return None, f"Erro inesperado: {str(e)}"

def commit_and_push(repo_name, files_to_add, commit_message, push=False):
    """
    Adiciona, faz commit e opcionalmente push das alterações para um repositório.

    Args:
        repo_name (str): O nome do repositório.
        files_to_add (list[str]): Lista de arquivos para adicionar ao commit.
        commit_message (str): A mensagem do commit.
        push (bool): Se True, executa 'git push' após o commit.

    Returns:
        str: O resultado das operações.
    """
    local_path = get_local_path(repo_name)
    if not os.path.exists(local_path):
        return f"Diretório do repositório '{repo_name}' não encontrado."

    output = []
    try:
        # Git Add
        add_command = ["git", "-C", local_path, "add"] + files_to_add
        result = subprocess.run(add_command, capture_output=True, text=True, check=True)
        output.append(f"Git add para {len(files_to_add)} arquivo(s) bem-sucedido.")

        # Git Commit
        commit_command = ["git", "-C", local_path, "commit", "-m", commit_message]
        result = subprocess.run(commit_command, capture_output=True, text=True, check=True)
        output.append(f"Git commit bem-sucedido:\n{result.stdout}")

        # Git Push
        if push:
            push_command = ["git", "-C", local_path, "push"]
            result = subprocess.run(push_command, capture_output=True, text=True, check=True)
            output.append(f"Git push bem-sucedido:\n{result.stdout}{result.stderr}")

        return "\n".join(output)
        
    except subprocess.CalledProcessError as e:
        return f"Erro durante a operação Git:\nComando: {' '.join(e.cmd)}\nErro: {e.stderr}"
    except Exception as e:
        return f"Erro inesperado: {str(e)}"
