"""Testes de validação, mascaramento LGPD e RBAC para Terras Indígenas e Aldeias."""

import uuid
from datetime import UTC, datetime
from decimal import Decimal

import pytest
from httpx import AsyncClient
from pydantic import ValidationError

from app.core.security import criar_access_token
from app.modules.cadastro.schemas import (
    AldeiaCreate,
    AldeiaRead,
    TerraIndigenaCreate,
)
from app.modules.cadastro.territorios_service import _mascarar_aldeia


def test_terra_indigena_suporta_varios_municipios_e_estados() -> None:
    payload = TerraIndigenaCreate(
        nome="TI Yanomami",
        codigo_funai="36001",
        codigo_ibge="14001",
        pais_id=uuid.uuid4(),
        estado_ids=[uuid.uuid4(), uuid.uuid4()],
        municipio_ids=[uuid.uuid4(), uuid.uuid4(), uuid.uuid4()],
        situacao_fundiaria="Regularizada",
        modalidade="Tradicionalmente Ocupada",
        area_ha=Decimal("9664975.0000"),
        cr_funai="CR Roraima",
        observacoes="Abrange múltiplos municípios nos estados de Roraima e Amazonas.",
    )
    assert len(payload.estado_ids) == 2
    assert len(payload.municipio_ids) == 3
    assert payload.codigo_funai == "36001"
    assert payload.codigo_ibge == "14001"


def test_aldeia_valida_intervalo_coordenadas_geograficas() -> None:
    with pytest.raises(ValidationError):
        AldeiaCreate(
            nome="Aldeia Inválida",
            municipio_id=uuid.uuid4(),
            latitude=Decimal("95.000000"),
            longitude=Decimal("-60.000000"),
        )


def test_mascaramento_coordenadas_aldeia_lgpd() -> None:
    agora = datetime.now(UTC)
    aldeia = AldeiaRead(
        id=uuid.uuid4(),
        nome="Aldeia Teste",
        codigo_funai="ALD-01",
        codigo_ibge="140010001",
        terra_indigena_id=None,
        municipio_id=uuid.uuid4(),
        estado_id=uuid.uuid4(),
        pais_id=uuid.uuid4(),
        latitude=Decimal("2.823500"),
        longitude=Decimal("-60.675800"),
        coordenada_restrita=True,
        contexto_territorial="TERRA_INDIGENA",
        dsei="DSEI Leste de Roraima",
        polo_base="Boa Vista",
        populacao_estimada=180,
        acesso_internet="Starlink",
        observacoes=None,
        criado_em=agora,
        atualizado_em=agora,
    )
    mascarada = _mascarar_aldeia(aldeia.model_copy(), pode_ver_coordenadas=False)
    assert mascarada.latitude is None
    assert mascarada.longitude is None

    autorizada = _mascarar_aldeia(aldeia.model_copy(), pode_ver_coordenadas=True)
    assert autorizada.latitude == Decimal("2.823500")
    assert autorizada.longitude == Decimal("-60.675800")


@pytest.mark.asyncio
async def test_rotas_territorios_exigem_autenticacao_e_permissao(client: AsyncClient) -> None:
    resp_sem_token = await client.get("/api/v1/cadastro/terras-indigenas")
    assert resp_sem_token.status_code == 401

    token_somente_leitura = criar_access_token(
        subject=str(uuid.uuid4()),
        perfil="saude_restrito",
        permissoes=["cadastro:read", "saude:read"],
    )
    resp_sem_escrita = await client.post(
        "/api/v1/cadastro/terras-indigenas",
        json={"nome": "TI Teste"},
        headers={"Authorization": f"Bearer {token_somente_leitura}"},
    )
    assert resp_sem_escrita.status_code == 403

    resp_aldeia_sem_escrita = await client.delete(
        f"/api/v1/cadastro/aldeias/{uuid.uuid4()}",
        headers={"Authorization": f"Bearer {token_somente_leitura}"},
    )
    assert resp_aldeia_sem_escrita.status_code == 403
