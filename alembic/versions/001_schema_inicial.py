"""schema inicial — tabelas principais da Fase 1

Revision ID: 001
Revises:
Create Date: 2026-05-18
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── licenciadas (sem dependências externas) ───────────────────────────────
    op.create_table(
        "licenciadas",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nome", sa.String(length=300), nullable=False),
        sa.Column("cnpj", sa.String(length=18), nullable=False),
        sa.Column("email", sa.String(length=200), nullable=False),
        sa.Column("telefone", sa.String(length=20), nullable=True),
        sa.Column("cidade", sa.String(length=150), nullable=False),
        sa.Column("estado", sa.String(length=2), nullable=False),
        sa.Column("responsavel", sa.String(length=200), nullable=False),
        sa.Column("ativa", sa.Boolean(), nullable=False),
        sa.Column("salesforce_id", sa.String(length=100), nullable=True),
        sa.Column("sankhya_id", sa.String(length=100), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_licenciadas_id", "licenciadas", ["id"], unique=False)
    op.create_index("ix_licenciadas_cnpj", "licenciadas", ["cnpj"], unique=True)

    # ── usuarios (FK → licenciadas) ───────────────────────────────────────────
    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nome", sa.String(length=200), nullable=False),
        sa.Column("email", sa.String(length=200), nullable=False),
        sa.Column("senha_hash", sa.String(length=200), nullable=False),
        sa.Column(
            "role",
            sa.Enum("admin", "licenciada", name="role_enum"),
            nullable=False,
        ),
        sa.Column("ativo", sa.Boolean(), nullable=False),
        sa.Column("licenciada_id", sa.Integer(), nullable=True),
        sa.Column("salesforce_id", sa.String(length=100), nullable=True),
        sa.Column("sankhya_id", sa.String(length=100), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["licenciada_id"], ["licenciadas.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_usuarios_id", "usuarios", ["id"], unique=False)
    op.create_index("ix_usuarios_email", "usuarios", ["email"], unique=True)

    # ── logs_auditoria (FK → usuarios) ────────────────────────────────────────
    op.create_table(
        "logs_auditoria",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column("acao", sa.String(length=100), nullable=False),
        sa.Column("tabela", sa.String(length=100), nullable=False),
        sa.Column("registro_id", sa.Integer(), nullable=True),
        sa.Column("dados_anteriores", sa.JSON(), nullable=True),
        sa.Column("dados_novos", sa.JSON(), nullable=True),
        sa.Column("ip", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuarios.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_logs_auditoria_id", "logs_auditoria", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_logs_auditoria_id", table_name="logs_auditoria")
    op.drop_table("logs_auditoria")

    op.drop_index("ix_usuarios_email", table_name="usuarios")
    op.drop_index("ix_usuarios_id", table_name="usuarios")
    op.drop_table("usuarios")

    op.drop_index("ix_licenciadas_cnpj", table_name="licenciadas")
    op.drop_index("ix_licenciadas_id", table_name="licenciadas")
    op.drop_table("licenciadas")
