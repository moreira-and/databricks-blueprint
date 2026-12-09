# Quickstart: Fundação

## Prerequisites

- Python 3.12+
- uv
- Databricks CLI 1.30.0 para validação do Bundle

## 1. Install and verify locally

```bash
uv sync --locked
uv run pytest
uv run ruff check .
uv run mypy src
databricks bundle schema > /dev/null
```

Expected: checks locais passam sem tokens ou acesso a workspace.

## 2. Validate authenticated targets

```bash
databricks auth describe --profile DEFAULT
databricks bundle validate -t dev
```

Execute o mesmo comando para `staging` e `prod` somente com credenciais do
target correspondente. `bundle schema` valida configuração local; `bundle
validate -t` também consulta o workspace.

## 3. Verify resource discovery

Add a YAML file below `resources/` in its type directory and run the local
resource tests. Expected: the file is discovered and either conforms to the
contract or reports a testable validation error.

## 4. Verify environment isolation

Inspect the three targets and confirm that workspace, catalog, schema, groups
and identities are parameterized. Expected: nenhum valor corporativo fica
hardcoded na configuração comum.

## 5. Verify security gates

Execute the CI workflow locally or through a pull request. Expected: secrets,
permissões excessivas, resources órfãos e YAML inválido bloqueiam a entrega.

## 6. Verify promotion contract

Record an immutable artifact, its validation result and approval. Exercise the
documented promotion checklist without deploying remotely. Expected: the same
artifact is referenced in each target and rollback points to a known prior
version.

## 7. Verify documentation

Follow the resource guide to add one smoke example. Expected: a developer can
locate the directory, understand ownership and permissions, and complete checks
using only the repository documentation.
