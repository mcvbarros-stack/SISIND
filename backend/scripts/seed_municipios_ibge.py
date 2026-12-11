"""Seed oficial de todos os 5.570 municípios brasileiros via API de Localidades do IBGE.

Requer acesso à internet (e que os 27 estados já tenham sido populados por `seed_referencia`).

Execução:
    cd backend
    python -m scripts.seed_municipios_ibge
"""

import asyncio
import json
import urllib.request

from sqlalchemy import text

from app.core.database import AsyncSessionLocal

IBGE_MUNICIPIOS_URL = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"


def baixar_municipios_ibge() -> list[dict[str, str]]:
    with urllib.request.urlopen(IBGE_MUNICIPIOS_URL, timeout=30) as response:
        raw = json.loads(response.read().decode("utf-8"))

    municipios: list[dict[str, str]] = []
    for item in raw:
        codigo_municipio = str(item["id"])
        nome = str(item["nome"]).strip()
        uf_codigo = codigo_municipio[:2]
        if item.get("microrregiao") and item["microrregiao"].get("mesorregiao"):
            uf_codigo = str(item["microrregiao"]["mesorregiao"]["UF"]["id"])
        elif item.get("regiao-imediata") and item["regiao-imediata"].get("regiao-intermediaria"):
            uf_codigo = str(item["regiao-imediata"]["regiao-intermediaria"]["UF"]["id"])
        municipios.append(
            {
                "codigo_ibge": codigo_municipio,
                "nome": nome,
                "uf_codigo_ibge": uf_codigo,
            }
        )
    return municipios


async def run_seed() -> None:
    print("Baixando municípios oficiais da API do IBGE...")
    municipios = baixar_municipios_ibge()
    print(f"Total recebido do IBGE: {len(municipios)} municípios.")

    async with AsyncSessionLocal() as db:
        estados_res = await db.execute(
            text("SELECT codigo_ibge, id FROM cadastro.estado WHERE codigo_ibge IS NOT NULL")
        )
        mapa_estados = {str(row.codigo_ibge): row.id for row in estados_res.fetchall()}

        inseridos = 0
        for m in municipios:
            estado_id = mapa_estados.get(m["uf_codigo_ibge"])
            if not estado_id:
                continue
            await db.execute(
                text(
                    """
                    INSERT INTO cadastro.municipio (estado_id, nome, codigo_ibge)
                    VALUES (:estado_id, :nome, :codigo_ibge)
                    ON CONFLICT (codigo_ibge) DO NOTHING
                    """
                ),
                {
                    "estado_id": estado_id,
                    "nome": m["nome"],
                    "codigo_ibge": m["codigo_ibge"],
                },
            )
            inseridos += 1

        await db.commit()
    print(f"Seed de municípios IBGE concluído ({inseridos} registros processados de forma idempotente).")


if __name__ == "__main__":
    asyncio.run(run_seed())
