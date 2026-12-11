"""Modelo e utilitário de auditoria (LGPD: rastreamento de alterações e leituras sensíveis)."""

import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, UUIDPrimaryKeyMixin


class Auditoria(UUIDPrimaryKeyMixin, Base):
    """Registra quem acessou ou alterou qual registro e quando."""

    __tablename__ = "auditoria"
    __table_args__ = {"schema": "core"}

    usuario_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("core.usuario.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    # Ex.: CREATE, UPDATE, DELETE, READ_SENSITIVE
    acao: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    schema_nome: Mapped[str] = mapped_column(String(64), nullable=False)
    tabela_nome: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    registro_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    dados_anteriores: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    dados_novos: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    ip_origem: Mapped[str | None] = mapped_column(String(64), nullable=True)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
        index=True,
    )


async def registrar_auditoria(
    db: AsyncSession,
    *,
    acao: str,
    schema_nome: str,
    tabela_nome: str,
    registro_id: uuid.UUID | None = None,
    usuario_id: uuid.UUID | None = None,
    dados_anteriores: dict[str, Any] | None = None,
    dados_novos: dict[str, Any] | None = None,
    ip_origem: str | None = None,
) -> Auditoria:
    """Cria um registro de auditoria na sessão atual (commit controlado pelo chamador)."""
    evento = Auditoria(
        usuario_id=usuario_id,
        acao=acao,
        schema_nome=schema_nome,
        tabela_nome=tabela_nome,
        registro_id=registro_id,
        dados_anteriores=dados_anteriores,
        dados_novos=dados_novos,
        ip_origem=ip_origem,
    )
    db.add(evento)
    return evento
