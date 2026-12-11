"""Cria o primeiro usuário administrador do SISIND (ou redefine sua senha).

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
    email = (os.getenv("SISIND_ADMIN_EMAIL") or input("E-mail do administrador: ")).strip().lower()

    async with AsyncSessionLocal() as db:
        res = await db.execute(select(Usuario).where(func.lower(Usuario.email) == email))
        existente = res.scalar_one_or_none()

        if existente:
            resp = (
                (
                    os.getenv("SISIND_REDEFINIR_SENHA")
                    or input(
                        f"Usuário '{email}' já existe ({existente.nome}). "
                        "Deseja redefinir a senha? (s/N): "
                    )
                )
                .strip()
                .lower()
            )
            if resp not in {"s", "sim", "y", "yes", "1", "true"}:
                print("Nenhuma alteração feita.")
                return

            nova_senha = os.getenv("SISIND_ADMIN_SENHA") or getpass.getpass(
                "Nova senha (mínimo 8 caracteres): "
            )
            if len(nova_senha) < 8:
                raise SystemExit("Erro: a senha deve ter pelo menos 8 caracteres.")

            existente.senha_hash = gerar_hash_senha(nova_senha)
            existente.ativo = True
            existente.excluido_em = None
            await db.commit()
            print(f"Senha do administrador '{email}' atualizada com sucesso.")
            return

        nome = os.getenv("SISIND_ADMIN_NOME") or input("Nome do administrador: ").strip()
        senha = os.getenv("SISIND_ADMIN_SENHA") or getpass.getpass("Senha (mínimo 8 caracteres): ")

        if len(senha) < 8:
            raise SystemExit("Erro: a senha deve ter pelo menos 8 caracteres.")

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
