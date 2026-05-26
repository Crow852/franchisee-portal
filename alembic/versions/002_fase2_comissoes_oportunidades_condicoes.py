"""Fase 2 — tabelas comissoes, oportunidades e condicoes_comerciais

Revision ID: 002
Revises: 001
Create Date: 2026-05-18
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Tabela de comissões
    op.create_table(
        "comissoes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("licenciada_id", sa.Integer(), sa.ForeignKey("licenciadas.id"), nullable=False),
        sa.Column("periodo_competencia", sa.String(7), nullable=False),
        sa.Column("tipo_operacao", sa.String(20), nullable=False, server_default="venda"),
        sa.Column("valor_base", sa.Float(), nullable=False),
        sa.Column("percentual", sa.Float(), nullable=False),
        sa.Column("valor_comissao", sa.Float(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="pendente"),
        sa.Column("data_pagamento", sa.DateTime(), nullable=True),
        sa.Column("numero_nf", sa.String(50), nullable=True),
        sa.Column("numero_pedido", sa.String(50), nullable=True),
        sa.Column("origem", sa.String(20), nullable=False, server_default="manual"),
        sa.Column("observacoes", sa.Text(), nullable=True),
        sa.Column("salesforce_id", sa.String(100), nullable=True),
        sa.Column("sankhya_id", sa.String(100), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_comissoes_id", "comissoes", ["id"])
    op.create_index("ix_comissoes_licenciada_id", "comissoes", ["licenciada_id"])

    # Tabela de oportunidades
    op.create_table(
        "oportunidades",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("licenciada_id", sa.Integer(), sa.ForeignKey("licenciadas.id"), nullable=False),
        sa.Column("nome", sa.String(300), nullable=False),
        sa.Column("cliente", sa.String(300), nullable=False),
        sa.Column("origem", sa.String(100), nullable=True),
        sa.Column("fase", sa.String(50), nullable=False, server_default="prospeccao"),
        sa.Column("valor_estimado", sa.Float(), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default="aberta"),
        sa.Column("vendedor_responsavel", sa.String(200), nullable=True),
        sa.Column("data_criacao", sa.DateTime(), nullable=False),
        sa.Column("data_ultima_movimentacao", sa.DateTime(), nullable=False),
        sa.Column("data_fechamento_prevista", sa.DateTime(), nullable=True),
        sa.Column("motivo_perda", sa.Text(), nullable=True),
        sa.Column("salesforce_id", sa.String(100), nullable=True),
        sa.Column("validada", sa.Boolean(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_oportunidades_id", "oportunidades", ["id"])
    op.create_index("ix_oportunidades_licenciada_id", "oportunidades", ["licenciada_id"])

    # Tabela de condições comerciais
    op.create_table(
        "condicoes_comerciais",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("licenciada_id", sa.Integer(), sa.ForeignKey("licenciadas.id"), nullable=False),
        sa.Column("tipo_condicao", sa.String(100), nullable=False),
        sa.Column("descricao", sa.Text(), nullable=False),
        sa.Column("percentual", sa.Float(), nullable=True),
        sa.Column("desconto_permitido", sa.Float(), nullable=True),
        sa.Column("regra_aplicavel", sa.Text(), nullable=True),
        sa.Column("data_inicio", sa.DateTime(), nullable=False),
        sa.Column("data_fim", sa.DateTime(), nullable=True),
        sa.Column("status", sa.String(20), nullable=False, server_default="ativa"),
        sa.Column("observacoes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_condicoes_comerciais_id", "condicoes_comerciais", ["id"])
    op.create_index("ix_condicoes_comerciais_licenciada_id", "condicoes_comerciais", ["licenciada_id"])


def downgrade() -> None:
    op.drop_table("condicoes_comerciais")
    op.drop_table("oportunidades")
    op.drop_table("comissoes")
