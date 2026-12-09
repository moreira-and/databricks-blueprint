# Implementation Plan: Fundação reutilizável para Databricks Bundles

**Branch**: `001-fundacao` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

Evoluir a base existente para um blueprint reutilizável que valide recursos,
targets e promoção localmente e em CI. A implementação manterá o core Python
independente, organizará resources por tipo, parametrizará ambientes e gerará
evidências de conformidade sem exigir credenciais Databricks para checks locais.

## Technical Context

**Language/Version**: Python >=3.12, YAML e shell declarativo existente.
**Primary Dependencies**: Streamlit 1.68; Databricks CLI 1.30; pytest 9.2;
Ruff 0.17; mypy 2.4; uv 0.13.
**Storage**: Catálogos Databricks parametrizados por target; sem dados persistidos
na fundação local.
**Testing**: Testes pytest para camadas e políticas; validação estática de Bundle
e secrets em CI.
**Target Platform**: Linux/macOS para desenvolvimento local e GitHub Actions.
**Project Type**: Blueprint Python com Databricks Asset Bundle e frontend mínimo.
**Performance Goals**: Checks locais determinísticos e adequados a execução em
pull request; pipelines produtivos governados pelas specs consumidoras.
**Constraints**: Sem credenciais remotas nos checks locais; sem secrets no
repositório; sem deploy remoto nesta entrega; compatibilidade com CLI pinada.
**Scale/Scope**: Estrutura agnóstica ao domínio, extensível para múltiplos tipos
de resources e três targets, sem workloads produtivos nesta feature.

## Constitution Check

*Pre-design gate: PASS*

- Limites do produto preservados: a fundação não implementa ingestão, agentes
  nem ações de negócio.
- Core independente: validações de SDK e entrada ficam em adaptadores e testes
  existentes continuam verificando fronteiras de importação.
- Segurança por padrão: identities, permissões, secrets e promoção são
  requisitos explícitos.
- Testes e evidência: checks locais usam dados fictícios e produção exige
  evidência e correlação.
- Blueprint reutilizável: nomes específicos e configurações externas são
  parametrizados.
- Resources declarativos: inclusão recursiva, um resource coeso por arquivo e
  exceções documentadas.
- Dados incrementais: padrões CDC são contratos e exemplos, sem implementação
  produtiva nesta fundação.
- Promoção segura: targets isolados, mesmo artefato, gates e rollback.

## Project Structure

### Documentation (this feature)

```text
specs/001-fundacao/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── foundation-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
resources/
├── apps/
├── jobs/
├── pipelines/
├── alerts/
└── dashboards/
src/
├── core/
├── frontend/
└── api/
tests/
├── test_dependencies.py
├── test_frontend.py
└── test_foundation.py
docs/
└── development/
.github/workflows/
databricks.yml
```

**Structure Decision**: manter projeto Python único. O core contém apenas regras
agnósticas; frontend, API e integrações são adaptadores. Bundle, CI e scripts de
validação ficam fora de `src/core`. Resources seguem diretórios por tipo.

## Design Decisions

1. `databricks.yml` inclui `resources/**/*.yml`; a árvore pode crescer sem
   alterações no manifesto raiz.
2. Targets `dev`, `staging` e `prod` compartilham o mesmo bundle. O CLI 1.30
   resolve `workspace.host` e `workspace.profile` antes da interpolação, então
   esses campos são literais por compatibilidade; variáveis de catalog, schema,
   grupo e identities permanecem parametrizadas.
3. Validação local usa schema do Bundle, testes Python e scan textual sem
   credenciais. `bundle validate -t <target>` é uma validação remota separada e
   exige autenticação do target.
4. Policies constitucionais são representadas em documentação e checks
   automatizados, sem criar framework genérico sem consumidor.
5. Exemplos avançados permanecem mínimos e desprovidos de side effects reais;
   recursos só são criados quando a plataforma suporta declaração.
6. Promoção e rollback são definidos como contrato operacional. O workflow
   `promotion-readiness` coleta evidência e depende da aprovação do environment
   GitHub `production`, mas não executa deploy remoto nesta spec.
7. `prod` designa o target Databricks; `production` designa o GitHub Environment
   protegido. Esses nomes não são sinônimos intercambiáveis.
8. Identidade de deploy e identidade de execução são contratos diferentes.
   Produção deve usar principais distintos; desenvolvimento pode compartilhar
   um usuário somente com exceção explícita.

## Phase 1 Constitution Re-check

*Post-design gate: PASS*

O desenho não adiciona dependência do core no SDK, não requer credenciais no
checkout, não cria ações externas e mantém os componentes de negócio fora da
fundação. A complexidade adicional é documentação e validação, não abstração.

## Complexity Tracking

Nenhuma violação constitucional requer justificativa.
