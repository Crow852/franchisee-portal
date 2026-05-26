from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator

FASES_VALIDAS = {"prospeccao", "qualificacao", "proposta", "negociacao", "fechado_ganho", "fechado_perdido"}
STATUS_VALIDOS = {"aberta", "ganha", "perdida", "cancelada"}


class OportunidadeBase(BaseModel):
    licenciada_id: int
    nome: str
    cliente: str
    origem: Optional[str] = None
    fase: str = "prospeccao"
    valor_estimado: Optional[float] = None
    status: str = "aberta"
    vendedor_responsavel: Optional[str] = None
    data_fechamento_prevista: Optional[datetime] = None
    motivo_perda: Optional[str] = None

    @field_validator("fase")
    @classmethod
    def validar_fase(cls, v: str) -> str:
        if v not in FASES_VALIDAS:
            raise ValueError(f"fase deve ser uma de: {sorted(FASES_VALIDAS)}")
        return v

    @field_validator("status")
    @classmethod
    def validar_status(cls, v: str) -> str:
        if v not in STATUS_VALIDOS:
            raise ValueError(f"status deve ser um de: {sorted(STATUS_VALIDOS)}")
        return v


class OportunidadeCreate(OportunidadeBase):
    salesforce_id: Optional[str] = None
    validada: bool = False


class OportunidadeUpdate(BaseModel):
    nome: Optional[str] = None
    cliente: Optional[str] = None
    origem: Optional[str] = None
    fase: Optional[str] = None
    valor_estimado: Optional[float] = None
    status: Optional[str] = None
    vendedor_responsavel: Optional[str] = None
    data_fechamento_prevista: Optional[datetime] = None
    motivo_perda: Optional[str] = None
    salesforce_id: Optional[str] = None
    validada: Optional[bool] = None

    @field_validator("fase")
    @classmethod
    def validar_fase(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in FASES_VALIDAS:
            raise ValueError(f"fase deve ser uma de: {sorted(FASES_VALIDAS)}")
        return v

    @field_validator("status")
    @classmethod
    def validar_status(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in STATUS_VALIDOS:
            raise ValueError(f"status deve ser um de: {sorted(STATUS_VALIDOS)}")
        return v


class OportunidadeRead(BaseModel):
    id: int
    licenciada_id: int
    licenciada_nome: Optional[str] = None
    nome: str
    cliente: str
    origem: Optional[str] = None
    fase: str
    valor_estimado: Optional[float] = None
    status: str
    vendedor_responsavel: Optional[str] = None
    data_criacao: datetime
    data_ultima_movimentacao: datetime
    data_fechamento_prevista: Optional[datetime] = None
    motivo_perda: Optional[str] = None
    salesforce_id: Optional[str] = None
    validada: bool
    # Calculado pelo service: dias sem movimentação (só para abertas)
    dias_parada: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class OportunidadeResumo(BaseModel):
    total_abertas: int
    paradas_30d: int
