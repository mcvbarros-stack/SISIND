"""Modelos do schema `core`: usuários e controle de acesso por módulo."""

from sqlalchemy import Boolean, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampSoftDeleteMixin, UUIDPrimaryKeyMixin


class Usuario(UUIDPrimaryKeyMixin, TimestampSoftDeleteMixin, Base):
    """Usuário autenticado do sistema com perfil e permissões granulares por módulo."""

    __tablename__ = "usuario"
    __table_args__ = {"schema": "core"}

    nome: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    senha_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    # Perfis sugeridos: admin, gestor, tecnico_campo, escritorio, saude_restrito
    perfil: Mapped[str] = mapped_column(String(50), nullable=False, default="tecnico_campo")
    # Ex.: ["cadastro:read", "cadastro:write", "saude:read"]
    permissoes: Mapped[list[str]] = mapped_column(
        ARRAY(String(64)),
        nullable=False,
        default=list,
    )
    ativo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
