"""Testes de autenticação JWT, hash Argon2 e controle de acesso por módulo (RBAC)."""

import uuid

import pytest
from httpx import AsyncClient

from app.core.security import (
    criar_access_token,
    decodificar_token,
    gerar_hash_senha,
    verificar_senha,
)


def test_hash_e_verificacao_senha_argon2() -> None:
    senha_plana = "Sisind@2026!Seguro"
    hashed = gerar_hash_senha(senha_plana)
    assert hashed != senha_plana
    assert verificar_senha(senha_plana, hashed) is True
    assert verificar_senha("senha-errada", hashed) is False


def test_geracao_e_decodificacao_jwt() -> None:
    user_id = str(uuid.uuid4())
    token = criar_access_token(
        subject=user_id,
        perfil="tecnico_campo",
        permissoes=["cadastro:read", "cadastro:write"],
    )
    payload = decodificar_token(token)
    assert payload.sub == user_id
    assert payload.perfil == "tecnico_campo"
    assert "cadastro:write" in payload.permissoes


@pytest.mark.asyncio
async def test_rotas_protegidas_exigem_token(client: AsyncClient) -> None:
    response = await client.get("/api/v1/cadastro/etnias")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_auth_me_retorna_usuario_do_token(client: AsyncClient) -> None:
    user_id = str(uuid.uuid4())
    token = criar_access_token(
        subject=user_id,
        perfil="saude_restrito",
        permissoes=["cadastro:read", "saude:read"],
    )
    response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["sub"] == user_id
    assert body["perfil"] == "saude_restrito"


@pytest.mark.asyncio
async def test_rbac_bloqueia_escrita_cadastro_sem_permissao(client: AsyncClient) -> None:
    token = criar_access_token(
        subject=str(uuid.uuid4()),
        perfil="saude_restrito",
        permissoes=["cadastro:read", "saude:read"],
    )
    response = await client.post(
        "/api/v1/cadastro/paises",
        json={"codigo_iso": "TST", "nome": "Teste"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_rbac_bloqueia_criacao_usuario_para_nao_admin(client: AsyncClient) -> None:
    token = criar_access_token(
        subject=str(uuid.uuid4()),
        perfil="tecnico_campo",
        permissoes=["cadastro:read", "cadastro:write"],
    )
    response = await client.post(
        "/api/v1/auth/usuarios",
        json={
            "nome": "Novo Técnico",
            "email": "tecnico@sisind.org",
            "senha": "SenhaForte123",
            "perfil": "tecnico_campo",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403
