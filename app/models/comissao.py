from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.licenciada import Licenciada

# Valores válidos — mantidos como constantes para reutilização no service
TIPOS_OPERACAO = {"venda", "locacao", "outro"}
ORIGENS = {"manual", "csv", "salesforce", "sankhya"}
STATUS_VALIDOS = {"pendente", "em_conferencia", "validada", "paga", "retida", "cancelada"}


class Comissao(Base):
    __tablename__ = "comissoes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    licenciada_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("licenciadas.id"), nullable=False, index=True
    )

    # Período no formato YYYY-MM (ex: 2026-05)
    periodo_competencia: Mapped[str] = mapped_column(String(7), nullable=False)
    tipo_operacao: Mapped[str] = mapped_column(String(20), nullable=False, default="venda")

    # Valores financeiros
    valor_base: Mapped[float] = mapped_column(Float, nullable=False)
    percentual: Mapped[float] = mapped_column(Float, nullable=False)
    valor_comissao: Mapped[float] = mapped_column(Float, nullable=False)

    # Máquina de estados: pendente → em_conferencia → validada → paga/retida/cancelada
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pendente")

    # Dados de pagamento e rastreamento
    data_pagamento: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    numero_nf: Mapped[str | None] = mapped_column(String(50), nullable=True)
    numero_pedido: Mapped[str | None] = mapped_column(String(50), nullable=True)
    origem: Mapped[str] = mapped_column(String(20), nullable=False, default="manual")
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Reservados para integrações futuras (Salesforce / Sankhya)
    salesforce_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    sankhya_id: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    licenciada: Mapped[Licenciada] = relationship("Licenciada", back_populates="comissoes")
