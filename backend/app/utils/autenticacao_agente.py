
import os
import secrets

from fastapi import Header, HTTPException, status


def autenticar_agente(
    x_tracker_agent_key: str | None = Header(default=None)
):
    chave_servidor = os.getenv("TRACKER_AGENT_KEY", "")

    # Bloqueia a autenticação enquanto não houver chave configurada.
    if not chave_servidor:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Autenticação dos agentes ainda não configurada."
        )

    if (
        not x_tracker_agent_key
        or not secrets.compare_digest(
            x_tracker_agent_key,
            chave_servidor
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Agente não autorizado."
        )

    return True
