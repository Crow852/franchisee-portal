from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator

from app.models.regra_comercial import CATEGORIAS_VALIDAS


class RegraComercialCreate(BaseModel):
    categoria: str
    titulo: str
    descricao: str
    visivel_portal: bool = True

    @field_validator("categoria")
    @classmethod
    def validar_categoria(cls, v: str) -> str:
        if v not in CATEGORIAS_VALIDAS:
            raise ValueError(f"categoria deve ser um de: {sorted(CATEGORIAS_VALIDAS)}")
        return v


class RegraComercialUpdate(BaseModel):
    categoria: Optional[str] = None
    titulo: Optional[str] = None
    descricao: Optional[str] = None
    visivel_portal: Optional[bool] = None
    ativo: Optional[bool] = None

    @field_validator("categoria")
    @classmethod
    def validar_categoria(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in CATEGORIAS_VALIDAS:
            raise ValueError(f"categoria deve ser um de: {sorted(CATEGORIAS_VALIDAS)}")
        return v


class RegraComercialRead(BaseModel):
    id: int
    categoria: str
    titulo: str
    descricao: str
    visivel_portal: bool
    ativo: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
