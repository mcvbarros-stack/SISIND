"""Serviços de Instituições e Fluxo de Migração Indígena (regras, LGPD e auditoria)."""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import registrar_auditoria
from app.modules.cadastro.instituicoes_migracao_repository import (
    InstituicaoRepository,
    PessoaMigracaoRepository,
)
from app.modules.cadastro.schemas import (
    InstituicaoCreate,
    InstituicaoRead,
    InstituicaoUpdate,
    PessoaMigracaoCreate,
    PessoaMigracaoRead,
    PessoaMigracaoUpdate,
)


def _mascarar_instituicao(
    instituicao: InstituicaoRead,
    pode_ver_coordenadas: bool,
) -> InstituicaoRead:
    if not pode_ver_coordenadas and instituicao.coordenada_restrita:
        instituicao.latitude = None
        instituicao.longitude = None
    return instituicao


class InstituicoesMigracaoService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.instituicoes = InstituicaoRepository(db)
        self.migracoes = PessoaMigracaoRepository(db)

    # -------------------------------------------------------------------------
    # Instituições (Escolas, UBS, DSEI, Polos Base, ONGs, Abrigos)
    # -------------------------------------------------------------------------

    async def listar_instituicoes(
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
        pode_ver_coordenadas: bool = False,
    ) -> list[InstituicaoRead]:
        itens = await self.instituicoes.list_all(
            busca=busca,
            tipo=tipo,
            municipio_id=municipio_id,
            estado_id=estado_id,
            pais_id=pais_id,
            aldeia_id=aldeia_id,
            terra_indigena_id=terra_indigena_id,
            limit=limit,
            offset=offset,
        )
        return [
            _mascarar_instituicao(InstituicaoRead.model_validate(item), pode_ver_coordenadas)
            for item in itens
        ]

    async def obter_instituicao(
        self,
        instituicao_id: uuid.UUID,
        *,
        pode_ver_coordenadas: bool = False,
    ) -> InstituicaoRead:
        inst = await self.instituicoes.get_by_id(instituicao_id)
        if not inst:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Instituição não encontrada.",
            )
        return _mascarar_instituicao(InstituicaoRead.model_validate(inst), pode_ver_coordenadas)

    async def criar_instituicao(
        self,
        payload: InstituicaoCreate,
        *,
        usuario_id: uuid.UUID | None = None,
        pode_ver_coordenadas: bool = False,
    ) -> InstituicaoRead:
        if payload.cnpj and await self.instituicoes.get_by_cnpj(payload.cnpj):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Já existe instituição cadastrada com o CNPJ '{payload.cnpj}'.",
            )
        if payload.codigo_inep and await self.instituicoes.get_by_codigo_inep(payload.codigo_inep):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Já existe instituição cadastrada com o código INEP '{payload.codigo_inep}'.",
            )
        if payload.codigo_cnes and await self.instituicoes.get_by_codigo_cnes(payload.codigo_cnes):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Já existe instituição cadastrada com o código CNES '{payload.codigo_cnes}'.",
            )

        inst = await self.instituicoes.create(payload)
        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="cadastro",
            tabela_nome="instituicao",
            registro_id=inst.id,
            usuario_id=usuario_id,
            dados_novos={
                "tipo": inst.tipo,
                "nome": inst.nome,
                "cnpj": inst.cnpj,
                "codigo_inep": inst.codigo_inep,
                "codigo_cnes": inst.codigo_cnes,
            },
        )
        await self.db.commit()
        recarregada = await self.instituicoes.get_by_id(inst.id)
        assert recarregada is not None
        return _mascarar_instituicao(
            InstituicaoRead.model_validate(recarregada),
            pode_ver_coordenadas,
        )

    async def atualizar_instituicao(
        self,
        instituicao_id: uuid.UUID,
        payload: InstituicaoUpdate,
        *,
        usuario_id: uuid.UUID | None = None,
        pode_ver_coordenadas: bool = False,
    ) -> InstituicaoRead:
        inst = await self.instituicoes.get_by_id(instituicao_id)
        if not inst:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Instituição não encontrada.",
            )

        if payload.cnpj:
            existente = await self.instituicoes.get_by_cnpj(payload.cnpj)
            if existente and existente.id != inst.id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"CNPJ '{payload.cnpj}' já está em uso por outra instituição.",
                )
        if payload.codigo_inep and payload.codigo_inep != inst.codigo_inep:
            if await self.instituicoes.get_by_codigo_inep(payload.codigo_inep):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Código INEP '{payload.codigo_inep}' já está em uso.",
                )
        if payload.codigo_cnes and payload.codigo_cnes != inst.codigo_cnes:
            if await self.instituicoes.get_by_codigo_cnes(payload.codigo_cnes):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Código CNES '{payload.codigo_cnes}' já está em uso.",
                )

        anteriores = {
            "tipo": inst.tipo,
            "nome": inst.nome,
            "cnpj": inst.cnpj,
            "codigo_inep": inst.codigo_inep,
            "codigo_cnes": inst.codigo_cnes,
        }
        await self.instituicoes.update(inst, payload)
        await registrar_auditoria(
            self.db,
            acao="UPDATE",
            schema_nome="cadastro",
            tabela_nome="instituicao",
            registro_id=inst.id,
            usuario_id=usuario_id,
            dados_anteriores=anteriores,
            dados_novos={
                "tipo": inst.tipo,
                "nome": inst.nome,
                "cnpj": inst.cnpj,
                "codigo_inep": inst.codigo_inep,
                "codigo_cnes": inst.codigo_cnes,
            },
        )
        await self.db.commit()
        recarregada = await self.instituicoes.get_by_id(inst.id)
        assert recarregada is not None
        return _mascarar_instituicao(
            InstituicaoRead.model_validate(recarregada),
            pode_ver_coordenadas,
        )

    async def excluir_instituicao(
        self,
        instituicao_id: uuid.UUID,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> None:
        inst = await self.instituicoes.get_by_id(instituicao_id)
        if not inst:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Instituição não encontrada.",
            )
        await self.instituicoes.soft_delete(inst)
        await registrar_auditoria(
            self.db,
            acao="DELETE",
            schema_nome="cadastro",
            tabela_nome="instituicao",
            registro_id=inst.id,
            usuario_id=usuario_id,
            dados_anteriores={"tipo": inst.tipo, "nome": inst.nome},
        )
        await self.db.commit()

    # -------------------------------------------------------------------------
    # Fluxo de Migração Indígena (Warao, Pemón, Aimara, Quechua etc.)
    # -------------------------------------------------------------------------

    async def listar_migracoes(
        self,
        *,
        busca: str | None = None,
        pais_origem_id: uuid.UUID | None = None,
        situacao_migratoria: str | None = None,
        instituicao_acolhimento_id: uuid.UUID | None = None,
        acompanhamento_acnur_oim: bool | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[PessoaMigracaoRead]:
        itens = await self.migracoes.list_all(
            busca=busca,
            pais_origem_id=pais_origem_id,
            situacao_migratoria=situacao_migratoria,
            instituicao_acolhimento_id=instituicao_acolhimento_id,
            acompanhamento_acnur_oim=acompanhamento_acnur_oim,
            limit=limit,
            offset=offset,
        )
        return [PessoaMigracaoRead.model_validate(item) for item in itens]

    async def obter_migracao(
        self,
        migracao_id: uuid.UUID,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> PessoaMigracaoRead:
        reg = await self.migracoes.get_by_id(migracao_id)
        if not reg:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Registro de migração não encontrado.",
            )
        await registrar_auditoria(
            self.db,
            acao="READ",
            schema_nome="cadastro",
            tabela_nome="pessoa_migracao",
            registro_id=reg.id,
            usuario_id=usuario_id,
        )
        await self.db.commit()
        return PessoaMigracaoRead.model_validate(reg)

    async def obter_migracao_por_pessoa(
        self,
        pessoa_id: uuid.UUID,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> PessoaMigracaoRead:
        reg = await self.migracoes.get_by_pessoa_id(pessoa_id)
        if not reg:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Esta pessoa não possui registro de migração cadastrado.",
            )
        await registrar_auditoria(
            self.db,
            acao="READ",
            schema_nome="cadastro",
            tabela_nome="pessoa_migracao",
            registro_id=reg.id,
            usuario_id=usuario_id,
        )
        await self.db.commit()
        return PessoaMigracaoRead.model_validate(reg)

    async def criar_migracao(
        self,
        payload: PessoaMigracaoCreate,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> PessoaMigracaoRead:
        if not await self.migracoes.pessoa_existe(payload.pessoa_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pessoa informada não foi encontrada.",
            )
        if await self.migracoes.get_by_pessoa_id(payload.pessoa_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Já existe um registro de migração ativo para esta pessoa.",
            )

        reg = await self.migracoes.create(payload)
        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="cadastro",
            tabela_nome="pessoa_migracao",
            registro_id=reg.id,
            usuario_id=usuario_id,
            dados_novos={
                "pessoa_id": str(reg.pessoa_id),
                "pais_origem_id": str(reg.pais_origem_id),
                "situacao_migratoria": reg.situacao_migratoria,
                "documento_tipo": reg.documento_tipo,
            },
        )
        await self.db.commit()
        recarregado = await self.migracoes.get_by_id(reg.id)
        assert recarregado is not None
        return PessoaMigracaoRead.model_validate(recarregado)

    async def atualizar_migracao(
        self,
        migracao_id: uuid.UUID,
        payload: PessoaMigracaoUpdate,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> PessoaMigracaoRead:
        reg = await self.migracoes.get_by_id(migracao_id)
        if not reg:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Registro de migração não encontrado.",
            )

        anteriores = {
            "situacao_migratoria": reg.situacao_migratoria,
            "documento_tipo": reg.documento_tipo,
            "instituicao_acolhimento_id": (
                str(reg.instituicao_acolhimento_id) if reg.instituicao_acolhimento_id else None
            ),
        }
        await self.migracoes.update(reg, payload)
        await registrar_auditoria(
            self.db,
            acao="UPDATE",
            schema_nome="cadastro",
            tabela_nome="pessoa_migracao",
            registro_id=reg.id,
            usuario_id=usuario_id,
            dados_anteriores=anteriores,
            dados_novos={
                "situacao_migratoria": reg.situacao_migratoria,
                "documento_tipo": reg.documento_tipo,
                "instituicao_acolhimento_id": (
                    str(reg.instituicao_acolhimento_id) if reg.instituicao_acolhimento_id else None
                ),
            },
        )
        await self.db.commit()
        recarregado = await self.migracoes.get_by_id(reg.id)
        assert recarregado is not None
        return PessoaMigracaoRead.model_validate(recarregado)

    async def excluir_migracao(
        self,
        migracao_id: uuid.UUID,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> None:
        reg = await self.migracoes.get_by_id(migracao_id)
        if not reg:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Registro de migração não encontrado.",
            )
        await self.migracoes.soft_delete(reg)
        await registrar_auditoria(
            self.db,
            acao="DELETE",
            schema_nome="cadastro",
            tabela_nome="pessoa_migracao",
            registro_id=reg.id,
            usuario_id=usuario_id,
            dados_anteriores={"pessoa_id": str(reg.pessoa_id)},
        )
        await self.db.commit()
