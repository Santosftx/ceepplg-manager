
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UsuarioCriacao(BaseModel):
    nome: str
    email: str
    senha: str
    perfil_id: int


class UsuarioResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: str
    perfil_id: int
    ativo: bool
    data_criacao: datetime | None = None
