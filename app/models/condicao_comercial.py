from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.licenciada import Licenciada

STATUS_VALIDOS = {"ativa", "expirada", "suspensa"}


class CondicaoComercial(Base):
    __tablename__ = "condicoes_comerciais"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    licenciada_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("licenciadas.id"), nullable=False, index=True
    )

    tipo_condicao: Mapped[str] = mapped_column(String(100), nullable=False)
    descricao: Mapped[str] = mapped_column(Text, nullable=False)
    percentual: Mapped[float | None] = mapped_column(Float, nullable=True)
    desconto_permitido: Mapped[float | None] = mapped_column(Float, nullable=True)
    regra_aplicavel: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Vigência: data_inicio obrigatória, data_fim opcional (null = sem vencimento)
    data_inicio: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    data_fim: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ativa")
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    licenciada: Mapped[Licenciada] = relationship("Licenciada", back_populates="condicoes_comerciais")
