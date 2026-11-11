from datetime import datetime, timezone, timedelta

from app.models.computador import Computador
from app.models.historico_monitoramento import HistoricoMonitoramento
from app.schemas.computador import ComputadorHeartbeat
from app.utils.autenticacao_agente import autenticar_agente
from fastapi import FastAPI, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database.connection import engine, SessionLocal
from app.models.usuario import Usuario
from app.models.perfil import Perfil
from app.schemas.usuario import UsuarioCriacao, UsuarioResposta
from app.utils.seguranca import gerar_hash_senha
from app.schemas.login import LoginEntrada, LoginResposta
from app.utils.seguranca import verificar_senha
from app.utils.token import criar_token
from app.utils.autenticacao import obter_usuario_atual
from app.utils.permissoes import exigir_perfis

app = FastAPI(
    title="CEEPPLG Manager API",
    description="Sistema de gerenciamento dos laboratórios do CEEPPLG",
    version="1.0.0",
    root_path="/api"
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

    except Exception:
        return {
            "status": "erro",
            "mysql": "não conectado"
        }


@app.get(
    "/usuarios",
    response_model=list[UsuarioResposta]
)
def listar_usuarios(
    banco: Session = Depends(obter_banco),
    usuario_atual: Usuario = Depends(exigir_perfis(1, 2))
):
    usuarios = banco.query(Usuario).all()
    return usuarios


@app.post(
    "/usuarios",
    response_model=UsuarioResposta,
    status_code=status.HTTP_201_CREATED
)
def criar_usuario(
    dados: UsuarioCriacao,
    banco: Session = Depends(obter_banco),
    usuario_atual: Usuario = Depends(exigir_perfis(1))
):
    perfil = banco.query(Perfil).filter(
        Perfil.id == dados.perfil_id
    ).first()

    if perfil is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O perfil informado não existe."
        )

    usuario_existente = banco.query(Usuario).filter(
        Usuario.email == dados.email
    ).first()

    if usuario_existente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um usuário com esse e-mail."
        )

    novo_usuario = Usuario(
        nome=dados.nome,
        email=dados.email,
        senha=gerar_hash_senha(dados.senha),
        perfil_id=dados.perfil_id,
        ativo=True
    )

    try:
        banco.add(novo_usuario)
        banco.commit()
        banco.refresh(novo_usuario)

        return novo_usuario

    except Exception:
        banco.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Não foi possível cadastrar o usuário."
        )
@app.post("/login", response_model=LoginResposta)
def realizar_login(
    dados: LoginEntrada,
    banco: Session = Depends(obter_banco)
):
    usuario = banco.query(Usuario).filter(
        Usuario.email == dados.email
    ).first()

    if usuario is None or not usuario.ativo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos."
        )

    try:
        senha_correta = verificar_senha(
            dados.senha,
            usuario.senha
        )
    except Exception:
        senha_correta = False

    if not senha_correta:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos."
        )

    token = criar_token(usuario.id)

    return LoginResposta(
        access_token=token,
        token_type="bearer"
    )
@app.get(
    "/usuarios/me",
    response_model=UsuarioResposta
)
def consultar_usuario_atual(
    usuario: Usuario = Depends(obter_usuario_atual)
):
    return usuario
@app.get("/admin/teste")
def testar_acesso_administrador(
    usuario: Usuario = Depends(exigir_perfis(1))
):
    return {
        "mensagem": "Acesso autorizado ao administrador.",
        "usuario": usuario.nome
    }

@app.post("/agentes/heartbeat")
def receber_heartbeat(
    dados: ComputadorHeartbeat,
    request: Request,
    autorizado: bool = Depends(autenticar_agente),
    banco: Session = Depends(obter_banco)
):
    computador = banco.query(Computador).filter(
        Computador.nome == dados.computador
    ).first()

    if computador is None:
        computador = Computador(nome=dados.computador)
        banco.add(computador)

    computador.laboratorio = dados.laboratorio
    computador.endereco_ip = request.client.host if request.client else None
    computador.sistema_operacional = dados.sistema_operacional
    computador.cpu_percentual = dados.cpu_percentual
    computador.ram_percentual = dados.ram_percentual
    computador.ram_total_gb = dados.ram_total_gb
    computador.disco_total_gb = dados.disco_total_gb
    computador.disco_usado_gb = dados.disco_usado_gb
    computador.disco_livre_gb = dados.disco_livre_gb
    computador.sessao_ativa = dados.sessao_ativa
    computador.ultima_comunicacao = datetime.now(timezone.utc).replace(
        tzinfo=None
    )

    banco.flush()

    historico = HistoricoMonitoramento(
        computador_id=computador.id,
        data_hora=computador.ultima_comunicacao,
        ram_disponivel_gb=dados.ram_disponivel_gb,
        ping_sucesso=None,
        latencia_ms=None
    )

    banco.add(historico)

    try:
        banco.commit()
    except Exception:
        banco.rollback()
        raise HTTPException(
            status_code=500,
            detail="Não foi possível atualizar o computador."
        )

    return {
        "status": "recebido",
        "computador": dados.computador
    }
@app.get("/computadores")
def listar_computadores(
    banco: Session = Depends(obter_banco),
    usuario_atual: Usuario = Depends(exigir_perfis(1, 2))
):
    computadores = banco.query(Computador).order_by(
        Computador.nome
    ).all()

    return [
        {
            "id": computador.id,
            "nome": computador.nome,
            "laboratorio": computador.laboratorio,
            "sistema_operacional": computador.sistema_operacional,
            "cpu_percentual": computador.cpu_percentual,
            "ram_percentual": computador.ram_percentual,
            "ram_total_gb": computador.ram_total_gb,
            "disco_total_gb": computador.disco_total_gb,
            "disco_usado_gb": computador.disco_usado_gb,
            "disco_livre_gb": computador.disco_livre_gb,
            "sessao_ativa": computador.sessao_ativa,
            "ultima_comunicacao": computador.ultima_comunicacao
        }
        for computador in computadores
    ]
@app.get("/relatorios/medicoes")
def listar_medicoes(
    banco: Session = Depends(obter_banco),
    usuario_atual: Usuario = Depends(exigir_perfis(1, 2))
):
    medicoes = (
        banco.query(HistoricoMonitoramento, Computador)
        .join(
            Computador,
            HistoricoMonitoramento.computador_id == Computador.id
        )
        .order_by(HistoricoMonitoramento.id.desc())
        .limit(100)
        .all()
    )

    return [
        {
            "computador": computador.nome,
            "laboratorio": computador.laboratorio,
            "data_hora": historico.data_hora,
            "ping_sucesso": historico.ping_sucesso,
            "latencia_ms": historico.latencia_ms,
            "ram_disponivel_gb": historico.ram_disponivel_gb
        }
        for historico, computador in medicoes
    ]
@app.get("/relatorios/resumo")
def resumo_relatorios(
    periodo: str = "semanal",
    banco: Session = Depends(obter_banco),
    usuario_atual: Usuario = Depends(exigir_perfis(1, 2))
):
    if periodo not in ("semanal", "mensal"):
        raise HTTPException(
            status_code=400,
            detail="Periodo deve ser semanal ou mensal"
        )

    dias = 7 if periodo == "semanal" else 30
    inicio = datetime.now(timezone.utc).replace(
        tzinfo=None
    ) - timedelta(days=dias)

    registros = (
        banco.query(HistoricoMonitoramento, Computador)
        .join(
            Computador,
            HistoricoMonitoramento.computador_id == Computador.id
        )
        .filter(HistoricoMonitoramento.data_hora >= inicio)
        .order_by(HistoricoMonitoramento.data_hora)
        .all()
    )

    grupos = {}

    for historico, computador in registros:
        chave = (
            computador.laboratorio,
            historico.data_hora.date().isoformat()
        )

        if chave not in grupos:
            grupos[chave] = {
                "laboratorio": computador.laboratorio,
                "data": chave[1],
                "pings": [],
                "latencias": [],
                "memorias_por_computador": {}
            }

        grupo = grupos[chave]

        if historico.ping_sucesso is not None:
            grupo["pings"].append(bool(historico.ping_sucesso))

        if historico.latencia_ms is not None:
            grupo["latencias"].append(historico.latencia_ms)

        if historico.ram_disponivel_gb is not None:
            grupo["memorias_por_computador"][
                computador.id
            ] = historico.ram_disponivel_gb

    resultado = []

    for grupo in grupos.values():
        pings = grupo["pings"]
        latencias = grupo["latencias"]
        memorias = list(
            grupo["memorias_por_computador"].values()
        )

        resultado.append({
            "laboratorio": grupo["laboratorio"],
            "data": grupo["data"],
            "disponibilidade_percentual": (
                round(100 * sum(pings) / len(pings), 2)
                if pings else None
            ),
            "latencia_media_ms": (
                round(sum(latencias) / len(latencias), 3)
                if latencias else None
            ),
            "ram_disponivel_media_gb": (
                round(sum(memorias) / len(memorias), 2)
                if memorias else None
            )
        })

    return {
        "periodo": periodo,
        "dados": resultado
    }
