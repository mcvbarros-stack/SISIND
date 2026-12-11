"""Estrutura inicial: schemas, core (usuario, auditoria) e tabelas base de cadastro.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-04-27
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Garante schemas dos módulos (idempotente para local e Supabase)
    for schema_name in ("core", "cadastro", "educacao", "saude", "assistencia"):
        op.execute(f"CREATE SCHEMA IF NOT EXISTS {schema_name}")

    # -------------------------------------------------------------------------
    # Schema: core
    # -------------------------------------------------------------------------
    op.create_table(
        "usuario",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("nome", sa.String(length=200), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("senha_hash", sa.String(length=255), nullable=False),
        sa.Column("perfil", sa.String(length=50), nullable=False, server_default="tecnico_campo"),
        sa.Column(
            "permissoes",
            postgresql.ARRAY(sa.String(length=64)),
            nullable=False,
            server_default="{}",
        ),
        sa.Column("ativo", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "atualizado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("excluido_em", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("email", name="uq_usuario_email"),
        schema="core",
    )

    op.create_table(
        "auditoria",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "usuario_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("core.usuario.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("acao", sa.String(length=32), nullable=False),
        sa.Column("schema_nome", sa.String(length=64), nullable=False),
        sa.Column("tabela_nome", sa.String(length=64), nullable=False),
        sa.Column("registro_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("dados_anteriores", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("dados_novos", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("ip_origem", sa.String(length=64), nullable=True),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        schema="core",
    )

    # -------------------------------------------------------------------------
    # Schema: cadastro — Tabelas de apoio iniciais (pais, estado, municipio, lingua, etnia)
    # -------------------------------------------------------------------------
    op.create_table(
        "pais",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("codigo_iso", sa.String(length=3), nullable=False),
        sa.Column("nome", sa.String(length=150), nullable=False),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "atualizado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("excluido_em", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("codigo_iso", name="uq_pais_codigo_iso"),
        schema="cadastro",
    )

    op.create_table(
        "estado",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "pais_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("cadastro.pais.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("sigla", sa.String(length=10), nullable=False),
        sa.Column("nome", sa.String(length=150), nullable=False),
        sa.Column("codigo_ibge", sa.String(length=10), nullable=True),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "atualizado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("excluido_em", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("pais_id", "sigla", name="uq_estado_pais_sigla"),
        sa.UniqueConstraint("codigo_ibge", name="uq_estado_codigo_ibge"),
        schema="cadastro",
    )

    op.create_table(
        "municipio",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "estado_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("cadastro.estado.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("nome", sa.String(length=180), nullable=False),
        sa.Column("codigo_ibge", sa.String(length=10), nullable=True),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "atualizado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("excluido_em", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("codigo_ibge", name="uq_municipio_codigo_ibge"),
        schema="cadastro",
    )

    op.create_table(
        "lingua",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("nome", sa.String(length=150), nullable=False),
        sa.Column("familia_linguistica", sa.String(length=150), nullable=True),
        sa.Column("codigo_iso_639", sa.String(length=10), nullable=True),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "atualizado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("excluido_em", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("nome", name="uq_lingua_nome"),
        sa.UniqueConstraint("codigo_iso_639", name="uq_lingua_codigo_iso_639"),
        schema="cadastro",
    )

    op.create_table(
        "etnia",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("nome", sa.String(length=150), nullable=False),
        sa.Column(
            "grafias_alternativas",
            postgresql.ARRAY(sa.String(length=150)),
            nullable=False,
            server_default="{}",
        ),
        sa.Column("familia_linguistica", sa.String(length=150), nullable=True),
        sa.Column("observacoes", sa.Text(), nullable=True),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "atualizado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("excluido_em", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("nome", name="uq_etnia_nome"),
        schema="cadastro",
    )

    op.create_table(
        "etnia_pais",
        sa.Column(
            "etnia_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("cadastro.etnia.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "pais_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("cadastro.pais.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        schema="cadastro",
    )

    op.create_table(
        "etnia_lingua",
        sa.Column(
            "etnia_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("cadastro.etnia.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "lingua_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("cadastro.lingua.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        schema="cadastro",
    )


def downgrade() -> None:
    op.drop_table("etnia_lingua", schema="cadastro")
    op.drop_table("etnia_pais", schema="cadastro")
    op.drop_table("etnia", schema="cadastro")
    op.drop_table("lingua", schema="cadastro")
    op.drop_table("municipio", schema="cadastro")
    op.drop_table("estado", schema="cadastro")
    op.drop_table("pais", schema="cadastro")
    op.drop_table("auditoria", schema="core")
    op.drop_table("usuario", schema="core")
