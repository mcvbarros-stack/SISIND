"""Rotas FastAPI do módulo Cadastro (/api/v1/cadastro/...) protegidas por RBAC."""

import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import TokenPayload, require_permission
from app.modules.cadastro.instituicoes_migracao_service import InstituicoesMigracaoService
from app.modules.cadastro.pessoas_avancado_service import PessoasAvancadoService
from app.modules.cadastro.schemas import (
    AldeiaCreate,
    AldeiaRead,
    AldeiaUpdate,
    ContextoTerritorial,
    CsvImportResumo,
    EstadoCivilRead,
    EstadoCreate,
    EstadoRead,
    EtniaCreate,
    EtniaRead,
    EtniaUpdate,
    InstituicaoCreate,
    InstituicaoRead,
    InstituicaoUpdate,
    MunicipioCreate,
    MunicipioRead,
    PaisCreate,
    PaisRead,
    PessoaCreate,
    PessoaDuplicidadeCheck,
    PessoaDuplicidadeResponse,
    PessoaMigracaoCreate,
    PessoaMigracaoRead,
    PessoaMigracaoUpdate,
    PessoaRead,
    PessoaUpdate,
    RacaCor,
    ResidenciaHistoricoCreate,
    ResidenciaHistoricoRead,
    ResidenciaHistoricoUpdate,
    SituacaoMigratoria,
    TerraIndigenaCreate,
    TerraIndigenaRead,
    TerraIndigenaUpdate,
    TipoInstituicao,
)
from app.modules.cadastro.service import CadastroService
from app.modules.cadastro.territorios_service import TerritoriosService

router = APIRouter(prefix="/cadastro", tags=["Cadastro"])


def get_service(db: AsyncSession = Depends(get_db)) -> CadastroService:
    return CadastroService(db)


def get_territorios_service(db: AsyncSession = Depends(get_db)) -> TerritoriosService:
    return TerritoriosService(db)


def get_instituicoes_migracao_service(
    db: AsyncSession = Depends(get_db),
) -> InstituicoesMigracaoService:
    return InstituicoesMigracaoService(db)


def get_pessoas_avancado_service(
    db: AsyncSession = Depends(get_db),
) -> PessoasAvancadoService:
    return PessoasAvancadoService(db)


def _user_uuid(user: TokenPayload) -> uuid.UUID | None:
    try:
        return uuid.UUID(user.sub)
    except ValueError:
        return None


def _pode_ver_coordenadas(user: TokenPayload) -> bool:
    return user.perfil == "admin" or "cadastro:coordenadas_exatas" in user.permissoes


@router.get("/estados-civis", response_model=list[EstadoCivilRead])
async def listar_estados_civis(
    _user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: CadastroService = Depends(get_service),
) -> list[EstadoCivilRead]:
    return await service.listar_estados_civis()


@router.get("/paises", response_model=list[PaisRead])
async def listar_paises(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: CadastroService = Depends(get_service),
) -> list[PaisRead]:
    return await service.listar_paises(limit=limit, offset=offset)


@router.post("/paises", response_model=PaisRead, status_code=status.HTTP_201_CREATED)
async def criar_pais(
    payload: PaisCreate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: CadastroService = Depends(get_service),
) -> PaisRead:
    return await service.criar_pais(payload, usuario_id=_user_uuid(user))


@router.get("/estados", response_model=list[EstadoRead])
async def listar_estados(
    pais_id: uuid.UUID | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: CadastroService = Depends(get_service),
) -> list[EstadoRead]:
    return await service.listar_estados(pais_id=pais_id, limit=limit, offset=offset)


@router.post("/estados", response_model=EstadoRead, status_code=status.HTTP_201_CREATED)
async def criar_estado(
    payload: EstadoCreate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: CadastroService = Depends(get_service),
) -> EstadoRead:
    return await service.criar_estado(payload, usuario_id=_user_uuid(user))


@router.get("/municipios", response_model=list[MunicipioRead])
async def listar_municipios(
    estado_id: uuid.UUID | None = None,
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    _user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: CadastroService = Depends(get_service),
) -> list[MunicipioRead]:
    return await service.listar_municipios(estado_id=estado_id, limit=limit, offset=offset)


@router.post("/municipios", response_model=MunicipioRead, status_code=status.HTTP_201_CREATED)
async def criar_municipio(
    payload: MunicipioCreate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: CadastroService = Depends(get_service),
) -> MunicipioRead:
    return await service.criar_municipio(payload, usuario_id=_user_uuid(user))


@router.get("/etnias", response_model=list[EtniaRead])
async def listar_etnias(
    busca: str | None = Query(default=None, description="Busca tolerante a acentos pelo nome"),
    codigo_funai: str | None = None,
    codigo_ibge: str | None = None,
    tronco_linguistico: str | None = None,
    familia_linguistica: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: CadastroService = Depends(get_service),
) -> list[EtniaRead]:
    return await service.listar_etnias(
        busca=busca,
        codigo_funai=codigo_funai,
        codigo_ibge=codigo_ibge,
        tronco_linguistico=tronco_linguistico,
        familia_linguistica=familia_linguistica,
        limit=limit,
        offset=offset,
    )


@router.get("/etnias/{etnia_id}", response_model=EtniaRead)
async def obter_etnia(
    etnia_id: uuid.UUID,
    _user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: CadastroService = Depends(get_service),
) -> EtniaRead:
    return await service.obter_etnia(etnia_id)


@router.post("/etnias", response_model=EtniaRead, status_code=status.HTTP_201_CREATED)
async def criar_etnia(
    payload: EtniaCreate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: CadastroService = Depends(get_service),
) -> EtniaRead:
    return await service.criar_etnia(payload, usuario_id=_user_uuid(user))


@router.patch("/etnias/{etnia_id}", response_model=EtniaRead)
async def atualizar_etnia(
    etnia_id: uuid.UUID,
    payload: EtniaUpdate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: CadastroService = Depends(get_service),
) -> EtniaRead:
    return await service.atualizar_etnia(etnia_id, payload, usuario_id=_user_uuid(user))


@router.delete("/etnias/{etnia_id}", status_code=status.HTTP_204_NO_CONTENT)
async def excluir_etnia(
    etnia_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: CadastroService = Depends(get_service),
) -> None:
    await service.excluir_etnia(etnia_id, usuario_id=_user_uuid(user))


@router.get("/pessoas", response_model=list[PessoaRead])
async def listar_pessoas(
    busca: str | None = Query(
        default=None,
        description="Busca tolerante a acentos/grafia (nome civil, indígena, social, mãe ou CPF)",
    ),
    raca_cor: RacaCor | None = Query(default=None),
    etnia_id: uuid.UUID | None = None,
    aldeia_id: uuid.UUID | None = None,
    terra_indigena_id: uuid.UUID | None = None,
    data_nascimento: date | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: PessoasAvancadoService = Depends(get_pessoas_avancado_service),
) -> list[PessoaRead]:
    return await service.listar_pessoas(
        busca=busca,
        raca_cor=raca_cor,
        etnia_id=etnia_id,
        aldeia_id=aldeia_id,
        terra_indigena_id=terra_indigena_id,
        data_nascimento=data_nascimento,
        limit=limit,
        offset=offset,
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.post("/pessoas/verificar-duplicidade", response_model=PessoaDuplicidadeResponse)
async def verificar_duplicidade_pessoa(
    payload: PessoaDuplicidadeCheck,
    _user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: PessoasAvancadoService = Depends(get_pessoas_avancado_service),
) -> PessoaDuplicidadeResponse:
    """Detecta potenciais duplicidades por CPF, nome, data de nascimento e nome da mãe."""
    return await service.verificar_duplicidade(payload)


@router.post("/pessoas/importar-csv", response_model=CsvImportResumo)
async def importar_pessoas_csv(
    arquivo: UploadFile,
    simular: bool = Query(
        default=False,
        description="Quando true, valida o CSV e retorna o relatório sem gravar no banco",
    ),
    ignorar_duplicados: bool = Query(
        default=True,
        description="Ignora automaticamente linhas duplicadas no lote ou já presentes no banco",
    ),
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: PessoasAvancadoService = Depends(get_pessoas_avancado_service),
) -> CsvImportResumo:
    conteudo = await arquivo.read()
    if len(conteudo) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Arquivo CSV excede o limite de 5 MB.",
        )
    return await service.importar_csv(
        conteudo,
        simular=simular,
        ignorar_duplicados=ignorar_duplicados,
        usuario_id=_user_uuid(user),
    )


@router.get("/pessoas/{pessoa_id}", response_model=PessoaRead)
async def obter_pessoa(
    pessoa_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: CadastroService = Depends(get_service),
) -> PessoaRead:
    return await service.obter_pessoa(
        pessoa_id,
        usuario_id=_user_uuid(user),
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.post("/pessoas", response_model=PessoaRead, status_code=status.HTTP_201_CREATED)
async def criar_pessoa(
    payload: PessoaCreate,
    ignorar_duplicidade: bool = Query(
        default=False,
        description="Confirma novo cadastro mesmo quando houver alerta de possível duplicidade",
    ),
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: PessoasAvancadoService = Depends(get_pessoas_avancado_service),
) -> PessoaRead:
    return await service.criar_pessoa_com_duplicidade(
        payload,
        ignorar_duplicidade=ignorar_duplicidade,
        usuario_id=_user_uuid(user),
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.patch("/pessoas/{pessoa_id}", response_model=PessoaRead)
async def atualizar_pessoa(
    pessoa_id: uuid.UUID,
    payload: PessoaUpdate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: PessoasAvancadoService = Depends(get_pessoas_avancado_service),
) -> PessoaRead:
    return await service.atualizar_pessoa(
        pessoa_id,
        payload,
        usuario_id=_user_uuid(user),
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.delete("/pessoas/{pessoa_id}", status_code=status.HTTP_204_NO_CONTENT)
async def excluir_pessoa(
    pessoa_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: PessoasAvancadoService = Depends(get_pessoas_avancado_service),
) -> None:
    await service.excluir_pessoa(pessoa_id, usuario_id=_user_uuid(user))


# -----------------------------------------------------------------------------
# Histórico de Residência (vinculado a Pessoa)
# -----------------------------------------------------------------------------


@router.get(
    "/pessoas/{pessoa_id}/historico-residencia",
    response_model=list[ResidenciaHistoricoRead],
)
async def listar_historico_residencia(
    pessoa_id: uuid.UUID,
    _user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: PessoasAvancadoService = Depends(get_pessoas_avancado_service),
) -> list[ResidenciaHistoricoRead]:
    return await service.listar_historico_residencia(pessoa_id)


@router.post(
    "/pessoas/{pessoa_id}/historico-residencia",
    response_model=ResidenciaHistoricoRead,
    status_code=status.HTTP_201_CREATED,
)
async def criar_historico_residencia(
    pessoa_id: uuid.UUID,
    payload: ResidenciaHistoricoCreate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: PessoasAvancadoService = Depends(get_pessoas_avancado_service),
) -> ResidenciaHistoricoRead:
    return await service.criar_historico_residencia(
        pessoa_id,
        payload,
        usuario_id=_user_uuid(user),
    )


@router.patch(
    "/pessoas/{pessoa_id}/historico-residencia/{historico_id}",
    response_model=ResidenciaHistoricoRead,
)
async def atualizar_historico_residencia(
    pessoa_id: uuid.UUID,
    historico_id: uuid.UUID,
    payload: ResidenciaHistoricoUpdate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: PessoasAvancadoService = Depends(get_pessoas_avancado_service),
) -> ResidenciaHistoricoRead:
    return await service.atualizar_historico_residencia(
        pessoa_id,
        historico_id,
        payload,
        usuario_id=_user_uuid(user),
    )


@router.delete(
    "/pessoas/{pessoa_id}/historico-residencia/{historico_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def excluir_historico_residencia(
    pessoa_id: uuid.UUID,
    historico_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: PessoasAvancadoService = Depends(get_pessoas_avancado_service),
) -> None:
    await service.excluir_historico_residencia(
        pessoa_id,
        historico_id,
        usuario_id=_user_uuid(user),
    )


# -----------------------------------------------------------------------------
# Terras Indígenas (CRUD completo + consulta espacial PostGIS de aldeias)
# -----------------------------------------------------------------------------


@router.get("/terras-indigenas", response_model=list[TerraIndigenaRead])
async def listar_terras_indigenas(
    busca: str | None = Query(default=None, description="Busca tolerante a acentos pelo nome"),
    codigo_funai: str | None = None,
    codigo_ibge: str | None = None,
    pais_id: uuid.UUID | None = None,
    estado_id: uuid.UUID | None = None,
    municipio_id: uuid.UUID | None = None,
    situacao_fundiaria: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: TerritoriosService = Depends(get_territorios_service),
) -> list[TerraIndigenaRead]:
    return await service.listar_terras_indigenas(
        busca=busca,
        codigo_funai=codigo_funai,
        codigo_ibge=codigo_ibge,
        pais_id=pais_id,
        estado_id=estado_id,
        municipio_id=municipio_id,
        situacao_fundiaria=situacao_fundiaria,
        limit=limit,
        offset=offset,
    )


@router.get("/terras-indigenas/{ti_id}", response_model=TerraIndigenaRead)
async def obter_terra_indigena(
    ti_id: uuid.UUID,
    _user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: TerritoriosService = Depends(get_territorios_service),
) -> TerraIndigenaRead:
    return await service.obter_terra_indigena(ti_id)


@router.get("/terras-indigenas/{ti_id}/aldeias", response_model=list[AldeiaRead])
async def listar_aldeias_da_terra_indigena(
    ti_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: TerritoriosService = Depends(get_territorios_service),
) -> list[AldeiaRead]:
    """Lista aldeias vinculadas à TI ou espacialmente contidas em seu polígono PostGIS."""
    return await service.listar_aldeias_da_terra_indigena(
        ti_id,
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.post(
    "/terras-indigenas",
    response_model=TerraIndigenaRead,
    status_code=status.HTTP_201_CREATED,
)
async def criar_terra_indigena(
    payload: TerraIndigenaCreate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: TerritoriosService = Depends(get_territorios_service),
) -> TerraIndigenaRead:
    return await service.criar_terra_indigena(payload, usuario_id=_user_uuid(user))


@router.patch("/terras-indigenas/{ti_id}", response_model=TerraIndigenaRead)
async def atualizar_terra_indigena(
    ti_id: uuid.UUID,
    payload: TerraIndigenaUpdate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: TerritoriosService = Depends(get_territorios_service),
) -> TerraIndigenaRead:
    return await service.atualizar_terra_indigena(ti_id, payload, usuario_id=_user_uuid(user))


@router.delete("/terras-indigenas/{ti_id}", status_code=status.HTTP_204_NO_CONTENT)
async def excluir_terra_indigena(
    ti_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: TerritoriosService = Depends(get_territorios_service),
) -> None:
    await service.excluir_terra_indigena(ti_id, usuario_id=_user_uuid(user))


# -----------------------------------------------------------------------------
# Aldeias / Comunidades Indígenas (CRUD completo + coordenadas GPS + LGPD)
# -----------------------------------------------------------------------------


@router.get("/aldeias", response_model=list[AldeiaRead])
async def listar_aldeias(
    busca: str | None = Query(default=None, description="Busca tolerante a acentos pelo nome"),
    codigo_funai: str | None = None,
    codigo_ibge: str | None = None,
    terra_indigena_id: uuid.UUID | None = None,
    municipio_id: uuid.UUID | None = None,
    estado_id: uuid.UUID | None = None,
    pais_id: uuid.UUID | None = None,
    contexto_territorial: ContextoTerritorial | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: TerritoriosService = Depends(get_territorios_service),
) -> list[AldeiaRead]:
    return await service.listar_aldeias(
        busca=busca,
        codigo_funai=codigo_funai,
        codigo_ibge=codigo_ibge,
        terra_indigena_id=terra_indigena_id,
        municipio_id=municipio_id,
        estado_id=estado_id,
        pais_id=pais_id,
        contexto_territorial=contexto_territorial,
        limit=limit,
        offset=offset,
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.get("/aldeias/{aldeia_id}", response_model=AldeiaRead)
async def obter_aldeia(
    aldeia_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: TerritoriosService = Depends(get_territorios_service),
) -> AldeiaRead:
    return await service.obter_aldeia(
        aldeia_id,
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.post("/aldeias", response_model=AldeiaRead, status_code=status.HTTP_201_CREATED)
async def criar_aldeia(
    payload: AldeiaCreate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: TerritoriosService = Depends(get_territorios_service),
) -> AldeiaRead:
    return await service.criar_aldeia(
        payload,
        usuario_id=_user_uuid(user),
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.patch("/aldeias/{aldeia_id}", response_model=AldeiaRead)
async def atualizar_aldeia(
    aldeia_id: uuid.UUID,
    payload: AldeiaUpdate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: TerritoriosService = Depends(get_territorios_service),
) -> AldeiaRead:
    return await service.atualizar_aldeia(
        aldeia_id,
        payload,
        usuario_id=_user_uuid(user),
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.delete("/aldeias/{aldeia_id}", status_code=status.HTTP_204_NO_CONTENT)
async def excluir_aldeia(
    aldeia_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: TerritoriosService = Depends(get_territorios_service),
) -> None:
    await service.excluir_aldeia(aldeia_id, usuario_id=_user_uuid(user))


# -----------------------------------------------------------------------------
# Instituições (Escolas, UBS, DSEI, Polos Base, ONGs, Abrigos)
# -----------------------------------------------------------------------------


@router.get("/instituicoes", response_model=list[InstituicaoRead])
async def listar_instituicoes(
    busca: str | None = Query(default=None, description="Busca por nome, CNPJ, INEP ou CNES"),
    tipo: TipoInstituicao | None = None,
    municipio_id: uuid.UUID | None = None,
    estado_id: uuid.UUID | None = None,
    pais_id: uuid.UUID | None = None,
    aldeia_id: uuid.UUID | None = None,
    terra_indigena_id: uuid.UUID | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: InstituicoesMigracaoService = Depends(get_instituicoes_migracao_service),
) -> list[InstituicaoRead]:
    return await service.listar_instituicoes(
        busca=busca,
        tipo=tipo,
        municipio_id=municipio_id,
        estado_id=estado_id,
        pais_id=pais_id,
        aldeia_id=aldeia_id,
        terra_indigena_id=terra_indigena_id,
        limit=limit,
        offset=offset,
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.get("/instituicoes/{instituicao_id}", response_model=InstituicaoRead)
async def obter_instituicao(
    instituicao_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: InstituicoesMigracaoService = Depends(get_instituicoes_migracao_service),
) -> InstituicaoRead:
    return await service.obter_instituicao(
        instituicao_id,
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.post(
    "/instituicoes",
    response_model=InstituicaoRead,
    status_code=status.HTTP_201_CREATED,
)
async def criar_instituicao(
    payload: InstituicaoCreate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: InstituicoesMigracaoService = Depends(get_instituicoes_migracao_service),
) -> InstituicaoRead:
    return await service.criar_instituicao(
        payload,
        usuario_id=_user_uuid(user),
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.patch("/instituicoes/{instituicao_id}", response_model=InstituicaoRead)
async def atualizar_instituicao(
    instituicao_id: uuid.UUID,
    payload: InstituicaoUpdate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: InstituicoesMigracaoService = Depends(get_instituicoes_migracao_service),
) -> InstituicaoRead:
    return await service.atualizar_instituicao(
        instituicao_id,
        payload,
        usuario_id=_user_uuid(user),
        pode_ver_coordenadas=_pode_ver_coordenadas(user),
    )


@router.delete("/instituicoes/{instituicao_id}", status_code=status.HTTP_204_NO_CONTENT)
async def excluir_instituicao(
    instituicao_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: InstituicoesMigracaoService = Depends(get_instituicoes_migracao_service),
) -> None:
    await service.excluir_instituicao(instituicao_id, usuario_id=_user_uuid(user))


# -----------------------------------------------------------------------------
# Fluxo de Migração Indígena (Warao, Pemón, Aimara, Quechua e demais povos)
# -----------------------------------------------------------------------------


@router.get("/migracoes", response_model=list[PessoaMigracaoRead])
async def listar_migracoes(
    busca: str | None = Query(
        default=None,
        description="Busca por nome da pessoa, documento ou ponto de entrada",
    ),
    pais_origem_id: uuid.UUID | None = None,
    situacao_migratoria: SituacaoMigratoria | None = None,
    instituicao_acolhimento_id: uuid.UUID | None = None,
    acompanhamento_acnur_oim: bool | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: InstituicoesMigracaoService = Depends(get_instituicoes_migracao_service),
) -> list[PessoaMigracaoRead]:
    return await service.listar_migracoes(
        busca=busca,
        pais_origem_id=pais_origem_id,
        situacao_migratoria=situacao_migratoria,
        instituicao_acolhimento_id=instituicao_acolhimento_id,
        acompanhamento_acnur_oim=acompanhamento_acnur_oim,
        limit=limit,
        offset=offset,
    )


@router.get("/migracoes/{migracao_id}", response_model=PessoaMigracaoRead)
async def obter_migracao(
    migracao_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: InstituicoesMigracaoService = Depends(get_instituicoes_migracao_service),
) -> PessoaMigracaoRead:
    return await service.obter_migracao(migracao_id, usuario_id=_user_uuid(user))


@router.get("/pessoas/{pessoa_id}/migracao", response_model=PessoaMigracaoRead)
async def obter_migracao_da_pessoa(
    pessoa_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:read")),
    service: InstituicoesMigracaoService = Depends(get_instituicoes_migracao_service),
) -> PessoaMigracaoRead:
    return await service.obter_migracao_por_pessoa(pessoa_id, usuario_id=_user_uuid(user))


@router.post(
    "/migracoes",
    response_model=PessoaMigracaoRead,
    status_code=status.HTTP_201_CREATED,
)
async def criar_migracao(
    payload: PessoaMigracaoCreate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: InstituicoesMigracaoService = Depends(get_instituicoes_migracao_service),
) -> PessoaMigracaoRead:
    return await service.criar_migracao(payload, usuario_id=_user_uuid(user))


@router.patch("/migracoes/{migracao_id}", response_model=PessoaMigracaoRead)
async def atualizar_migracao(
    migracao_id: uuid.UUID,
    payload: PessoaMigracaoUpdate,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: InstituicoesMigracaoService = Depends(get_instituicoes_migracao_service),
) -> PessoaMigracaoRead:
    return await service.atualizar_migracao(migracao_id, payload, usuario_id=_user_uuid(user))


@router.delete("/migracoes/{migracao_id}", status_code=status.HTTP_204_NO_CONTENT)
async def excluir_migracao(
    migracao_id: uuid.UUID,
    user: TokenPayload = Depends(require_permission("cadastro:write")),
    service: InstituicoesMigracaoService = Depends(get_instituicoes_migracao_service),
) -> None:
    await service.excluir_migracao(migracao_id, usuario_id=_user_uuid(user))
