"""Testes de validação, mascaramento LGPD e RBAC para Instituições e Migração Indígena."""

import uuid
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from httpx import AsyncClient
from pydantic import ValidationError

from app.core.security import criar_access_token
from app.modules.cadastro.instituicoes_migracao_service import _mascarar_instituicao
from app.modules.cadastro.schemas import (
    InstituicaoCreate,
    InstituicaoRead,
    PessoaMigracaoCreate,
)


def test_instituicao_exige_latitude_e_longitude_juntas() -> None:
    with pytest.raises(ValidationError):
        InstituicaoCreate(
            tipo="ABRIGO",
            nome="Abrigo Indígena Pintolândia",
            latitude=Decimal("2.819500"),
            longitude=None,
        )

    valida = InstituicaoCreate(
        tipo="UBS",
        nome="UBS Indígena Surucucu",
        codigo_cnes="2345678",
        latitude=Decimal("2.832100"),
        longitude=Decimal("-63.648900"),
        coordenada_restrita=True,
    )
    assert valida.tipo == "UBS"
    assert valida.codigo_cnes == "2345678"


def test_mascaramento_coordenadas_instituicao_lgpd() -> None:
    agora = datetime.now(UTC)
    inst = InstituicaoRead(
        id=uuid.uuid4(),
        tipo="ABRIGO",
        nome="Abrigo Warao",
        cnpj=None,
        codigo_inep=None,
        codigo_cnes=None,
        endereco="Boa Vista - RR",
        telefone=None,
        email=None,
        responsavel=None,
        latitude=Decimal("2.823500"),
        longitude=Decimal("-60.675800"),
        coordenada_restrita=True,
        municipio_id=None,
        estado_id=None,
        pais_id=None,
        aldeia_id=None,
        terra_indigena_id=None,
        observacoes=None,
        criado_em=agora,
        atualizado_em=agora,
    )
    mascarada = _mascarar_instituicao(inst.model_copy(), pode_ver_coordenadas=False)
    assert mascarada.latitude is None
    assert mascarada.longitude is None

    autorizada = _mascarar_instituicao(inst.model_copy(), pode_ver_coordenadas=True)
    assert autorizada.latitude == Decimal("2.823500")
    assert autorizada.longitude == Decimal("-60.675800")


def test_migracao_valida_documento_e_datas() -> None:
    with pytest.raises(ValidationError):
        PessoaMigracaoCreate(
            pessoa_id=uuid.uuid4(),
            pais_origem_id=uuid.uuid4(),
            documento_tipo="SEM_DOCUMENTO",
            documento_numero="12345",
        )

    with pytest.raises(ValidationError):
        PessoaMigracaoCreate(
            pessoa_id=uuid.uuid4(),
            pais_origem_id=uuid.uuid4(),
            data_entrada=date(2025, 6, 10),
            data_acolhimento=date(2025, 5, 1),
        )

    valida = PessoaMigracaoCreate(
        pessoa_id=uuid.uuid4(),
        pais_origem_id=uuid.uuid4(),
        cidade_origem="Tucupita (Delta Amacuro)",
        data_entrada=date(2025, 3, 15),
        ponto_entrada="Pacaraima - RR",
        situacao_migratoria="SOLICITANTE_REFUGIO",
        documento_tipo="PROTOCOLO_REFUGIO",
        documento_numero="PR-2025-00981",
        documento_validade=date(2026, 3, 15),
        data_acolhimento=date(2025, 3, 20),
        acompanhamento_acnur_oim=True,
    )
    assert valida.situacao_migratoria == "SOLICITANTE_REFUGIO"
    assert valida.acompanhamento_acnur_oim is True


@pytest.mark.asyncio
async def test_rotas_instituicoes_e_migracoes_exigem_auth_e_rbac(client: AsyncClient) -> None:
    resp_inst = await client.get("/api/v1/cadastro/instituicoes")
    assert resp_inst.status_code == 401

    resp_mig = await client.get("/api/v1/cadastro/migracoes")
    assert resp_mig.status_code == 401

    token_leitura = criar_access_token(
        subject=str(uuid.uuid4()),
        perfil="saude_restrito",
        permissoes=["cadastro:read", "saude:read"],
    )
    headers = {"Authorization": f"Bearer {token_leitura}"}

    resp_post_inst = await client.post(
        "/api/v1/cadastro/instituicoes",
        json={"tipo": "ONG", "nome": "ONG Parceira"},
        headers=headers,
    )
    assert resp_post_inst.status_code == 403

    resp_post_mig = await client.post(
        "/api/v1/cadastro/migracoes",
        json={
            "pessoa_id": str(uuid.uuid4()),
            "pais_origem_id": str(uuid.uuid4()),
        },
        headers=headers,
    )
    assert resp_post_mig.status_code == 403
