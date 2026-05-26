"""Fase 3 — tabelas regras_comerciais e solicitacoes_clientes

Revision ID: 003
Revises: 002
Create Date: 2026-05-21
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "003"
down_revision: Union[str, None] = "002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Tabela de regras comerciais (base de conhecimento)
    op.create_table(
        "regras_comerciais",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("categoria", sa.String(50), nullable=False),
        sa.Column("titulo", sa.String(300), nullable=False),
        sa.Column("descricao", sa.Text(), nullable=False),
        sa.Column("visivel_portal", sa.Boolean(), nullable=False, server_default="1"),
        sa.Column("ativo", sa.Boolean(), nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_regras_comerciais_id", "regras_comerciais", ["id"])
    op.create_index("ix_regras_comerciais_categoria", "regras_comerciais", ["categoria"])

    # Tabela de solicitações de cadastro de clientes
    op.create_table(
        "solicitacoes_clientes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("licenciada_id", sa.Integer(), sa.ForeignKey("licenciadas.id"), nullable=False),
        sa.Column("razao_social", sa.String(300), nullable=False),
        sa.Column("nome_fantasia", sa.String(300), nullable=True),
        sa.Column("cnpj_cpf", sa.String(20), nullable=False),
        sa.Column("inscricao_estadual", sa.String(50), nullable=True),
        sa.Column("endereco_completo", sa.Text(), nullable=True),
        sa.Column("email_financeiro", sa.String(200), nullable=True),
        sa.Column("email_fiscal", sa.String(200), nullable=True),
        sa.Column("telefone", sa.String(20), nullable=True),
        sa.Column("responsavel", sa.String(200), nullable=True),
        sa.Column("vendedor", sa.String(200), nullable=True),
        sa.Column("tipo_operacao", sa.String(100), nullable=True),
        sa.Column("produto_interesse", sa.Text(), nullable=True),
        sa.Column("documentos_necessarios", sa.Text(), nullable=True),
        sa.Column("observacoes", sa.Text(), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default="rascunho"),
        sa.Column("sankhya_id", sa.String(100), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_solicitacoes_clientes_id", "solicitacoes_clientes", ["id"])
    op.create_index("ix_solicitacoes_clientes_licenciada_id", "solicitacoes_clientes", ["licenciada_id"])


def downgrade() -> None:
    op.drop_table("solicitacoes_clientes")
    op.drop_table("regras_comerciais")
