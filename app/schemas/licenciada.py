from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, field_validator


class LicenciadaBase(BaseModel):
    nome: str
    cnpj: str
    email: EmailStr
    telefone: Optional[str] = None
    cidade: str
    estado: str
    responsavel: str
    ativa: bool = True

    @field_validator("estado")
    @classmethod
    def validar_estado(cls, v: str) -> str:
        ufs = {
            "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO",
            "MA", "MT", "MS", "MG", "PA", "PB", "PR", "PE", "PI",
            "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO",
        }
        uf = v.upper().strip()
        if uf not in ufs:
            raise ValueError(f"UF inválida: {v}")
        return uf

    @field_validator("cnpj")
    @classmethod
    def validar_cnpj(cls, v: str) -> str:
        # Remove formatação e valida tamanho
        cnpj = "".join(c for c in v if c.isdigit())
        if len(cnpj) != 14:
            raise ValueError("CNPJ deve conter 14 dígitos")
        return v.strip()


class LicenciadaCreate(LicenciadaBase):
    pass


class LicenciadaUpdate(BaseModel):
    nome: Optional[str] = None
    cnpj: Optional[str] = None
    email: Optional[EmailStr] = None
    telefone: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    responsavel: Optional[str] = None
    ativa: Optional[bool] = None
    salesforce_id: Optional[str] = None
    sankhya_id: Optional[str] = None


class LicenciadaRead(LicenciadaBase):
    id: int
    salesforce_id: Optional[str] = None
    sankhya_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
