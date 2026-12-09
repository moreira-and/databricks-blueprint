# Quickstart

## Prerequisites

- Python 3.12 or newer
- uv 0.13.13
- Databricks CLI 1.30.0
- no workspace credentials for local policy checks

## Validate locally

```bash
uv sync --locked
uv run ruff check src jobs tests
uv run mypy src jobs tests
uv run pytest
databricks bundle schema > /dev/null
```

The frontend can be started without Databricks:

```bash
uv run streamlit run src/frontend/app.py
```

Workspace validation requires a logged-in profile:

```bash
databricks auth describe --profile DEFAULT
databricks bundle validate -t dev
```

Promotion and remote deployment are intentionally separate from this foundation.
