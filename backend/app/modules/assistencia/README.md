# Módulo Assistência Social (Futuro)

- **Schema PostgreSQL**: `assistencia`
- **Isolamento**: Referenciar `cadastro.pessoa.id` e `cadastro.instituicao.id` via UUID no PostgreSQL sem importar código Python do módulo `cadastro`.
- **Permissões**: Controladas via RBAC (`assistencia:read`, `assistencia:write`).
