# Módulo Educação (Futuro)

- **Schema PostgreSQL**: `educacao`
- **Isolamento**: Não importar código Python de `app.modules.cadastro`. Referenciar `cadastro.pessoa.id` e `cadastro.instituicao.id` apenas por chave estrangeira (UUID) no banco de dados.
- **Permissões**: Controladas via RBAC (`educacao:read`, `educacao:write`).
