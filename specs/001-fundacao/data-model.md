# Data Model: Fundação

## Resource

Representa uma capacidade declarativa.

- `id`: identificador estável e único no Bundle.
- `type`: app, job, pipeline, alert, dashboard, page, agent ou tipo suportado.
- `path`: arquivo responsável pela declaração.
- `purpose`: finalidade resumida.
- `owner`: equipe ou grupo responsável.
- `dependencies`: identifiers de recursos externos necessários.
- `permissions`: acessos por principal e privilégio.
- `tags`: metadados mínimos, incluindo owner e ambiente.
- `targets`: ambientes nos quais o resource é habilitado.

Validação: `id` e `path` são únicos; `purpose`, `owner`, `permissions` e `type`
são obrigatórios; nenhum resource pode referenciar dependência inexistente.

## Target

Representa um ambiente de implantação.

- `name`: dev, staging ou prod.
- `mode`: desenvolvimento ou produção.
- `workspace`: localização parametrizada.
- `catalog`: catálogo parametrizado.
- `schema`: schema parametrizado.
- `deployment_identity`: identidade de deploy.
- `execution_identity`: identidade de execução.

Transições: configuração é validada → artefato é produzido → promoção ocorre
entre targets.

## Artifact

Representa o conjunto validado promovido entre ambientes.

- `version`: referência imutável.
- `source_revision`: revisão de origem.
- `validation_result`: checks executados e resultado.
- `validated_at`: timestamp.

Regra: artefato promovido deve corresponder exatamente ao artefato validado.

## Exception

Representa um desvio explícito.

- `subject`: regra ou recurso afetado.
- `reason`: justificativa.
- `owner`: responsável.
- `created_at`: data de criação.
- `review_by`: prazo de revisão.
- `resolution`: condição de remoção ou regularização.

Estados: `proposed` → `approved` → `active` → `resolved` ou `expired`.
Uma exceção ativa sem owner ou critério de revisão é inválida.
