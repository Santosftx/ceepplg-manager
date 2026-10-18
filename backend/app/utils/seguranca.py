
from pwdlib import PasswordHash


# Configura o algoritmo de hash das senhas
password_hash = PasswordHash.recommended()


def gerar_hash_senha(senha: str) -> str:
    """Transforma uma senha em um hash seguro."""
    return password_hash.hash(senha)


def verificar_senha(senha: str, hash_armazenado: str) -> bool:
    """Confere se a senha corresponde ao hash armazenado."""
    return password_hash.verify(senha, hash_armazenado)
