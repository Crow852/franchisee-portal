from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.licenciada import Licenciada
    from app.models.auditoria import LogAuditoria


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nome: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True, nullable=False)
    senha_hash: Mapped[str] = mapped_column(String(200), nullable=False)
    role: Mapped[str] = mapped_column(
        Enum("admin", "licenciada", name="role_enum"), nullable=False
    )
    ativo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Apenas preenchido quando role == "licenciada"
    licenciada_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("licenciadas.id"), nullable=True
    )

    # Reservados para integrações futuras
    salesforce_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    sankhya_id: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    licenciada: Mapped[Licenciada | None] = relationship(
        "Licenciada", back_populates="usuarios", foreign_keys=[licenciada_id]
    )
    logs: Mapped[list[LogAuditoria]] = relationship("LogAuditoria", back_populates="usuario")
