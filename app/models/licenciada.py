from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.usuario import Usuario
    from app.models.comissao import Comissao
    from app.models.oportunidade import Oportunidade
    from app.models.condicao_comercial import CondicaoComercial
    from app.models.solicitacao_cliente import SolicitacaoCliente


class Licenciada(Base):
    __tablename__ = "licenciadas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nome: Mapped[str] = mapped_column(String(300), nullable=False)
    cnpj: Mapped[str] = mapped_column(String(18), unique=True, index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(200), nullable=False)
    telefone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    cidade: Mapped[str] = mapped_column(String(150), nullable=False)
    estado: Mapped[str] = mapped_column(String(2), nullable=False)  # UF (ex: SP, RJ)
    responsavel: Mapped[str] = mapped_column(String(200), nullable=False)
    ativa: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Reservados para integrações futuras (Salesforce / Sankhya)
    salesforce_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    sankhya_id: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    usuarios: Mapped[list[Usuario]] = relationship(
        "Usuario", back_populates="licenciada", foreign_keys="Usuario.licenciada_id"
    )
    comissoes: Mapped[list[Comissao]] = relationship("Comissao", back_populates="licenciada")
    oportunidades: Mapped[list[Oportunidade]] = relationship("Oportunidade", back_populates="licenciada")
    condicoes_comerciais: Mapped[list[CondicaoComercial]] = relationship(
        "CondicaoComercial", back_populates="licenciada"
    )
    solicitacoes_clientes: Mapped[list[SolicitacaoCliente]] = relationship(
        "SolicitacaoCliente", back_populates="licenciada"
    )
