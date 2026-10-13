from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database.connection import engine, SessionLocal
from app.models.usuario import Usuario
from app.models.perfil import Perfil


app = FastAPI(
    title="CEEPPLG Manager API",
    description="Sistema de gerenciamento dos laboratórios do CEEPPLG",
    version="1.0.0"
)


def obter_banco():
    banco = SessionLocal()

    try:
        yield banco
    finally:
        banco.close()


@app.get("/")
def inicio():
    return {
        "status": "online",
        "mensagem": "API funcionando!"
    }


@app.get("/teste-banco")
def teste_banco():
    try:
        with engine.connect() as connection:
            resultado = connection.execute(text("SELECT 1"))

            return {
                "status": "online",
                "mysql": "conectado",
                "resultado": resultado.scalar()
            }

    except Exception as erro:
        return {
            "status": "erro",
            "mysql": "não conectado",
            "erro": str(erro)
        }


@app.get("/usuarios")
def listar_usuarios(banco: Session = Depends(obter_banco)):
    usuarios = banco.query(Usuario).all()

    return usuarios


@app.post("/usuarios")
def criar_usuario(
    nome: str,
    email: str,
    senha: str,
    perfil_id: int,
    banco: Session = Depends(obter_banco)
):
    novo_usuario = Usuario(
        nome=nome,
        email=email,
        senha=senha,
        perfil_id=perfil_id,
        ativo=True
    )

    banco.add(novo_usuario)
    banco.commit()
    banco.refresh(novo_usuario)

    return novo_usuario