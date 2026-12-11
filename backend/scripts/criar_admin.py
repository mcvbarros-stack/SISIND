"""Cria o primeiro usuário administrador do SISIND via variáveis de ambiente ou prompt.

Execução:
    cd backend
    python -m scripts.criar_admin
"""

import asyncio
import getpass
import os

from sqlalchemy import func, select

from app.core.auth_schemas import PERMISSOES_PADRAO_POR_PERFIL
from app.core.database import AsyncSessionLocal
from app.core.models import Usuario
from app.core.security import gerar_hash_senha


async def run() -> None:
    nome = os.getenv("SISIND_ADMIN_NOME") or input("Nome do administrador: ").strip()
    email = (os.getenv("SISIND_ADMIN_EMAIL") or input("E-mail do administrador: ")).strip().lower()
    senha = os.getenv("SISIND_ADMIN_SENHA") or getpass.getpass("Senha (mínimo 8 caracteres): ")

    if len(senha) < 8:
        raise SystemExit("Erro: a senha deve ter pelo menos 8 caracteres.")

    async with AsyncSessionLocal() as db:
        existente = await db.execute(select(Usuario).where(func.lower(Usuario.email) == email))
        if existente.scalar_one_or_none():
            print(f"Usuário '{email}' já existe. Nenhuma alteração feita.")
            return

        admin = Usuario(
            nome=nome,
            email=email,
            senha_hash=gerar_hash_senha(senha),
            perfil="admin",
            permissoes=PERMISSOES_PADRAO_POR_PERFIL["admin"],
            ativo=True,
        )
        db.add(admin)
        await db.commit()
        print(f"Administrador '{email}' criado com sucesso (ID: {admin.id}).")


if __name__ == "__main__":
    asyncio.run(run())
