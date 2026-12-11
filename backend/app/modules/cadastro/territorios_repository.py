"""Repositórios assíncronos de Terras Indígenas e Aldeias (com consulta espacial PostGIS)."""

import uuid
from datetime import UTC, datetime

from geoalchemy2.functions import ST_Contains
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.cadastro.models import (
    Aldeia,
    Estado,
    Etnia,
    Municipio,
    TerraIndigena,
)
from app.modules.cadastro.schemas import (
    AldeiaCreate,
    AldeiaUpdate,
    TerraIndigenaCreate,
    TerraIndigenaUpdate,
)


class TerraIndigenaRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _base_query(self):
        return (
            select(TerraIndigena)
            .options(
                selectinload(TerraIndigena.estados),
                selectinload(TerraIndigena.municipios),
                selectinload(TerraIndigena.etnias),
            )
            .where(TerraIndigena.excluido_em.is_(None))
        )

    async def list_all(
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
    ) -> list[TerraIndigena]:
        stmt = self._base_query()
        if busca:
            termo = f"%{busca.strip()}%"
            stmt = stmt.where(func.unaccent(TerraIndigena.nome).ilike(func.unaccent(termo)))
        if codigo_funai:
            stmt = stmt.where(TerraIndigena.codigo_funai == codigo_funai.strip())
        if codigo_ibge:
            stmt = stmt.where(TerraIndigena.codigo_ibge == codigo_ibge.strip())
        if pais_id is not None:
            stmt = stmt.where(TerraIndigena.pais_id == pais_id)
        if estado_id is not None:
            stmt = stmt.where(TerraIndigena.estados.any(Estado.id == estado_id))
        if municipio_id is not None:
            stmt = stmt.where(TerraIndigena.municipios.any(Municipio.id == municipio_id))
        if situacao_fundiaria:
            stmt = stmt.where(
                func.unaccent(func.coalesce(TerraIndigena.situacao_fundiaria, "")).ilike(
                    func.unaccent(f"%{situacao_fundiaria.strip()}%")
                )
            )
        stmt = stmt.order_by(TerraIndigena.nome.asc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, ti_id: uuid.UUID) -> TerraIndigena | None:
        stmt = self._base_query().where(TerraIndigena.id == ti_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_codigo_funai(self, codigo_funai: str) -> TerraIndigena | None:
        stmt = select(TerraIndigena).where(
            TerraIndigena.codigo_funai == codigo_funai.strip(),
            TerraIndigena.excluido_em.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_codigo_ibge(self, codigo_ibge: str) -> TerraIndigena | None:
        stmt = select(TerraIndigena).where(
            TerraIndigena.codigo_ibge == codigo_ibge.strip(),
            TerraIndigena.excluido_em.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def _carregar_relacoes(
        self,
        *,
        estado_ids: list[uuid.UUID] | None,
        municipio_ids: list[uuid.UUID] | None,
        etnia_ids: list[uuid.UUID] | None,
    ) -> tuple[list[Estado] | None, list[Municipio] | None, list[Etnia] | None]:
        estados = None
        if estado_ids is not None:
            res = await self.db.execute(
                select(Estado).where(Estado.id.in_(estado_ids), Estado.excluido_em.is_(None))
            )
            estados = list(res.scalars().all())

        municipios = None
        if municipio_ids is not None:
            res = await self.db.execute(
                select(Municipio).where(
                    Municipio.id.in_(municipio_ids), Municipio.excluido_em.is_(None)
                )
            )
            municipios = list(res.scalars().all())

        etnias = None
        if etnia_ids is not None:
            res = await self.db.execute(
                select(Etnia).where(Etnia.id.in_(etnia_ids), Etnia.excluido_em.is_(None))
            )
            etnias = list(res.scalars().all())

        return estados, municipios, etnias

    async def create(self, payload: TerraIndigenaCreate) -> TerraIndigena:
        estados, municipios, etnias = await self._carregar_relacoes(
            estado_ids=payload.estado_ids,
            municipio_ids=payload.municipio_ids,
            etnia_ids=payload.etnia_ids,
        )
        ti = TerraIndigena(
            nome=payload.nome.strip(),
            codigo_funai=payload.codigo_funai.strip() if payload.codigo_funai else None,
            codigo_ibge=payload.codigo_ibge.strip() if payload.codigo_ibge else None,
            pais_id=payload.pais_id,
            situacao_fundiaria=payload.situacao_fundiaria,
            modalidade=payload.modalidade,
            area_ha=payload.area_ha,
            cr_funai=payload.cr_funai,
            decreto_homologacao=payload.decreto_homologacao,
            data_homologacao=payload.data_homologacao,
            observacoes=payload.observacoes,
            estados=estados or [],
            municipios=municipios or [],
            etnias=etnias or [],
        )
        self.db.add(ti)
        await self.db.flush()
        return ti

    async def update(self, ti: TerraIndigena, payload: TerraIndigenaUpdate) -> TerraIndigena:
        data = payload.model_dump(exclude_unset=True)
        estado_ids = data.pop("estado_ids", None)
        municipio_ids = data.pop("municipio_ids", None)
        etnia_ids = data.pop("etnia_ids", None)

        for field, value in data.items():
            if isinstance(value, str):
                value = value.strip() or None
            setattr(ti, field, value)

        estados, municipios, etnias = await self._carregar_relacoes(
            estado_ids=estado_ids,
            municipio_ids=municipio_ids,
            etnia_ids=etnia_ids,
        )
        if estados is not None:
            ti.estados = estados
        if municipios is not None:
            ti.municipios = municipios
        if etnias is not None:
            ti.etnias = etnias

        await self.db.flush()
        return ti

    async def soft_delete(self, ti: TerraIndigena) -> None:
        ti.excluido_em = datetime.now(UTC)
        await self.db.flush()

    async def list_aldeias_espacial(self, ti: TerraIndigena) -> list[Aldeia]:
        """Retorna aldeias vinculadas por FK ou contidas no polígono PostGIS da TI."""
        condicoes = [Aldeia.terra_indigena_id == ti.id]
        if ti.poligono is not None:
            condicoes.append(
                (Aldeia.localizacao.is_not(None)) & ST_Contains(ti.poligono, Aldeia.localizacao)
            )
        stmt = (
            select(Aldeia)
            .options(selectinload(Aldeia.etnias))
            .where(Aldeia.excluido_em.is_(None), or_(*condicoes))
            .order_by(Aldeia.nome.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())


class AldeiaRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _base_query(self):
        return (
            select(Aldeia)
            .options(selectinload(Aldeia.etnias))
            .where(Aldeia.excluido_em.is_(None))
        )

    async def list_all(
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
    ) -> list[Aldeia]:
        stmt = self._base_query()
        if busca:
            termo = f"%{busca.strip()}%"
            stmt = stmt.where(func.unaccent(Aldeia.nome).ilike(func.unaccent(termo)))
        if codigo_funai:
            stmt = stmt.where(Aldeia.codigo_funai == codigo_funai.strip())
        if codigo_ibge:
            stmt = stmt.where(Aldeia.codigo_ibge == codigo_ibge.strip())
        if terra_indigena_id is not None:
            stmt = stmt.where(Aldeia.terra_indigena_id == terra_indigena_id)
        if municipio_id is not None:
            stmt = stmt.where(Aldeia.municipio_id == municipio_id)
        if estado_id is not None:
            stmt = stmt.where(Aldeia.estado_id == estado_id)
        if pais_id is not None:
            stmt = stmt.where(Aldeia.pais_id == pais_id)
        if contexto_territorial:
            stmt = stmt.where(Aldeia.contexto_territorial == contexto_territorial)
        stmt = stmt.order_by(Aldeia.nome.asc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, aldeia_id: uuid.UUID) -> Aldeia | None:
        stmt = self._base_query().where(Aldeia.id == aldeia_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_codigo_funai(self, codigo_funai: str) -> Aldeia | None:
        stmt = select(Aldeia).where(
            Aldeia.codigo_funai == codigo_funai.strip(),
            Aldeia.excluido_em.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_codigo_ibge(self, codigo_ibge: str) -> Aldeia | None:
        stmt = select(Aldeia).where(
            Aldeia.codigo_ibge == codigo_ibge.strip(),
            Aldeia.excluido_em.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def _carregar_etnias(self, etnia_ids: list[uuid.UUID]) -> list[Etnia]:
        if not etnia_ids:
            return []
        res = await self.db.execute(
            select(Etnia).where(Etnia.id.in_(etnia_ids), Etnia.excluido_em.is_(None))
        )
        return list(res.scalars().all())

    async def create(self, payload: AldeiaCreate) -> Aldeia:
        etnias = await self._carregar_etnias(payload.etnia_ids)
        aldeia = Aldeia(
            nome=payload.nome.strip(),
            codigo_funai=payload.codigo_funai.strip() if payload.codigo_funai else None,
            codigo_ibge=payload.codigo_ibge.strip() if payload.codigo_ibge else None,
            terra_indigena_id=payload.terra_indigena_id,
            municipio_id=payload.municipio_id,
            estado_id=payload.estado_id,
            pais_id=payload.pais_id,
            latitude=payload.latitude,
            longitude=payload.longitude,
            coordenada_restrita=payload.coordenada_restrita,
            contexto_territorial=payload.contexto_territorial,
            dsei=payload.dsei,
            polo_base=payload.polo_base,
            populacao_estimada=payload.populacao_estimada,
            acesso_internet=payload.acesso_internet,
            observacoes=payload.observacoes,
            etnias=etnias,
        )
        self.db.add(aldeia)
        await self.db.flush()
        return aldeia

    async def update(self, aldeia: Aldeia, payload: AldeiaUpdate) -> Aldeia:
        data = payload.model_dump(exclude_unset=True)
        etnia_ids = data.pop("etnia_ids", None)

        for field, value in data.items():
            if isinstance(value, str):
                value = value.strip() or None
            setattr(aldeia, field, value)

        if etnia_ids is not None:
            aldeia.etnias = await self._carregar_etnias(etnia_ids)

        await self.db.flush()
        return aldeia

    async def soft_delete(self, aldeia: Aldeia) -> None:
        aldeia.excluido_em = datetime.now(UTC)
        await self.db.flush()
