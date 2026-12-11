# Módulo Saúde (Futuro)

- **Schema PostgreSQL**: `saude`
- **Restrição LGPD (Art. 11)**: Dados de saúde são altamente sensíveis. Exigir permissões dedicadas (`saude:read`, `saude:write`), 2FA para administradores e registro obrigatório de auditoria de leitura (`READ_SENSITIVE`).
- **Isolamento**: Referenciar `cadastro.pessoa.id` via UUID sem importar código de `app.modules.cadastro`.
