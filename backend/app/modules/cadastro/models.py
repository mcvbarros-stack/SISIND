"""Modelos SQLAlchemy 2 + PostGIS do módulo Cadastro (schema `cadastro`).

IMPORTANTE (Governança e Ética):
- Povos indígenas isolados ou de recente contato NÃO devem ser cadastrados nem ter
  suas coordenadas geográficas registradas neste banco, em conformidade com as
  normas da FUNAI, Convenção 169 da OIT e princípios CARE.
- Coordenadas exatas de aldeias possuem flag de acesso restrito para mascaramento.
"""

import uuid
from datetime import date
from decimal import Decimal
from typing import Any

from geoalchemy2 import Geometry
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Table,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampSoftDeleteMixin, UUIDPrimaryKeyMixin

SCHEMA = "cadastro"


# -----------------------------------------------------------------------------
# Tabelas associativas (N:N)
# -----------------------------------------------------------------------------

etnia_pais = Table(
    "etnia_pais",
    Base.metadata,
    Column(
        "etnia_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.etnia.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "pais_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pais.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    schema=SCHEMA,
)

etnia_lingua = Table(
    "etnia_lingua",
    Base.metadata,
    Column(
        "etnia_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.etnia.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "lingua_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.lingua.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    schema=SCHEMA,
)

terra_indigena_estado = Table(
    "terra_indigena_estado",
    Base.metadata,
    Column(
        "terra_indigena_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.terra_indigena.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "estado_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.estado.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    schema=SCHEMA,
)

terra_indigena_municipio = Table(
    "terra_indigena_municipio",
    Base.metadata,
    Column(
        "terra_indigena_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.terra_indigena.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "municipio_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.municipio.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    schema=SCHEMA,
)

terra_indigena_etnia = Table(
    "terra_indigena_etnia",
    Base.metadata,
    Column(
        "terra_indigena_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.terra_indigena.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "etnia_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.etnia.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    schema=SCHEMA,
)

aldeia_etnia = Table(
    "aldeia_etnia",
    Base.metadata,
    Column(
        "aldeia_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.aldeia.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "etnia_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.etnia.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    schema=SCHEMA,
)

pessoa_etnia = Table(
    "pessoa_etnia",
    Base.metadata,
    Column(
        "pessoa_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pessoa.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "etnia_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.etnia.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    schema=SCHEMA,
)

pessoa_lingua = Table(
    "pessoa_lingua",
    Base.metadata,
    Column(
        "pessoa_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pessoa.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "lingua_id",
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.lingua.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    schema=SCHEMA,
)


# -----------------------------------------------------------------------------
# Tabelas de apoio geográfico e linguístico/étnico (Fase 2)
# -----------------------------------------------------------------------------


class EstadoCivil(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    __tablename__ = "estado_civil"
    __table_args__ = {"schema": SCHEMA}

    nome: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    descricao: Mapped[str | None] = mapped_column(Text, nullable=True)


class Pais(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    __tablename__ = "pais"
    __table_args__ = {"schema": SCHEMA}

    codigo_iso: Mapped[str] = mapped_column(String(3), nullable=False, unique=True, index=True)
    sigla2: Mapped[str | None] = mapped_column(String(2), nullable=True, unique=True)
    nome: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    nome_en: Mapped[str | None] = mapped_column(String(150), nullable=True)
    codigo_numerico: Mapped[str | None] = mapped_column(String(10), nullable=True)

    estados: Mapped[list["Estado"]] = relationship(back_populates="pais")
    etnias: Mapped[list["Etnia"]] = relationship(
        secondary=etnia_pais,
        back_populates="paises_ocorrencia",
    )


class Estado(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    __tablename__ = "estado"
    __table_args__ = (
        UniqueConstraint("pais_id", "sigla", name="uq_estado_pais_sigla"),
        {"schema": SCHEMA},
    )

    pais_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pais.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    sigla: Mapped[str] = mapped_column(String(10), nullable=False)
    nome: Mapped[str] = mapped_column(String(150), nullable=False)
    codigo_ibge: Mapped[str | None] = mapped_column(String(10), nullable=True, unique=True)

    pais: Mapped["Pais"] = relationship(back_populates="estados")
    municipios: Mapped[list["Municipio"]] = relationship(back_populates="estado")


class Municipio(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    __tablename__ = "municipio"
    __table_args__ = {"schema": SCHEMA}

    estado_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.estado.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    nome: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    codigo_ibge: Mapped[str | None] = mapped_column(String(10), nullable=True, unique=True)

    estado: Mapped["Estado"] = relationship(back_populates="municipios")


class Lingua(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    __tablename__ = "lingua"
    __table_args__ = {"schema": SCHEMA}

    nome: Mapped[str] = mapped_column(String(150), nullable=False, unique=True, index=True)
    familia_linguistica: Mapped[str | None] = mapped_column(String(150), nullable=True)
    codigo_iso_639: Mapped[str | None] = mapped_column(String(10), nullable=True, unique=True)

    etnias: Mapped[list["Etnia"]] = relationship(
        secondary=etnia_lingua,
        back_populates="linguas",
    )


class Etnia(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    """Povo / etnia indígena (classificação IBGE + código FUNAI, tronco e família linguística)."""

    __tablename__ = "etnia"
    __table_args__ = {"schema": SCHEMA}

    codigo_funai: Mapped[str | None] = mapped_column(String(50), nullable=True)
    codigo_ibge: Mapped[str | None] = mapped_column(String(50), nullable=True)
    sequencial_ibge: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    agrupamento_ibge: Mapped[str | None] = mapped_column(String(150), nullable=True)
    nome: Mapped[str] = mapped_column(String(150), nullable=False, unique=True, index=True)
    grafias_alternativas: Mapped[list[str]] = mapped_column(
        ARRAY(String(150)),
        nullable=False,
        default=list,
    )
    tronco_linguistico: Mapped[str | None] = mapped_column(String(150), nullable=True)
    familia_linguistica: Mapped[str | None] = mapped_column(String(150), nullable=True)
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)

    paises_ocorrencia: Mapped[list["Pais"]] = relationship(
        secondary=etnia_pais,
        back_populates="etnias",
    )
    linguas: Mapped[list["Lingua"]] = relationship(
        secondary=etnia_lingua,
        back_populates="etnias",
    )


# -----------------------------------------------------------------------------
# Territórios e instituições (Fase 3)
# -----------------------------------------------------------------------------


class TerraIndigena(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    __tablename__ = "terra_indigena"
    __table_args__ = {"schema": SCHEMA}

    nome: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    codigo_funai: Mapped[str | None] = mapped_column(String(50), nullable=True, unique=True)
    codigo_ibge: Mapped[str | None] = mapped_column(String(50), nullable=True, unique=True)
    pais_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pais.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    situacao_fundiaria: Mapped[str | None] = mapped_column(String(100), nullable=True)
    modalidade: Mapped[str | None] = mapped_column(String(80), nullable=True)
    area_ha: Mapped[Decimal | None] = mapped_column(Numeric(14, 4), nullable=True)
    cr_funai: Mapped[str | None] = mapped_column(String(120), nullable=True)
    decreto_homologacao: Mapped[str | None] = mapped_column(String(150), nullable=True)
    data_homologacao: Mapped[date | None] = mapped_column(Date, nullable=True)
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)
    # WGS 84 (SRID 4326) para interoperabilidade com GPS, mapas web e mobile
    poligono: Mapped[Any | None] = mapped_column(
        Geometry(geometry_type="MULTIPOLYGON", srid=4326),
        nullable=True,
    )

    pais: Mapped["Pais | None"] = relationship()
    estados: Mapped[list["Estado"]] = relationship(secondary=terra_indigena_estado)
    municipios: Mapped[list["Municipio"]] = relationship(secondary=terra_indigena_municipio)
    etnias: Mapped[list["Etnia"]] = relationship(secondary=terra_indigena_etnia)
    aldeias: Mapped[list["Aldeia"]] = relationship(back_populates="terra_indigena")


class Aldeia(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    """Aldeia ou comunidade indígena (dentro ou fora de Terra Indígena)."""

    __tablename__ = "aldeia"
    __table_args__ = {"schema": SCHEMA}

    nome: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    codigo_funai: Mapped[str | None] = mapped_column(String(50), nullable=True, unique=True)
    codigo_ibge: Mapped[str | None] = mapped_column(String(50), nullable=True, unique=True)
    terra_indigena_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.terra_indigena.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    municipio_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.municipio.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    estado_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.estado.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    pais_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pais.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    localizacao: Mapped[Any | None] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326),
        nullable=True,
    )
    # Permite mascarar coordenadas exatas para perfis sem autorização
    coordenada_restrita: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    contexto_territorial: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
        default="TERRA_INDIGENA",
    )
    dsei: Mapped[str | None] = mapped_column(String(120), nullable=True)
    polo_base: Mapped[str | None] = mapped_column(String(120), nullable=True)
    populacao_estimada: Mapped[int | None] = mapped_column(Integer, nullable=True)
    acesso_internet: Mapped[str | None] = mapped_column(String(60), nullable=True)
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)

    terra_indigena: Mapped["TerraIndigena | None"] = relationship(back_populates="aldeias")
    municipio: Mapped["Municipio"] = relationship()
    estado: Mapped["Estado | None"] = relationship()
    pais: Mapped["Pais | None"] = relationship()
    etnias: Mapped[list["Etnia"]] = relationship(secondary=aldeia_etnia)


class Instituicao(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    """Escola, UBS, DSEI, Polo Base, ONG, abrigo ou órgão parceiro com vínculo territorial."""

    __tablename__ = "instituicao"
    __table_args__ = {"schema": SCHEMA}

    tipo: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    nome: Mapped[str] = mapped_column(String(220), nullable=False, index=True)
    cnpj: Mapped[str | None] = mapped_column(String(18), nullable=True, unique=True)
    codigo_inep: Mapped[str | None] = mapped_column(String(20), nullable=True, unique=True)
    codigo_cnes: Mapped[str | None] = mapped_column(String(20), nullable=True, unique=True)
    endereco: Mapped[str | None] = mapped_column(Text, nullable=True)
    telefone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    email: Mapped[str | None] = mapped_column(String(250), nullable=True)
    responsavel: Mapped[str | None] = mapped_column(String(150), nullable=True)
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    localizacao: Mapped[Any | None] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326),
        nullable=True,
    )
    coordenada_restrita: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    municipio_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.municipio.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    estado_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.estado.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    pais_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pais.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    aldeia_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.aldeia.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    terra_indigena_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.terra_indigena.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)

    municipio: Mapped["Municipio | None"] = relationship()
    estado: Mapped["Estado | None"] = relationship()
    pais: Mapped["Pais | None"] = relationship()
    aldeia: Mapped["Aldeia | None"] = relationship()
    terra_indigena: Mapped["TerraIndigena | None"] = relationship()


# -----------------------------------------------------------------------------
# Pessoas, documentos, histórico de residência e migração (Fase 4)
# -----------------------------------------------------------------------------


class Pessoa(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    """Cadastro individual de pessoa física (referenciado por outros módulos via UUID)."""

    __tablename__ = "pessoa"
    __table_args__ = {"schema": SCHEMA}

    nome_civil: Mapped[str] = mapped_column(String(220), nullable=False, index=True)
    nome_indigena: Mapped[str | None] = mapped_column(String(220), nullable=True, index=True)
    nome_social: Mapped[str | None] = mapped_column(String(220), nullable=True)
    cpf: Mapped[str | None] = mapped_column(String(11), nullable=True, index=True)
    email: Mapped[str | None] = mapped_column(String(250), nullable=True)
    estado_civil_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.estado_civil.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    data_nascimento: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    sexo: Mapped[str | None] = mapped_column(String(30), nullable=True)
    naturalidade: Mapped[str | None] = mapped_column(String(150), nullable=True)
    nacionalidade: Mapped[str | None] = mapped_column(String(150), nullable=True)
    # Classificação IBGE: BRANCA, PRETA, PARDA, AMARELA, INDIGENA, NAO_DECLARADA
    raca_cor: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    tipo_sanguineo: Mapped[str | None] = mapped_column(String(3), nullable=True)
    nome_mae: Mapped[str | None] = mapped_column(String(220), nullable=True)
    nome_pai: Mapped[str | None] = mapped_column(String(220), nullable=True)
    contatos: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    aldeia_atual_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.aldeia.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    # LGPD art. 11: registro de base legal / consentimento
    base_legal_lgpd: Mapped[str | None] = mapped_column(String(120), nullable=True)
    consentimento_registrado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    estado_civil: Mapped["EstadoCivil | None"] = relationship()
    aldeia_atual: Mapped["Aldeia | None"] = relationship()
    etnias: Mapped[list["Etnia"]] = relationship(secondary=pessoa_etnia)
    linguas: Mapped[list["Lingua"]] = relationship(secondary=pessoa_lingua)
    documentos: Mapped[list["PessoaDocumento"]] = relationship(back_populates="pessoa")
    enderecos: Mapped[list["Endereco"]] = relationship(back_populates="pessoa")
    dados_indigenas: Mapped["PessoaDadosIndigenas | None"] = relationship(
        back_populates="pessoa",
        uselist=False,
    )
    historico_residencia: Mapped[list["PessoaResidenciaHistorico"]] = relationship(
        back_populates="pessoa"
    )
    migracao: Mapped["PessoaMigracao | None"] = relationship(
        back_populates="pessoa",
        uselist=False,
    )


class Endereco(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    """Endereços de pessoas ou instituições com coordenadas geográficas (lat/lng + PostGIS)."""

    __tablename__ = "endereco"
    __table_args__ = {"schema": SCHEMA}

    pessoa_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pessoa.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    instituicao_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.instituicao.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    logradouro: Mapped[str | None] = mapped_column(String(150), nullable=True)
    numero: Mapped[str | None] = mapped_column(String(20), nullable=True)
    complemento: Mapped[str | None] = mapped_column(String(100), nullable=True)
    bairro: Mapped[str | None] = mapped_column(String(100), nullable=True)
    cep: Mapped[str | None] = mapped_column(String(8), nullable=True)
    municipio_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.municipio.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    estado_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.estado.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    pais_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pais.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    ponto_referencia: Mapped[str | None] = mapped_column(Text, nullable=True)
    telefone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    principal: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    correspondencia: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    localizacao: Mapped[Any | None] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326),
        nullable=True,
    )
    coordenada_restrita: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    pessoa: Mapped["Pessoa | None"] = relationship(back_populates="enderecos")


class PessoaDadosIndigenas(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    """Bloco condicional preenchido quando `pessoa.raca_cor == 'INDIGENA'`."""

    __tablename__ = "pessoa_dados_indigenas"
    __table_args__ = {"schema": SCHEMA}

    pessoa_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pessoa.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    etnia_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.etnia.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    etnia_nome_informado: Mapped[str | None] = mapped_column(String(150), nullable=True)
    terra_indigena_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.terra_indigena.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    terra_indigena_nome_informado: Mapped[str | None] = mapped_column(String(200), nullable=True)
    aldeia_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.aldeia.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    aldeia_nome_informado: Mapped[str | None] = mapped_column(String(200), nullable=True)
    municipio_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.municipio.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    estado_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.estado.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    pais_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pais.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    localizacao: Mapped[Any | None] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326),
        nullable=True,
    )
    coordenada_restrita: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)

    pessoa: Mapped["Pessoa"] = relationship(back_populates="dados_indigenas")


class PessoaDocumento(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    __tablename__ = "pessoa_documento"
    __table_args__ = {"schema": SCHEMA}

    pessoa_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pessoa.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # Ex.: CPF, RG, RANI, CNS, CRNM, CNH, TITULO_ELEITORAL, RESERVISTA, PROTOCOLO_REFUGIO
    tipo: Mapped[str] = mapped_column(String(50), nullable=False)
    numero: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    orgao_emissor: Mapped[str | None] = mapped_column(String(80), nullable=True)
    data_emissao: Mapped[date | None] = mapped_column(Date, nullable=True)
    data_vencimento: Mapped[date | None] = mapped_column(Date, nullable=True)
    metadados: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)

    pessoa: Mapped["Pessoa"] = relationship(back_populates="documentos")


class PessoaResidenciaHistorico(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    __tablename__ = "pessoa_residencia_historico"
    __table_args__ = {"schema": SCHEMA}

    pessoa_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pessoa.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    aldeia_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.aldeia.id", ondelete="SET NULL"),
        nullable=True,
    )
    municipio_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.municipio.id", ondelete="SET NULL"),
        nullable=True,
    )
    data_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    data_fim: Mapped[date | None] = mapped_column(Date, nullable=True)
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)

    pessoa: Mapped["Pessoa"] = relationship(back_populates="historico_residencia")
    aldeia: Mapped["Aldeia | None"] = relationship()
    municipio: Mapped["Municipio | None"] = relationship()


class PessoaMigracao(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    """Fluxo migratório para povos indígenas imigrantes (Venezuela, Bolívia, Peru, Colômbia)."""

    __tablename__ = "pessoa_migracao"
    __table_args__ = {"schema": SCHEMA}

    pessoa_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pessoa.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    pais_origem_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.pais.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    cidade_origem: Mapped[str | None] = mapped_column(String(150), nullable=True)
    data_entrada: Mapped[date | None] = mapped_column(Date, nullable=True)
    ponto_entrada: Mapped[str | None] = mapped_column(String(150), nullable=True)
    situacao_migratoria: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    documento_tipo: Mapped[str | None] = mapped_column(String(50), nullable=True)
    documento_numero: Mapped[str | None] = mapped_column(String(80), nullable=True)
    documento_validade: Mapped[date | None] = mapped_column(Date, nullable=True)
    instituicao_acolhimento_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.instituicao.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    data_acolhimento: Mapped[date | None] = mapped_column(Date, nullable=True)
    acompanhamento_acnur_oim: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)

    pessoa: Mapped["Pessoa"] = relationship(back_populates="migracao")
    pais_origem: Mapped["Pais"] = relationship()
    instituicao_acolhimento: Mapped["Instituicao | None"] = relationship()
