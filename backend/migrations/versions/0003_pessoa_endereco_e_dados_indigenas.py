"""Adaptação de Pessoa Física, Estado Civil, Endereço com GPS e Dados Indígenas condicionais.

Revision ID: 0003_pessoa_endereco_indigenas
Revises: 0002_territorios_pessoas_e_rls
Create Date: 2026-04-27
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0003_pessoa_endereco_indigenas"
down_revision: str | None = "0002_territorios_pessoas_e_rls"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS cadastro.estado_civil (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            nome VARCHAR(50) NOT NULL,
            descricao TEXT NULL,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            excluido_em TIMESTAMPTZ NULL,
            CONSTRAINT uq_estado_civil_nome UNIQUE (nome)
        );

        INSERT INTO cadastro.estado_civil (nome, descricao) VALUES
            ('Solteiro(a)', 'Quem nunca se casou ou teve o casamento anulado.'),
            ('Casado(a)', 'Quem contraiu matrimônio, independente do regime de bens.'),
            ('União Estável', 'Convivência pública, contínua e duradoura com objetivo de constituição de família.'),
            ('Separado(a) judicialmente', 'Separação decretada por sentença judicial sem divórcio definitivo.'),
            ('Divorciado(a)', 'Após a homologação do divórcio.'),
            ('Viúvo(a)', 'Pessoa cujo cônjuge faleceu.')
        ON CONFLICT (nome) DO NOTHING;

        ALTER TABLE cadastro.pais
            ADD COLUMN IF NOT EXISTS sigla2 CHAR(2) NULL,
            ADD COLUMN IF NOT EXISTS nome_en VARCHAR(150) NULL,
            ADD COLUMN IF NOT EXISTS codigo_numerico VARCHAR(10) NULL;

        CREATE UNIQUE INDEX IF NOT EXISTS uq_pais_sigla2
            ON cadastro.pais (sigla2) WHERE sigla2 IS NOT NULL;

        ALTER TABLE cadastro.pessoa
            ADD COLUMN IF NOT EXISTS estado_civil_id UUID NULL REFERENCES cadastro.estado_civil (id) ON DELETE SET NULL,
            ADD COLUMN IF NOT EXISTS cpf VARCHAR(11) NULL,
            ADD COLUMN IF NOT EXISTS nome_pai VARCHAR(220) NULL,
            ADD COLUMN IF NOT EXISTS naturalidade VARCHAR(150) NULL,
            ADD COLUMN IF NOT EXISTS nacionalidade VARCHAR(150) NULL,
            ADD COLUMN IF NOT EXISTS raca_cor VARCHAR(20) NULL,
            ADD COLUMN IF NOT EXISTS tipo_sanguineo VARCHAR(3) NULL,
            ADD COLUMN IF NOT EXISTS email VARCHAR(250) NULL;

        CREATE INDEX IF NOT EXISTS ix_pessoa_estado_civil_id ON cadastro.pessoa (estado_civil_id);
        CREATE INDEX IF NOT EXISTS ix_pessoa_raca_cor ON cadastro.pessoa (raca_cor);
        CREATE UNIQUE INDEX IF NOT EXISTS uq_pessoa_cpf_ativo
            ON cadastro.pessoa (cpf) WHERE cpf IS NOT NULL AND excluido_em IS NULL;

        ALTER TABLE cadastro.pessoa_documento
            ADD COLUMN IF NOT EXISTS data_vencimento DATE NULL,
            ADD COLUMN IF NOT EXISTS metadados JSONB NULL;

        CREATE OR REPLACE FUNCTION cadastro.fn_sync_point_from_lat_lng()
        RETURNS TRIGGER
        LANGUAGE plpgsql
        SECURITY INVOKER
        SET search_path = public, extensions
        AS $$
        BEGIN
            IF NEW.latitude IS NOT NULL AND NEW.longitude IS NOT NULL THEN
                NEW.localizacao := ST_SetSRID(
                    ST_MakePoint(NEW.longitude::double precision, NEW.latitude::double precision),
                    4326
                );
            ELSIF NEW.localizacao IS NOT NULL AND (NEW.latitude IS NULL OR NEW.longitude IS NULL) THEN
                NEW.latitude := ROUND(ST_Y(NEW.localizacao)::numeric, 6);
                NEW.longitude := ROUND(ST_X(NEW.localizacao)::numeric, 6);
            END IF;
            RETURN NEW;
        END;
        $$;

        CREATE TABLE IF NOT EXISTS cadastro.endereco (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            pessoa_id UUID NULL REFERENCES cadastro.pessoa (id) ON DELETE CASCADE,
            instituicao_id UUID NULL REFERENCES cadastro.instituicao (id) ON DELETE CASCADE,
            logradouro VARCHAR(150) NULL,
            numero VARCHAR(20) NULL,
            complemento VARCHAR(100) NULL,
            bairro VARCHAR(100) NULL,
            cep VARCHAR(8) NULL,
            municipio_id UUID NULL REFERENCES cadastro.municipio (id) ON DELETE SET NULL,
            estado_id UUID NULL REFERENCES cadastro.estado (id) ON DELETE SET NULL,
            pais_id UUID NULL REFERENCES cadastro.pais (id) ON DELETE SET NULL,
            ponto_referencia TEXT NULL,
            telefone VARCHAR(20) NULL,
            principal BOOLEAN NOT NULL DEFAULT FALSE,
            correspondencia BOOLEAN NOT NULL DEFAULT FALSE,
            latitude NUMERIC(9, 6) NULL,
            longitude NUMERIC(9, 6) NULL,
            localizacao geometry(Point, 4326) NULL,
            coordenada_restrita BOOLEAN NOT NULL DEFAULT TRUE,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            excluido_em TIMESTAMPTZ NULL,
            CONSTRAINT ck_endereco_vinculo CHECK (pessoa_id IS NOT NULL OR instituicao_id IS NOT NULL),
            CONSTRAINT ck_endereco_latitude CHECK (latitude IS NULL OR (latitude >= -90 AND latitude <= 90)),
            CONSTRAINT ck_endereco_longitude CHECK (longitude IS NULL OR (longitude >= -180 AND longitude <= 180))
        );

        CREATE INDEX IF NOT EXISTS ix_endereco_pessoa_id ON cadastro.endereco (pessoa_id);
        CREATE INDEX IF NOT EXISTS ix_endereco_instituicao_id ON cadastro.endereco (instituicao_id);
        CREATE INDEX IF NOT EXISTS ix_endereco_municipio_id ON cadastro.endereco (municipio_id);
        CREATE INDEX IF NOT EXISTS ix_endereco_estado_id ON cadastro.endereco (estado_id);
        CREATE INDEX IF NOT EXISTS ix_endereco_pais_id ON cadastro.endereco (pais_id);
        CREATE INDEX IF NOT EXISTS ix_endereco_localizacao_gist
            ON cadastro.endereco USING GIST (localizacao);
        CREATE UNIQUE INDEX IF NOT EXISTS uq_endereco_principal_por_pessoa
            ON cadastro.endereco (pessoa_id)
            WHERE principal = TRUE AND pessoa_id IS NOT NULL AND excluido_em IS NULL;

        DROP TRIGGER IF EXISTS trg_endereco_sync_point ON cadastro.endereco;
        CREATE TRIGGER trg_endereco_sync_point
            BEFORE INSERT OR UPDATE ON cadastro.endereco
            FOR EACH ROW
            EXECUTE FUNCTION cadastro.fn_sync_point_from_lat_lng();

        CREATE TABLE IF NOT EXISTS cadastro.pessoa_dados_indigenas (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            pessoa_id UUID NOT NULL REFERENCES cadastro.pessoa (id) ON DELETE CASCADE,
            etnia_id UUID NULL REFERENCES cadastro.etnia (id) ON DELETE SET NULL,
            etnia_nome_informado VARCHAR(150) NULL,
            terra_indigena_id UUID NULL REFERENCES cadastro.terra_indigena (id) ON DELETE SET NULL,
            terra_indigena_nome_informado VARCHAR(200) NULL,
            aldeia_id UUID NULL REFERENCES cadastro.aldeia (id) ON DELETE SET NULL,
            aldeia_nome_informado VARCHAR(200) NULL,
            municipio_id UUID NULL REFERENCES cadastro.municipio (id) ON DELETE SET NULL,
            estado_id UUID NULL REFERENCES cadastro.estado (id) ON DELETE SET NULL,
            pais_id UUID NULL REFERENCES cadastro.pais (id) ON DELETE SET NULL,
            latitude NUMERIC(9, 6) NULL,
            longitude NUMERIC(9, 6) NULL,
            localizacao geometry(Point, 4326) NULL,
            coordenada_restrita BOOLEAN NOT NULL DEFAULT TRUE,
            observacoes TEXT NULL,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            excluido_em TIMESTAMPTZ NULL,
            CONSTRAINT uq_pessoa_dados_indigenas_pessoa_id UNIQUE (pessoa_id),
            CONSTRAINT ck_pdi_latitude CHECK (latitude IS NULL OR (latitude >= -90 AND latitude <= 90)),
            CONSTRAINT ck_pdi_longitude CHECK (longitude IS NULL OR (longitude >= -180 AND longitude <= 180))
        );

        CREATE INDEX IF NOT EXISTS ix_pdi_etnia_id ON cadastro.pessoa_dados_indigenas (etnia_id);
        CREATE INDEX IF NOT EXISTS ix_pdi_terra_indigena_id ON cadastro.pessoa_dados_indigenas (terra_indigena_id);
        CREATE INDEX IF NOT EXISTS ix_pdi_aldeia_id ON cadastro.pessoa_dados_indigenas (aldeia_id);
        CREATE INDEX IF NOT EXISTS ix_pdi_municipio_id ON cadastro.pessoa_dados_indigenas (municipio_id);
        CREATE INDEX IF NOT EXISTS ix_pdi_estado_id ON cadastro.pessoa_dados_indigenas (estado_id);
        CREATE INDEX IF NOT EXISTS ix_pdi_pais_id ON cadastro.pessoa_dados_indigenas (pais_id);
        CREATE INDEX IF NOT EXISTS ix_pdi_localizacao_gist
            ON cadastro.pessoa_dados_indigenas USING GIST (localizacao);

        DROP TRIGGER IF EXISTS trg_pdi_sync_point ON cadastro.pessoa_dados_indigenas;
        CREATE TRIGGER trg_pdi_sync_point
            BEFORE INSERT OR UPDATE ON cadastro.pessoa_dados_indigenas
            FOR EACH ROW
            EXECUTE FUNCTION cadastro.fn_sync_point_from_lat_lng();

        ALTER TABLE cadastro.estado_civil ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.endereco ENABLE ROW LEVEL SECURITY;
        ALTER TABLE cadastro.pessoa_dados_indigenas ENABLE ROW LEVEL SECURITY;
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS cadastro.pessoa_dados_indigenas CASCADE")
    op.execute("DROP TABLE IF EXISTS cadastro.endereco CASCADE")
    op.execute("DROP FUNCTION IF EXISTS cadastro.fn_sync_point_from_lat_lng() CASCADE")
    op.execute("DROP TABLE IF EXISTS cadastro.estado_civil CASCADE")
