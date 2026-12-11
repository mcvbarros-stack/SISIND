"""Rotas de autenticação OAuth2/JWT, gestão administrativa de usuários/perfis e auditoria."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import registrar_auditoria
from app.core.auth_schemas import (
    AlterarPropriaSenha,
    AuditoriaRead,
    CatalogoPerfisRead,
    PerfilUsuario,
    TokenResponse,
    UsuarioCreate,
    UsuarioRead,
    UsuarioRedefinirSenha,
    UsuarioStatusUpdate,
    UsuarioUpdate,
)
from app.core.config import get_settings
from app.core.database import get_db
from app.core.models import Usuario
from app.core.security import (
    TokenPayload,
    criar_access_token,
    get_current_user,
    require_permission,
    verificar_senha,
)
from app.core.usuarios_service import UsuariosAdminService

router = APIRouter(prefix="/auth", tags=["Autenticação e Usuários"])


def get_usuarios_service(db: AsyncSession = Depends(get_db)) -> UsuariosAdminService:
    return UsuariosAdminService(db)


def _uuid_ou_none(sub: str | None) -> uuid.UUID | None:
    if not sub:
        return None
    try:
        return uuid.UUID(sub)
    except ValueError:
        return None


@router.post("/token", response_model=TokenResponse)
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Autentica usuário (email no campo `username`) e emite JWT assinado."""
    email_normalizado = form_data.username.strip().lower()
    stmt = select(Usuario).where(
        func.lower(Usuario.email) == email_normalizado,
        Usuario.excluido_em.is_(None),
        Usuario.ativo.is_(True),
    )
    result = await db.execute(stmt)
    usuario = result.scalar_one_or_none()

    if not usuario or not verificar_senha(form_data.password, usuario.senha_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciais inválidas.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    settings = get_settings()
    token = criar_access_token(
        subject=str(usuario.id),
        perfil=usuario.perfil,
        permissoes=list(usuario.permissoes or []),
    )

    ip = request.client.host if request.client else None
    await registrar_auditoria(
        db,
        acao="LOGIN",
        schema_nome="core",
        tabela_nome="usuario",
        registro_id=usuario.id,
        usuario_id=usuario.id,
        ip_origem=ip,
    )
    await db.commit()

    return TokenResponse(
        access_token=token,
        expires_in=settings.access_token_expire_minutes * 60,
    )


@router.get("/me", response_model=TokenPayload)
async def me(current_user: TokenPayload = Depends(get_current_user)) -> TokenPayload:
    """Retorna identidade, perfil e permissões do token JWT ativo."""
    return current_user


@router.post("/alterar-senha", status_code=status.HTTP_204_NO_CONTENT)
async def alterar_propria_senha(
    payload: AlterarPropriaSenha,
    request: Request,
    current_user: TokenPayload = Depends(get_current_user),
    service: UsuariosAdminService = Depends(get_usuarios_service),
) -> None:
    """Permite ao próprio usuário autenticado alterar sua senha."""
    user_uuid = _uuid_ou_none(current_user.sub)
    if user_uuid is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identidade de usuário inválida no token.",
        )
    ip = request.client.host if request.client else None
    await service.alterar_propria_senha(
        user_uuid,
        senha_atual=payload.senha_atual,
        nova_senha=payload.nova_senha,
        ip_origem=ip,
    )


# -----------------------------------------------------------------------------
# Gestão Administrativa de Usuários, Perfis e Permissões (RBAC: admin:users)
# -----------------------------------------------------------------------------


@router.get("/perfis", response_model=CatalogoPerfisRead)
async def listar_catalogo_perfis(
    _admin: TokenPayload = Depends(require_permission("admin:users")),
    service: UsuariosAdminService = Depends(get_usuarios_service),
) -> CatalogoPerfisRead:
    """Retorna perfis disponíveis, matriz padrão e catálogo de permissões por módulo."""
    return service.obter_catalogo_perfis()


@router.get("/usuarios", response_model=list[UsuarioRead])
async def listar_usuarios(
    busca: str | None = Query(default=None, description="Busca por nome ou e-mail"),
    perfil: PerfilUsuario | None = None,
    ativo: bool | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _admin: TokenPayload = Depends(require_permission("admin:users")),
    service: UsuariosAdminService = Depends(get_usuarios_service),
) -> list[UsuarioRead]:
    return await service.listar_usuarios(
        busca=busca,
        perfil=perfil,
        ativo=ativo,
        limit=limit,
        offset=offset,
    )


@router.get("/usuarios/{usuario_id}", response_model=UsuarioRead)
async def obter_usuario(
    usuario_id: uuid.UUID,
    _admin: TokenPayload = Depends(require_permission("admin:users")),
    service: UsuariosAdminService = Depends(get_usuarios_service),
) -> UsuarioRead:
    return await service.obter_usuario(usuario_id)


@router.post(
    "/usuarios",
    response_model=UsuarioRead,
    status_code=status.HTTP_201_CREATED,
)
async def criar_usuario(
    payload: UsuarioCreate,
    request: Request,
    admin: TokenPayload = Depends(require_permission("admin:users")),
    service: UsuariosAdminService = Depends(get_usuarios_service),
) -> UsuarioRead:
    """Cria novo usuário (restrito a administradores) com hash Argon2 e auditoria."""
    ip = request.client.host if request.client else None
    return await service.criar_usuario(
        payload,
        admin_id=_uuid_ou_none(admin.sub),
        ip_origem=ip,
    )


@router.patch("/usuarios/{usuario_id}", response_model=UsuarioRead)
async def atualizar_usuario(
    usuario_id: uuid.UUID,
    payload: UsuarioUpdate,
    request: Request,
    admin: TokenPayload = Depends(require_permission("admin:users")),
    service: UsuariosAdminService = Depends(get_usuarios_service),
) -> UsuarioRead:
    ip = request.client.host if request.client else None
    return await service.atualizar_usuario(
        usuario_id,
        payload,
        admin_id=_uuid_ou_none(admin.sub),
        ip_origem=ip,
    )


@router.patch("/usuarios/{usuario_id}/status", response_model=UsuarioRead)
async def alterar_status_usuario(
    usuario_id: uuid.UUID,
    payload: UsuarioStatusUpdate,
    request: Request,
    admin: TokenPayload = Depends(require_permission("admin:users")),
    service: UsuariosAdminService = Depends(get_usuarios_service),
) -> UsuarioRead:
    ip = request.client.host if request.client else None
    return await service.alterar_status(
        usuario_id,
        payload.ativo,
        admin_id=_uuid_ou_none(admin.sub),
        ip_origem=ip,
    )


@router.post(
    "/usuarios/{usuario_id}/redefinir-senha",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def redefinir_senha_usuario(
    usuario_id: uuid.UUID,
    payload: UsuarioRedefinirSenha,
    request: Request,
    admin: TokenPayload = Depends(require_permission("admin:users")),
    service: UsuariosAdminService = Depends(get_usuarios_service),
) -> None:
    ip = request.client.host if request.client else None
    await service.redefinir_senha(
        usuario_id,
        payload.nova_senha,
        admin_id=_uuid_ou_none(admin.sub),
        ip_origem=ip,
    )


@router.delete("/usuarios/{usuario_id}", status_code=status.HTTP_204_NO_CONTENT)
async def excluir_usuario(
    usuario_id: uuid.UUID,
    request: Request,
    admin: TokenPayload = Depends(require_permission("admin:users")),
    service: UsuariosAdminService = Depends(get_usuarios_service),
) -> None:
    ip = request.client.host if request.client else None
    await service.excluir_usuario(
        usuario_id,
        admin_id=_uuid_ou_none(admin.sub),
        ip_origem=ip,
    )


# -----------------------------------------------------------------------------
# Trilha de Auditoria (RBAC: auditoria:read)
# -----------------------------------------------------------------------------


@router.get("/auditoria", response_model=list[AuditoriaRead])
async def listar_auditoria(
    acao: str | None = Query(default=None, description="Ex.: LOGIN, CREATE, UPDATE, DELETE"),
    tabela_nome: str | None = Query(default=None, description="Ex.: pessoa, usuario, aldeia"),
    usuario_id: uuid.UUID | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _user: TokenPayload = Depends(require_permission("auditoria:read")),
    service: UsuariosAdminService = Depends(get_usuarios_service),
) -> list[AuditoriaRead]:
    return await service.listar_auditoria(
        acao=acao,
        tabela_nome=tabela_nome,
        usuario_id=usuario_id,
        limit=limit,
        offset=offset,
    )
