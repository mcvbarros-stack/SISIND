"""Schemas Pydantic v2 do módulo Cadastro (entrada e saída da API OpenAPI)."""

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

RacaCor = Literal["BRANCA", "PRETA", "PARDA", "AMARELA", "INDIGENA", "NAO_DECLARADA"]
TipoSanguineo = Literal["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
ContextoTerritorial = Literal[
    "TERRA_INDIGENA",
    "FORA_TI_RURAL",
    "CONTEXTO_URBANO",
    "ACAMPAMENTO_ABRIGO",
]
TipoInstituicao = Literal[
    "ESCOLA",
    "UBS",
    "DSEI",
    "POLO_BASE",
    "ONG",
    "ABRIGO",
    "ORGAO_PUBLICO",
    "OUTRO",
]
SituacaoMigratoria = Literal[
    "SOLICITANTE_REFUGIO",
    "REFUGIADO",
    "RESIDENCIA_TEMPORARIA",
    "RESIDENCIA_PERMANENTE",
    "INDOCUMENTADO",
    "OUTRA",
]
DocumentoMigratorioTipo = Literal[
    "CRNM",
    "PROTOCOLO_REFUGIO",
    "PASSAPORTE",
    "CEDULA_IDENTIDADE",
    "SEM_DOCUMENTO",
    "OUTRO",
]


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# -----------------------------------------------------------------------------
# Estado Civil
# -----------------------------------------------------------------------------


class EstadoCivilRead(BaseSchema):
    id: uuid.UUID
    nome: str
    descricao: str | None


# -----------------------------------------------------------------------------
# País
# -----------------------------------------------------------------------------


class PaisCreate(BaseSchema):
    codigo_iso: str = Field(..., min_length=2, max_length=3, examples=["BRA", "VEN", "BOL"])
    sigla2: str | None = Field(default=None, min_length=2, max_length=2, examples=["BR"])
    nome: str = Field(..., min_length=2, max_length=150, examples=["Brasil"])
    nome_en: str | None = Field(default=None, max_length=150, examples=["Brazil"])


class PaisRead(BaseSchema):
    id: uuid.UUID
    codigo_iso: str
    sigla2: str | None
    nome: str
    nome_en: str | None
    criado_em: datetime
    atualizado_em: datetime


# -----------------------------------------------------------------------------
# Estado
# -----------------------------------------------------------------------------


class EstadoCreate(BaseSchema):
    pais_id: uuid.UUID
    sigla: str = Field(..., min_length=2, max_length=10, examples=["RR", "AM", "MT"])
    nome: str = Field(..., min_length=2, max_length=150, examples=["Roraima"])
    codigo_ibge: str | None = Field(default=None, max_length=10, examples=["14"])


class EstadoRead(BaseSchema):
    id: uuid.UUID
    pais_id: uuid.UUID
    sigla: str
    nome: str
    codigo_ibge: str | None
    criado_em: datetime
    atualizado_em: datetime


# -----------------------------------------------------------------------------
# Município
# -----------------------------------------------------------------------------


class MunicipioCreate(BaseSchema):
    estado_id: uuid.UUID
    nome: str = Field(..., min_length=2, max_length=180, examples=["Boa Vista"])
    codigo_ibge: str | None = Field(default=None, max_length=10, examples=["1400100"])


class MunicipioRead(BaseSchema):
    id: uuid.UUID
    estado_id: uuid.UUID
    nome: str
    codigo_ibge: str | None
    criado_em: datetime
    atualizado_em: datetime


# -----------------------------------------------------------------------------
# Etnia
# -----------------------------------------------------------------------------


class EtniaCreate(BaseSchema):
    codigo_funai: str | None = Field(default=None, max_length=50)
    codigo_ibge: str | None = Field(default=None, max_length=50, examples=["2023970001"])
    sequencial_ibge: str | None = Field(default=None, max_length=20, examples=["337.8"])
    agrupamento_ibge: str | None = Field(default=None, max_length=150)
    nome: str = Field(..., min_length=2, max_length=150, examples=["Warao", "Guarani", "Kaingang"])
    grafias_alternativas: list[str] = Field(default_factory=list, examples=[["Guarao", "Warrau"]])
    tronco_linguistico: str | None = Field(
        default=None,
        max_length=150,
        examples=["Tupi", "Macro-Jê", "Famílias não classificadas em troncos", "Línguas isoladas"],
    )
    familia_linguistica: str | None = Field(
        default=None,
        max_length=150,
        examples=["Tupi-Guarani", "Jê", "Karib", "Aruak", "Yanomami"],
    )
    observacoes: str | None = None


class EtniaUpdate(BaseSchema):
    codigo_funai: str | None = Field(default=None, max_length=50)
    codigo_ibge: str | None = Field(default=None, max_length=50)
    sequencial_ibge: str | None = Field(default=None, max_length=20)
    agrupamento_ibge: str | None = Field(default=None, max_length=150)
    nome: str | None = Field(default=None, min_length=2, max_length=150)
    grafias_alternativas: list[str] | None = None
    tronco_linguistico: str | None = Field(default=None, max_length=150)
    familia_linguistica: str | None = Field(default=None, max_length=150)
    observacoes: str | None = None


class EtniaRead(BaseSchema):
    id: uuid.UUID
    codigo_funai: str | None
    codigo_ibge: str | None
    sequencial_ibge: str | None
    agrupamento_ibge: str | None
    nome: str
    grafias_alternativas: list[str]
    tronco_linguistico: str | None
    familia_linguistica: str | None
    observacoes: str | None
    criado_em: datetime
    atualizado_em: datetime


# -----------------------------------------------------------------------------
# Terras Indígenas (CRUD completo — abrange N:N municípios, estados e etnias)
# -----------------------------------------------------------------------------


class RefResumo(BaseSchema):
    id: uuid.UUID
    nome: str


class TerraIndigenaCreate(BaseSchema):
    nome: str = Field(..., min_length=2, max_length=200, examples=["TI Yanomami"])
    codigo_funai: str | None = Field(default=None, max_length=50, examples=["36001"])
    codigo_ibge: str | None = Field(default=None, max_length=50, examples=["14001"])
    pais_id: uuid.UUID | None = None
    estado_ids: list[uuid.UUID] = Field(
        default_factory=list,
        description="Um ou mais estados abrangidos pela Terra Indígena",
    )
    municipio_ids: list[uuid.UUID] = Field(
        default_factory=list,
        description="Um ou mais municípios abrangidos pela Terra Indígena",
    )
    etnia_ids: list[uuid.UUID] = Field(default_factory=list)
    situacao_fundiaria: str | None = Field(
        default=None,
        max_length=100,
        examples=["Regularizada", "Homologada", "Declarada", "Delimitada", "Em estudo"],
    )
    modalidade: str | None = Field(
        default=None,
        max_length=80,
        examples=["Tradicionalmente Ocupada", "Reserva Indígena", "Dominial"],
    )
    area_ha: Decimal | None = Field(default=None, ge=Decimal("0"))
    cr_funai: str | None = Field(default=None, max_length=120, examples=["CR Roraima"])
    decreto_homologacao: str | None = Field(default=None, max_length=150)
    data_homologacao: date | None = None
    observacoes: str | None = Field(
        default=None,
        description=(
            "Observações gerais, abrangência intermunicipal/interestadual e histórico fundiário"
        ),
    )


class TerraIndigenaUpdate(BaseSchema):
    nome: str | None = Field(default=None, min_length=2, max_length=200)
    codigo_funai: str | None = Field(default=None, max_length=50)
    codigo_ibge: str | None = Field(default=None, max_length=50)
    pais_id: uuid.UUID | None = None
    estado_ids: list[uuid.UUID] | None = None
    municipio_ids: list[uuid.UUID] | None = None
    etnia_ids: list[uuid.UUID] | None = None
    situacao_fundiaria: str | None = Field(default=None, max_length=100)
    modalidade: str | None = Field(default=None, max_length=80)
    area_ha: Decimal | None = Field(default=None, ge=Decimal("0"))
    cr_funai: str | None = Field(default=None, max_length=120)
    decreto_homologacao: str | None = Field(default=None, max_length=150)
    data_homologacao: date | None = None
    observacoes: str | None = None


class TerraIndigenaRead(BaseSchema):
    id: uuid.UUID
    nome: str
    codigo_funai: str | None
    codigo_ibge: str | None
    pais_id: uuid.UUID | None
    situacao_fundiaria: str | None
    modalidade: str | None
    area_ha: Decimal | None
    cr_funai: str | None
    decreto_homologacao: str | None
    data_homologacao: date | None
    observacoes: str | None
    estados: list[RefResumo] = Field(default_factory=list)
    municipios: list[RefResumo] = Field(default_factory=list)
    etnias: list[RefResumo] = Field(default_factory=list)
    criado_em: datetime
    atualizado_em: datetime


# -----------------------------------------------------------------------------
# Aldeias / Comunidades Indígenas (CRUD completo — GPS, FUNAI, IBGE, DSEI)
# -----------------------------------------------------------------------------


class AldeiaCreate(BaseSchema):
    nome: str = Field(..., min_length=2, max_length=200, examples=["Aldeia Maturacá"])
    codigo_funai: str | None = Field(default=None, max_length=50)
    codigo_ibge: str | None = Field(default=None, max_length=50)
    terra_indigena_id: uuid.UUID | None = Field(
        default=None,
        description="Opcional: aldeias fora de TI ou em contexto urbano ficam com este campo nulo",
    )
    municipio_id: uuid.UUID
    estado_id: uuid.UUID | None = None
    pais_id: uuid.UUID | None = None
    latitude: Decimal | None = Field(default=None, ge=Decimal("-90"), le=Decimal("90"))
    longitude: Decimal | None = Field(default=None, ge=Decimal("-180"), le=Decimal("180"))
    coordenada_restrita: bool = True
    contexto_territorial: ContextoTerritorial = "TERRA_INDIGENA"
    dsei: str | None = Field(default=None, max_length=120, examples=["DSEI Yanomami"])
    polo_base: str | None = Field(default=None, max_length=120)
    populacao_estimada: int | None = Field(default=None, ge=0)
    acesso_internet: str | None = Field(default=None, max_length=60, examples=["Starlink"])
    observacoes: str | None = None
    etnia_ids: list[uuid.UUID] = Field(default_factory=list)


class AldeiaUpdate(BaseSchema):
    nome: str | None = Field(default=None, min_length=2, max_length=200)
    codigo_funai: str | None = Field(default=None, max_length=50)
    codigo_ibge: str | None = Field(default=None, max_length=50)
    terra_indigena_id: uuid.UUID | None = None
    municipio_id: uuid.UUID | None = None
    estado_id: uuid.UUID | None = None
    pais_id: uuid.UUID | None = None
    latitude: Decimal | None = Field(default=None, ge=Decimal("-90"), le=Decimal("90"))
    longitude: Decimal | None = Field(default=None, ge=Decimal("-180"), le=Decimal("180"))
    coordenada_restrita: bool | None = None
    contexto_territorial: ContextoTerritorial | None = None
    dsei: str | None = Field(default=None, max_length=120)
    polo_base: str | None = Field(default=None, max_length=120)
    populacao_estimada: int | None = Field(default=None, ge=0)
    acesso_internet: str | None = Field(default=None, max_length=60)
    observacoes: str | None = None
    etnia_ids: list[uuid.UUID] | None = None


class AldeiaRead(BaseSchema):
    id: uuid.UUID
    nome: str
    codigo_funai: str | None
    codigo_ibge: str | None
    terra_indigena_id: uuid.UUID | None
    municipio_id: uuid.UUID
    estado_id: uuid.UUID | None
    pais_id: uuid.UUID | None
    latitude: Decimal | None
    longitude: Decimal | None
    coordenada_restrita: bool
    contexto_territorial: str
    dsei: str | None
    polo_base: str | None
    populacao_estimada: int | None
    acesso_internet: str | None
    observacoes: str | None
    etnias: list[RefResumo] = Field(default_factory=list)
    criado_em: datetime
    atualizado_em: datetime


# -----------------------------------------------------------------------------
# Endereço (com coordenadas geográficas)
# -----------------------------------------------------------------------------


class EnderecoCreate(BaseSchema):
    logradouro: str | None = Field(default=None, max_length=150)
    numero: str | None = Field(default=None, max_length=20)
    complemento: str | None = Field(default=None, max_length=100)
    bairro: str | None = Field(default=None, max_length=100)
    cep: str | None = Field(default=None, max_length=8)
    municipio_id: uuid.UUID | None = None
    estado_id: uuid.UUID | None = None
    pais_id: uuid.UUID | None = None
    ponto_referencia: str | None = None
    telefone: str | None = Field(default=None, max_length=20)
    principal: bool = True
    correspondencia: bool = False
    latitude: Decimal | None = Field(default=None, ge=Decimal("-90"), le=Decimal("90"))
    longitude: Decimal | None = Field(default=None, ge=Decimal("-180"), le=Decimal("180"))
    coordenada_restrita: bool = True


class EnderecoRead(BaseSchema):
    id: uuid.UUID
    logradouro: str | None
    numero: str | None
    complemento: str | None
    bairro: str | None
    cep: str | None
    municipio_id: uuid.UUID | None
    estado_id: uuid.UUID | None
    pais_id: uuid.UUID | None
    ponto_referencia: str | None
    telefone: str | None
    principal: bool
    correspondencia: bool
    latitude: Decimal | None
    longitude: Decimal | None
    coordenada_restrita: bool


# -----------------------------------------------------------------------------
# Dados Indígenas (condicional: preenchido quando raca_cor == 'INDIGENA')
# -----------------------------------------------------------------------------


class PessoaDadosIndigenasCreate(BaseSchema):
    etnia_id: uuid.UUID | None = None
    etnia_nome_informado: str | None = Field(default=None, max_length=150)
    terra_indigena_id: uuid.UUID | None = None
    terra_indigena_nome_informado: str | None = Field(default=None, max_length=200)
    aldeia_id: uuid.UUID | None = None
    aldeia_nome_informado: str | None = Field(default=None, max_length=200)
    municipio_id: uuid.UUID | None = None
    estado_id: uuid.UUID | None = None
    pais_id: uuid.UUID | None = None
    latitude: Decimal | None = Field(default=None, ge=Decimal("-90"), le=Decimal("90"))
    longitude: Decimal | None = Field(default=None, ge=Decimal("-180"), le=Decimal("180"))
    coordenada_restrita: bool = True
    observacoes: str | None = None

    @model_validator(mode="after")
    def validar_etnia_informada(self) -> "PessoaDadosIndigenasCreate":
        if not self.etnia_id and not (self.etnia_nome_informado or "").strip():
            raise ValueError("Informe 'etnia_id' ou 'etnia_nome_informado' nos dados indígenas.")
        return self


class PessoaDadosIndigenasRead(BaseSchema):
    id: uuid.UUID
    etnia_id: uuid.UUID | None
    etnia_nome_informado: str | None
    terra_indigena_id: uuid.UUID | None
    terra_indigena_nome_informado: str | None
    aldeia_id: uuid.UUID | None
    aldeia_nome_informado: str | None
    municipio_id: uuid.UUID | None
    estado_id: uuid.UUID | None
    pais_id: uuid.UUID | None
    latitude: Decimal | None
    longitude: Decimal | None
    coordenada_restrita: bool
    observacoes: str | None


# -----------------------------------------------------------------------------
# Pessoa Física
# -----------------------------------------------------------------------------


class PessoaCreate(BaseSchema):
    nome_civil: str = Field(..., min_length=2, max_length=220)
    nome_indigena: str | None = Field(default=None, max_length=220)
    nome_social: str | None = Field(default=None, max_length=220)
    cpf: str | None = Field(default=None, min_length=11, max_length=11)
    email: str | None = Field(default=None, max_length=250)
    estado_civil_id: uuid.UUID | None = None
    data_nascimento: date | None = None
    sexo: str | None = Field(default=None, max_length=30)
    naturalidade: str | None = Field(default=None, max_length=150)
    nacionalidade: str | None = Field(default=None, max_length=150)
    raca_cor: RacaCor | None = None
    tipo_sanguineo: TipoSanguineo | None = None
    nome_mae: str | None = Field(default=None, max_length=220)
    nome_pai: str | None = Field(default=None, max_length=220)
    base_legal_lgpd: str | None = Field(default=None, max_length=120)
    consentimento_registrado: bool = False
    enderecos: list[EnderecoCreate] = Field(default_factory=list)
    dados_indigenas: PessoaDadosIndigenasCreate | None = None

    @model_validator(mode="after")
    def validar_dados_indigenas_condicional(self) -> "PessoaCreate":
        if self.raca_cor == "INDIGENA" and self.dados_indigenas is None:
            raise ValueError(
                "Quando 'raca_cor' for 'INDIGENA', o bloco 'dados_indigenas' é obrigatório."
            )
        if self.raca_cor != "INDIGENA" and self.dados_indigenas is not None:
            raise ValueError(
                "O bloco 'dados_indigenas' só deve ser informado quando 'raca_cor' for 'INDIGENA'."
            )
        return self


class PessoaRead(BaseSchema):
    id: uuid.UUID
    nome_civil: str
    nome_indigena: str | None
    nome_social: str | None
    cpf: str | None
    email: str | None
    estado_civil_id: uuid.UUID | None
    data_nascimento: date | None
    sexo: str | None
    naturalidade: str | None
    nacionalidade: str | None
    raca_cor: str | None
    tipo_sanguineo: str | None
    nome_mae: str | None
    nome_pai: str | None
    base_legal_lgpd: str | None
    consentimento_registrado: bool
    aldeia_atual_id: uuid.UUID | None = None
    enderecos: list[EnderecoRead] = Field(default_factory=list)
    dados_indigenas: PessoaDadosIndigenasRead | None = None
    criado_em: datetime
    atualizado_em: datetime


class PessoaUpdate(BaseSchema):
    nome_civil: str | None = Field(default=None, min_length=2, max_length=220)
    nome_indigena: str | None = Field(default=None, max_length=220)
    nome_social: str | None = Field(default=None, max_length=220)
    cpf: str | None = Field(default=None, min_length=11, max_length=11)
    email: str | None = Field(default=None, max_length=250)
    estado_civil_id: uuid.UUID | None = None
    data_nascimento: date | None = None
    sexo: str | None = Field(default=None, max_length=30)
    naturalidade: str | None = Field(default=None, max_length=150)
    nacionalidade: str | None = Field(default=None, max_length=150)
    raca_cor: RacaCor | None = None
    tipo_sanguineo: TipoSanguineo | None = None
    nome_mae: str | None = Field(default=None, max_length=220)
    nome_pai: str | None = Field(default=None, max_length=220)
    aldeia_atual_id: uuid.UUID | None = None
    base_legal_lgpd: str | None = Field(default=None, max_length=120)
    consentimento_registrado: bool | None = None
    enderecos: list[EnderecoCreate] | None = None
    dados_indigenas: PessoaDadosIndigenasCreate | None = None


class PessoaDuplicidadeCheck(BaseSchema):
    nome_civil: str = Field(..., min_length=2, max_length=220)
    nome_indigena: str | None = Field(default=None, max_length=220)
    data_nascimento: date | None = None
    nome_mae: str | None = Field(default=None, max_length=220)
    cpf: str | None = Field(default=None, max_length=14)
    ignorar_pessoa_id: uuid.UUID | None = None


class PessoaDuplicidadeCandidato(BaseSchema):
    id: uuid.UUID
    nome_civil: str
    nome_indigena: str | None = None
    data_nascimento: date | None = None
    nome_mae: str | None = None
    cpf: str | None = None
    score: int = Field(..., ge=0, le=100)
    motivos: list[str] = Field(default_factory=list)


class PessoaDuplicidadeResponse(BaseSchema):
    possui_possiveis_duplicatas: bool
    candidatos: list[PessoaDuplicidadeCandidato] = Field(default_factory=list)


class ResidenciaHistoricoCreate(BaseSchema):
    aldeia_id: uuid.UUID | None = None
    municipio_id: uuid.UUID | None = None
    data_inicio: date
    data_fim: date | None = None
    observacoes: str | None = None
    encerrar_anterior: bool = Field(
        default=True,
        description="Encerra automaticamente residência anterior em aberto na data_inicio",
    )

    @model_validator(mode="after")
    def validar_local_e_periodo(self) -> "ResidenciaHistoricoCreate":
        if self.aldeia_id is None and self.municipio_id is None:
            raise ValueError("Informe ao menos 'aldeia_id' ou 'municipio_id' no histórico.")
        if self.data_fim is not None and self.data_fim < self.data_inicio:
            raise ValueError("A data_fim não pode ser anterior à data_inicio.")
        return self


class ResidenciaHistoricoUpdate(BaseSchema):
    aldeia_id: uuid.UUID | None = None
    municipio_id: uuid.UUID | None = None
    data_inicio: date | None = None
    data_fim: date | None = None
    observacoes: str | None = None

    @model_validator(mode="after")
    def validar_periodo(self) -> "ResidenciaHistoricoUpdate":
        if (
            self.data_inicio is not None
            and self.data_fim is not None
            and self.data_fim < self.data_inicio
        ):
            raise ValueError("A data_fim não pode ser anterior à data_inicio.")
        return self


class ResidenciaHistoricoRead(BaseSchema):
    id: uuid.UUID
    pessoa_id: uuid.UUID
    aldeia_id: uuid.UUID | None
    municipio_id: uuid.UUID | None
    data_inicio: date
    data_fim: date | None
    observacoes: str | None
    aldeia: RefResumo | None = None
    municipio: RefResumo | None = None
    criado_em: datetime
    atualizado_em: datetime


class CsvImportErroLinha(BaseSchema):
    linha: int
    nome_civil: str | None = None
    erro: str


class CsvImportResumo(BaseSchema):
    simulado: bool
    total_linhas: int
    importados: int
    duplicados_ignorados: int
    erros: int
    detalhes_erros: list[CsvImportErroLinha] = Field(default_factory=list)


# -----------------------------------------------------------------------------
# Instituições (Escolas, UBS, DSEI, Polos Base, ONGs, Abrigos, Órgãos Públicos)
# -----------------------------------------------------------------------------


class InstituicaoCreate(BaseSchema):
    tipo: TipoInstituicao = Field(..., examples=["ESCOLA", "UBS", "DSEI", "ABRIGO", "ONG"])
    nome: str = Field(..., min_length=2, max_length=220, examples=["Abrigo Indígena Pintolândia"])
    cnpj: str | None = Field(default=None, max_length=18, examples=["12345678000199"])
    codigo_inep: str | None = Field(default=None, max_length=20)
    codigo_cnes: str | None = Field(default=None, max_length=20)
    endereco: str | None = None
    telefone: str | None = Field(default=None, max_length=30)
    email: str | None = Field(default=None, max_length=250)
    responsavel: str | None = Field(default=None, max_length=150)
    latitude: Decimal | None = Field(default=None, ge=Decimal("-90"), le=Decimal("90"))
    longitude: Decimal | None = Field(default=None, ge=Decimal("-180"), le=Decimal("180"))
    coordenada_restrita: bool = False
    municipio_id: uuid.UUID | None = None
    estado_id: uuid.UUID | None = None
    pais_id: uuid.UUID | None = None
    aldeia_id: uuid.UUID | None = None
    terra_indigena_id: uuid.UUID | None = None
    observacoes: str | None = None

    @model_validator(mode="after")
    def validar_coordenadas(self) -> "InstituicaoCreate":
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Informe latitude e longitude juntas ou deixe ambas vazias.")
        return self


class InstituicaoUpdate(BaseSchema):
    tipo: TipoInstituicao | None = None
    nome: str | None = Field(default=None, min_length=2, max_length=220)
    cnpj: str | None = Field(default=None, max_length=18)
    codigo_inep: str | None = Field(default=None, max_length=20)
    codigo_cnes: str | None = Field(default=None, max_length=20)
    endereco: str | None = None
    telefone: str | None = Field(default=None, max_length=30)
    email: str | None = Field(default=None, max_length=250)
    responsavel: str | None = Field(default=None, max_length=150)
    latitude: Decimal | None = Field(default=None, ge=Decimal("-90"), le=Decimal("90"))
    longitude: Decimal | None = Field(default=None, ge=Decimal("-180"), le=Decimal("180"))
    coordenada_restrita: bool | None = None
    municipio_id: uuid.UUID | None = None
    estado_id: uuid.UUID | None = None
    pais_id: uuid.UUID | None = None
    aldeia_id: uuid.UUID | None = None
    terra_indigena_id: uuid.UUID | None = None
    observacoes: str | None = None

    @model_validator(mode="after")
    def validar_coordenadas(self) -> "InstituicaoUpdate":
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Informe latitude e longitude juntas ou deixe ambas vazias.")
        return self


class InstituicaoRead(BaseSchema):
    id: uuid.UUID
    tipo: str
    nome: str
    cnpj: str | None
    codigo_inep: str | None
    codigo_cnes: str | None
    endereco: str | None
    telefone: str | None
    email: str | None
    responsavel: str | None
    latitude: Decimal | None
    longitude: Decimal | None
    coordenada_restrita: bool
    municipio_id: uuid.UUID | None
    estado_id: uuid.UUID | None
    pais_id: uuid.UUID | None
    aldeia_id: uuid.UUID | None
    terra_indigena_id: uuid.UUID | None
    municipio: RefResumo | None = None
    estado: RefResumo | None = None
    pais: RefResumo | None = None
    aldeia: RefResumo | None = None
    terra_indigena: RefResumo | None = None
    observacoes: str | None
    criado_em: datetime
    atualizado_em: datetime


# -----------------------------------------------------------------------------
# Fluxo de Migração Indígena (Warao, Pemón, Aimara, Quechua e demais povos)
# -----------------------------------------------------------------------------


class PessoaResumo(BaseSchema):
    id: uuid.UUID
    nome_civil: str
    nome_indigena: str | None = None


class PessoaMigracaoCreate(BaseSchema):
    pessoa_id: uuid.UUID
    pais_origem_id: uuid.UUID
    cidade_origem: str | None = Field(
        default=None, max_length=150, examples=["Tucupita (Delta Amacuro)"]
    )
    data_entrada: date | None = None
    ponto_entrada: str | None = Field(
        default=None, max_length=150, examples=["Pacaraima - RR", "Corumbá - MS"]
    )
    situacao_migratoria: SituacaoMigratoria | None = None
    documento_tipo: DocumentoMigratorioTipo | None = None
    documento_numero: str | None = Field(default=None, max_length=80)
    documento_validade: date | None = None
    instituicao_acolhimento_id: uuid.UUID | None = None
    data_acolhimento: date | None = None
    acompanhamento_acnur_oim: bool = False
    observacoes: str | None = None

    @model_validator(mode="after")
    def validar_documento_e_datas(self) -> "PessoaMigracaoCreate":
        if self.documento_tipo == "SEM_DOCUMENTO" and self.documento_numero:
            raise ValueError(
                "Não informe número de documento quando 'documento_tipo' for 'SEM_DOCUMENTO'."
            )
        if (
            self.data_entrada
            and self.data_acolhimento
            and self.data_acolhimento < self.data_entrada
        ):
            raise ValueError(
                "A data de acolhimento não pode ser anterior à data de entrada no país."
            )
        return self


class PessoaMigracaoUpdate(BaseSchema):
    pais_origem_id: uuid.UUID | None = None
    cidade_origem: str | None = Field(default=None, max_length=150)
    data_entrada: date | None = None
    ponto_entrada: str | None = Field(default=None, max_length=150)
    situacao_migratoria: SituacaoMigratoria | None = None
    documento_tipo: DocumentoMigratorioTipo | None = None
    documento_numero: str | None = Field(default=None, max_length=80)
    documento_validade: date | None = None
    instituicao_acolhimento_id: uuid.UUID | None = None
    data_acolhimento: date | None = None
    acompanhamento_acnur_oim: bool | None = None
    observacoes: str | None = None

    @model_validator(mode="after")
    def validar_documento_e_datas(self) -> "PessoaMigracaoUpdate":
        if self.documento_tipo == "SEM_DOCUMENTO" and self.documento_numero:
            raise ValueError(
                "Não informe número de documento quando 'documento_tipo' for 'SEM_DOCUMENTO'."
            )
        if (
            self.data_entrada
            and self.data_acolhimento
            and self.data_acolhimento < self.data_entrada
        ):
            raise ValueError(
                "A data de acolhimento não pode ser anterior à data de entrada no país."
            )
        return self


class PessoaMigracaoRead(BaseSchema):
    id: uuid.UUID
    pessoa_id: uuid.UUID
    pais_origem_id: uuid.UUID
    cidade_origem: str | None
    data_entrada: date | None
    ponto_entrada: str | None
    situacao_migratoria: str | None
    documento_tipo: str | None
    documento_numero: str | None
    documento_validade: date | None
    instituicao_acolhimento_id: uuid.UUID | None
    data_acolhimento: date | None
    acompanhamento_acnur_oim: bool
    observacoes: str | None
    pessoa: PessoaResumo | None = None
    pais_origem: RefResumo | None = None
    instituicao_acolhimento: RefResumo | None = None
    criado_em: datetime
    atualizado_em: datetime
