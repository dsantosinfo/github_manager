"""
Este módulo lida com a autenticação na API do GitHub.
"""

from github import Github, GithubException

class AuthenticationError(Exception):
    """Exceção para falhas de autenticação."""
    pass

def authenticate(username, token):
    """
    Valida o nome de usuário e o token de acesso pessoal (PAT) com a API do GitHub.

    Args:
        username (str): Nome de usuário do GitHub.
        token (str): Personal Access Token do GitHub.

    Returns:
        bool: True se a autenticação for bem-sucedida.

    Raises:
        AuthenticationError: Se as credenciais forem inválidas ou ocorrer um erro na API.
    """
    if not token:
        raise AuthenticationError("O Personal Access Token não pode estar vazio.")

    try:
        g = Github(token)
        user = g.get_user()
        
        if user.login == username:
            return True
        else:
            raise AuthenticationError("O nome de usuário não corresponde ao token fornecido.")
            
    except GithubException as e:
        # PyGithub pode levantar GithubException para várias falhas (ex: token inválido)
        raise AuthenticationError(f"Falha na autenticação com o GitHub: {e.data.get('message', 'Erro desconhecido')}")
    except Exception as e:
        # Captura outras exceções (ex: problemas de rede)
        raise AuthenticationError(f"Ocorreu um erro inesperado durante a autenticação: {str(e)}")
