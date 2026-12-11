# SISIND — Sistema de Acompanhamento dos Povos Indígenas

Monorepo do projeto **SISIND**, estruturado como **monólito modular** com backend em **FastAPI + PostgreSQL/PostGIS** e aplicativo multiplataforma em **Flutter (Android + Web)**.

## Decisões-chave deste repositório

- **Arquitetura**: Monólito modular com schemas isolados no PostgreSQL (`core`, `cadastro`, `educacao`, `saude`, `assistencia`).
- **Conectividade (Online-first)**: Como as equipes de campo utilizam **Starlink**, o aplicativo Flutter opera em modo **online-first** (sem sincronização offline local via SQLite/Drift/Isar), reduzindo drasticamente a complexidade de resolução de conflitos no MVP.
- **Banco de dados e nuvem**:
  - Desenvolvimento local via **Docker Compose** (PostgreSQL 16 + PostGIS + `pg_trgm` + `unaccent`).
  - Banco gerenciado em nuvem conectado ao projeto **Supabase** (`https://zkjozhwmphvpcysfopps.supabase.co`).
  - **Atenção (LGPD)**: enquanto o projeto estiver no plano gratuito do Supabase, utilize **apenas dados fictícios/de teste**. Migre para plano pago (com backups automáticos e região/salvaguardas adequadas) antes de inserir dados reais.

## Estrutura do repositório

```text
SISIND/
├── .github/                  # GitHub Actions (CI) e Dependabot
├── backend/                  # API FastAPI + SQLAlchemy 2 + Alembic + PostGIS
│   ├── app/
│   │   ├── core/             # Config, banco, segurança (JWT/RBAC), auditoria
│   │   └── modules/
│   │       ├── cadastro/     # Módulo principal (models, schemas, repository, service, router)
│   │       ├── educacao/     # Módulo futuro
│   │       ├── saude/        # Módulo futuro (acesso mais restrito)
│   │       └── assistencia/  # Módulo futuro
│   ├── migrations/           # Migrações Alembic
│   └── tests/                # Testes automatizados (pytest)
├── app/                      # App Flutter (Android + Web, online-first)
│   └── lib/
│       ├── core/             # Config, rede (Dio), tema, auth (Riverpod), rotas (go_router)
│       └── modules/cadastro/ # Camadas data / domain / presentation
├── infra/                    # Dockerfile, docker-compose.yml e scripts SQL (Postgres/Supabase)
└── docs/                     # Roteiro, arquitetura e governança LGPD/CARE
```

## Primeiros passos (Local)

### 1. Configurar variáveis de ambiente

Copie `backend/.env.example` para `backend/.env` e ajuste as credenciais (nunca faça commit do arquivo `.env`).

### 2. Subir PostgreSQL/PostGIS + API com Docker Compose

```bash
docker compose -f infra/docker-compose.yml up --build
```

A API ficará disponível em `http://localhost:8000` e a documentação interativa OpenAPI em `http://localhost:8000/docs`.

### 3. Rodar migrações do banco

Com o ambiente Python local ou dentro do container:

```bash
cd backend
alembic upgrade head
```

### 4. Preparar o Supabase (homologação / nuvem)

1. Acesse o **SQL Editor** do projeto `SISIND` no Supabase (`https://zkjozhwmphvpcysfopps.supabase.co`).
2. Execute o script `infra/supabase/00_setup_extensions_and_schemas.sql` para habilitar `postgis`, `pg_trgm`, `unaccent` e criar os schemas (`core`, `cadastro`, `educacao`, `saude`, `assistencia`).
3. Configure `DATABASE_URL` no `backend/.env` usando a string de conexão do **Session Pooler** do Supabase (compatível com IPv4) e rode `alembic upgrade head`.

### 5. Executar o app Flutter

```bash
cd app
flutter pub get
flutter run -d chrome --dart-define=API_BASE_URL=http://localhost:8000
```

## Convenções de Git

- Branch principal protegida: `main`
- Branch de integração: `develop`
- Commits no padrão [Conventional Commits](https://www.conventionalcommits.org/pt-br/) (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`).

## Documentação

- [Roteiro do Projeto](docs/roteiro.md)
- [Arquitetura e Decisões (ADRs)](docs/arquitetura.md)
- [Segurança, LGPD e Ética de Dados Indígenas](docs/governanca-lgpd.md)
