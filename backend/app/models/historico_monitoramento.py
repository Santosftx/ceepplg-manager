from sqlalchemy import (
    Column,
    Integer,
    Float,
    Boolean,
    DateTime,
    ForeignKey
)

from app.database.connection import Base


class HistoricoMonitoramento(Base):
    __tablename__ = "historico_monitoramento"

    id = Column(Integer, primary_key=True, index=True)

    computador_id = Column(
        Integer,
        ForeignKey("computadores.id"),
        nullable=False,
        index=True
    )

    data_hora = Column(
        DateTime,
        nullable=False,
        index=True
    )

    ping_sucesso = Column(Boolean, nullable=True)
    latencia_ms = Column(Float, nullable=True)
    ram_disponivel_gb = Column(Float, nullable=True)