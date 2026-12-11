"""Camada de serviços do módulo Cadastro (regras de negócio, LGPD e auditoria)."""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import registrar_auditoria
from app.modules.cadastro.models import Estado, EstadoCivil, Etnia, Municipio, Pais, Pessoa
from app.modules.cadastro.repository import (
    EstadoCivilRepository,
    EstadoRepository,
    EtniaRepository,
    MunicipioRepository,
    PaisRepository,
    PessoaRepository,
)
from app.modules.cadastro.schemas import (
    EstadoCreate,
    EtniaCreate,
    EtniaUpdate,
    MunicipioCreate,
    PaisCreate,
    PessoaCreate,
    PessoaRead,
)


def _mascarar_coordenadas_pessoa(pessoa_read: PessoaRead, pode_ver_coordenadas: bool) -> PessoaRead:
    """Oculta latitude/longitude restritas caso o perfil não tenha permissão explícita."""
    if pode_ver_coordenadas:
        return pessoa_read

    for end in pessoa_read.enderecos:
        if end.coordenada_restrita:
            end.latitude = None
            end.longitude = None

    if pessoa_read.dados_indigenas and pessoa_read.dados_indigenas.coordenada_restrita:
        pessoa_read.dados_indigenas.latitude = None
        pessoa_read.dados_indigenas.longitude = None

    return pessoa_read


class CadastroService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.estados_civis = EstadoCivilRepository(db)
        self.paises = PaisRepository(db)
        self.estados = EstadoRepository(db)
        self.municipios = MunicipioRepository(db)
        self.etnias = EtniaRepository(db)
        self.pessoas = PessoaRepository(db)

    async def listar_estados_civis(self) -> list[EstadoCivil]:
        return await self.estados_civis.list_all()

    async def listar_paises(self, *, limit: int = 100, offset: int = 0) -> list[Pais]:
        return await self.paises.list_all(limit=limit, offset=offset)

    async def criar_pais(self, payload: PaisCreate, *, usuario_id: uuid.UUID | None = None) -> Pais:
        existente = await self.paises.get_by_iso(payload.codigo_iso)
        if existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"País com código ISO '{payload.codigo_iso.upper()}' já cadastrado.",
            )
        pais = await self.paises.create(
            codigo_iso=payload.codigo_iso,
            sigla2=payload.sigla2,
            nome=payload.nome,
            nome_en=payload.nome_en,
        )
        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="cadastro",
            tabela_nome="pais",
            registro_id=pais.id,
            usuario_id=usuario_id,
            dados_novos={"codigo_iso": pais.codigo_iso, "nome": pais.nome},
        )
        await self.db.commit()
        await self.db.refresh(pais)
        return pais

    async def listar_estados(
        self,
        *,
        pais_id: uuid.UUID | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Estado]:
        return await self.estados.list_all(pais_id=pais_id, limit=limit, offset=offset)

    async def criar_estado(
        self,
        payload: EstadoCreate,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> Estado:
        estado = await self.estados.create(
            pais_id=payload.pais_id,
            sigla=payload.sigla,
            nome=payload.nome,
            codigo_ibge=payload.codigo_ibge,
        )
        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="cadastro",
            tabela_nome="estado",
            registro_id=estado.id,
            usuario_id=usuario_id,
            dados_novos={"sigla": estado.sigla, "nome": estado.nome},
        )
        await self.db.commit()
        await self.db.refresh(estado)
        return estado

    async def listar_municipios(
        self,
        *,
        estado_id: uuid.UUID | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Municipio]:
        return await self.municipios.list_all(estado_id=estado_id, limit=limit, offset=offset)

    async def criar_municipio(
        self,
        payload: MunicipioCreate,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> Municipio:
        municipio = await self.municipios.create(
            estado_id=payload.estado_id,
            nome=payload.nome,
            codigo_ibge=payload.codigo_ibge,
        )
        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="cadastro",
            tabela_nome="municipio",
            registro_id=municipio.id,
            usuario_id=usuario_id,
            dados_novos={"nome": municipio.nome, "codigo_ibge": municipio.codigo_ibge},
        )
        await self.db.commit()
        await self.db.refresh(municipio)
        return municipio

    async def listar_etnias(
        self,
        *,
        busca: str | None = None,
        codigo_funai: str | None = None,
        codigo_ibge: str | None = None,
        tronco_linguistico: str | None = None,
        familia_linguistica: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Etnia]:
        return await self.etnias.list_all(
            busca=busca,
            codigo_funai=codigo_funai,
            codigo_ibge=codigo_ibge,
            tronco_linguistico=tronco_linguistico,
            familia_linguistica=familia_linguistica,
            limit=limit,
            offset=offset,
        )

    async def obter_etnia(self, etnia_id: uuid.UUID) -> Etnia:
        etnia = await self.etnias.get_by_id(etnia_id)
        if not etnia:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Etnia não encontrada.",
            )
        return etnia

    async def criar_etnia(
        self,
        payload: EtniaCreate,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> Etnia:
        existente = await self.etnias.get_by_nome(payload.nome)
        if existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Etnia '{payload.nome}' já cadastrada.",
            )
        etnia = await self.etnias.create(
            codigo_funai=payload.codigo_funai,
            codigo_ibge=payload.codigo_ibge,
            sequencial_ibge=payload.sequencial_ibge,
            agrupamento_ibge=payload.agrupamento_ibge,
            nome=payload.nome,
            grafias_alternativas=payload.grafias_alternativas,
            tronco_linguistico=payload.tronco_linguistico,
            familia_linguistica=payload.familia_linguistica,
            observacoes=payload.observacoes,
        )
        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="cadastro",
            tabela_nome="etnia",
            registro_id=etnia.id,
            usuario_id=usuario_id,
            dados_novos={
                "nome": etnia.nome,
                "codigo_ibge": etnia.codigo_ibge,
                "tronco_linguistico": etnia.tronco_linguistico,
                "familia_linguistica": etnia.familia_linguistica,
            },
        )
        await self.db.commit()
        await self.db.refresh(etnia)
        return etnia

    async def atualizar_etnia(
        self,
        etnia_id: uuid.UUID,
        payload: EtniaUpdate,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> Etnia:
        etnia = await self.obter_etnia(etnia_id)
        anteriores = {
            "nome": etnia.nome,
            "codigo_funai": etnia.codigo_funai,
            "codigo_ibge": etnia.codigo_ibge,
            "tronco_linguistico": etnia.tronco_linguistico,
            "familia_linguistica": etnia.familia_linguistica,
        }
        await self.etnias.update(etnia, payload.model_dump(exclude_unset=True))
        await registrar_auditoria(
            self.db,
            acao="UPDATE",
            schema_nome="cadastro",
            tabela_nome="etnia",
            registro_id=etnia.id,
            usuario_id=usuario_id,
            dados_anteriores=anteriores,
            dados_novos={
                "nome": etnia.nome,
                "codigo_funai": etnia.codigo_funai,
                "codigo_ibge": etnia.codigo_ibge,
                "tronco_linguistico": etnia.tronco_linguistico,
                "familia_linguistica": etnia.familia_linguistica,
            },
        )
        await self.db.commit()
        await self.db.refresh(etnia)
        return etnia

    async def excluir_etnia(
        self,
        etnia_id: uuid.UUID,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> None:
        etnia = await self.obter_etnia(etnia_id)
        await self.etnias.soft_delete(etnia)
        await registrar_auditoria(
            self.db,
            acao="DELETE",
            schema_nome="cadastro",
            tabela_nome="etnia",
            registro_id=etnia.id,
            usuario_id=usuario_id,
            dados_anteriores={"nome": etnia.nome, "codigo_ibge": etnia.codigo_ibge},
        )
        await self.db.commit()

    async def listar_pessoas(
        self,
        *,
        busca: str | None = None,
        raca_cor: str | None = None,
        limit: int = 50,
        offset: int = 0,
        pode_ver_coordenadas: bool = False,
    ) -> list[PessoaRead]:
        registros: list[Pessoa] = await self.pessoas.list_all(
            busca=busca,
            raca_cor=raca_cor,
            limit=limit,
            offset=offset,
        )
        return [
            _mascarar_coordenadas_pessoa(PessoaRead.model_validate(p), pode_ver_coordenadas)
            for p in registros
        ]

    async def obter_pessoa(
        self,
        pessoa_id: uuid.UUID,
        *,
        usuario_id: uuid.UUID | None = None,
        pode_ver_coordenadas: bool = False,
    ) -> PessoaRead:
        pessoa = await self.pessoas.get_by_id(pessoa_id)
        if not pessoa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pessoa não encontrada.",
            )
        await registrar_auditoria(
            self.db,
            acao="READ_SENSITIVE",
            schema_nome="cadastro",
            tabela_nome="pessoa",
            registro_id=pessoa.id,
            usuario_id=usuario_id,
        )
        await self.db.commit()
        return _mascarar_coordenadas_pessoa(PessoaRead.model_validate(pessoa), pode_ver_coordenadas)

    async def criar_pessoa(
        self,
        payload: PessoaCreate,
        *,
        usuario_id: uuid.UUID | None = None,
        pode_ver_coordenadas: bool = False,
    ) -> PessoaRead:
        if payload.cpf:
            existente = await self.pessoas.get_by_cpf(payload.cpf)
            if existente:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Já existe uma pessoa cadastrada com este CPF.",
                )

        pessoa = await self.pessoas.create(payload)
        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="cadastro",
            tabela_nome="pessoa",
            registro_id=pessoa.id,
            usuario_id=usuario_id,
            dados_novos={
                "nome_civil": pessoa.nome_civil,
                "raca_cor": pessoa.raca_cor,
                "possui_dados_indigenas": payload.dados_indigenas is not None,
                "qtd_enderecos": len(payload.enderecos),
            },
        )
        await self.db.commit()
        recarregada = await self.pessoas.get_by_id(pessoa.id)
        assert recarregada is not None
        return _mascarar_coordenadas_pessoa(
            PessoaRead.model_validate(recarregada),
            pode_ver_coordenadas,
        )
