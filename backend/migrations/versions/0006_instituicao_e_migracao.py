"""Expansão de cadastro.instituicao e cadastro.pessoa_migracao para CRUD completo.

Revision ID: 0006_instituicao_e_migracao
Revises: 0005_etnia_campos_ibge_funai
Create Date: 2026-04-28
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0006_instituicao_e_migracao"
down_revision: str | None = "0005_etnia_campos_ibge_funai"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE cadastro.instituicao
            ADD COLUMN IF NOT EXISTS estado_id UUID NULL REFERENCES cadastro.estado(id) ON DELETE SET NULL,
            ADD COLUMN IF NOT EXISTS pais_id UUID NULL REFERENCES cadastro.pais(id) ON DELETE SET NULL,
            ADD COLUMN IF NOT EXISTS latitude NUMERIC(9, 6) NULL,
            ADD COLUMN IF NOT EXISTS longitude NUMERIC(9, 6) NULL,
            ADD COLUMN IF NOT EXISTS coordenada_restrita BOOLEAN NOT NULL DEFAULT false,
            ADD COLUMN IF NOT EXISTS telefone VARCHAR(30) NULL,
            ADD COLUMN IF NOT EXISTS email VARCHAR(250) NULL,
            ADD COLUMN IF NOT EXISTS responsavel VARCHAR(150) NULL,
            ADD COLUMN IF NOT EXISTS observacoes TEXT NULL;

        CREATE INDEX IF NOT EXISTS ix_instituicao_estado_id
            ON cadastro.instituicao (estado_id);

        CREATE INDEX IF NOT EXISTS ix_instituicao_pais_id
            ON cadastro.instituicao (pais_id);

        CREATE INDEX IF NOT EXISTS ix_instituicao_nome_trgm
            ON cadastro.instituicao USING gin (nome extensions.gin_trgm_ops);

        DROP TRIGGER IF EXISTS trg_instituicao_sync_point ON cadastro.instituicao;
        CREATE TRIGGER trg_instituicao_sync_point
            BEFORE INSERT OR UPDATE OF latitude, longitude ON cadastro.instituicao
            FOR EACH ROW
            EXECUTE FUNCTION cadastro.fn_sync_point_from_lat_lng();

        ALTER TABLE cadastro.pessoa_migracao
            ADD COLUMN IF NOT EXISTS cidade_origem VARCHAR(150) NULL,
            ADD COLUMN IF NOT EXISTS documento_validade DATE NULL,
            ADD COLUMN IF NOT EXISTS data_acolhimento DATE NULL,
            ADD COLUMN IF NOT EXISTS acompanhamento_acnur_oim BOOLEAN NOT NULL DEFAULT false,
            ADD COLUMN IF NOT EXISTS observacoes TEXT NULL;

        CREATE INDEX IF NOT EXISTS ix_pessoa_migracao_situacao
            ON cadastro.pessoa_migracao (situacao_migratoria);
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP INDEX IF EXISTS cadastro.ix_pessoa_migracao_situacao;
        ALTER TABLE cadastro.pessoa_migracao
            DROP COLUMN IF EXISTS observacoes,
            DROP COLUMN IF EXISTS acompanhamento_acnur_oim,
            DROP COLUMN IF EXISTS data_acolhimento,
            DROP COLUMN IF EXISTS documento_validade,
            DROP COLUMN IF EXISTS cidade_origem;

        DROP TRIGGER IF EXISTS trg_instituicao_sync_point ON cadastro.instituicao;
        DROP INDEX IF EXISTS cadastro.ix_instituicao_nome_trgm;
        DROP INDEX IF EXISTS cadastro.ix_instituicao_pais_id;
        DROP INDEX IF EXISTS cadastro.ix_instituicao_estado_id;
        ALTER TABLE cadastro.instituicao
            DROP COLUMN IF EXISTS observacoes,
            DROP COLUMN IF EXISTS responsavel,
            DROP COLUMN IF EXISTS email,
            DROP COLUMN IF EXISTS telefone,
            DROP COLUMN IF EXISTS coordenada_restrita,
            DROP COLUMN IF EXISTS longitude,
            DROP COLUMN IF EXISTS latitude,
            DROP COLUMN IF EXISTS pais_id,
            DROP COLUMN IF EXISTS estado_id;
        """
    )
