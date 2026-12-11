# Segurança, LGPD e Ética de Dados Indígenas — SISIND

## 1. Dados sensíveis (LGPD, Art. 11)

Dados sobre **origem racial/étnica** e **saúde** são classificados como **dados pessoais sensíveis** pela Lei Geral de Proteção de Dados (Lei nº 13.709/2018).

Requisitos obrigatórios antes de ir para produção:
- Definir formalmente a **base legal** e a **finalidade** do tratamento.
- Registrar consentimento informado ou autorização institucional do órgão competente no campo `cadastro.pessoa.base_legal_lgpd` / `consentimento_registrado`.
- Não armazenar dados reais em ambientes de plano gratuito (sem backup automático, PITR ou contrato/salvaguardas).

## 2. Consulta prévia e soberania de dados (OIT 169 e Princípios CARE)

- **Convenção 169 da OIT**: garantir diálogo e consulta às lideranças e organizações indígenas sobre finalidade, guarda e regras de acesso aos dados.
- **Princípios CARE** (*Collective Benefit, Authority to Control, Responsibility, Ethics*): orientar a governança do SISIND para que os dados beneficiem coletivamente as comunidades, respeitando sua autonomia.

## 3. Povos isolados e de recente contato

> **Regra inviolável**: **NÃO cadastrar** pessoas nem registrar ou expor coordenadas geográficas de povos indígenas isolados ou de recente contato, em estrita observância às diretrizes de proteção da FUNAI.

## 4. Controles técnicos adotados no repositório

- **Trânsito e repouso**: HTTPS obrigatório em produção e banco gerenciado com criptografia em repouso.
- **Autenticação e senhas**: Hash forte **Argon2** (`pwdlib`) e tokens JWT com expiração curta. Exigir 2FA para administradores em produção.
- **Princípio do menor privilégio (RBAC)**: permissões granulares por módulo (`cadastro:read`, `cadastro:write`, `saude:read`, `saude:write`). O módulo `saude` deve ser mais restrito que `cadastro`.
- **Auditoria**: tabela `core.auditoria` registra alterações (`CREATE`, `UPDATE`, `DELETE`) e leituras de dados sensíveis (`READ_SENSITIVE`).
- **Mascaramento geográfico**: a flag `cadastro.aldeia.coordenada_restrita` permite ocultar coordenadas precisas de aldeias para perfis sem autorização explícita.
