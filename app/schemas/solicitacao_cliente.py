from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator

from app.models.solicitacao_cliente import STATUS_VALIDOS


class SolicitacaoClienteCreate(BaseModel):
    """Payload de criação — licenciada_id é injetado pelo service via JWT."""
    razao_social: str
    cnpj_cpf: str
    nome_fantasia: Optional[str] = None
    inscricao_estadual: Optional[str] = None
    endereco_completo: Optional[str] = None
    email_financeiro: Optional[str] = None
    email_fiscal: Optional[str] = None
    telefone: Optional[str] = None
    responsavel: Optional[str] = None
    vendedor: Optional[str] = None
    tipo_operacao: Optional[str] = None
    produto_interesse: Optional[str] = None
    documentos_necessarios: Optional[str] = None
    observacoes: Optional[str] = None


class SolicitacaoClienteUpdate(BaseModel):
    """
    Edição pela licenciada — permitida apenas quando status=rascunho ou aguardando_correcao.
    A licenciada pode também enviar a solicitação definindo status='enviado'.
    """
    razao_social: Optional[str] = None
    cnpj_cpf: Optional[str] = None
    nome_fantasia: Optional[str] = None
    inscricao_estadual: Optional[str] = None
    endereco_completo: Optional[str] = None
    email_financeiro: Optional[str] = None
    email_fiscal: Optional[str] = None
    telefone: Optional[str] = None
    responsavel: Optional[str] = None
    vendedor: Optional[str] = None
    tipo_operacao: Optional[str] = None
    produto_interesse: Optional[str] = None
    documentos_necessarios: Optional[str] = None
    observacoes: Optional[str] = None
    # Licenciada só pode transitar para 'enviado'
    status: Optional[str] = None

    @field_validator("status")
    @classmethod
    def validar_status(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in STATUS_VALIDOS:
            raise ValueError(f"status deve ser um de: {sorted(STATUS_VALIDOS)}")
        return v


class SolicitacaoClienteAlterarStatus(BaseModel):
    """Payload exclusivo para admins alterarem o status via máquina de estados."""
    status: str
    observacoes: Optional[str] = None

    @field_validator("status")
    @classmethod
    def validar_status(cls, v: str) -> str:
        if v not in STATUS_VALIDOS:
            raise ValueError(f"status deve ser um de: {sorted(STATUS_VALIDOS)}")
        return v


class SolicitacaoClienteRead(BaseModel):
    id: int
    licenciada_id: int
    licenciada_nome: Optional[str] = None
    razao_social: str
    cnpj_cpf: str
    nome_fantasia: Optional[str] = None
    inscricao_estadual: Optional[str] = None
    endereco_completo: Optional[str] = None
    email_financeiro: Optional[str] = None
    email_fiscal: Optional[str] = None
    telefone: Optional[str] = None
    responsavel: Optional[str] = None
    vendedor: Optional[str] = None
    tipo_operacao: Optional[str] = None
    produto_interesse: Optional[str] = None
    documentos_necessarios: Optional[str] = None
    observacoes: Optional[str] = None
    status: str
    sankhya_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
