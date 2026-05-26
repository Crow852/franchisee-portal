from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator

STATUS_VALIDOS = {"ativa", "expirada", "suspensa"}


class CondicaoComercialBase(BaseModel):
    licenciada_id: int
    tipo_condicao: str
    descricao: str
    percentual: Optional[float] = None
    desconto_permitido: Optional[float] = None
    regra_aplicavel: Optional[str] = None
    data_inicio: datetime
    data_fim: Optional[datetime] = None
    status: str = "ativa"
    observacoes: Optional[str] = None

    @field_validator("status")
    @classmethod
    def validar_status(cls, v: str) -> str:
        if v not in STATUS_VALIDOS:
            raise ValueError(f"status deve ser um de: {sorted(STATUS_VALIDOS)}")
        return v


class CondicaoComercialCreate(CondicaoComercialBase):
    pass


class CondicaoComercialUpdate(BaseModel):
    tipo_condicao: Optional[str] = None
    descricao: Optional[str] = None
    percentual: Optional[float] = None
    desconto_permitido: Optional[float] = None
    regra_aplicavel: Optional[str] = None
    data_inicio: Optional[datetime] = None
    data_fim: Optional[datetime] = None
    status: Optional[str] = None
    observacoes: Optional[str] = None

    @field_validator("status")
    @classmethod
    def validar_status(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in STATUS_VALIDOS:
            raise ValueError(f"status deve ser um de: {sorted(STATUS_VALIDOS)}")
        return v


class CondicaoComercialRead(BaseModel):
    id: int
    licenciada_id: int
    licenciada_nome: Optional[str] = None
    tipo_condicao: str
    descricao: str
    percentual: Optional[float] = None
    desconto_permitido: Optional[float] = None
    regra_aplicavel: Optional[str] = None
    data_inicio: datetime
    data_fim: Optional[datetime] = None
    status: str
    observacoes: Optional[str] = None
    # Calculado pelo service com base em data_inicio, data_fim e status
    vigente: bool = False
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
