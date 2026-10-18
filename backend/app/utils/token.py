import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from jose import jwt, JWTError

load_dotenv()

CHAVE_SECRETA = os.getenv("JWT_SECRET_KEY")
ALGORITMO = os.getenv("JWT_ALGORITHM", "HS256")
EXPIRACAO_MINUTOS = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

if not CHAVE_SECRETA:
    raise RuntimeError("JWT_SECRET_KEY não configurada no .env")


def criar_token(usuario_id: int) -> str:
    """Gera um token JWT para um usuário."""

    expiracao = datetime.now(timezone.utc) + timedelta(
        minutes=EXPIRACAO_MINUTOS
    )

    dados = {
        "sub": str(usuario_id),
        "exp": expiracao
    }

    return jwt.encode(
        dados,
        CHAVE_SECRETA,
        algorithm=ALGORITMO
    )


def verificar_token(token: str) -> dict | None:
    """Verifica um token e retorna seus dados."""

    try:
        dados = jwt.decode(
            token,
            CHAVE_SECRETA,
            algorithms=[ALGORITMO]
        )

        if not dados.get("sub"):
            return None

        return dados

    except JWTError:
        return None
