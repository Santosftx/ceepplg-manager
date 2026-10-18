from fastapi import Depends, HTTPException, status

from app.models.usuario import Usuario
from app.utils.autenticacao import obter_usuario_atual


def exigir_perfis(*perfis_permitidos: int):
    """Restringe o acesso aos perfis informados."""

    def verificar_permissao(
        usuario: Usuario = Depends(obter_usuario_atual)
    ):
        if usuario.perfil_id not in perfis_permitidos:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para acessar este recurso."
            )

        return usuario

    return verificar_permissao