"""Testes da Fase 4 complementar: duplicidade, histórico de residência, CSV e RBAC."""

import uuid
from datetime import date
from types import SimpleNamespace

import pytest
from httpx import AsyncClient
from pydantic import ValidationError

from app.core.security import criar_access_token
from app.modules.cadastro.pessoas_avancado_service import (
    avaliar_duplicidade_candidatos,
    parsear_csv_pessoas,
)
from app.modules.cadastro.schemas import (
    ResidenciaHistoricoCreate,
    ResidenciaHistoricoUpdate,
)


def test_duplicidade_detecta_nome_nascimento_e_mae_com_grafia_variante() -> None:
    candidato = SimpleNamespace(
        id=uuid.uuid4(),
        nome_civil="José Yanomami da Silva",
        nome_indigena="Xapiri",
        data_nascimento=date(1992, 4, 15),
        nome_mae="Maria Conceição Silva",
        cpf=None,
    )
    outro = SimpleNamespace(
        id=uuid.uuid4(),
        nome_civil="Carlos Alberto Souza",
        nome_indigena=None,
        data_nascimento=date(1980, 1, 10),
        nome_mae="Ana Pereira",
        cpf="12345678901",
    )

    resultados = avaliar_duplicidade_candidatos(
        nome_civil="Jose Yanomami da Silva",
        nome_indigena=None,
        data_nascimento=date(1992, 4, 15),
        nome_mae="Maria Conceicao Silva",
        cpf=None,
        candidatos=[outro, candidato],
    )
    assert len(resultados) == 1
    assert resultados[0].id == candidato.id
    assert resultados[0].score == 95
    assert "Nome, data de nascimento e nome da mãe compatíveis" in resultados[0].motivos


def test_duplicidade_prioriza_cpf_identico_com_score_100() -> None:
    candidato = SimpleNamespace(
        id=uuid.uuid4(),
        nome_civil="Ana Warao",
        nome_indigena=None,
        data_nascimento=None,
        nome_mae=None,
        cpf="12345678901",
    )
    resultados = avaliar_duplicidade_candidatos(
        nome_civil="Outro Nome",
        nome_indigena=None,
        data_nascimento=None,
        nome_mae=None,
        cpf="123.456.789-01",
        candidatos=[candidato],
    )
    assert len(resultados) == 1
    assert resultados[0].score == 100
    assert "CPF idêntico" in resultados[0].motivos


def test_historico_residencia_valida_local_e_datas() -> None:
    with pytest.raises(ValidationError):
        ResidenciaHistoricoCreate(data_inicio=date(2024, 1, 1))

    with pytest.raises(ValidationError):
        ResidenciaHistoricoCreate(
            aldeia_id=uuid.uuid4(),
            data_inicio=date(2024, 5, 10),
            data_fim=date(2024, 5, 1),
        )

    with pytest.raises(ValidationError):
        ResidenciaHistoricoUpdate(
            data_inicio=date(2025, 2, 1),
            data_fim=date(2025, 1, 1),
        )

    valido = ResidenciaHistoricoCreate(
        aldeia_id=uuid.uuid4(),
        municipio_id=uuid.uuid4(),
        data_inicio=date(2024, 1, 15),
        observacoes="Mudança sazonal",
    )
    assert valido.encerrar_anterior is True


def test_parsear_csv_pessoas_suporta_ponto_e_virgula_e_utf8_bom() -> None:
    conteudo = (
        "\ufeffNome Civil;Raça Cor;Data Nascimento;Etnia Nome\n"
        "Maria Tikúna;Indígena;15/03/1995;Tikúna\n"
        "João Warao;INDIGENA;1998-07-20;Warao\n"
    ).encode("utf-8")

    linhas = parsear_csv_pessoas(conteudo)
    assert len(linhas) == 2
    assert linhas[0][0] == 2
    assert linhas[0][1]["nome_civil"] == "Maria Tikúna"
    assert linhas[0][1]["raca_cor"] == "Indígena"
    assert linhas[1][1]["etnia_nome"] == "Warao"


@pytest.mark.asyncio
async def test_rotas_pessoas_avancadas_exigem_auth_e_rbac(client: AsyncClient) -> None:
    resp_sem_token = await client.post(
        "/api/v1/cadastro/pessoas/verificar-duplicidade",
        json={"nome_civil": "Maria Teste"},
    )
    assert resp_sem_token.status_code == 401

    token_leitura = criar_access_token(
        subject=str(uuid.uuid4()),
        perfil="saude_restrito",
        permissoes=["cadastro:read", "saude:read"],
    )
    headers = {"Authorization": f"Bearer {token_leitura}"}

    resp_patch = await client.patch(
        f"/api/v1/cadastro/pessoas/{uuid.uuid4()}",
        json={"nome_civil": "Alterado"},
        headers=headers,
    )
    assert resp_patch.status_code == 403

    resp_delete = await client.delete(
        f"/api/v1/cadastro/pessoas/{uuid.uuid4()}",
        headers=headers,
    )
    assert resp_delete.status_code == 403

    resp_hist_post = await client.post(
        f"/api/v1/cadastro/pessoas/{uuid.uuid4()}/historico-residencia",
        json={"aldeia_id": str(uuid.uuid4()), "data_inicio": "2024-01-01"},
        headers=headers,
    )
    assert resp_hist_post.status_code == 403

    resp_csv = await client.post(
        "/api/v1/cadastro/pessoas/importar-csv",
        files={"arquivo": ("pessoas.csv", b"nome_civil\nMaria\n", "text/csv")},
        headers=headers,
    )
    assert resp_csv.status_code == 403
