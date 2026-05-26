from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, field_validator


class UsuarioBase(BaseModel):
    nome: str
    email: EmailStr
    role: Literal["admin", "licenciada"]
    ativo: bool = True
    licenciada_id: Optional[int] = None


class UsuarioCreate(UsuarioBase):
    senha: str


class UsuarioUpdate(BaseModel):
    nome: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[Literal["admin", "licenciada"]] = None
    ativo: Optional[bool] = None
    licenciada_id: Optional[int] = None
    senha: Optional[str] = None


class UsuarioRead(UsuarioBase):
    id: int
    salesforce_id: Optional[str] = None
    sankhya_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UsuarioLogin(BaseModel):
    email: EmailStr
    senha: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: UsuarioRead
