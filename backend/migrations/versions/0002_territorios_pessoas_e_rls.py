"""Territórios (PostGIS), instituições, pessoas, índices e RLS no schema cadastro.

Revision ID: 0002_territorios_pessoas_e_rls
Revises: 0001_initial_schema
Create Date: 2026-04-27
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0002_territorios_pessoas_e_rls"
down_revision: str | None = "0001_initial_schema"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS cadastro.terra_indigena (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            nome VARCHAR(200) NOT NULL,
            codigo_funai VARCHAR(50) NULL,
            situacao_fundiaria VARCHAR(100) NULL,
            area_ha NUMERIC(14, 4) NULL,
            poligono geometry(MultiPolygon, 4326) NULL,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            excluido_em TIMESTAMPTZ NULL,
            CONSTRAINT uq_terra_indigena_codigo_funai UNIQUE (codigo_funai)
        );

        CREATE INDEX IF NOT EXISTS ix_terra_indigena_poligono_gist
            ON cadastro.terra_indigena USING GIST (poligono);
        CREATE INDEX IF NOT EXISTS ix_terra_indigena_nome_trgm
            ON cadastro.terra_indigena USING GIN (nome gin_trgm_ops);

        CREATE TABLE IF NOT EXISTS cadastro.terra_indigena_municipio (
            terra_indigena_id UUID NOT NULL REFERENCES cadastro.terra_indigena (id) ON DELETE CASCADE,
            municipio_id UUID NOT NULL REFERENCES cadastro.municipio (id) ON DELETE CASCADE,
            PRIMARY KEY (terra_indigena_id, municipio_id)
        );
        CREATE INDEX IF NOT EXISTS ix_ti_municipio_municipio_id
            ON cadastro.terra_indigena_municipio (municipio_id);

        CREATE TABLE IF NOT EXISTS cadastro.terra_indigena_etnia (
            terra_indigena_id UUID NOT NULL REFERENCES cadastro.terra_indigena (id) ON DELETE CASCADE,
            etnia_id UUID NOT NULL REFERENCES cadastro.etnia (id) ON DELETE CASCADE,
            PRIMARY KEY (terra_indigena_id, etnia_id)
        );
        CREATE INDEX IF NOT EXISTS ix_ti_etnia_etnia_id
            ON cadastro.terra_indigena_etnia (etnia_id);

        CREATE TABLE IF NOT EXISTS cadastro.aldeia (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            nome VARCHAR(200) NOT NULL,
            terra_indigena_id UUID NULL REFERENCES cadastro.terra_indigena (id) ON DELETE SET NULL,
            municipio_id UUID NOT NULL REFERENCES cadastro.municipio (id) ON DELETE RESTRICT,
            localizacao geometry(Point, 4326) NULL,
            coordenada_restrita BOOLEAN NOT NULL DEFAULT TRUE,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            excluido_em TIMESTAMPTZ NULL
        );
        CREATE INDEX IF NOT EXISTS ix_aldeia_terra_indigena_id ON cadastro.aldeia (terra_indigena_id);
        CREATE INDEX IF NOT EXISTS ix_aldeia_municipio_id ON cadastro.aldeia (municipio_id);
        CREATE INDEX IF NOT EXISTS ix_aldeia_localizacao_gist
            ON cadastro.aldeia USING GIST (localizacao);
        CREATE INDEX IF NOT EXISTS ix_aldeia_nome_trgm
            ON cadastro.aldeia USING GIN (nome gin_trgm_ops);

        CREATE TABLE IF NOT EXISTS cadastro.aldeia_etnia (
            aldeia_id UUID NOT NULL REFERENCES cadastro.aldeia (id) ON DELETE CASCADE,
            etnia_id UUID NOT NULL REFERENCES cadastro.etnia (id) ON DELETE CASCADE,
            PRIMARY KEY (aldeia_id, etnia_id)
        );
        CREATE INDEX IF NOT EXISTS ix_aldeia_etnia_etnia_id ON cadastro.aldeia_etnia (etnia_id);

        CREATE TABLE IF NOT EXISTS cadastro.instituicao (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            tipo VARCHAR(60) NOT NULL,
            nome VARCHAR(220) NOT NULL,
            cnpj VARCHAR(18) NULL,
            codigo_inep VARCHAR(20) NULL,
            codigo_cnes VARCHAR(20) NULL,
            endereco TEXT NULL,
            localizacao geometry(Point, 4326) NULL,
            municipio_id UUID NULL REFERENCES cadastro.municipio (id) ON DELETE SET NULL,
            aldeia_id UUID NULL REFERENCES cadastro.aldeia (id) ON DELETE SET NULL,
            terra_indigena_id UUID NULL REFERENCES cadastro.terra_indigena (id) ON DELETE SET NULL,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            excluido_em TIMESTAMPTZ NULL,
            CONSTRAINT uq_instituicao_cnpj UNIQUE (cnpj),
            CONSTRAINT uq_instituicao_codigo_inep UNIQUE (codigo_inep),
            CONSTRAINT uq_instituicao_codigo_cnes UNIQUE (codigo_cnes)
        );
        CREATE INDEX IF NOT EXISTS ix_instituicao_tipo ON cadastro.instituicao (tipo);
        CREATE INDEX IF NOT EXISTS ix_instituicao_municipio_id ON cadastro.instituicao (municipio_id);
        CREATE INDEX IF NOT EXISTS ix_instituicao_aldeia_id ON cadastro.instituicao (aldeia_id);
        CREATE INDEX IF NOT EXISTS ix_instituicao_terra_indigena_id ON cadastro.instituicao (terra_indigena_id);
        CREATE INDEX IF NOT EXISTS ix_instituicao_localizacao_gist
            ON cadastro.instituicao USING GIST (localizacao);

        CREATE TABLE IF NOT EXISTS cadastro.pessoa (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            nome_civil VARCHAR(220) NOT NULL,
            nome_indigena VARCHAR(220) NULL,
            nome_social VARCHAR(220) NULL,
            data_nascimento DATE NULL,
            sexo VARCHAR(30) NULL,
            nome_mae VARCHAR(220) NULL,
            contatos JSONB NULL,
            aldeia_atual_id UUID NULL REFERENCES cadastro.aldeia (id) ON DELETE SET NULL,
            base_legal_lgpd VARCHAR(120) NULL,
            consentimento_registrado BOOLEAN NOT NULL DEFAULT FALSE,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            excluido_em TIMESTAMPTZ NULL
        );
        CREATE INDEX IF NOT EXISTS ix_pessoa_aldeia_atual_id ON cadastro.pessoa (aldeia_atual_id);
        CREATE INDEX IF NOT EXISTS ix_pessoa_data_nascimento ON cadastro.pessoa (data_nascimento);
        CREATE INDEX IF NOT EXISTS ix_pessoa_nome_civil_trgm
            ON cadastro.pessoa USING GIN (nome_civil gin_trgm_ops);
        CREATE INDEX IF NOT EXISTS ix_pessoa_nome_indigena_trgm
            ON cadastro.pessoa USING GIN (nome_indigena gin_trgm_ops);

        CREATE TABLE IF NOT EXISTS cadastro.pessoa_etnia (
            pessoa_id UUID NOT NULL REFERENCES cadastro.pessoa (id) ON DELETE CASCADE,
            etnia_id UUID NOT NULL REFERENCES cadastro.etnia (id) ON DELETE CASCADE,
            PRIMARY KEY (pessoa_id, etnia_id)
        );
        CREATE INDEX IF NOT EXISTS ix_pessoa_etnia_etnia_id ON cadastro.pessoa_etnia (etnia_id);

        CREATE TABLE IF NOT EXISTS cadastro.pessoa_lingua (
            pessoa_id UUID NOT NULL REFERENCES cadastro.pessoa (id) ON DELETE CASCADE,
            lingua_id UUID NOT NULL REFERENCES cadastro.lingua (id) ON DELETE CASCADE,
            PRIMARY KEY (pessoa_id, lingua_id)
        );
        CREATE INDEX IF NOT EXISTS ix_pessoa_lingua_lingua_id ON cadastro.pessoa_lingua (lingua_id);

        CREATE TABLE IF NOT EXISTS cadastro.pessoa_documento (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            pessoa_id UUID NOT NULL REFERENCES cadastro.pessoa (id) ON DELETE CASCADE,
            tipo VARCHAR(50) NOT NULL,
            numero VARCHAR(80) NOT NULL,
            orgao_emissor VARCHAR(80) NULL,
            data_emissao DATE NULL,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            excluido_em TIMESTAMPTZ NULL
        );
        CREATE INDEX IF NOT EXISTS ix_pessoa_documento_pessoa_id ON cadastro.pessoa_documento (pessoa_id);
        CREATE INDEX IF NOT EXISTS ix_pessoa_documento_tipo_numero ON cadastro.pessoa_documento (tipo, numero);

        CREATE TABLE IF NOT EXISTS cadastro.pessoa_residencia_historico (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            pessoa_id UUID NOT NULL REFERENCES cadastro.pessoa (id) ON DELETE CASCADE,
            aldeia_id UUID NULL REFERENCES cadastro.aldeia (id) ON DELETE SET NULL,
            municipio_id UUID NULL REFERENCES cadastro.municipio (id) ON DELETE SET NULL,
            data_inicio DATE NOT NULL,
            data_fim DATE NULL,
            observacoes TEXT NULL,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            excluido_em TIMESTAMPTZ NULL
        );
        CREATE INDEX IF NOT EXISTS ix_pessoa_res_hist_pessoa_id
            ON cadastro.pessoa_residencia_historico (pessoa_id);
        CREATE INDEX IF NOT EXISTS ix_pessoa_res_hist_aldeia_id
            ON cadastro.pessoa_residencia_historico (aldeia_id);
        CREATE INDEX IF NOT EXISTS ix_pessoa_res_hist_municipio_id
            ON cadastro.pessoa_residencia_historico (municipio_id);

        CREATE TABLE IF NOT EXISTS cadastro.pessoa_migracao (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            pessoa_id UUID NOT NULL REFERENCES cadastro.pessoa (id) ON DELETE CASCADE,
            pais_origem_id UUID NOT NULL REFERENCES cadastro.pais (id) ON DELETE RESTRICT,
            data_entrada DATE NULL,
            ponto_entrada VARCHAR(150) NULL,
            situacao_migratoria VARCHAR(100) NULL,
            documento_tipo VARCHAR(50) NULL,
            documento_numero VARCHAR(80) NULL,
            instituicao_acolhimento_id UUID NULL REFERENCES cadastro.instituicao (id) ON DELETE SET NULL,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            excluido_em TIMESTAMPTZ NULL,
            CONSTRAINT uq_pessoa_migracao_pessoa_id UNIQUE (pessoa_id)
        );
        CREATE INDEX IF NOT EXISTS ix_pessoa_migracao_pais_origem_id
            ON cadastro.pessoa_migracao (pais_origem_id);
        CREATE INDEX IF NOT EXISTS ix_pessoa_migracao_instituicao_id
            ON cadastro.pessoa_migracao (instituicao_acolhimento_id);

        -- Row-Level Security (defesa em profundidade em todos os ambientes)
        ALTER TABLE core.usuario ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.auditoria ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.pais ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.estado ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.municipio ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.lingua ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.etnia ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.etnia_pais ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.etnia_lingua ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.terra_indigena ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.terra_indigena_municipio ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.terra_indigena_etnia ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.aldeia ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.aldeia_etnia ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.instituicao ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.pessoa ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.pessoa_etnia ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.pessoa_lingua ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.pessoa_documento ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.pessoa_residencia_historico ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.pessoa_migracao ENABLE ROW LEVEL SECURITY;
        """
    )


def downgrade() -> None:
    for tabela in (
        "pessoa_migracao",
        "pessoa_residencia_historico",
        "pessoa_documento",
        "pessoa_lingua",
        "pessoa_etnia",
        "pessoa",
        "instituicao",
        "aldeia_etnia",
        "aldeia",
        "terra_indigena_etnia",
        "terra_indigena_municipio",
        "terra_indigena",
    ):
        op.execute(f"DROP TABLE IF EXISTS cadastro.{tabela} CASCADE")
