"""Seed idempotente de referência: países ISO, 27 estados (IBGE), línguas e etnias.

Execução:
    cd backend
    python -m scripts.seed_referencia
"""

import asyncio

from sqlalchemy import text

from app.core.database import AsyncSessionLocal

PAISES = [
    ("BRA", "Brasil"),
    ("VEN", "Venezuela"),
    ("BOL", "Bolívia"),
    ("PER", "Peru"),
    ("COL", "Colômbia"),
    ("GUY", "Guiana"),
    ("SUR", "Suriname"),
    ("GUF", "Guiana Francesa"),
    ("PRY", "Paraguai"),
    ("ARG", "Argentina"),
    ("URY", "Uruguai"),
    ("ECU", "Equador"),
    ("CHL", "Chile"),
]

ESTADOS_BR = [
    ("RO", "Rondônia", "11"),
    ("AC", "Acre", "12"),
    ("AM", "Amazonas", "13"),
    ("RR", "Roraima", "14"),
    ("PA", "Pará", "15"),
    ("AP", "Amapá", "16"),
    ("TO", "Tocantins", "17"),
    ("MA", "Maranhão", "21"),
    ("PI", "Piauí", "22"),
    ("CE", "Ceará", "23"),
    ("RN", "Rio Grande do Norte", "24"),
    ("PB", "Paraíba", "25"),
    ("PE", "Pernambuco", "26"),
    ("AL", "Alagoas", "27"),
    ("SE", "Sergipe", "28"),
    ("BA", "Bahia", "29"),
    ("MG", "Minas Gerais", "31"),
    ("ES", "Espírito Santo", "32"),
    ("RJ", "Rio de Janeiro", "33"),
    ("SP", "São Paulo", "35"),
    ("PR", "Paraná", "41"),
    ("SC", "Santa Catarina", "42"),
    ("RS", "Rio Grande do Sul", "43"),
    ("MS", "Mato Grosso do Sul", "50"),
    ("MT", "Mato Grosso", "51"),
    ("GO", "Goiás", "52"),
    ("DF", "Distrito Federal", "53"),
]

LINGUAS = [
    ("Português", "Indo-Europeia", "por"),
    ("Espanhol", "Indo-Europeia", "spa"),
    ("Warao", "Isolada", "wba"),
    ("Pemón", "Karib", "aoc"),
    ("Aymara", "Aymara", "aym"),
    ("Quechua", "Quechua", "que"),
    ("Guarani", "Tupi-Guarani", "grn"),
    ("Yanomami", "Yanomami", "wca"),
    ("Macuxi", "Karib", "mbc"),
    ("Wapichana", "Aruak", "wap"),
    ("Ticuna", "Isolada", "tca"),
    ("Tukano", "Tukano", "tuo"),
    ("Baniwa", "Aruak", "bwi"),
    ("Mebêngôkre (Kayapó)", "Jê", "txu"),
    ("Tenetehára (Guajajara)", "Tupi-Guarani", "gub"),
    ("Kaingang", "Jê", "kgp"),
    ("Xavante", "Jê", "xav"),
    ("Munduruku", "Munduruku", "myu"),
    ("Terena", "Aruak", "ter"),
    ("Ye'kwana", "Karib", "mch"),
    ("Sateré-Mawé", "Mawé", "mav"),
    ("Nheengatu", "Tupi-Guarani", "yrl"),
]

ETNIAS = [
    ("Warao", ["Guarao", "Warrau", "Guaraúno"], "Isolada", ["VEN", "BRA", "GUY"], ["Warao"]),
    ("Pemón", ["Pemon", "Taurepang", "Arekuna", "Kamarakoto"], "Karib", ["VEN", "BRA", "GUY"], ["Pemón"]),
    ("Aymara", ["Aimará", "Aimara"], "Aymara", ["BOL", "PER", "CHL", "ARG", "BRA"], ["Aymara"]),
    ("Quechua", ["Quíchua", "Kichwa", "Kechua"], "Quechua", ["PER", "BOL", "ECU", "COL", "ARG", "CHL", "BRA"], ["Quechua"]),
    ("Guarani", ["Guarani Mbya", "Guarani Kaiowá", "Guarani Nhandeva"], "Tupi-Guarani", ["BRA", "PRY", "ARG", "BOL", "URY"], ["Guarani"]),
    ("Yanomami", ["Ianomâmi", "Yanoama", "Sanöma", "Ninam"], "Yanomami", ["BRA", "VEN"], ["Yanomami"]),
    ("Macuxi", ["Makuxi", "Makushi"], "Karib", ["BRA", "GUY", "VEN"], ["Macuxi"]),
    ("Wapichana", ["Wapixana", "Uapixana"], "Aruak", ["BRA", "GUY"], ["Wapichana"]),
    ("Ye'kwana", ["Yekuana", "Maiongong", "Mayongong"], "Karib", ["BRA", "VEN"], ["Ye'kwana"]),
    ("Ingarikó", ["Ingarico", "Kapon"], "Karib", ["BRA", "GUY", "VEN"], []),
    ("Ticuna", ["Tikuna", "Magüta"], "Isolada", ["BRA", "COL", "PER"], ["Ticuna"]),
    ("Tukano", ["Tucano", "Ye'pâ-masa"], "Tukano", ["BRA", "COL"], ["Tukano"]),
    ("Baniwa", ["Baniua", "Kuripako"], "Aruak", ["BRA", "COL", "VEN"], ["Baniwa"]),
    ("Kayapó", ["Mebêngôkre", "Caiapó"], "Jê", ["BRA"], ["Mebêngôkre (Kayapó)"]),
    ("Guajajara", ["Tenetehára", "Tenetehara"], "Tupi-Guarani", ["BRA"], ["Tenetehára (Guajajara)"]),
    ("Kaingang", ["Caingangue", "Kanhgág"], "Jê", ["BRA"], ["Kaingang"]),
    ("Xavante", ["A'uwê", "Auwê"], "Jê", ["BRA"], ["Xavante"]),
    ("Munduruku", ["Mundurucu", "Wuy Jugu"], "Munduruku", ["BRA"], ["Munduruku"]),
    ("Terena", ["Tereno"], "Aruak", ["BRA"], ["Terena"]),
    ("Pataxó", ["Pataxo"], "Maxakali", ["BRA"], []),
    ("Sateré-Mawé", ["Satere-Mawe", "Mawé"], "Mawé", ["BRA"], ["Sateré-Mawé"]),
    ("Xukuru", ["Xucuru"], "Isolada", ["BRA"], []),
    ("Potiguara", ["Potiguara"], "Tupi-Guarani", ["BRA"], []),
    ("Karajá", ["Iny", "Carajá"], "Macro-Jê", ["BRA"], []),
]


async def run_seed() -> None:
    async with AsyncSessionLocal() as db:
        for iso, nome in PAISES:
            await db.execute(
                text(
                    """
                    INSERT INTO cadastro.pais (codigo_iso, nome)
                    VALUES (:iso, :nome)
                    ON CONFLICT (codigo_iso) DO NOTHING
                    """
                ),
                {"iso": iso, "nome": nome},
            )

        for sigla, nome, ibge in ESTADOS_BR:
            await db.execute(
                text(
                    """
                    INSERT INTO cadastro.estado (pais_id, sigla, nome, codigo_ibge)
                    SELECT id, :sigla, :nome, :ibge
                    FROM cadastro.pais WHERE codigo_iso = 'BRA'
                    ON CONFLICT (codigo_ibge) DO NOTHING
                    """
                ),
                {"sigla": sigla, "nome": nome, "ibge": ibge},
            )

        for nome, familia, iso639 in LINGUAS:
            await db.execute(
                text(
                    """
                    INSERT INTO cadastro.lingua (nome, familia_linguistica, codigo_iso_639)
                    VALUES (:nome, :familia, :iso639)
                    ON CONFLICT (nome) DO NOTHING
                    """
                ),
                {"nome": nome, "familia": familia, "iso639": iso639},
            )

        for nome, grafias, familia, paises, linguas in ETNIAS:
            await db.execute(
                text(
                    """
                    INSERT INTO cadastro.etnia (nome, grafias_alternativas, familia_linguistica)
                    VALUES (:nome, :grafias, :familia)
                    ON CONFLICT (nome) DO NOTHING
                    """
                ),
                {"nome": nome, "grafias": grafias, "familia": familia},
            )
            for iso in paises:
                await db.execute(
                    text(
                        """
                        INSERT INTO cadastro.etnia_pais (etnia_id, pais_id)
                        SELECT e.id, p.id
                        FROM cadastro.etnia e, cadastro.pais p
                        WHERE e.nome = :etnia AND p.codigo_iso = :iso
                        ON CONFLICT DO NOTHING
                        """
                    ),
                    {"etnia": nome, "iso": iso},
                )
            for lingua_nome in linguas:
                await db.execute(
                    text(
                        """
                        INSERT INTO cadastro.etnia_lingua (etnia_id, lingua_id)
                        SELECT e.id, l.id
                        FROM cadastro.etnia e, cadastro.lingua l
                        WHERE e.nome = :etnia AND l.nome = :lingua
                        ON CONFLICT DO NOTHING
                        """
                    ),
                    {"etnia": nome, "lingua": lingua_nome},
                )

        await db.commit()
    print("Seed de referência (países, estados, línguas e etnias) concluído com sucesso.")


if __name__ == "__main__":
    asyncio.run(run_seed())
