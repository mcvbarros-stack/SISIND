"""Serviço de Gestão de Usuários, Perfis, Permissões (RBAC) e Auditoria."""

import uuid
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import Auditoria, registrar_auditoria
from app.core.auth_schemas import (
    PERMISSOES_CATALOGO,
    PERMISSOES_PADRAO_POR_PERFIL,
    AuditoriaRead,
    CatalogoPerfisRead,
    PermissaoCatalogoRead,
    UsuarioCreate,
    UsuarioRead,
    UsuarioUpdate,
)
from app.core.models import Usuario
from app.core.security import gerar_hash_senha, verificar_senha


def validar_nao_autobloqueio_admin(
    *,
    alvo_id: uuid.UUID,
    admin_id: uuid.UUID | None,
    novo_ativo: bool,
    novo_perfil: str,
    novas_permissoes: list[str],
) -> None:
    """Impede que o administrador ativo remova o próprio acesso administrativo ou se desative."""
    if admin_id is None or alvo_id != admin_id:
        return
    if not novo_ativo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não é permitido desativar ou excluir o próprio usuário administrador.",
        )
    if novo_perfil != "admin" and "admin:users" not in novas_permissoes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não é permitido remover a própria permissão administrativa ('admin:users').",
        )


class UsuariosAdminService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    @staticmethod
    def obter_catalogo_perfis() -> CatalogoPerfisRead:
        return CatalogoPerfisRead(
            perfis=list(PERMISSOES_PADRAO_POR_PERFIL.keys()),
            permissoes_padrao_por_perfil=PERMISSOES_PADRAO_POR_PERFIL,
            permissoes_catalogo=[PermissaoCatalogoRead(**item) for item in PERMISSOES_CATALOGO],
        )

    async def listar_usuarios(
        self,
        *,
        busca: str | None = None,
        perfil: str | None = None,
        ativo: bool | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[UsuarioRead]:
        stmt = select(Usuario).where(Usuario.excluido_em.is_(None))
        if busca and busca.strip():
            termo = f"%{busca.strip()}%"
            stmt = stmt.where(
                or_(
                    func.unaccent(Usuario.nome).ilike(func.unaccent(termo)),
                    func.lower(Usuario.email).ilike(termo.lower()),
                )
            )
        if perfil:
            stmt = stmt.where(Usuario.perfil == perfil)
        if ativo is not None:
            stmt = stmt.where(Usuario.ativo.is_(ativo))

        stmt = stmt.order_by(Usuario.nome.asc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return [UsuarioRead.model_validate(u) for u in result.scalars().all()]

    async def _obter_orm(self, usuario_id: uuid.UUID) -> Usuario:
        stmt = select(Usuario).where(
            Usuario.id == usuario_id,
            Usuario.excluido_em.is_(None),
        )
        result = await self.db.execute(stmt)
        usuario = result.scalar_one_or_none()
        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuário não encontrado.",
            )
        return usuario

    async def obter_usuario(self, usuario_id: uuid.UUID) -> UsuarioRead:
        usuario = await self._obter_orm(usuario_id)
        return UsuarioRead.model_validate(usuario)

    async def criar_usuario(
        self,
        payload: UsuarioCreate,
        *,
        admin_id: uuid.UUID | None = None,
        ip_origem: str | None = None,
    ) -> UsuarioRead:
        email_normalizado = payload.email.strip().lower()
        existente = await self.db.execute(
            select(Usuario).where(func.lower(Usuario.email) == email_normalizado)
        )
        if existente.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Já existe um usuário cadastrado com este e-mail.",
            )

        permissoes = (
            payload.permissoes
            if payload.permissoes is not None
            else list(PERMISSOES_PADRAO_POR_PERFIL[payload.perfil])
        )

        usuario = Usuario(
            nome=payload.nome.strip(),
            email=email_normalizado,
            senha_hash=gerar_hash_senha(payload.senha),
            perfil=payload.perfil,
            permissoes=permissoes,
            ativo=True,
        )
        self.db.add(usuario)
        await self.db.flush()

        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="core",
            tabela_nome="usuario",
            registro_id=usuario.id,
            usuario_id=admin_id,
            dados_novos={
                "email": usuario.email,
                "perfil": usuario.perfil,
                "permissoes": usuario.permissoes,
            },
            ip_origem=ip_origem,
        )
        await self.db.commit()
        await self.db.refresh(usuario)
        return UsuarioRead.model_validate(usuario)

    async def atualizar_usuario(
        self,
        usuario_id: uuid.UUID,
        payload: UsuarioUpdate,
        *,
        admin_id: uuid.UUID | None = None,
        ip_origem: str | None = None,
    ) -> UsuarioRead:
        usuario = await self._obter_orm(usuario_id)
        anteriores = {
            "nome": usuario.nome,
            "email": usuario.email,
            "perfil": usuario.perfil,
            "permissoes": list(usuario.permissoes or []),
            "ativo": usuario.ativo,
        }

        novo_email = payload.email.strip().lower() if payload.email is not None else usuario.email
        if novo_email != usuario.email:
            existente = await self.db.execute(
                select(Usuario).where(
                    func.lower(Usuario.email) == novo_email,
                    Usuario.id != usuario.id,
                )
            )
            if existente.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Já existe outro usuário cadastrado com este e-mail.",
                )

        novo_perfil = payload.perfil if payload.perfil is not None else usuario.perfil
        novo_ativo = payload.ativo if payload.ativo is not None else usuario.ativo
        if payload.permissoes is not None:
            novas_permissoes = payload.permissoes
        elif payload.aplicar_permissoes_padrao_perfil and payload.perfil is not None:
            novas_permissoes = list(PERMISSOES_PADRAO_POR_PERFIL[novo_perfil])
        else:
            novas_permissoes = list(usuario.permissoes or [])

        validar_nao_autobloqueio_admin(
            alvo_id=usuario.id,
            admin_id=admin_id,
            novo_ativo=novo_ativo,
            novo_perfil=novo_perfil,
            novas_permissoes=novas_permissoes,
        )

        if payload.nome is not None:
            usuario.nome = payload.nome.strip()
        usuario.email = novo_email
        usuario.perfil = novo_perfil
        usuario.permissoes = novas_permissoes
        usuario.ativo = novo_ativo
        await self.db.flush()

        await registrar_auditoria(
            self.db,
            acao="UPDATE",
            schema_nome="core",
            tabela_nome="usuario",
            registro_id=usuario.id,
            usuario_id=admin_id,
            dados_anteriores=anteriores,
            dados_novos={
                "nome": usuario.nome,
                "email": usuario.email,
                "perfil": usuario.perfil,
                "permissoes": list(usuario.permissoes or []),
                "ativo": usuario.ativo,
            },
            ip_origem=ip_origem,
        )
        await self.db.commit()
        await self.db.refresh(usuario)
        return UsuarioRead.model_validate(usuario)

    async def alterar_status(
        self,
        usuario_id: uuid.UUID,
        ativo: bool,
        *,
        admin_id: uuid.UUID | None = None,
        ip_origem: str | None = None,
    ) -> UsuarioRead:
        usuario = await self._obter_orm(usuario_id)
        validar_nao_autobloqueio_admin(
            alvo_id=usuario.id,
            admin_id=admin_id,
            novo_ativo=ativo,
            novo_perfil=usuario.perfil,
            novas_permissoes=list(usuario.permissoes or []),
        )
        anterior = usuario.ativo
        usuario.ativo = ativo
        await self.db.flush()

        await registrar_auditoria(
            self.db,
            acao="ACTIVATE" if ativo else "DEACTIVATE",
            schema_nome="core",
            tabela_nome="usuario",
            registro_id=usuario.id,
            usuario_id=admin_id,
            dados_anteriores={"ativo": anterior},
            dados_novos={"ativo": usuario.ativo},
            ip_origem=ip_origem,
        )
        await self.db.commit()
        await self.db.refresh(usuario)
        return UsuarioRead.model_validate(usuario)

    async def redefinir_senha(
        self,
        usuario_id: uuid.UUID,
        nova_senha: str,
        *,
        admin_id: uuid.UUID | None = None,
        ip_origem: str | None = None,
    ) -> None:
        usuario = await self._obter_orm(usuario_id)
        usuario.senha_hash = gerar_hash_senha(nova_senha)
        await self.db.flush()

        await registrar_auditoria(
            self.db,
            acao="PASSWORD_RESET",
            schema_nome="core",
            tabela_nome="usuario",
            registro_id=usuario.id,
            usuario_id=admin_id,
            ip_origem=ip_origem,
        )
        await self.db.commit()

    async def alterar_propria_senha(
        self,
        usuario_id: uuid.UUID,
        *,
        senha_atual: str,
        nova_senha: str,
        ip_origem: str | None = None,
    ) -> None:
        usuario = await self._obter_orm(usuario_id)
        if not verificar_senha(senha_atual, usuario.senha_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Senha atual incorreta.",
            )
        usuario.senha_hash = gerar_hash_senha(nova_senha)
        await self.db.flush()

        await registrar_auditoria(
            self.db,
            acao="PASSWORD_CHANGE",
            schema_nome="core",
            tabela_nome="usuario",
            registro_id=usuario.id,
            usuario_id=usuario.id,
            ip_origem=ip_origem,
        )
        await self.db.commit()

    async def excluir_usuario(
        self,
        usuario_id: uuid.UUID,
        *,
        admin_id: uuid.UUID | None = None,
        ip_origem: str | None = None,
    ) -> None:
        usuario = await self._obter_orm(usuario_id)
        validar_nao_autobloqueio_admin(
            alvo_id=usuario.id,
            admin_id=admin_id,
            novo_ativo=False,
            novo_perfil=usuario.perfil,
            novas_permissoes=list(usuario.permissoes or []),
        )
        usuario.ativo = False
        usuario.excluido_em = datetime.now(UTC)
        await self.db.flush()

        await registrar_auditoria(
            self.db,
            acao="DELETE",
            schema_nome="core",
            tabela_nome="usuario",
            registro_id=usuario.id,
            usuario_id=admin_id,
            dados_anteriores={"email": usuario.email, "perfil": usuario.perfil},
            ip_origem=ip_origem,
        )
        await self.db.commit()

    async def listar_auditoria(
        self,
        *,
        acao: str | None = None,
        tabela_nome: str | None = None,
        usuario_id: uuid.UUID | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[AuditoriaRead]:
        stmt = select(Auditoria)
        if acao:
            stmt = stmt.where(Auditoria.acao == acao.strip().upper())
        if tabela_nome:
            stmt = stmt.where(Auditoria.tabela_nome == tabela_nome.strip().lower())
        if usuario_id is not None:
            stmt = stmt.where(Auditoria.usuario_id == usuario_id)

        stmt = stmt.order_by(Auditoria.criado_em.desc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return [AuditoriaRead.model_validate(item) for item in result.scalars().all()]
