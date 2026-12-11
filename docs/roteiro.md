# Roteiro do Projeto SISIND — Sistema de Acompanhamento dos Povos Indígenas

Este documento adapta o roteiro inicial à realidade operacional do **SISIND**:
- Repositório GitHub: `https://github.com/mcvbarros-stack/SISIND.git`
- Banco em nuvem (homologação inicial): Supabase `https://zkjozhwmphvpcysfopps.supabase.co`
- Conectividade em campo: **Starlink** (dispensa sincronização offline no MVP).

---

## Fase 0: Fundamentos (1 a 2 semanas)

- [ ] Definir escopo do MVP e perfis de usuários (equipe de campo, escritório, gestores).
- [ ] Consolidar governança de dados (ver `docs/governanca-lgpd.md`) antes de carregar dados reais.
- [x] Criar repositório GitHub e estrutura inicial do monorepo (`backend/`, `app/`, `infra/`, `docs/`).
- [ ] Configurar proteção da branch `main`, branch `develop`, Dependabot e *secret scanning* no GitHub.
- [x] Configurar Docker Compose local (PostgreSQL/PostGIS + FastAPI) e script SQL de preparação do Supabase.

## Fase 1: Base técnica (2 semanas)

- [x] Esqueleto FastAPI com variáveis de ambiente, SQLAlchemy 2 assíncrono, Alembic, logging e `/health`.
- [x] Base de autenticação JWT/Argon2, RBAC por módulo e tabela `core.auditoria`.
- [x] Implementar endpoints completos de login (`/api/v1/auth/token`), `/api/v1/auth/me` e gestão de usuários (`/api/v1/auth/usuarios`) com RBAC por módulo.
- [x] Pipeline CI no GitHub Actions (`ruff`, `pytest`, build Docker e `flutter analyze/test`).
- [x] Esqueleto Flutter (Android + Web, online-first) com Riverpod, `go_router` e `dio`.

## Fase 2: Tabelas de apoio (2 semanas)

- [x] Modelagem e endpoints iniciais de `pais`, `estado`, `municipio` e `etnia` (protegidos por RBAC).
- [x] Criar scripts de *seed* oficial do IBGE (`scripts/seed_referencia.py` e `scripts/seed_municipios_ibge.py`) e popular países ISO + 27 estados no Supabase.
- [x] Criar carga inicial de etnias e línguas a partir de fontes oficiais (incluindo povos transfronteiriços Warao, Pemón, Aymara, Quechua, Guarani, Yanomami) no Supabase.

## Fase 3: Territórios e instituições (3 semanas)

- [x] Criar migração Alembic (`0002_territorios_pessoas_e_rls.py`) e aplicar no Supabase as tabelas `terra_indigena`, `aldeia`, `instituicao`, `pessoa`, `pessoa_documento`, `pessoa_residencia_historico` e `pessoa_migracao` com índices PostGIS/trigram e RLS.
- [ ] CRUD de Terras Indígenas com importação de polígonos oficiais da FUNAI e consultas espaciais PostGIS (`ST_Contains` / `ST_Intersects`).
- [ ] CRUD de aldeias com captura de coordenadas GPS no app Flutter e mascaramento para perfis restritos.
- [ ] CRUD de instituições (escolas, UBS, ONGs, abrigos) com vínculo territorial.

## Fase 4: Cadastro de pessoas e migração (3 a 4 semanas)

- [ ] Gerar migração Alembic para `pessoa`, `pessoa_documento`, `pessoa_residencia_historico` e `pessoa_migracao`.
- [ ] Busca tolerante a grafia (`pg_trgm` + `unaccent`) e detecção de duplicidade (nome, nascimento e nome da mãe).
- [ ] Fluxo de migração indígena (Venezuela, Bolívia e demais países).
- [ ] Importação em lote via CSV para planilhas legadas (se aplicável).

## Fase 5: Piloto e produção (2 semanas)

> *Nota*: Como as equipes utilizam **Starlink**, a etapa de sincronização offline foi removida do caminho crítico do MVP, encurtando a Fase 5 diretamente para testes integrados, homologação e piloto em campo.

- [ ] Migrar Supabase para plano pago (com backups automáticos e *point-in-time recovery*) e definir hospedagem de produção da API (Render / Cloud Run em São Paulo).
- [ ] Realizar piloto em uma região com treinamento e coleta de feedback.

## Fase 6: Próximos módulos

- [ ] Replicar o padrão modular em `modules/educacao`, `modules/saude` (com permissões reforçadas e auditoria de leitura) e `modules/assistencia`.
