"""Repositórios assíncronos do módulo Cadastro (com exclusão lógica e busca tolerante)."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.cadastro.models import (
    Endereco,
    Estado,
    EstadoCivil,
    Etnia,
    Municipio,
    Pais,
    Pessoa,
    PessoaDadosIndigenas,
)
from app.modules.cadastro.schemas import PessoaCreate


class EstadoCivilRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_all(self) -> list[EstadoCivil]:
        stmt = (
            select(EstadoCivil)
            .where(EstadoCivil.excluido_em.is_(None))
            .order_by(EstadoCivil.nome.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())


class PaisRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_all(self, *, limit: int = 100, offset: int = 0) -> list[Pais]:
        stmt = (
            select(Pais)
            .where(Pais.excluido_em.is_(None))
            .order_by(Pais.nome.asc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, pais_id: uuid.UUID) -> Pais | None:
        stmt = select(Pais).where(Pais.id == pais_id, Pais.excluido_em.is_(None))
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_iso(self, codigo_iso: str) -> Pais | None:
        stmt = select(Pais).where(
            func.upper(Pais.codigo_iso) == codigo_iso.upper(),
            Pais.excluido_em.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self,
        *,
        codigo_iso: str,
        nome: str,
        sigla2: str | None = None,
        nome_en: str | None = None,
    ) -> Pais:
        pais = Pais(
            codigo_iso=codigo_iso.upper().strip(),
            sigla2=sigla2.upper().strip() if sigla2 else None,
            nome=nome.strip(),
            nome_en=nome_en.strip() if nome_en else None,
        )
        self.db.add(pais)
        await self.db.flush()
        return pais

    async def soft_delete(self, pais: Pais) -> None:
        pais.excluido_em = datetime.now(UTC)
        await self.db.flush()


class EstadoRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_all(
        self,
        *,
        pais_id: uuid.UUID | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Estado]:
        stmt = select(Estado).where(Estado.excluido_em.is_(None))
        if pais_id is not None:
            stmt = stmt.where(Estado.pais_id == pais_id)
        stmt = stmt.order_by(Estado.nome.asc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create(
        self,
        *,
        pais_id: uuid.UUID,
        sigla: str,
        nome: str,
        codigo_ibge: str | None = None,
    ) -> Estado:
        estado = Estado(
            pais_id=pais_id,
            sigla=sigla.upper().strip(),
            nome=nome.strip(),
            codigo_ibge=codigo_ibge,
        )
        self.db.add(estado)
        await self.db.flush()
        return estado


class MunicipioRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_all(
        self,
        *,
        estado_id: uuid.UUID | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Municipio]:
        stmt = select(Municipio).where(Municipio.excluido_em.is_(None))
        if estado_id is not None:
            stmt = stmt.where(Municipio.estado_id == estado_id)
        stmt = stmt.order_by(Municipio.nome.asc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create(
        self,
        *,
        estado_id: uuid.UUID,
        nome: str,
        codigo_ibge: str | None = None,
    ) -> Municipio:
        municipio = Municipio(
            estado_id=estado_id,
            nome=nome.strip(),
            codigo_ibge=codigo_ibge,
        )
        self.db.add(municipio)
        await self.db.flush()
        return municipio


class EtniaRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_all(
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
        stmt = select(Etnia).where(Etnia.excluido_em.is_(None))
        if busca:
            termo = f"%{busca.strip()}%"
            stmt = stmt.where(func.unaccent(Etnia.nome).ilike(func.unaccent(termo)))
        if codigo_funai:
            stmt = stmt.where(Etnia.codigo_funai == codigo_funai.strip())
        if codigo_ibge:
            stmt = stmt.where(Etnia.codigo_ibge == codigo_ibge.strip())
        if tronco_linguistico:
            stmt = stmt.where(
                func.unaccent(func.coalesce(Etnia.tronco_linguistico, "")).ilike(
                    func.unaccent(f"%{tronco_linguistico.strip()}%")
                )
            )
        if familia_linguistica:
            stmt = stmt.where(
                func.unaccent(func.coalesce(Etnia.familia_linguistica, "")).ilike(
                    func.unaccent(f"%{familia_linguistica.strip()}%")
                )
            )
        stmt = stmt.order_by(Etnia.nome.asc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, etnia_id: uuid.UUID) -> Etnia | None:
        stmt = select(Etnia).where(Etnia.id == etnia_id, Etnia.excluido_em.is_(None))
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_nome(self, nome: str) -> Etnia | None:
        stmt = select(Etnia).where(
            func.lower(Etnia.nome) == nome.strip().lower(),
            Etnia.excluido_em.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self,
        *,
        nome: str,
        grafias_alternativas: list[str],
        codigo_funai: str | None = None,
        codigo_ibge: str | None = None,
        sequencial_ibge: str | None = None,
        agrupamento_ibge: str | None = None,
        tronco_linguistico: str | None = None,
        familia_linguistica: str | None = None,
        observacoes: str | None = None,
    ) -> Etnia:
        etnia = Etnia(
            codigo_funai=codigo_funai.strip() if codigo_funai else None,
            codigo_ibge=codigo_ibge.strip() if codigo_ibge else None,
            sequencial_ibge=sequencial_ibge.strip() if sequencial_ibge else None,
            agrupamento_ibge=agrupamento_ibge.strip() if agrupamento_ibge else None,
            nome=nome.strip(),
            grafias_alternativas=grafias_alternativas,
            tronco_linguistico=tronco_linguistico.strip() if tronco_linguistico else None,
            familia_linguistica=familia_linguistica.strip() if familia_linguistica else None,
            observacoes=observacoes,
        )
        self.db.add(etnia)
        await self.db.flush()
        return etnia

    async def update(self, etnia: Etnia, data: dict) -> Etnia:
        for field, value in data.items():
            if isinstance(value, str):
                value = value.strip() or None
            setattr(etnia, field, value)
        await self.db.flush()
        return etnia

    async def soft_delete(self, etnia: Etnia) -> None:
        etnia.excluido_em = datetime.now(UTC)
        await self.db.flush()


class PessoaRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_all(
        self,
        *,
        busca: str | None = None,
        raca_cor: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Pessoa]:
        stmt = (
            select(Pessoa)
            .options(
                selectinload(Pessoa.enderecos),
                selectinload(Pessoa.dados_indigenas),
            )
            .where(Pessoa.excluido_em.is_(None))
        )
        if busca:
            termo = f"%{busca.strip()}%"
            stmt = stmt.where(
                or_(
                    func.unaccent(Pessoa.nome_civil).ilike(func.unaccent(termo)),
                    func.unaccent(func.coalesce(Pessoa.nome_indigena, "")).ilike(
                        func.unaccent(termo)
                    ),
                )
            )
        if raca_cor:
            stmt = stmt.where(Pessoa.raca_cor == raca_cor)
        stmt = stmt.order_by(Pessoa.nome_civil.asc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, pessoa_id: uuid.UUID) -> Pessoa | None:
        stmt = (
            select(Pessoa)
            .options(
                selectinload(Pessoa.enderecos),
                selectinload(Pessoa.dados_indigenas),
            )
            .where(Pessoa.id == pessoa_id, Pessoa.excluido_em.is_(None))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_cpf(self, cpf: str) -> Pessoa | None:
        stmt = select(Pessoa).where(Pessoa.cpf == cpf, Pessoa.excluido_em.is_(None))
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, payload: PessoaCreate) -> Pessoa:
        pessoa = Pessoa(
            nome_civil=payload.nome_civil.strip(),
            nome_indigena=payload.nome_indigena.strip() if payload.nome_indigena else None,
            nome_social=payload.nome_social.strip() if payload.nome_social else None,
            cpf=payload.cpf,
            email=payload.email.strip().lower() if payload.email else None,
            estado_civil_id=payload.estado_civil_id,
            data_nascimento=payload.data_nascimento,
            sexo=payload.sexo,
            naturalidade=payload.naturalidade,
            nacionalidade=payload.nacionalidade,
            raca_cor=payload.raca_cor,
            tipo_sanguineo=payload.tipo_sanguineo,
            nome_mae=payload.nome_mae,
            nome_pai=payload.nome_pai,
            base_legal_lgpd=payload.base_legal_lgpd,
            consentimento_registrado=payload.consentimento_registrado,
        )
        self.db.add(pessoa)
        await self.db.flush()

        for end in payload.enderecos:
            self.db.add(
                Endereco(
                    pessoa_id=pessoa.id,
                    logradouro=end.logradouro,
                    numero=end.numero,
                    complemento=end.complemento,
                    bairro=end.bairro,
                    cep=end.cep,
                    municipio_id=end.municipio_id,
                    estado_id=end.estado_id,
                    pais_id=end.pais_id,
                    ponto_referencia=end.ponto_referencia,
                    telefone=end.telefone,
                    principal=end.principal,
                    correspondencia=end.correspondencia,
                    latitude=end.latitude,
                    longitude=end.longitude,
                    coordenada_restrita=end.coordenada_restrita,
                )
            )

        if payload.dados_indigenas is not None:
            di = payload.dados_indigenas
            self.db.add(
                PessoaDadosIndigenas(
                    pessoa_id=pessoa.id,
                    etnia_id=di.etnia_id,
                    etnia_nome_informado=di.etnia_nome_informado,
                    terra_indigena_id=di.terra_indigena_id,
                    terra_indigena_nome_informado=di.terra_indigena_nome_informado,
                    aldeia_id=di.aldeia_id,
                    aldeia_nome_informado=di.aldeia_nome_informado,
                    municipio_id=di.municipio_id,
                    estado_id=di.estado_id,
                    pais_id=di.pais_id,
                    latitude=di.latitude,
                    longitude=di.longitude,
                    coordenada_restrita=di.coordenada_restrita,
                    observacoes=di.observacoes,
                )
            )

        await self.db.flush()
        return pessoa
