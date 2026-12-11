"""Serviços de Terras Indígenas e Aldeias (regras de negócio, LGPD e auditoria)."""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import registrar_auditoria
from app.modules.cadastro.schemas import (
    AldeiaCreate,
    AldeiaRead,
    AldeiaUpdate,
    TerraIndigenaCreate,
    TerraIndigenaRead,
    TerraIndigenaUpdate,
)
from app.modules.cadastro.territorios_repository import (
    AldeiaRepository,
    TerraIndigenaRepository,
)


def _mascarar_aldeia(aldeia: AldeiaRead, pode_ver_coordenadas: bool) -> AldeiaRead:
    if not pode_ver_coordenadas and aldeia.coordenada_restrita:
        aldeia.latitude = None
        aldeia.longitude = None
    return aldeia


class TerritoriosService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.tis = TerraIndigenaRepository(db)
        self.aldeias = AldeiaRepository(db)

    # -------------------------------------------------------------------------
    # Terras Indígenas
    # -------------------------------------------------------------------------

    async def listar_terras_indigenas(
        self,
        *,
        busca: str | None = None,
        codigo_funai: str | None = None,
        codigo_ibge: str | None = None,
        pais_id: uuid.UUID | None = None,
        estado_id: uuid.UUID | None = None,
        municipio_id: uuid.UUID | None = None,
        situacao_fundiaria: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[TerraIndigenaRead]:
        itens = await self.tis.list_all(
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
        return [TerraIndigenaRead.model_validate(item) for item in itens]

    async def obter_terra_indigena(self, ti_id: uuid.UUID) -> TerraIndigenaRead:
        ti = await self.tis.get_by_id(ti_id)
        if not ti:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Terra Indígena não encontrada.",
            )
        return TerraIndigenaRead.model_validate(ti)

    async def criar_terra_indigena(
        self,
        payload: TerraIndigenaCreate,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> TerraIndigenaRead:
        if payload.codigo_funai and await self.tis.get_by_codigo_funai(payload.codigo_funai):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Já existe Terra Indígena com código FUNAI '{payload.codigo_funai}'.",
            )
        if payload.codigo_ibge and await self.tis.get_by_codigo_ibge(payload.codigo_ibge):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Já existe Terra Indígena com código IBGE '{payload.codigo_ibge}'.",
            )

        ti = await self.tis.create(payload)
        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="cadastro",
            tabela_nome="terra_indigena",
            registro_id=ti.id,
            usuario_id=usuario_id,
            dados_novos={
                "nome": ti.nome,
                "codigo_funai": ti.codigo_funai,
                "codigo_ibge": ti.codigo_ibge,
            },
        )
        await self.db.commit()
        recarregada = await self.tis.get_by_id(ti.id)
        assert recarregada is not None
        return TerraIndigenaRead.model_validate(recarregada)

    async def atualizar_terra_indigena(
        self,
        ti_id: uuid.UUID,
        payload: TerraIndigenaUpdate,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> TerraIndigenaRead:
        ti = await self.tis.get_by_id(ti_id)
        if not ti:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Terra Indígena não encontrada.",
            )

        if payload.codigo_funai and payload.codigo_funai != ti.codigo_funai:
            if await self.tis.get_by_codigo_funai(payload.codigo_funai):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Código FUNAI '{payload.codigo_funai}' já está em uso.",
                )
        if payload.codigo_ibge and payload.codigo_ibge != ti.codigo_ibge:
            if await self.tis.get_by_codigo_ibge(payload.codigo_ibge):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Código IBGE '{payload.codigo_ibge}' já está em uso.",
                )

        anteriores = {
            "nome": ti.nome,
            "codigo_funai": ti.codigo_funai,
            "codigo_ibge": ti.codigo_ibge,
            "situacao_fundiaria": ti.situacao_fundiaria,
        }
        await self.tis.update(ti, payload)
        await registrar_auditoria(
            self.db,
            acao="UPDATE",
            schema_nome="cadastro",
            tabela_nome="terra_indigena",
            registro_id=ti.id,
            usuario_id=usuario_id,
            dados_anteriores=anteriores,
            dados_novos={
                "nome": ti.nome,
                "codigo_funai": ti.codigo_funai,
                "codigo_ibge": ti.codigo_ibge,
                "situacao_fundiaria": ti.situacao_fundiaria,
            },
        )
        await self.db.commit()
        recarregada = await self.tis.get_by_id(ti.id)
        assert recarregada is not None
        return TerraIndigenaRead.model_validate(recarregada)

    async def excluir_terra_indigena(
        self,
        ti_id: uuid.UUID,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> None:
        ti = await self.tis.get_by_id(ti_id)
        if not ti:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Terra Indígena não encontrada.",
            )
        await self.tis.soft_delete(ti)
        await registrar_auditoria(
            self.db,
            acao="DELETE",
            schema_nome="cadastro",
            tabela_nome="terra_indigena",
            registro_id=ti.id,
            usuario_id=usuario_id,
            dados_anteriores={"nome": ti.nome, "codigo_funai": ti.codigo_funai},
        )
        await self.db.commit()

    async def listar_aldeias_da_terra_indigena(
        self,
        ti_id: uuid.UUID,
        *,
        pode_ver_coordenadas: bool = False,
    ) -> list[AldeiaRead]:
        ti = await self.tis.get_by_id(ti_id)
        if not ti:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Terra Indígena não encontrada.",
            )
        aldeias = await self.tis.list_aldeias_espacial(ti)
        return [
            _mascarar_aldeia(AldeiaRead.model_validate(a), pode_ver_coordenadas)
            for a in aldeias
        ]

    # -------------------------------------------------------------------------
    # Aldeias / Comunidades Indígenas
    # -------------------------------------------------------------------------

    async def listar_aldeias(
        self,
        *,
        busca: str | None = None,
        codigo_funai: str | None = None,
        codigo_ibge: str | None = None,
        terra_indigena_id: uuid.UUID | None = None,
        municipio_id: uuid.UUID | None = None,
        estado_id: uuid.UUID | None = None,
        pais_id: uuid.UUID | None = None,
        contexto_territorial: str | None = None,
        limit: int = 100,
        offset: int = 0,
        pode_ver_coordenadas: bool = False,
    ) -> list[AldeiaRead]:
        itens = await self.aldeias.list_all(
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
        )
        return [
            _mascarar_aldeia(AldeiaRead.model_validate(a), pode_ver_coordenadas)
            for a in itens
        ]

    async def obter_aldeia(
        self,
        aldeia_id: uuid.UUID,
        *,
        pode_ver_coordenadas: bool = False,
    ) -> AldeiaRead:
        aldeia = await self.aldeias.get_by_id(aldeia_id)
        if not aldeia:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Aldeia não encontrada.",
            )
        return _mascarar_aldeia(AldeiaRead.model_validate(aldeia), pode_ver_coordenadas)

    async def criar_aldeia(
        self,
        payload: AldeiaCreate,
        *,
        usuario_id: uuid.UUID | None = None,
        pode_ver_coordenadas: bool = False,
    ) -> AldeiaRead:
        if payload.codigo_funai and await self.aldeias.get_by_codigo_funai(payload.codigo_funai):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Já existe aldeia com código FUNAI '{payload.codigo_funai}'.",
            )
        if payload.codigo_ibge and await self.aldeias.get_by_codigo_ibge(payload.codigo_ibge):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Já existe aldeia com código IBGE '{payload.codigo_ibge}'.",
            )

        aldeia = await self.aldeias.create(payload)
        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="cadastro",
            tabela_nome="aldeia",
            registro_id=aldeia.id,
            usuario_id=usuario_id,
            dados_novos={
                "nome": aldeia.nome,
                "codigo_funai": aldeia.codigo_funai,
                "codigo_ibge": aldeia.codigo_ibge,
                "contexto_territorial": aldeia.contexto_territorial,
            },
        )
        await self.db.commit()
        recarregada = await self.aldeias.get_by_id(aldeia.id)
        assert recarregada is not None
        return _mascarar_aldeia(AldeiaRead.model_validate(recarregada), pode_ver_coordenadas)

    async def atualizar_aldeia(
        self,
        aldeia_id: uuid.UUID,
        payload: AldeiaUpdate,
        *,
        usuario_id: uuid.UUID | None = None,
        pode_ver_coordenadas: bool = False,
    ) -> AldeiaRead:
        aldeia = await self.aldeias.get_by_id(aldeia_id)
        if not aldeia:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Aldeia não encontrada.",
            )

        if payload.codigo_funai and payload.codigo_funai != aldeia.codigo_funai:
            if await self.aldeias.get_by_codigo_funai(payload.codigo_funai):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Código FUNAI '{payload.codigo_funai}' já está em uso.",
                )
        if payload.codigo_ibge and payload.codigo_ibge != aldeia.codigo_ibge:
            if await self.aldeias.get_by_codigo_ibge(payload.codigo_ibge):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Código IBGE '{payload.codigo_ibge}' já está em uso.",
                )

        anteriores = {
            "nome": aldeia.nome,
            "codigo_funai": aldeia.codigo_funai,
            "codigo_ibge": aldeia.codigo_ibge,
        }
        await self.aldeias.update(aldeia, payload)
        await registrar_auditoria(
            self.db,
            acao="UPDATE",
            schema_nome="cadastro",
            tabela_nome="aldeia",
            registro_id=aldeia.id,
            usuario_id=usuario_id,
            dados_anteriores=anteriores,
            dados_novos={
                "nome": aldeia.nome,
                "codigo_funai": aldeia.codigo_funai,
                "codigo_ibge": aldeia.codigo_ibge,
            },
        )
        await self.db.commit()
        recarregada = await self.aldeias.get_by_id(aldeia.id)
        assert recarregada is not None
        return _mascarar_aldeia(AldeiaRead.model_validate(recarregada), pode_ver_coordenadas)

    async def excluir_aldeia(
        self,
        aldeia_id: uuid.UUID,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> None:
        aldeia = await self.aldeias.get_by_id(aldeia_id)
        if not aldeia:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Aldeia não encontrada.",
            )
        await self.aldeias.soft_delete(aldeia)
        await registrar_auditoria(
            self.db,
            acao="DELETE",
            schema_nome="cadastro",
            tabela_nome="aldeia",
            registro_id=aldeia.id,
            usuario_id=usuario_id,
            dados_anteriores={"nome": aldeia.nome, "codigo_funai": aldeia.codigo_funai},
        )
        await self.db.commit()
