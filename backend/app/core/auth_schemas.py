"""Schemas Pydantic e matriz padrão de permissões por perfil (RBAC)."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

PerfilUsuario = Literal["admin", "gestor", "tecnico_campo", "escritorio", "saude_restrito"]

PERMISSOES_CATALOGO: list[dict[str, str]] = [
    {
        "codigo": "admin:users",
        "modulo": "Administração",
        "descricao": "Gerenciar usuários, perfis, permissões e redefinição de senhas",
    },
    {
        "codigo": "auditoria:read",
        "modulo": "Administração",
        "descricao": "Consultar trilha de auditoria de acessos e alterações",
    },
    {
        "codigo": "cadastro:read",
        "modulo": "Cadastro",
        "descricao": "Consultar pessoas, etnias, terras indígenas, aldeias e instituições",
    },
    {
        "codigo": "cadastro:write",
        "modulo": "Cadastro",
        "descricao": "Criar, editar, importar e excluir logicamente registros de cadastro",
    },
    {
        "codigo": "cadastro:coordenadas_exatas",
        "modulo": "Cadastro",
        "descricao": "Visualizar coordenadas geográficas exatas restritas (LGPD/FUNAI)",
    },
    {
        "codigo": "educacao:read",
        "modulo": "Educação",
        "descricao": "Consultar acompanhamento escolar e matrículas indígenas",
    },
    {
        "codigo": "educacao:write",
        "modulo": "Educação",
        "descricao": "Registrar e atualizar dados do módulo de educação",
    },
    {
        "codigo": "saude:read",
        "modulo": "Saúde",
        "descricao": "Consultar prontuários e acompanhamentos de saúde (acesso restrito LGPD)",
    },
    {
        "codigo": "saude:write",
        "modulo": "Saúde",
        "descricao": "Registrar e atualizar atendimentos e dados de saúde indígena",
    },
    {
        "codigo": "assistencia:read",
        "modulo": "Assistência Social",
        "descricao": "Consultar acompanhamentos socioassistenciais e acolhimento",
    },
    {
        "codigo": "assistencia:write",
        "modulo": "Assistência Social",
        "descricao": "Registrar e atualizar atendimentos de assistência social",
    },
]

PERMISSOES_VALIDAS: set[str] = {item["codigo"] for item in PERMISSOES_CATALOGO}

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


def _validar_lista_permissoes(permissoes: list[str] | None) -> list[str] | None:
    if permissoes is None:
        return None
    normalizadas: list[str] = []
    invalidas: list[str] = []
    for perm in permissoes:
        codigo = perm.strip()
        if not codigo:
            continue
        if codigo not in PERMISSOES_VALIDAS:
            invalidas.append(codigo)
        elif codigo not in normalizadas:
            normalizadas.append(codigo)
    if invalidas:
        raise ValueError(f"Permissões desconhecidas: {', '.join(invalidas)}.")
    return normalizadas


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

    @field_validator("permissoes")
    @classmethod
    def validar_permissoes(cls, value: list[str] | None) -> list[str] | None:
        return _validar_lista_permissoes(value)


class UsuarioUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=200)
    email: str | None = Field(default=None, min_length=5, max_length=255)
    perfil: PerfilUsuario | None = None
    permissoes: list[str] | None = None
    ativo: bool | None = None
    aplicar_permissoes_padrao_perfil: bool = Field(
        default=False,
        description="Quando true e perfil for alterado, substitui permissões pelo padrão do perfil",
    )

    @field_validator("permissoes")
    @classmethod
    def validar_permissoes(cls, value: list[str] | None) -> list[str] | None:
        return _validar_lista_permissoes(value)


class UsuarioStatusUpdate(BaseModel):
    ativo: bool


class UsuarioRedefinirSenha(BaseModel):
    nova_senha: str = Field(..., min_length=8, max_length=128)


class AlterarPropriaSenha(BaseModel):
    senha_atual: str = Field(..., min_length=1, max_length=128)
    nova_senha: str = Field(..., min_length=8, max_length=128)


class UsuarioRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nome: str
    email: str
    perfil: str
    permissoes: list[str]
    ativo: bool
    criado_em: datetime
    atualizado_em: datetime | None = None


class PermissaoCatalogoRead(BaseModel):
    codigo: str
    modulo: str
    descricao: str


class CatalogoPerfisRead(BaseModel):
    perfis: list[str]
    permissoes_padrao_por_perfil: dict[str, list[str]]
    permissoes_catalogo: list[PermissaoCatalogoRead]


class AuditoriaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    usuario_id: uuid.UUID | None
    acao: str
    schema_nome: str
    tabela_nome: str
    registro_id: uuid.UUID | None
    ip_origem: str | None
    criado_em: datetime
