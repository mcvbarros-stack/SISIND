-- =============================================================================
-- SISIND — Inicialização do PostgreSQL local (Docker Compose)
-- Extensões necessárias: PostGIS, pg_trgm, unaccent, pgcrypto
-- Um schema isolado por módulo do monólito modular
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Schemas do sistema
CREATE SCHEMA IF NOT EXISTS core;
CREATE SCHEMA IF NOT EXISTS cadastro;
CREATE SCHEMA IF NOT EXISTS educacao;
CREATE SCHEMA IF NOT EXISTS saude;
CREATE SCHEMA IF NOT EXISTS assistencia;
