-- =============================================================================
-- SISIND — Preparação inicial no Supabase
-- Projeto: https://zkjozhwmphvpcysfopps.supabase.co
--
-- Execute este script uma única vez no SQL Editor do Supabase antes de rodar
-- as migrações do Alembic (`alembic upgrade head`).
--
-- AVISO LGPD: Enquanto estiver no plano gratuito do Supabase, utilize APENAS
-- dados fictícios/homologação. Não armazene dados reais de pessoas indígenas
-- sem plano pago com backup automático e governança LGPD definida.
-- =============================================================================

-- No Supabase, extensões ficam preferencialmente no schema `extensions`
CREATE SCHEMA IF NOT EXISTS extensions;

CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA extensions;
CREATE EXTENSION IF NOT EXISTS pg_trgm WITH SCHEMA extensions;
CREATE EXTENSION IF NOT EXISTS unaccent WITH SCHEMA extensions;
CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA extensions;

-- Schemas dos módulos do monólito modular SISIND
CREATE SCHEMA IF NOT EXISTS core;
CREATE SCHEMA IF NOT EXISTS cadastro;
CREATE SCHEMA IF NOT EXISTS educacao;
CREATE SCHEMA IF NOT EXISTS saude;
CREATE SCHEMA IF NOT EXISTS assistencia;

-- Garante que PostGIS e extensões fiquem no search_path para a role padrão do banco
ALTER DATABASE postgres SET search_path TO public, extensions, core, cadastro;
