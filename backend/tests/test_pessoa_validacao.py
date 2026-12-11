"""Testes da regra condicional de raça 'INDIGENA' -> bloco `dados_indigenas` e endereço GPS."""

import uuid
from decimal import Decimal

import pytest
from httpx import AsyncClient
from pydantic import ValidationError

from app.core.security import criar_access_token
from app.modules.cadastro.schemas import (
    EnderecoCreate,
    PessoaCreate,
    PessoaDadosIndigenasCreate,
)


def test_raca_indigena_exige_dados_indigenas() -> None:
    with pytest.raises(ValidationError, match="dados_indigenas"):
        PessoaCreate(
            nome_civil="Maria da Silva",
            raca_cor="INDIGENA",
        )


def test_raca_nao_indigena_rejeita_dados_indigenas() -> None:
    with pytest.raises(ValidationError, match="dados_indigenas"):
        PessoaCreate(
            nome_civil="João Souza",
            raca_cor="PARDA",
            dados_indigenas=PessoaDadosIndigenasCreate(etnia_nome_informado="Warao"),
        )


def test_pessoa_indigena_valida_com_endereco_gps_e_dados_indigenas() -> None:
    payload = PessoaCreate(
        nome_civil="Carlos Warao",
        nome_indigena="Kari Warao",
        raca_cor="INDIGENA",
        enderecos=[
            EnderecoCreate(
                logradouro="Comunidade Nova Esperança",
                principal=True,
                latitude=Decimal("2.823500"),
                longitude=Decimal("-60.675800"),
            )
        ],
        dados_indigenas=PessoaDadosIndigenasCreate(
            etnia_nome_informado="Warao",
            terra_indigena_nome_informado="Fora de TI / Área Urbana",
            aldeia_nome_informado="Comunidade Pintolândia",
            latitude=Decimal("2.823500"),
            longitude=Decimal("-60.675800"),
        ),
    )
    assert payload.raca_cor == "INDIGENA"
    assert payload.dados_indigenas is not None
    assert payload.enderecos[0].latitude == Decimal("2.823500")


@pytest.mark.asyncio
async def test_api_rejeita_pessoa_indigena_sem_bloco_dados_indigenas(
    client: AsyncClient,
) -> None:
    token = criar_access_token(
        subject=str(uuid.uuid4()),
        perfil="tecnico_campo",
        permissoes=["cadastro:read", "cadastro:write"],
    )
    response = await client.post(
        "/api/v1/cadastro/pessoas",
        json={"nome_civil": "Teste Indígena", "raca_cor": "INDIGENA"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 422
