
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime

from app.database.connection import Base


class Computador(Base):
    __tablename__ = "computadores"

    id = Column(Integer, primary_key=True, index=True)

    nome = Column(String(100), unique=True, nullable=False)
    laboratorio = Column(String(100), nullable=False)
    endereco_ip = Column(String(45), nullable=True)
    sistema_operacional = Column(String(100))

    cpu_percentual = Column(Float)
    ram_percentual = Column(Float)
    ram_total_gb = Column(Float)

    disco_total_gb = Column(Float)
    disco_usado_gb = Column(Float)
    disco_livre_gb = Column(Float)

    sessao_ativa = Column(Boolean, default=False)
    ultima_comunicacao = Column(DateTime)
