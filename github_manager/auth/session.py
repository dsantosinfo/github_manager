"""
Gerencia o armazenamento e a recuperação seguros de credenciais de usuário
usando a biblioteca keyring do sistema.
"""

import keyring
import keyring.errors

# Nome do serviço usado para armazenar as credenciais no chaveiro do sistema.
SERVICE_NAME = "github_manager_app"

def save_credentials(username, token):
    """
    Salva o nome de usuário e o token de forma segura no chaveiro do sistema.

    Args:
        username (str): Nome de usuário do GitHub.
        token (str): Personal Access Token do GitHub.
    """
    try:
        keyring.set_password(SERVICE_NAME, username, token)
        print("Credenciais salvas com sucesso.")
    except keyring.errors.NoKeyringError:
        print("Aviso: Nenhum backend de chaveiro suportado. As credenciais não serão salvas.")
    except Exception as e:
        print(f"Erro ao salvar credenciais: {e}")

def load_credential_by_username(username):
    """
    Carrega o token para um nome de usuário específico.

    Args:
        username (str): O nome de usuário para o qual carregar o token.

    Returns:
        str | None: O token se encontrado, caso contrário None.
    """
    try:
        return keyring.get_password(SERVICE_NAME, username)
    except keyring.errors.NoKeyringError:
        return None # Se não houver chaveiro, não há credenciais salvas.
    except Exception as e:
        print(f"Erro ao carregar credenciais: {e}")
        return None

def clear_credentials(username):
    """
    Remove as credenciais salvas para um nome de usuário.

    Args:
        username (str): O nome de usuário cujas credenciais devem ser removidas.
    """
    try:
        keyring.delete_password(SERVICE_NAME, username)
        print(f"Credenciais para '{username}' removidas.")
    except keyring.errors.PasswordDeleteError:
        # A senha/usuário não existia, o que é aceitável.
        pass
    except keyring.errors.NoKeyringError:
        pass # Se não houver chaveiro, não há nada a fazer.
    except Exception as e:
        print(f"Erro ao limpar credenciais: {e}")
