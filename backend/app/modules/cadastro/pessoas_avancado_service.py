"""Serviços avançados de Pessoas: edição, duplicidade, histórico de residência e CSV."""

import csv
import io
import unicodedata
import uuid
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from difflib import SequenceMatcher
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import registrar_auditoria
from app.modules.cadastro.models import Pessoa
from app.modules.cadastro.pessoas_avancado_repository import (
    PessoaAvancadoRepository,
    ResidenciaHistoricoRepository,
)
from app.modules.cadastro.repository import PessoaRepository
from app.modules.cadastro.schemas import (
    CsvImportErroLinha,
    CsvImportResumo,
    EnderecoCreate,
    PessoaCreate,
    PessoaDadosIndigenasCreate,
    PessoaDuplicidadeCandidato,
    PessoaDuplicidadeCheck,
    PessoaDuplicidadeResponse,
    PessoaRead,
    PessoaUpdate,
    ResidenciaHistoricoCreate,
    ResidenciaHistoricoRead,
    ResidenciaHistoricoUpdate,
)
from app.modules.cadastro.service import _mascarar_coordenadas_pessoa


def _normalizar_texto(texto: str | None) -> str:
    if not texto:
        return ""
    sem_acento = "".join(
        ch for ch in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(ch)
    )
    return " ".join(sem_acento.lower().split())


def _limpar_digitos(valor: str | None) -> str | None:
    if not valor:
        return None
    limpo = "".join(ch for ch in valor if ch.isdigit())
    return limpo or None


def _similaridade(a: str | None, b: str | None) -> float:
    na, nb = _normalizar_texto(a), _normalizar_texto(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0
    return SequenceMatcher(None, na, nb).ratio()


def avaliar_duplicidade_candidatos(
    *,
    nome_civil: str,
    nome_indigena: str | None,
    data_nascimento: date | None,
    nome_mae: str | None,
    cpf: str | None,
    candidatos: list[Any],
) -> list[PessoaDuplicidadeCandidato]:
    """Pontua candidatos de duplicidade por CPF, nome, data de nascimento e nome da mãe."""
    cpf_limpo = _limpar_digitos(cpf)
    resultados: list[PessoaDuplicidadeCandidato] = []

    for cand in candidatos:
        motivos: list[str] = []
        score = 0

        cand_cpf = _limpar_digitos(getattr(cand, "cpf", None))
        if cpf_limpo and cand_cpf and cpf_limpo == cand_cpf:
            motivos.append("CPF idêntico")
            score = 100

        sim_nome = max(
            _similaridade(nome_civil, getattr(cand, "nome_civil", None)),
            _similaridade(nome_indigena, getattr(cand, "nome_indigena", None)),
        )
        mesmo_nasc = (
            data_nascimento is not None
            and getattr(cand, "data_nascimento", None) == data_nascimento
        )
        sim_mae = _similaridade(nome_mae, getattr(cand, "nome_mae", None))

        if sim_nome >= 0.80 and mesmo_nasc and sim_mae >= 0.75:
            motivos.append("Nome, data de nascimento e nome da mãe compatíveis")
            score = max(score, 95)
        elif sim_nome >= 0.80 and mesmo_nasc:
            motivos.append("Nome e data de nascimento compatíveis")
            score = max(score, 80)
        elif sim_nome >= 0.80 and sim_mae >= 0.75:
            motivos.append("Nome e nome da mãe compatíveis")
            score = max(score, 75)
        elif sim_nome >= 0.92:
            motivos.append("Nome muito semelhante")
            score = max(score, 65)

        if score >= 65:
            resultados.append(
                PessoaDuplicidadeCandidato(
                    id=cand.id,
                    nome_civil=cand.nome_civil,
                    nome_indigena=getattr(cand, "nome_indigena", None),
                    data_nascimento=getattr(cand, "data_nascimento", None),
                    nome_mae=getattr(cand, "nome_mae", None),
                    cpf=cand_cpf,
                    score=score,
                    motivos=motivos,
                )
            )

    resultados.sort(key=lambda c: (-c.score, c.nome_civil))
    return resultados


def _parsear_data_csv(valor: str | None) -> date | None:
    if not valor or not valor.strip():
        return None
    texto = valor.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(texto, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Data inválida '{texto}' (use AAAA-MM-DD ou DD/MM/AAAA).")


def _parsear_bool_csv(valor: str | None) -> bool:
    if not valor:
        return False
    return _normalizar_texto(valor) in {"1", "true", "sim", "s", "yes", "y", "verdadeiro"}


def _parsear_decimal_csv(valor: str | None) -> Decimal | None:
    if not valor or not valor.strip():
        return None
    normalizado = valor.strip().replace(",", ".")
    try:
        return Decimal(normalizado)
    except InvalidOperation as exc:
        raise ValueError(f"Coordenada numérica inválida: '{valor}'.") from exc


def _normalizar_raca_csv(valor: str | None) -> str | None:
    if not valor or not valor.strip():
        return None
    mapa = {
        "branca": "BRANCA",
        "branco": "BRANCA",
        "b": "BRANCA",
        "preta": "PRETA",
        "preto": "PRETA",
        "negra": "PRETA",
        "negro": "PRETA",
        "n": "PRETA",
        "parda": "PARDA",
        "pardo": "PARDA",
        "p": "PARDA",
        "amarela": "AMARELA",
        "amarelo": "AMARELA",
        "indigena": "INDIGENA",
        "indio": "INDIGENA",
        "i": "INDIGENA",
        "nao declarada": "NAO_DECLARADA",
        "nao_declarada": "NAO_DECLARADA",
    }
    chave = _normalizar_texto(valor)
    if chave not in mapa:
        raise ValueError(f"Raça/cor inválida: '{valor}'.")
    return mapa[chave]


def parsear_csv_pessoas(conteudo: bytes) -> list[tuple[int, dict[str, str]]]:
    """Decodifica CSV (UTF-8-SIG/UTF-8/Latin-1, separador ',' ou ';') com headers normalizados."""
    texto: str | None = None
    for enc in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            texto = conteudo.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    if texto is None or not texto.strip():
        raise ValueError("Arquivo CSV vazio ou com codificação não suportada.")

    primeira_linha = texto.splitlines()[0]
    delimitador = ";" if primeira_linha.count(";") >= primeira_linha.count(",") else ","

    reader = csv.DictReader(io.StringIO(texto), delimiter=delimitador)
    if not reader.fieldnames:
        raise ValueError("Cabeçalho CSV ausente.")

    linhas: list[tuple[int, dict[str, str]]] = []
    for idx, row in enumerate(reader, start=2):
        normalizada: dict[str, str] = {}
        for k, v in row.items():
            if k is None:
                continue
            chave = _normalizar_texto(k).replace(" ", "_").replace("-", "_")
            normalizada[chave] = (v or "").strip()
        if any(normalizada.values()):
            linhas.append((idx, normalizada))
    return linhas


def _pessoa_para_read(pessoa: Pessoa, pode_ver_coordenadas: bool) -> PessoaRead:
    """Converte Pessoa ORM filtrando endereços e dados indígenas excluídos logicamente."""
    enderecos_ativos = [e for e in (pessoa.enderecos or []) if e.excluido_em is None]
    pdi_ativo = (
        pessoa.dados_indigenas
        if pessoa.dados_indigenas and pessoa.dados_indigenas.excluido_em is None
        else None
    )
    read = PessoaRead.model_validate(
        {
            "id": pessoa.id,
            "nome_civil": pessoa.nome_civil,
            "nome_indigena": pessoa.nome_indigena,
            "nome_social": pessoa.nome_social,
            "cpf": pessoa.cpf,
            "email": pessoa.email,
            "estado_civil_id": pessoa.estado_civil_id,
            "data_nascimento": pessoa.data_nascimento,
            "sexo": pessoa.sexo,
            "naturalidade": pessoa.naturalidade,
            "nacionalidade": pessoa.nacionalidade,
            "raca_cor": pessoa.raca_cor,
            "tipo_sanguineo": pessoa.tipo_sanguineo,
            "nome_mae": pessoa.nome_mae,
            "nome_pai": pessoa.nome_pai,
            "base_legal_lgpd": pessoa.base_legal_lgpd,
            "consentimento_registrado": pessoa.consentimento_registrado,
            "aldeia_atual_id": pessoa.aldeia_atual_id,
            "enderecos": enderecos_ativos,
            "dados_indigenas": pdi_ativo,
            "criado_em": pessoa.criado_em,
            "atualizado_em": pessoa.atualizado_em,
        }
    )
    return _mascarar_coordenadas_pessoa(read, pode_ver_coordenadas)


class PessoasAvancadoService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.pessoas = PessoaAvancadoRepository(db)
        self.pessoas_base = PessoaRepository(db)
        self.historico = ResidenciaHistoricoRepository(db)

    async def listar_pessoas(
        self,
        *,
        busca: str | None = None,
        raca_cor: str | None = None,
        etnia_id: uuid.UUID | None = None,
        aldeia_id: uuid.UUID | None = None,
        terra_indigena_id: uuid.UUID | None = None,
        data_nascimento: date | None = None,
        limit: int = 50,
        offset: int = 0,
        pode_ver_coordenadas: bool = False,
    ) -> list[PessoaRead]:
        itens = await self.pessoas.list_pessoas_filtradas(
            busca=busca,
            raca_cor=raca_cor,
            etnia_id=etnia_id,
            aldeia_id=aldeia_id,
            terra_indigena_id=terra_indigena_id,
            data_nascimento=data_nascimento,
            limit=limit,
            offset=offset,
        )
        return [_pessoa_para_read(p, pode_ver_coordenadas) for p in itens]

    async def verificar_duplicidade(
        self,
        payload: PessoaDuplicidadeCheck,
    ) -> PessoaDuplicidadeResponse:
        candidatos_orm = await self.pessoas.buscar_candidatos_duplicidade(
            nome_civil=payload.nome_civil,
            nome_indigena=payload.nome_indigena,
            data_nascimento=payload.data_nascimento,
            nome_mae=payload.nome_mae,
            cpf=payload.cpf,
            ignorar_pessoa_id=payload.ignorar_pessoa_id,
        )
        candidatos = avaliar_duplicidade_candidatos(
            nome_civil=payload.nome_civil,
            nome_indigena=payload.nome_indigena,
            data_nascimento=payload.data_nascimento,
            nome_mae=payload.nome_mae,
            cpf=payload.cpf,
            candidatos=candidatos_orm,
        )
        return PessoaDuplicidadeResponse(
            possui_possiveis_duplicatas=len(candidatos) > 0,
            candidatos=candidatos,
        )

    async def criar_pessoa_com_duplicidade(
        self,
        payload: PessoaCreate,
        *,
        ignorar_duplicidade: bool = False,
        usuario_id: uuid.UUID | None = None,
        pode_ver_coordenadas: bool = False,
    ) -> PessoaRead:
        if payload.cpf:
            existente = await self.pessoas.get_by_cpf(payload.cpf)
            if existente:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Já existe uma pessoa cadastrada com este CPF.",
                )

        if not ignorar_duplicidade:
            check = await self.verificar_duplicidade(
                PessoaDuplicidadeCheck(
                    nome_civil=payload.nome_civil,
                    nome_indigena=payload.nome_indigena,
                    data_nascimento=payload.data_nascimento,
                    nome_mae=payload.nome_mae,
                    cpf=payload.cpf,
                )
            )
            fortes = [c for c in check.candidatos if c.score >= 75]
            if fortes:
                resumo = "; ".join(f"{c.nome_civil} ({', '.join(c.motivos)})" for c in fortes[:3])
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=(
                        f"Possível duplicidade detectada: {resumo}. "
                        "Use 'ignorar_duplicidade=true' para confirmar novo cadastro."
                    ),
                )

        pessoa = await self.pessoas_base.create(payload)
        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="cadastro",
            tabela_nome="pessoa",
            registro_id=pessoa.id,
            usuario_id=usuario_id,
            dados_novos={
                "nome_civil": pessoa.nome_civil,
                "raca_cor": pessoa.raca_cor,
                "possui_dados_indigenas": payload.dados_indigenas is not None,
                "qtd_enderecos": len(payload.enderecos),
                "ignorar_duplicidade": ignorar_duplicidade,
            },
        )
        await self.db.commit()
        recarregada = await self.pessoas.get_by_id(pessoa.id)
        assert recarregada is not None
        return _pessoa_para_read(recarregada, pode_ver_coordenadas)

    async def atualizar_pessoa(
        self,
        pessoa_id: uuid.UUID,
        payload: PessoaUpdate,
        *,
        usuario_id: uuid.UUID | None = None,
        pode_ver_coordenadas: bool = False,
    ) -> PessoaRead:
        pessoa = await self.pessoas.get_by_id(pessoa_id)
        if not pessoa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pessoa não encontrada.",
            )

        if payload.cpf and payload.cpf != pessoa.cpf:
            existente = await self.pessoas.get_by_cpf(payload.cpf)
            if existente and existente.id != pessoa.id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Já existe outra pessoa cadastrada com este CPF.",
                )

        raca_final = payload.raca_cor if "raca_cor" in payload.model_fields_set else pessoa.raca_cor
        pdi_atual_ativo = (
            pessoa.dados_indigenas is not None and pessoa.dados_indigenas.excluido_em is None
        )
        if "dados_indigenas" in payload.model_fields_set:
            pdi_final_existe = payload.dados_indigenas is not None
        else:
            pdi_final_existe = pdi_atual_ativo

        if raca_final == "INDIGENA" and not pdi_final_existe:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    "Quando 'raca_cor' for 'INDIGENA', o bloco 'dados_indigenas' é obrigatório."
                ),
            )
        if raca_final != "INDIGENA" and payload.dados_indigenas is not None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    "O bloco 'dados_indigenas' só deve ser informado quando 'raca_cor' "
                    "for 'INDIGENA'."
                ),
            )

        anteriores = {
            "nome_civil": pessoa.nome_civil,
            "raca_cor": pessoa.raca_cor,
            "aldeia_atual_id": str(pessoa.aldeia_atual_id) if pessoa.aldeia_atual_id else None,
        }
        await self.pessoas.update_pessoa(pessoa, payload)
        await registrar_auditoria(
            self.db,
            acao="UPDATE",
            schema_nome="cadastro",
            tabela_nome="pessoa",
            registro_id=pessoa.id,
            usuario_id=usuario_id,
            dados_anteriores=anteriores,
            dados_novos={
                "nome_civil": pessoa.nome_civil,
                "raca_cor": pessoa.raca_cor,
                "aldeia_atual_id": str(pessoa.aldeia_atual_id) if pessoa.aldeia_atual_id else None,
            },
        )
        await self.db.commit()
        recarregada = await self.pessoas.get_by_id(pessoa.id)
        assert recarregada is not None
        return _pessoa_para_read(recarregada, pode_ver_coordenadas)

    async def excluir_pessoa(
        self,
        pessoa_id: uuid.UUID,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> None:
        pessoa = await self.pessoas.get_by_id(pessoa_id)
        if not pessoa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pessoa não encontrada.",
            )
        await self.pessoas.soft_delete_pessoa(pessoa)
        await registrar_auditoria(
            self.db,
            acao="DELETE",
            schema_nome="cadastro",
            tabela_nome="pessoa",
            registro_id=pessoa.id,
            usuario_id=usuario_id,
            dados_anteriores={"nome_civil": pessoa.nome_civil, "raca_cor": pessoa.raca_cor},
        )
        await self.db.commit()

    # -------------------------------------------------------------------------
    # Histórico de Residência
    # -------------------------------------------------------------------------

    async def listar_historico_residencia(
        self,
        pessoa_id: uuid.UUID,
    ) -> list[ResidenciaHistoricoRead]:
        pessoa = await self.pessoas.get_by_id(pessoa_id)
        if not pessoa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pessoa não encontrada.",
            )
        itens = await self.historico.list_by_pessoa(pessoa_id)
        return [ResidenciaHistoricoRead.model_validate(item) for item in itens]

    async def criar_historico_residencia(
        self,
        pessoa_id: uuid.UUID,
        payload: ResidenciaHistoricoCreate,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> ResidenciaHistoricoRead:
        pessoa = await self.pessoas.get_by_id(pessoa_id)
        if not pessoa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pessoa não encontrada.",
            )

        if payload.encerrar_anterior:
            await self.historico.encerrar_residencias_abertas(pessoa_id, payload.data_inicio)

        reg = await self.historico.create(pessoa_id, payload)
        if payload.data_fim is None and payload.aldeia_id is not None:
            pessoa.aldeia_atual_id = payload.aldeia_id
            await self.db.flush()

        await registrar_auditoria(
            self.db,
            acao="CREATE",
            schema_nome="cadastro",
            tabela_nome="pessoa_residencia_historico",
            registro_id=reg.id,
            usuario_id=usuario_id,
            dados_novos={
                "pessoa_id": str(pessoa_id),
                "aldeia_id": str(reg.aldeia_id) if reg.aldeia_id else None,
                "municipio_id": str(reg.municipio_id) if reg.municipio_id else None,
                "data_inicio": str(reg.data_inicio),
            },
        )
        await self.db.commit()
        recarregado = await self.historico.get_by_id(pessoa_id, reg.id)
        assert recarregado is not None
        return ResidenciaHistoricoRead.model_validate(recarregado)

    async def atualizar_historico_residencia(
        self,
        pessoa_id: uuid.UUID,
        historico_id: uuid.UUID,
        payload: ResidenciaHistoricoUpdate,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> ResidenciaHistoricoRead:
        reg = await self.historico.get_by_id(pessoa_id, historico_id)
        if not reg:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Registro de histórico de residência não encontrado.",
            )
        nova_inicio = payload.data_inicio if payload.data_inicio is not None else reg.data_inicio
        nova_fim = payload.data_fim if "data_fim" in payload.model_fields_set else reg.data_fim
        if nova_fim is not None and nova_fim < nova_inicio:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="A data_fim não pode ser anterior à data_inicio.",
            )

        await self.historico.update(reg, payload)
        await registrar_auditoria(
            self.db,
            acao="UPDATE",
            schema_nome="cadastro",
            tabela_nome="pessoa_residencia_historico",
            registro_id=reg.id,
            usuario_id=usuario_id,
            dados_novos={
                "data_inicio": str(reg.data_inicio),
                "data_fim": str(reg.data_fim) if reg.data_fim else None,
            },
        )
        await self.db.commit()
        recarregado = await self.historico.get_by_id(pessoa_id, reg.id)
        assert recarregado is not None
        return ResidenciaHistoricoRead.model_validate(recarregado)

    async def excluir_historico_residencia(
        self,
        pessoa_id: uuid.UUID,
        historico_id: uuid.UUID,
        *,
        usuario_id: uuid.UUID | None = None,
    ) -> None:
        reg = await self.historico.get_by_id(pessoa_id, historico_id)
        if not reg:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Registro de histórico de residência não encontrado.",
            )
        await self.historico.soft_delete(reg)
        await registrar_auditoria(
            self.db,
            acao="DELETE",
            schema_nome="cadastro",
            tabela_nome="pessoa_residencia_historico",
            registro_id=reg.id,
            usuario_id=usuario_id,
            dados_anteriores={"pessoa_id": str(pessoa_id)},
        )
        await self.db.commit()

    # -------------------------------------------------------------------------
    # Importação em Lote por CSV
    # -------------------------------------------------------------------------

    async def importar_csv(
        self,
        conteudo: bytes,
        *,
        simular: bool = False,
        ignorar_duplicados: bool = True,
        usuario_id: uuid.UUID | None = None,
    ) -> CsvImportResumo:
        try:
            linhas = parsear_csv_pessoas(conteudo)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(exc),
            ) from exc

        importados = 0
        duplicados = 0
        erros: list[CsvImportErroLinha] = []
        vistos_lote: set[tuple[str, str, str]] = set()
        cpfs_lote: set[str] = set()

        for num_linha, row in linhas:
            nome_civil = row.get("nome_civil") or row.get("nome") or ""
            try:
                if len(nome_civil.strip()) < 2:
                    raise ValueError("Coluna obrigatória 'nome_civil' ausente ou muito curta.")

                cpf = _limpar_digitos(row.get("cpf"))
                if cpf and len(cpf) != 11:
                    raise ValueError(f"CPF inválido '{row.get('cpf')}' (esperados 11 dígitos).")

                data_nasc = _parsear_data_csv(row.get("data_nascimento"))
                raca_cor = _normalizar_raca_csv(row.get("raca_cor") or row.get("raca"))
                nome_mae = row.get("nome_mae") or None
                nome_indigena = row.get("nome_indigena") or None

                chave_lote = (
                    _normalizar_texto(nome_civil),
                    str(data_nasc or ""),
                    _normalizar_texto(nome_mae),
                )
                duplicado_no_lote = (cpf is not None and cpf in cpfs_lote) or (
                    data_nasc is not None and chave_lote in vistos_lote
                )
                if duplicado_no_lote:
                    if ignorar_duplicados:
                        duplicados += 1
                        continue
                    raise ValueError("Registro duplicado dentro do próprio arquivo CSV.")

                check = await self.verificar_duplicidade(
                    PessoaDuplicidadeCheck(
                        nome_civil=nome_civil,
                        nome_indigena=nome_indigena,
                        data_nascimento=data_nasc,
                        nome_mae=nome_mae,
                        cpf=cpf,
                    )
                )
                if any(c.score >= 75 for c in check.candidatos):
                    if ignorar_duplicados:
                        duplicados += 1
                        continue
                    raise ValueError("Possível duplicidade já existente no banco de dados.")

                dados_indigenas: PessoaDadosIndigenasCreate | None = None
                if raca_cor == "INDIGENA":
                    etnia_nome = row.get("etnia_nome") or row.get("etnia") or None
                    etnia_orm = (
                        await self.pessoas.buscar_etnia_por_nome(etnia_nome) if etnia_nome else None
                    )
                    dados_indigenas = PessoaDadosIndigenasCreate(
                        etnia_id=etnia_orm.id if etnia_orm else None,
                        etnia_nome_informado=etnia_nome,
                        terra_indigena_nome_informado=(
                            row.get("terra_indigena_nome") or row.get("terra_indigena") or None
                        ),
                        aldeia_nome_informado=row.get("aldeia_nome") or row.get("aldeia") or None,
                        latitude=_parsear_decimal_csv(row.get("latitude")),
                        longitude=_parsear_decimal_csv(row.get("longitude")),
                        coordenada_restrita=True,
                    )

                enderecos: list[EnderecoCreate] = []
                if any(row.get(k) for k in ("logradouro", "bairro", "cep")):
                    enderecos.append(
                        EnderecoCreate(
                            logradouro=row.get("logradouro") or None,
                            numero=row.get("numero") or None,
                            bairro=row.get("bairro") or None,
                            cep=_limpar_digitos(row.get("cep")),
                            principal=True,
                            latitude=_parsear_decimal_csv(row.get("end_latitude")),
                            longitude=_parsear_decimal_csv(row.get("end_longitude")),
                            coordenada_restrita=True,
                        )
                    )

                pessoa_payload = PessoaCreate(
                    nome_civil=nome_civil,
                    nome_indigena=nome_indigena,
                    nome_social=row.get("nome_social") or None,
                    cpf=cpf,
                    email=row.get("email") or None,
                    data_nascimento=data_nasc,
                    sexo=row.get("sexo") or None,
                    naturalidade=row.get("naturalidade") or None,
                    nacionalidade=row.get("nacionalidade") or None,
                    raca_cor=raca_cor,  # type: ignore[arg-type]
                    tipo_sanguineo=(row.get("tipo_sanguineo") or None),  # type: ignore[arg-type]
                    nome_mae=nome_mae,
                    nome_pai=row.get("nome_pai") or None,
                    base_legal_lgpd=row.get("base_legal_lgpd") or "Importação em lote CSV",
                    consentimento_registrado=_parsear_bool_csv(row.get("consentimento_registrado")),
                    enderecos=enderecos,
                    dados_indigenas=dados_indigenas,
                )

                if not simular:
                    await self.pessoas_base.create(pessoa_payload)

                if cpf:
                    cpfs_lote.add(cpf)
                if data_nasc is not None:
                    vistos_lote.add(chave_lote)
                importados += 1
            except Exception as exc:  # noqa: BLE001
                erros.append(
                    CsvImportErroLinha(
                        linha=num_linha,
                        nome_civil=nome_civil or None,
                        erro=str(exc),
                    )
                )

        if not simular and importados > 0:
            await registrar_auditoria(
                self.db,
                acao="IMPORT_CSV",
                schema_nome="cadastro",
                tabela_nome="pessoa",
                usuario_id=usuario_id,
                dados_novos={
                    "total_linhas": len(linhas),
                    "importados": importados,
                    "duplicados_ignorados": duplicados,
                    "erros": len(erros),
                },
            )
            await self.db.commit()

        return CsvImportResumo(
            simulado=simular,
            total_linhas=len(linhas),
            importados=importados,
            duplicados_ignorados=duplicados,
            erros=len(erros),
            detalhes_erros=erros,
        )
