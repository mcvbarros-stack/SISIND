"""Repositórios avançados de Pessoas: busca fuzzy, edição, duplicidade e histórico."""

import uuid
from datetime import UTC, date, datetime

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.cadastro.models import (
    Endereco,
    Etnia,
    Pessoa,
    PessoaDadosIndigenas,
    PessoaResidenciaHistorico,
)
from app.modules.cadastro.schemas import (
    PessoaUpdate,
    ResidenciaHistoricoCreate,
    ResidenciaHistoricoUpdate,
)


def _limpar_digitos(valor: str | None) -> str | None:
    if not valor:
        return None
    limpo = "".join(ch for ch in valor if ch.isdigit())
    return limpo or None


class PessoaAvancadoRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _base_pessoa_query(self):
        return (
            select(Pessoa)
            .options(
                selectinload(Pessoa.enderecos),
                selectinload(Pessoa.dados_indigenas),
            )
            .where(Pessoa.excluido_em.is_(None))
        )

    async def list_pessoas_filtradas(
        self,
        *,
        busca: str | None = None,
        raca_cor: str | None = None,
        etnia_id: uuid.UUID | None = None,
        aldeia_id: uuid.UUID | None = None,
        terra_indigena_id: uuid.UUID | None = None,
        data_nascimento: date | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Pessoa]:
        """Busca pessoas com tolerância a acentos e grafia (pg_trgm + unaccent)."""
        stmt = self._base_pessoa_query()

        if busca and busca.strip():
            raw = busca.strip()
            termo = f"%{raw}%"
            digitos = _limpar_digitos(raw)
            condicoes = [
                func.unaccent(Pessoa.nome_civil).ilike(func.unaccent(termo)),
                func.unaccent(func.coalesce(Pessoa.nome_indigena, "")).ilike(func.unaccent(termo)),
                func.unaccent(func.coalesce(Pessoa.nome_social, "")).ilike(func.unaccent(termo)),
                func.unaccent(func.coalesce(Pessoa.nome_mae, "")).ilike(func.unaccent(termo)),
                func.similarity(func.unaccent(Pessoa.nome_civil), func.unaccent(raw)) >= 0.3,
                func.similarity(
                    func.unaccent(func.coalesce(Pessoa.nome_indigena, "")),
                    func.unaccent(raw),
                )
                >= 0.3,
            ]
            if digitos and len(digitos) >= 3:
                condicoes.append(func.coalesce(Pessoa.cpf, "").ilike(f"%{digitos}%"))
            stmt = stmt.where(or_(*condicoes))

        if raca_cor:
            stmt = stmt.where(Pessoa.raca_cor == raca_cor)
        if data_nascimento is not None:
            stmt = stmt.where(Pessoa.data_nascimento == data_nascimento)
        if etnia_id is not None:
            stmt = stmt.where(
                Pessoa.dados_indigenas.has(
                    (PessoaDadosIndigenas.etnia_id == etnia_id)
                    & (PessoaDadosIndigenas.excluido_em.is_(None))
                )
            )
        if terra_indigena_id is not None:
            stmt = stmt.where(
                Pessoa.dados_indigenas.has(
                    (PessoaDadosIndigenas.terra_indigena_id == terra_indigena_id)
                    & (PessoaDadosIndigenas.excluido_em.is_(None))
                )
            )
        if aldeia_id is not None:
            stmt = stmt.where(
                or_(
                    Pessoa.aldeia_atual_id == aldeia_id,
                    Pessoa.dados_indigenas.has(
                        (PessoaDadosIndigenas.aldeia_id == aldeia_id)
                        & (PessoaDadosIndigenas.excluido_em.is_(None))
                    ),
                )
            )

        stmt = stmt.order_by(Pessoa.nome_civil.asc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, pessoa_id: uuid.UUID) -> Pessoa | None:
        stmt = self._base_pessoa_query().where(Pessoa.id == pessoa_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_cpf(self, cpf: str) -> Pessoa | None:
        stmt = select(Pessoa).where(Pessoa.cpf == cpf, Pessoa.excluido_em.is_(None))
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def buscar_candidatos_duplicidade(
        self,
        *,
        nome_civil: str,
        nome_indigena: str | None = None,
        data_nascimento: date | None = None,
        nome_mae: str | None = None,
        cpf: str | None = None,
        ignorar_pessoa_id: uuid.UUID | None = None,
        limit: int = 20,
    ) -> list[Pessoa]:
        """Seleciona potenciais duplicatas por CPF, nascimento, nome ou mãe (pg_trgm)."""
        filtros = []
        cpf_limpo = _limpar_digitos(cpf)
        if cpf_limpo:
            filtros.append(Pessoa.cpf == cpf_limpo)

        nome_clean = nome_civil.strip()
        if nome_clean:
            filtros.append(
                func.similarity(func.unaccent(Pessoa.nome_civil), func.unaccent(nome_clean)) >= 0.45
            )
            filtros.append(func.unaccent(Pessoa.nome_civil).ilike(func.unaccent(f"%{nome_clean}%")))
        if nome_indigena and nome_indigena.strip():
            ni = nome_indigena.strip()
            filtros.append(
                func.similarity(
                    func.unaccent(func.coalesce(Pessoa.nome_indigena, "")),
                    func.unaccent(ni),
                )
                >= 0.5
            )
        if data_nascimento is not None:
            filtros.append(Pessoa.data_nascimento == data_nascimento)
        if nome_mae and nome_mae.strip():
            mae = nome_mae.strip()
            filtros.append(
                func.similarity(
                    func.unaccent(func.coalesce(Pessoa.nome_mae, "")),
                    func.unaccent(mae),
                )
                >= 0.55
            )

        if not filtros:
            return []

        stmt = select(Pessoa).where(Pessoa.excluido_em.is_(None), or_(*filtros))
        if ignorar_pessoa_id is not None:
            stmt = stmt.where(Pessoa.id != ignorar_pessoa_id)
        stmt = stmt.limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def update_pessoa(self, pessoa: Pessoa, payload: PessoaUpdate) -> Pessoa:
        dados = payload.model_dump(exclude_unset=True, exclude={"enderecos", "dados_indigenas"})
        for campo, valor in dados.items():
            if campo == "email" and isinstance(valor, str):
                valor = valor.strip().lower() or None
            elif campo == "cpf" and isinstance(valor, str):
                valor = _limpar_digitos(valor)
            elif isinstance(valor, str) and campo not in ("raca_cor", "tipo_sanguineo"):
                valor = valor.strip() or None
            setattr(pessoa, campo, valor)

        if "enderecos" in payload.model_fields_set and payload.enderecos is not None:
            agora = datetime.now(UTC)
            for end_atual in pessoa.enderecos:
                if end_atual.excluido_em is None:
                    end_atual.excluido_em = agora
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

        if "dados_indigenas" in payload.model_fields_set:
            if payload.dados_indigenas is None:
                if pessoa.dados_indigenas and pessoa.dados_indigenas.excluido_em is None:
                    pessoa.dados_indigenas.excluido_em = datetime.now(UTC)
            else:
                di = payload.dados_indigenas
                if pessoa.dados_indigenas is not None:
                    pdi = pessoa.dados_indigenas
                    pdi.excluido_em = None
                    pdi.etnia_id = di.etnia_id
                    pdi.etnia_nome_informado = di.etnia_nome_informado
                    pdi.terra_indigena_id = di.terra_indigena_id
                    pdi.terra_indigena_nome_informado = di.terra_indigena_nome_informado
                    pdi.aldeia_id = di.aldeia_id
                    pdi.aldeia_nome_informado = di.aldeia_nome_informado
                    pdi.municipio_id = di.municipio_id
                    pdi.estado_id = di.estado_id
                    pdi.pais_id = di.pais_id
                    pdi.latitude = di.latitude
                    pdi.longitude = di.longitude
                    pdi.coordenada_restrita = di.coordenada_restrita
                    pdi.observacoes = di.observacoes
                else:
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
        elif pessoa.raca_cor != "INDIGENA" and pessoa.dados_indigenas is not None:
            if pessoa.dados_indigenas.excluido_em is None:
                pessoa.dados_indigenas.excluido_em = datetime.now(UTC)

        await self.db.flush()
        return pessoa

    async def soft_delete_pessoa(self, pessoa: Pessoa) -> None:
        agora = datetime.now(UTC)
        pessoa.excluido_em = agora
        if pessoa.dados_indigenas and pessoa.dados_indigenas.excluido_em is None:
            pessoa.dados_indigenas.excluido_em = agora
        for end in pessoa.enderecos:
            if end.excluido_em is None:
                end.excluido_em = agora
        await self.db.flush()

    async def buscar_etnia_por_nome(self, nome: str) -> Etnia | None:
        termo = nome.strip()
        if not termo:
            return None
        stmt = (
            select(Etnia)
            .where(
                Etnia.excluido_em.is_(None),
                func.unaccent(func.lower(Etnia.nome)) == func.unaccent(func.lower(termo)),
            )
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()


class ResidenciaHistoricoRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _base_query(self):
        return (
            select(PessoaResidenciaHistorico)
            .options(
                selectinload(PessoaResidenciaHistorico.aldeia),
                selectinload(PessoaResidenciaHistorico.municipio),
            )
            .where(PessoaResidenciaHistorico.excluido_em.is_(None))
        )

    async def list_by_pessoa(self, pessoa_id: uuid.UUID) -> list[PessoaResidenciaHistorico]:
        stmt = (
            self._base_query()
            .where(PessoaResidenciaHistorico.pessoa_id == pessoa_id)
            .order_by(
                PessoaResidenciaHistorico.data_inicio.desc(),
                PessoaResidenciaHistorico.criado_em.desc(),
            )
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(
        self,
        pessoa_id: uuid.UUID,
        historico_id: uuid.UUID,
    ) -> PessoaResidenciaHistorico | None:
        stmt = self._base_query().where(
            PessoaResidenciaHistorico.pessoa_id == pessoa_id,
            PessoaResidenciaHistorico.id == historico_id,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def encerrar_residencias_abertas(self, pessoa_id: uuid.UUID, data_fim: date) -> None:
        stmt = select(PessoaResidenciaHistorico).where(
            PessoaResidenciaHistorico.pessoa_id == pessoa_id,
            PessoaResidenciaHistorico.excluido_em.is_(None),
            PessoaResidenciaHistorico.data_fim.is_(None),
        )
        result = await self.db.execute(stmt)
        for aberto in result.scalars().all():
            aberto.data_fim = max(data_fim, aberto.data_inicio)
        await self.db.flush()

    async def create(
        self,
        pessoa_id: uuid.UUID,
        payload: ResidenciaHistoricoCreate,
    ) -> PessoaResidenciaHistorico:
        reg = PessoaResidenciaHistorico(
            pessoa_id=pessoa_id,
            aldeia_id=payload.aldeia_id,
            municipio_id=payload.municipio_id,
            data_inicio=payload.data_inicio,
            data_fim=payload.data_fim,
            observacoes=payload.observacoes.strip() if payload.observacoes else None,
        )
        self.db.add(reg)
        await self.db.flush()
        return reg

    async def update(
        self,
        reg: PessoaResidenciaHistorico,
        payload: ResidenciaHistoricoUpdate,
    ) -> PessoaResidenciaHistorico:
        dados = payload.model_dump(exclude_unset=True)
        for campo, valor in dados.items():
            if isinstance(valor, str):
                valor = valor.strip() or None
            setattr(reg, campo, valor)
        await self.db.flush()
        return reg

    async def soft_delete(self, reg: PessoaResidenciaHistorico) -> None:
        reg.excluido_em = datetime.now(UTC)
        await self.db.flush()
