from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.licenciada import Licenciada

# Status válidos — máquina de estados explícita
STATUS_VALIDOS = {
    "rascunho",
    "enviado",
    "em_analise",
    "aprovado",
    "recusado",
    "aguardando_correcao",
    "cadastrado",
}

STATUS_LABELS: dict[str, str] = {
    "rascunho": "Rascunho",
    "enviado": "Enviado",
    "em_analise": "Em Análise",
    "aprovado": "Aprovado",
    "recusado": "Recusado",
    "aguardando_correcao": "Aguardando Correção",
    "cadastrado": "Cadastrado",
}


class SolicitacaoCliente(Base):
    __tablename__ = "solicitacoes_clientes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    licenciada_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("licenciadas.id"), nullable=False, index=True
    )

    # Dados do cliente a ser cadastrado
    razao_social: Mapped[str] = mapped_column(String(300), nullable=False)
    nome_fantasia: Mapped[str | None] = mapped_column(String(300), nullable=True)
    cnpj_cpf: Mapped[str] = mapped_column(String(20), nullable=False)
    inscricao_estadual: Mapped[str | None] = mapped_column(String(50), nullable=True)
    endereco_completo: Mapped[str | None] = mapped_column(Text, nullable=True)
    email_financeiro: Mapped[str | None] = mapped_column(String(200), nullable=True)
    email_fiscal: Mapped[str | None] = mapped_column(String(200), nullable=True)
    telefone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    responsavel: Mapped[str | None] = mapped_column(String(200), nullable=True)
    vendedor: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # Detalhes comerciais da operação
    tipo_operacao: Mapped[str | None] = mapped_column(String(100), nullable=True)
    produto_interesse: Mapped[str | None] = mapped_column(Text, nullable=True)
    documentos_necessarios: Mapped[str | None] = mapped_column(Text, nullable=True)
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Máquina de estados:
    # rascunho → enviado → em_analise → aprovado / recusado / aguardando_correcao
    # aguardando_correcao → enviado (licenciada corrige e resubmete)
    # aprovado → cadastrado
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="rascunho")

    # Reservado para integração futura com Sankhya (ID do cliente no ERP)
    sankhya_id: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    licenciada: Mapped[Licenciada] = relationship(
        "Licenciada", back_populates="solicitacoes_clientes"
    )
