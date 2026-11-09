
from pydantic import BaseModel, Field


class ComputadorHeartbeat(BaseModel):
    computador: str = Field(min_length=1, max_length=100)
    laboratorio: str = Field(min_length=1, max_length=100)
    sistema_operacional: str = Field(max_length=100)

    cpu_percentual: float = Field(ge=0, le=100)
    ram_percentual: float = Field(ge=0, le=100)
    ram_total_gb: float = Field(ge=0)
    ram_disponivel_gb: float | None = Field(default=None, ge=0)

    disco_total_gb: float = Field(ge=0)
    disco_usado_gb: float = Field(ge=0)
    disco_livre_gb: float = Field(ge=0)

    sessao_ativa: bool
