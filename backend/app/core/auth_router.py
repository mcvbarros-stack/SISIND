"""Rotas de autenticação OAuth2/JWT e gestão de usuários com RBAC."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import registrar_auditoria
from app.core.auth_schemas import (
    PERMISSOES_PADRAO_POR_PERFIL,
    TokenResponse,
    UsuarioCreate,
    UsuarioRead,
)
from app.core.config import get_settings
from app.core.database import get_db
from app.core.models import Usuario
from app.core.security import (
    TokenPayload,
    criar_access_token,
    gerar_hash_senha,
    get_current_user,
    require_permission,
    verificar_senha,
)

router = APIRouter(prefix="/auth", tags=["Autenticação"])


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


@router.post(
    "/usuarios",
    response_model=UsuarioRead,
    status_code=status.HTTP_201_CREATED,
)
async def criar_usuario(
    payload: UsuarioCreate,
    request: Request,
    admin: TokenPayload = Depends(require_permission("admin:users")),
    db: AsyncSession = Depends(get_db),
) -> UsuarioRead:
    """Cria novo usuário (restrito a administradores) com hash Argon2 e trilha de auditoria."""
    email_normalizado = payload.email.strip().lower()
    existente = await db.execute(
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
        else PERMISSOES_PADRAO_POR_PERFIL[payload.perfil]
    )

    usuario = Usuario(
        nome=payload.nome.strip(),
        email=email_normalizado,
        senha_hash=gerar_hash_senha(payload.senha),
        perfil=payload.perfil,
        permissoes=permissoes,
        ativo=True,
    )
    db.add(usuario)
    await db.flush()

    ip = request.client.host if request.client else None
    admin_uuid = uuid.UUID(admin.sub) if admin.sub else None
    await registrar_auditoria(
        db,
        acao="CREATE",
        schema_nome="core",
        tabela_nome="usuario",
        registro_id=usuario.id,
        usuario_id=admin_uuid,
        dados_novos={"email": usuario.email, "perfil": usuario.perfil},
        ip_origem=ip,
    )
    await db.commit()
    await db.refresh(usuario)
    return usuario
