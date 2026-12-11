"""Repositórios assíncronos de Instituições e Fluxo de Migração Indígena."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.cadastro.models import Instituicao, Pessoa, PessoaMigracao
from app.modules.cadastro.schemas import (
    InstituicaoCreate,
    InstituicaoUpdate,
    PessoaMigracaoCreate,
    PessoaMigracaoUpdate,
)


def _limpar_digitos(valor: str | None) -> str | None:
    if valor is None:
        return None
    limpo = "".join(ch for ch in valor if ch.isdigit())
    return limpo or None


class InstituicaoRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _base_query(self):
        return (
            select(Instituicao)
            .options(
                selectinload(Instituicao.municipio),
                selectinload(Instituicao.estado),
                selectinload(Instituicao.pais),
                selectinload(Instituicao.aldeia),
                selectinload(Instituicao.terra_indigena),
            )
            .where(Instituicao.excluido_em.is_(None))
        )

    async def list_all(
        self,
        *,
        busca: str | None = None,
        tipo: str | None = None,
        municipio_id: uuid.UUID | None = None,
        estado_id: uuid.UUID | None = None,
        pais_id: uuid.UUID | None = None,
        aldeia_id: uuid.UUID | None = None,
        terra_indigena_id: uuid.UUID | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Instituicao]:
        stmt = self._base_query()
        if busca:
            termo = f"%{busca.strip()}%"
            stmt = stmt.where(
                or_(
                    func.unaccent(Instituicao.nome).ilike(func.unaccent(termo)),
                    func.coalesce(Instituicao.cnpj, "").ilike(termo),
                    func.coalesce(Instituicao.codigo_inep, "").ilike(termo),
                    func.coalesce(Instituicao.codigo_cnes, "").ilike(termo),
                )
            )
        if tipo:
            stmt = stmt.where(Instituicao.tipo == tipo)
        if municipio_id is not None:
            stmt = stmt.where(Instituicao.municipio_id == municipio_id)
        if estado_id is not None:
            stmt = stmt.where(Instituicao.estado_id == estado_id)
        if pais_id is not None:
            stmt = stmt.where(Instituicao.pais_id == pais_id)
        if aldeia_id is not None:
            stmt = stmt.where(Instituicao.aldeia_id == aldeia_id)
        if terra_indigena_id is not None:
            stmt = stmt.where(Instituicao.terra_indigena_id == terra_indigena_id)

        stmt = stmt.order_by(Instituicao.nome.asc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, instituicao_id: uuid.UUID) -> Instituicao | None:
        stmt = self._base_query().where(Instituicao.id == instituicao_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_cnpj(self, cnpj: str) -> Instituicao | None:
        limpo = _limpar_digitos(cnpj)
        if not limpo:
            return None
        stmt = select(Instituicao).where(
            Instituicao.cnpj == limpo,
            Instituicao.excluido_em.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_codigo_inep(self, codigo_inep: str) -> Instituicao | None:
        stmt = select(Instituicao).where(
            Instituicao.codigo_inep == codigo_inep.strip(),
            Instituicao.excluido_em.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_codigo_cnes(self, codigo_cnes: str) -> Instituicao | None:
        stmt = select(Instituicao).where(
            Instituicao.codigo_cnes == codigo_cnes.strip(),
            Instituicao.excluido_em.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, payload: InstituicaoCreate) -> Instituicao:
        inst = Instituicao(
            tipo=payload.tipo,
            nome=payload.nome.strip(),
            cnpj=_limpar_digitos(payload.cnpj),
            codigo_inep=payload.codigo_inep.strip() if payload.codigo_inep else None,
            codigo_cnes=payload.codigo_cnes.strip() if payload.codigo_cnes else None,
            endereco=payload.endereco.strip() if payload.endereco else None,
            telefone=payload.telefone.strip() if payload.telefone else None,
            email=payload.email.strip().lower() if payload.email else None,
            responsavel=payload.responsavel.strip() if payload.responsavel else None,
            latitude=payload.latitude,
            longitude=payload.longitude,
            coordenada_restrita=payload.coordenada_restrita,
            municipio_id=payload.municipio_id,
            estado_id=payload.estado_id,
            pais_id=payload.pais_id,
            aldeia_id=payload.aldeia_id,
            terra_indigena_id=payload.terra_indigena_id,
            observacoes=payload.observacoes,
        )
        self.db.add(inst)
        await self.db.flush()
        return inst

    async def update(self, inst: Instituicao, payload: InstituicaoUpdate) -> Instituicao:
        dados = payload.model_dump(exclude_unset=True)
        for campo, valor in dados.items():
            if campo == "cnpj":
                valor = _limpar_digitos(valor)
            elif campo == "email" and isinstance(valor, str):
                valor = valor.strip().lower() or None
            elif isinstance(valor, str):
                valor = valor.strip() or None
            setattr(inst, campo, valor)
        await self.db.flush()
        return inst

    async def soft_delete(self, inst: Instituicao) -> None:
        inst.excluido_em = datetime.now(UTC)
        await self.db.flush()


class PessoaMigracaoRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _base_query(self):
        return (
            select(PessoaMigracao)
            .options(
                selectinload(PessoaMigracao.pessoa),
                selectinload(PessoaMigracao.pais_origem),
                selectinload(PessoaMigracao.instituicao_acolhimento),
            )
            .where(PessoaMigracao.excluido_em.is_(None))
        )

    async def list_all(
        self,
        *,
        busca: str | None = None,
        pais_origem_id: uuid.UUID | None = None,
        situacao_migratoria: str | None = None,
        instituicao_acolhimento_id: uuid.UUID | None = None,
        acompanhamento_acnur_oim: bool | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[PessoaMigracao]:
        stmt = self._base_query()
        if busca:
            termo = f"%{busca.strip()}%"
            stmt = stmt.join(PessoaMigracao.pessoa).where(
                or_(
                    func.unaccent(Pessoa.nome_civil).ilike(func.unaccent(termo)),
                    func.unaccent(func.coalesce(Pessoa.nome_indigena, "")).ilike(
                        func.unaccent(termo)
                    ),
                    func.coalesce(PessoaMigracao.documento_numero, "").ilike(termo),
                    func.unaccent(func.coalesce(PessoaMigracao.ponto_entrada, "")).ilike(
                        func.unaccent(termo)
                    ),
                )
            )
        if pais_origem_id is not None:
            stmt = stmt.where(PessoaMigracao.pais_origem_id == pais_origem_id)
        if situacao_migratoria:
            stmt = stmt.where(PessoaMigracao.situacao_migratoria == situacao_migratoria)
        if instituicao_acolhimento_id is not None:
            stmt = stmt.where(
                PessoaMigracao.instituicao_acolhimento_id == instituicao_acolhimento_id
            )
        if acompanhamento_acnur_oim is not None:
            stmt = stmt.where(
                PessoaMigracao.acompanhamento_acnur_oim.is_(acompanhamento_acnur_oim)
            )

        stmt = stmt.order_by(PessoaMigracao.criado_em.desc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, migracao_id: uuid.UUID) -> PessoaMigracao | None:
        stmt = self._base_query().where(PessoaMigracao.id == migracao_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_pessoa_id(self, pessoa_id: uuid.UUID) -> PessoaMigracao | None:
        stmt = self._base_query().where(PessoaMigracao.pessoa_id == pessoa_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def pessoa_existe(self, pessoa_id: uuid.UUID) -> bool:
        stmt = select(Pessoa.id).where(
            Pessoa.id == pessoa_id,
            Pessoa.excluido_em.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def create(self, payload: PessoaMigracaoCreate) -> PessoaMigracao:
        reg = PessoaMigracao(
            pessoa_id=payload.pessoa_id,
            pais_origem_id=payload.pais_origem_id,
            cidade_origem=payload.cidade_origem.strip() if payload.cidade_origem else None,
            data_entrada=payload.data_entrada,
            ponto_entrada=payload.ponto_entrada.strip() if payload.ponto_entrada else None,
            situacao_migratoria=payload.situacao_migratoria,
            documento_tipo=payload.documento_tipo,
            documento_numero=payload.documento_numero.strip() if payload.documento_numero else None,
            documento_validade=payload.documento_validade,
            instituicao_acolhimento_id=payload.instituicao_acolhimento_id,
            data_acolhimento=payload.data_acolhimento,
            acompanhamento_acnur_oim=payload.acompanhamento_acnur_oim,
            observacoes=payload.observacoes,
        )
        self.db.add(reg)
        await self.db.flush()
        return reg

    async def update(
        self,
        reg: PessoaMigracao,
        payload: PessoaMigracaoUpdate,
    ) -> PessoaMigracao:
        dados = payload.model_dump(exclude_unset=True)
        for campo, valor in dados.items():
            if isinstance(valor, str) and campo not in ("situacao_migratoria", "documento_tipo"):
                valor = valor.strip() or None
            setattr(reg, campo, valor)
        await self.db.flush()
        return reg

    async def soft_delete(self, reg: PessoaMigracao) -> None:
        reg.excluido_em = datetime.now(UTC)
        await self.db.flush()
