"""Schemas Pydantic e matriz padrão de permissões por perfil (RBAC)."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

PerfilUsuario = Literal["admin", "gestor", "tecnico_campo", "escritorio", "saude_restrito"]

PERMISSOES_PADRAO_POR_PERFIL: dict[str, list[str]] = {
    "admin": [
        "admin:users",
        "auditoria:read",
        "cadastro:read",
        "cadastro:write",
        "cadastro:coordenadas_exatas",
        "educacao:read",
        "educacao:write",
        "saude:read",
        "saude:write",
        "assistencia:read",
        "assistencia:write",
    ],
    "gestor": [
        "auditoria:read",
        "cadastro:read",
        "cadastro:write",
        "educacao:read",
        "assistencia:read",
    ],
    "tecnico_campo": [
        "cadastro:read",
        "cadastro:write",
    ],
    "escritorio": [
        "cadastro:read",
        "cadastro:write",
        "educacao:read",
        "assistencia:read",
    ],
    "saude_restrito": [
        "cadastro:read",
        "saude:read",
        "saude:write",
    ],
}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UsuarioCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=200)
    email: str = Field(..., min_length=5, max_length=255)
    senha: str = Field(..., min_length=8, max_length=128)
    perfil: PerfilUsuario = "tecnico_campo"
    permissoes: list[str] | None = None


class UsuarioRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nome: str
    email: str
    perfil: str
    permissoes: list[str]
    ativo: bool
    criado_em: datetime
