# Desenvolvimento

Use Python 3.12, uv 0.13.13 e dados fictícios. Na raiz:

```bash
uv sync --locked
uv run streamlit run src/frontend/app.py
uv run ruff check src jobs tests
uv run mypy src jobs tests
uv run pytest
uv run python jobs/smoke.py
```

O projeto é instalado editável pelo uv, permitindo importar `core` e
`frontend` fora do diretório de trabalho. O teste de arquitetura verifica
imports estáticos; revisões também devem examinar imports dinâmicos e impedir
que camadas de entrada contenham regras de negócio ou importem umas às outras.
Integrações Databricks futuras devem ficar em adaptadores fora do core.

## Spec Kit

A versão oficial usada é **v1.4.9**:

```bash
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git@v1.4.9
specify version
specify init --here --integration copilot --non-interactive
```

Em raiz não vazia, inspecione e preserve os arquivos antes de `--force`.
Quando o agente não estiver instalado, use `--ignore-agent-tools` e confirme
no Copilot que as skills estão disponíveis. A inicialização desta fundação
usou essas duas opções; as skills geradas estão versionadas, mas sua
disponibilidade no chat do usuário ainda deve ser confirmada.

Para cada incremento, crie uma única branch pela spec, usando o mecanismo do
Spec Kit quando habilitado. No chat, use `/speckit-specify`,
`/speckit-clarify`, `/speckit-plan`, `/speckit-tasks` e
`/speckit-analyze` antes de `/speckit-implement`; mantenha tarefas verificáveis
e commits por tarefa validada. Revise o PR contra constituição e escopo,
sem dados ou credenciais corporativas nos prompts. A numeração do roteiro é
ordem, não obrigação sobre IDs atribuídos pelo Spec Kit.
