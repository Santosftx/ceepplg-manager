from pydantic import BaseModel


class LoginEntrada(BaseModel):
    email: str
    senha: str


class LoginResposta(BaseModel):
    access_token: str
    token_type: str = "bearer"
    