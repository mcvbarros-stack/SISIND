"""Expansão de cadastro.etnia com código FUNAI, código IBGE, sequencial IBGE e tronco linguístico.

Revision ID: 0005_etnia_campos_ibge_funai
Revises: 0004_ti_aldeias_completo
Create Date: 2026-04-27
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0005_etnia_campos_ibge_funai"
down_revision: str | None = "0004_ti_aldeias_completo"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE cadastro.etnia
            ADD COLUMN IF NOT EXISTS codigo_funai VARCHAR(50) NULL,
            ADD COLUMN IF NOT EXISTS codigo_ibge VARCHAR(50) NULL,
            ADD COLUMN IF NOT EXISTS sequencial_ibge VARCHAR(20) NULL,
            ADD COLUMN IF NOT EXISTS agrupamento_ibge VARCHAR(150) NULL,
            ADD COLUMN IF NOT EXISTS tronco_linguistico VARCHAR(150) NULL;

        CREATE UNIQUE INDEX IF NOT EXISTS uq_etnia_codigo_funai
            ON cadastro.etnia (codigo_funai)
            WHERE codigo_funai IS NOT NULL AND excluido_em IS NULL;

        CREATE UNIQUE INDEX IF NOT EXISTS uq_etnia_codigo_ibge
            ON cadastro.etnia (codigo_ibge)
            WHERE codigo_ibge IS NOT NULL AND excluido_em IS NULL;

        CREATE INDEX IF NOT EXISTS ix_etnia_sequencial_ibge
            ON cadastro.etnia (sequencial_ibge);

        CREATE INDEX IF NOT EXISTS ix_etnia_tronco_familia
            ON cadastro.etnia (tronco_linguistico, familia_linguistica);
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS cadastro.ix_etnia_tronco_familia")
    op.execute("DROP INDEX IF EXISTS cadastro.ix_etnia_sequencial_ibge")
    op.execute("DROP INDEX IF EXISTS cadastro.uq_etnia_codigo_ibge")
    op.execute("DROP INDEX IF EXISTS cadastro.uq_etnia_codigo_funai")
    op.execute(
        """
        ALTER TABLE cadastro.etnia
            DROP COLUMN IF EXISTS tronco_linguistico,
            DROP COLUMN IF EXISTS agrupamento_ibge,
            DROP COLUMN IF EXISTS sequencial_ibge,
            DROP COLUMN IF EXISTS codigo_ibge,
            DROP COLUMN IF EXISTS codigo_funai
        """
    )
