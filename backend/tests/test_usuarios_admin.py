"""Testes de Gestão de Usuários, catálogo de permissões, autobloqueio e RBAC."""

import uuid

import pytest
from fastapi import HTTPException
from httpx import AsyncClient
from pydantic import ValidationError

from app.core.auth_schemas import (
    PERMISSOES_PADRAO_POR_PERFIL,
    PERMISSOES_VALIDAS,
    UsuarioCreate,
    UsuarioRedefinirSenha,
    UsuarioUpdate,
)
from app.core.security import criar_access_token
from app.core.usuarios_service import validar_nao_autobloqueio_admin


def test_matriz_permissoes_padrao_so_contem_permissoes_do_catalogo() -> None:
    for perfil, perms in PERMISSOES_PADRAO_POR_PERFIL.items():
        for perm in perms:
            assert perm in PERMISSOES_VALIDAS, f"Permissão inválida em {perfil}: {perm}"

    # Saúde deve permanecer mais restrita que cadastro
    assert "saude:read" not in PERMISSOES_PADRAO_POR_PERFIL["tecnico_campo"]
    assert "saude:read" not in PERMISSOES_PADRAO_POR_PERFIL["escritorio"]
    assert "cadastro:write" not in PERMISSOES_PADRAO_POR_PERFIL["saude_restrito"]
    assert "admin:users" not in PERMISSOES_PADRAO_POR_PERFIL["gestor"]


def test_usuario_rejeita_permissao_desconhecida_e_remove_duplicatas() -> None:
    with pytest.raises(ValidationError):
        UsuarioCreate(
            nome="Usuário Teste",
            email="teste@sisind.org",
            senha="SenhaForte123",
            perfil="tecnico_campo",
            permissoes=["cadastro:read", "modulo:inexistente"],
        )

    valido = UsuarioUpdate(
        permissoes=["cadastro:read", "cadastro:write", "cadastro:read"],
    )
    assert valido.permissoes == ["cadastro:read", "cadastro:write"]


def test_redefinicao_senha_exige_minimo_8_caracteres() -> None:
    with pytest.raises(ValidationError):
        UsuarioRedefinirSenha(nova_senha="1234567")

    valido = UsuarioRedefinirSenha(nova_senha="Sisind@2026")
    assert len(valido.nova_senha) >= 8


def test_protecao_contra_autobloqueio_do_administrador() -> None:
    admin_id = uuid.uuid4()
    outro_id = uuid.uuid4()

    with pytest.raises(HTTPException) as exc_desativar:
        validar_nao_autobloqueio_admin(
            alvo_id=admin_id,
            admin_id=admin_id,
            novo_ativo=False,
            novo_perfil="admin",
            novas_permissoes=["admin:users"],
        )
    assert exc_desativar.value.status_code == 400

    with pytest.raises(HTTPException) as exc_rebaixar:
        validar_nao_autobloqueio_admin(
            alvo_id=admin_id,
            admin_id=admin_id,
            novo_ativo=True,
            novo_perfil="gestor",
            novas_permissoes=["cadastro:read"],
        )
    assert exc_rebaixar.value.status_code == 400

    # Alterar outro usuário é permitido normalmente
    validar_nao_autobloqueio_admin(
        alvo_id=outro_id,
        admin_id=admin_id,
        novo_ativo=False,
        novo_perfil="tecnico_campo",
        novas_permissoes=["cadastro:read"],
    )


@pytest.mark.asyncio
async def test_rotas_admin_usuarios_e_auditoria_respeitam_rbac(client: AsyncClient) -> None:
    resp_sem_token = await client.get("/api/v1/auth/usuarios")
    assert resp_sem_token.status_code == 401

    token_tecnico = criar_access_token(
        subject=str(uuid.uuid4()),
        perfil="tecnico_campo",
        permissoes=["cadastro:read", "cadastro:write"],
    )
    headers_tecnico = {"Authorization": f"Bearer {token_tecnico}"}

    assert (await client.get("/api/v1/auth/usuarios", headers=headers_tecnico)).status_code == 403
    assert (await client.get("/api/v1/auth/perfis", headers=headers_tecnico)).status_code == 403
    assert (await client.get("/api/v1/auth/auditoria", headers=headers_tecnico)).status_code == 403
    assert (
        await client.patch(
            f"/api/v1/auth/usuarios/{uuid.uuid4()}/status",
            json={"ativo": False},
            headers=headers_tecnico,
        )
    ).status_code == 403
    assert (
        await client.post(
            f"/api/v1/auth/usuarios/{uuid.uuid4()}/redefinir-senha",
            json={"nova_senha": "NovaSenha@2026"},
            headers=headers_tecnico,
        )
    ).status_code == 403
    assert (
        await client.delete(
            f"/api/v1/auth/usuarios/{uuid.uuid4()}",
            headers=headers_tecnico,
        )
    ).status_code == 403

    token_admin = criar_access_token(
        subject=str(uuid.uuid4()),
        perfil="admin",
        permissoes=["admin:users", "auditoria:read"],
    )
    resp_perfis = await client.get(
        "/api/v1/auth/perfis",
        headers={"Authorization": f"Bearer {token_admin}"},
    )
    assert resp_perfis.status_code == 200
    body = resp_perfis.json()
    assert "admin" in body["perfis"]
    assert "saude_restrito" in body["perfis"]
    assert len(body["permissoes_catalogo"]) == len(PERMISSOES_VALIDAS)
