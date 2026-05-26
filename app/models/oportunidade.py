from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.licenciada import Licenciada

# Fases do funil de vendas
FASES_VALIDAS = {"prospeccao", "qualificacao", "proposta", "negociacao", "fechado_ganho", "fechado_perdido"}
STATUS_VALIDOS = {"aberta", "ganha", "perdida", "cancelada"}


class Oportunidade(Base):
    __tablename__ = "oportunidades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    licenciada_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("licenciadas.id"), nullable=False, index=True
    )

    nome: Mapped[str] = mapped_column(String(300), nullable=False)
    cliente: Mapped[str] = mapped_column(String(300), nullable=False)
    origem: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Fase no funil de vendas
    fase: Mapped[str] = mapped_column(String(50), nullable=False, default="prospeccao")
    valor_estimado: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="aberta")
    vendedor_responsavel: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # Datas de rastreamento — data_ultima_movimentacao é atualizada pelo service
    data_criacao: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    data_ultima_movimentacao: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    data_fechamento_prevista: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    motivo_perda: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Integração futura com Salesforce
    salesforce_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    validada: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    licenciada: Mapped[Licenciada] = relationship("Licenciada", back_populates="oportunidades")
