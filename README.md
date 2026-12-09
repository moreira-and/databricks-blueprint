# Databricks Blueprint

Fundação para triagem futura de alertas existentes e investigação por
especialistas da equipe no Databricks.

- **Local:** página Streamlit mínima, smoke Job, testes e checks sem credenciais.
- **Databricks:** App e Job declarados no Bundle `dev`; validação autenticada,
  deploy, inicialização e saúde **pendentes**.
- **Proposta:** webhook, triagem, tickets, investigação, ações, API e MCP.
  Não há ingestão, detecção, chat, agentes ou telas de negócio nesta entrega.

## Início local

Requer Python 3.12 e [uv](https://docs.astral.sh/uv/).

```bash
uv sync --locked
uv run streamlit run src/frontend/app.py
uv run ruff check src jobs tests
uv run mypy src jobs tests
uv run pytest
```

Consulte [visão do produto](docs/architecture/visao-do-produto.md),
[arquitetura](docs/architecture/arquitetura.md),
[decisões](docs/architecture/decisoes.md),
[desenvolvimento](docs/desenvolvimento.md),
[deploy](docs/deploy/databricks.md) e [roteiro](docs/plano-de-specs.md).

Para reutilizar a fundação, consulte o
[quickstart](docs/development/quickstart.md), o
[catálogo de resources](docs/development/resource-catalog.md), a
[matriz de targets](docs/development/targets.md) e o
[fluxo de promoção](docs/development/promotion.md).
