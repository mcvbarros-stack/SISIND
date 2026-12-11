# Arquitetura e Decisões Técnicas (ADRs) — SISIND

## ADR-001: Monólito Modular com Schemas Isolados

- **Decisão**: Um único backend FastAPI e um único banco PostgreSQL + PostGIS, separados por módulos independentes (`core`, `cadastro`, `educacao`, `saude`, `assistencia`).
- **Isolamento**:
  - Cada módulo possui seu próprio *schema* no PostgreSQL.
  - Módulos futuros (`educacao`, `saude`, `assistencia`) podem referenciar `cadastro.pessoa.id` via chave estrangeira UUID no banco, **sem importar código Python** de `app/modules/cadastro`.
- **Convenções de banco**:
  - Chaves primárias `UUID` v4.
  - Colunas padrão `criado_em`, `atualizado_em` e `excluido_em` (exclusão lógica).
  - Extensões obrigatórias: `postgis`, `pg_trgm`, `unaccent`, `pgcrypto`.

## ADR-002: Operação Online-first (Starlink)

- **Contexto**: As equipes técnicas de campo utilizam conectividade via **Starlink**.
- **Decisão**: O aplicativo Flutter (Android + Web) opera em modo **online-first**, comunicando-se diretamente com a API REST via `dio`, sem banco local SQLite/Drift/Isar nem engine de sincronização/resolução de conflitos.
- **Consequências**:
  - Redução significativa do tempo de desenvolvimento e manutenção do MVP.
  - Menor superfície de risco LGPD (dados sensíveis não ficam armazenados em dispositivos móveis em campo).
  - Como o app separa `data / domain / presentation`, uma camada de cache/fila offline poderá ser introduzida futuramente apenas se surgirem frentes de trabalho sem cobertura.

## ADR-003: Banco Local (Docker) e Nuvem (Supabase Free → Pago)

- **Desenvolvimento local**: `infra/docker-compose.yml` com `postgis/postgis:16-3.4`.
- **Homologação / Nuvem**: Projeto Supabase `SISIND` (`https://zkjozhwmphvpcysfopps.supabase.co`).
- **Atenção na conexão com Supabase**:
  - Prefira a string de conexão do **Session Pooler** (porta `5432`) para evitar incompatibilidades de redes IPv4 locais.
  - O plano gratuito pausa após 7 dias sem uso e tem limite de 500 MB sem PITR. **Não insira dados reais no plano gratuito**; realize o upgrade para plano pago antes do piloto com dados reais.
- **Portabilidade**: O backend é empacotado em Docker (`infra/backend.Dockerfile`) e usa SQLAlchemy/Alembic padrão, permitindo migrar facilmente para Cloud SQL (GCP São Paulo) ou RDS (AWS São Paulo) quando necessário.
