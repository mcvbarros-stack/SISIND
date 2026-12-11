"""Índices trigram para busca tolerante/duplicidade em pessoa e ordenação de histórico.

Revision ID: 0007_pessoa_busca_duplicidade
Revises: 0006_instituicao_e_migracao
Create Date: 2026-04-28
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0007_pessoa_busca_duplicidade"
down_revision: str | None = "0006_instituicao_e_migracao"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_pessoa_nome_mae_trgm
            ON cadastro.pessoa USING gin (nome_mae extensions.gin_trgm_ops);

        CREATE INDEX IF NOT EXISTS ix_pessoa_nome_social_trgm
            ON cadastro.pessoa USING gin (nome_social extensions.gin_trgm_ops);

        CREATE INDEX IF NOT EXISTS ix_pessoa_res_hist_periodo
            ON cadastro.pessoa_residencia_historico (pessoa_id, data_inicio DESC)
            WHERE excluido_em IS NULL;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP INDEX IF EXISTS cadastro.ix_pessoa_res_hist_periodo;
        DROP INDEX IF EXISTS cadastro.ix_pessoa_nome_social_trgm;
        DROP INDEX IF EXISTS cadastro.ix_pessoa_nome_mae_trgm;
        """
    )
