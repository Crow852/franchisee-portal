import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator


class ComissaoBase(BaseModel):
    licenciada_id: int
    periodo_competencia: str  # formato YYYY-MM
    tipo_operacao: str = "venda"
    valor_base: float
    percentual: float
    valor_comissao: float
    numero_nf: Optional[str] = None
    numero_pedido: Optional[str] = None
    observacoes: Optional[str] = None

    @field_validator("periodo_competencia")
    @classmethod
    def validar_periodo(cls, v: str) -> str:
        if not re.match(r"^\d{4}-\d{2}$", v):
            raise ValueError("Período deve estar no formato YYYY-MM")
        return v

    @field_validator("tipo_operacao")
    @classmethod
    def validar_tipo(cls, v: str) -> str:
        validos = {"venda", "locacao", "outro"}
        if v not in validos:
            raise ValueError(f"tipo_operacao deve ser um de: {sorted(validos)}")
        return v


class ComissaoCreate(ComissaoBase):
    origem: str = "manual"
    salesforce_id: Optional[str] = None
    sankhya_id: Optional[str] = None

    @field_validator("origem")
    @classmethod
    def validar_origem(cls, v: str) -> str:
        validos = {"manual", "csv", "salesforce", "sankhya"}
        if v not in validos:
            raise ValueError(f"origem deve ser um de: {sorted(validos)}")
        return v


class ComissaoUpdate(BaseModel):
    periodo_competencia: Optional[str] = None
    tipo_operacao: Optional[str] = None
    valor_base: Optional[float] = None
    percentual: Optional[float] = None
    valor_comissao: Optional[float] = None
    numero_nf: Optional[str] = None
    numero_pedido: Optional[str] = None
    observacoes: Optional[str] = None
    salesforce_id: Optional[str] = None
    sankhya_id: Optional[str] = None


class ComissaoAlterarStatus(BaseModel):
    """Payload para alterar o status respeitando a máquina de estados."""
    status: str
    observacoes: Optional[str] = None
    data_pagamento: Optional[datetime] = None

    @field_validator("status")
    @classmethod
    def validar_status(cls, v: str) -> str:
        validos = {"pendente", "em_conferencia", "validada", "paga", "retida", "cancelada"}
        if v not in validos:
            raise ValueError(f"status deve ser um de: {sorted(validos)}")
        return v


class ComissaoRead(BaseModel):
    id: int
    licenciada_id: int
    licenciada_nome: Optional[str] = None
    periodo_competencia: str
    tipo_operacao: str
    valor_base: float
    percentual: float
    valor_comissao: float
    status: str
    data_pagamento: Optional[datetime] = None
    numero_nf: Optional[str] = None
    numero_pedido: Optional[str] = None
    origem: str
    observacoes: Optional[str] = None
    salesforce_id: Optional[str] = None
    sankhya_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ComissaoResumo(BaseModel):
    total_pendentes_valor: float
    total_pendentes_count: int
