"""Expansão completa de cadastro.terra_indigena e cadastro.aldeia.

Revision ID: 0004_ti_aldeias_completo
Revises: 0003_pessoa_endereco_indigenas
Create Date: 2026-04-27
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0004_ti_aldeias_completo"
down_revision: str | None = "0003_pessoa_endereco_indigenas"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE cadastro.terra_indigena
            ADD COLUMN IF NOT EXISTS codigo_ibge VARCHAR(50) NULL,
            ADD COLUMN IF NOT EXISTS pais_id UUID NULL REFERENCES cadastro.pais (id) ON DELETE RESTRICT,
            ADD COLUMN IF NOT EXISTS modalidade VARCHAR(80) NULL,
            ADD COLUMN IF NOT EXISTS cr_funai VARCHAR(120) NULL,
            ADD COLUMN IF NOT EXISTS decreto_homologacao VARCHAR(150) NULL,
            ADD COLUMN IF NOT EXISTS data_homologacao DATE NULL,
            ADD COLUMN IF NOT EXISTS observacoes TEXT NULL;

        CREATE UNIQUE INDEX IF NOT EXISTS uq_terra_indigena_codigo_ibge
            ON cadastro.terra_indigena (codigo_ibge)
            WHERE codigo_ibge IS NOT NULL AND excluido_em IS NULL;
        CREATE INDEX IF NOT EXISTS ix_terra_indigena_pais_id
            ON cadastro.terra_indigena (pais_id);

        CREATE TABLE IF NOT EXISTS cadastro.terra_indigena_estado (
            terra_indigena_id UUID NOT NULL REFERENCES cadastro.terra_indigena (id) ON DELETE CASCADE,
            estado_id UUID NOT NULL REFERENCES cadastro.estado (id) ON DELETE CASCADE,
            PRIMARY KEY (terra_indigena_id, estado_id)
        );
        CREATE INDEX IF NOT EXISTS ix_ti_estado_estado_id
            ON cadastro.terra_indigena_estado (estado_id);
        ALTER TABLE cadastro.terra_indigena_estado ENABLE ROW LEVEL SECURITY;

        ALTER TABLE cadastro.aldeia
            ADD COLUMN IF NOT EXISTS codigo_funai VARCHAR(50) NULL,
            ADD COLUMN IF NOT EXISTS codigo_ibge VARCHAR(50) NULL,
            ADD COLUMN IF NOT EXISTS estado_id UUID NULL REFERENCES cadastro.estado (id) ON DELETE RESTRICT,
            ADD COLUMN IF NOT EXISTS pais_id UUID NULL REFERENCES cadastro.pais (id) ON DELETE RESTRICT,
            ADD COLUMN IF NOT EXISTS latitude NUMERIC(9, 6) NULL,
            ADD COLUMN IF NOT EXISTS longitude NUMERIC(9, 6) NULL,
            ADD COLUMN IF NOT EXISTS contexto_territorial VARCHAR(40) NOT NULL DEFAULT 'TERRA_INDIGENA',
            ADD COLUMN IF NOT EXISTS dsei VARCHAR(120) NULL,
            ADD COLUMN IF NOT EXISTS polo_base VARCHAR(120) NULL,
            ADD COLUMN IF NOT EXISTS populacao_estimada INTEGER NULL,
            ADD COLUMN IF NOT EXISTS acesso_internet VARCHAR(60) NULL,
            ADD COLUMN IF NOT EXISTS observacoes TEXT NULL;

        CREATE UNIQUE INDEX IF NOT EXISTS uq_aldeia_codigo_funai
            ON cadastro.aldeia (codigo_funai)
            WHERE codigo_funai IS NOT NULL AND excluido_em IS NULL;
        CREATE UNIQUE INDEX IF NOT EXISTS uq_aldeia_codigo_ibge
            ON cadastro.aldeia (codigo_ibge)
            WHERE codigo_ibge IS NOT NULL AND excluido_em IS NULL;
        CREATE INDEX IF NOT EXISTS ix_aldeia_estado_id ON cadastro.aldeia (estado_id);
        CREATE INDEX IF NOT EXISTS ix_aldeia_pais_id ON cadastro.aldeia (pais_id);
        CREATE INDEX IF NOT EXISTS ix_aldeia_contexto ON cadastro.aldeia (contexto_territorial);

        DROP TRIGGER IF EXISTS trg_aldeia_sync_point ON cadastro.aldeia;
        CREATE TRIGGER trg_aldeia_sync_point
            BEFORE INSERT OR UPDATE ON cadastro.aldeia
            FOR EACH ROW
            EXECUTE FUNCTION cadastro.fn_sync_point_from_lat_lng();
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_aldeia_sync_point ON cadastro.aldeia")
    op.execute("DROP TABLE IF EXISTS cadastro.terra_indigena_estado CASCADE")
