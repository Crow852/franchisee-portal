from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base

# Categorias válidas — cada uma agrupa regras de um tema específico
CATEGORIAS_VALIDAS = {
    "validacao_oportunidade",
    "tempo_atendimento",
    "cadastro",
    "vendedor",
    "comissionamento",
    "emissao_nf",
}

# Labels legíveis para exibição no frontend
CATEGORIAS_LABELS: dict[str, str] = {
    "validacao_oportunidade": "Validação de Oportunidade",
    "tempo_atendimento": "Tempo de Atendimento",
    "cadastro": "Cadastro",
    "vendedor": "Vendedor",
    "comissionamento": "Comissionamento",
    "emissao_nf": "Emissão de NF",
}


class RegraComercial(Base):
    __tablename__ = "regras_comerciais"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Categoriza a regra para exibição agrupada
    categoria: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    titulo: Mapped[str] = mapped_column(String(300), nullable=False)
    descricao: Mapped[str] = mapped_column(Text, nullable=False)

    # Controla visibilidade no portal da licenciada
    visivel_portal: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Soft delete — registros inativos não aparecem nas listagens
    ativo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
