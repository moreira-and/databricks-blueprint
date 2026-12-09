# Tasks: Fundação reutilizável para Databricks Bundles

**Input**: Design documents from `/specs/001-fundacao/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Test tasks are included because the specification requires local
tests, Bundle validation, security gates and independently verifiable stories.

**Organization**: Tasks are grouped by user story for independent delivery.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Align the repository layout and developer tooling with the plan.

- [X] T001 Update recursive resource inclusion in `databricks.yml`
- [X] T002 [P] Add version and compatibility guidance in `pyproject.toml` and
  `databricks.yml`
- [X] T003 [P] Create resource-type directories under `resources/` for
  `apps`, `jobs`, `pipelines`, `alerts`, and `dashboards`
- [X] T004 [P] Create the documentation hierarchy in `docs/development/`
- [X] T005 [P] Create the pull-request validation workflow in
  `.github/workflows/ci.yml`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Establish shared configuration, validation and contracts before
user stories.

- [X] T006 Define parameterized `dev`, `staging`, and `prod` targets in
  `databricks.yml`
- [X] T007 Define shared resource metadata, naming, tags, and permissions
  conventions in `docs/development/resources.md`
- [X] T008 Create reusable foundation-policy checks for YAML resource
  discovery in `tests/test_foundation.py`
- [X] T009 Implement Resource validation for `data-model.md` fields
  `Resource.id`, `Resource.type`, `Resource.path`, `Resource.purpose`,
  `Resource.owner`, `Resource.dependencies`, `Resource.permissions`,
  `Resource.tags`, and `Resource.targets` in `tests/test_foundation.py`
- [X] T010 Implement Target validation for `data-model.md` fields `Target.name`,
  `Target.mode`, `Target.workspace`, `Target.catalog`, `Target.schema`,
  `Target.deployment_identity`, and `Target.execution_identity` in
  `tests/test_foundation.py`
- [X] T011 [P] Add secret and sensitive identifier scanning to
  `.github/workflows/ci.yml`
- [X] T012 [P] Add deterministic lint, type, test, and Bundle validation steps
  to `.github/workflows/ci.yml`
- [X] T013 Preserve Python import-boundary checks for the core in
  `tests/test_dependencies.py`

**Checkpoint**: Foundation checks and parameterized targets are available.

---

## Phase 3: User Story 1 — Reutilizar a fundação (Priority: P1) 🎯 MVP

**Goal**: A clean checkout remains executable without credentials and can be
adapted to another repository.

**Independent Test**: Install from the lock and execute tests, frontend,
formatting, typing, and Bundle validation without Databricks credentials.

### Tests

- [X] T014 [P] [US1] Add clean-checkout verification coverage for commands in
  `specs/001-fundacao/quickstart.md` to `tests/test_foundation.py`
- [X] T015 [P] [US1] Add domain-specific identifier detection coverage in
  `tests/test_foundation.py`

### Implementation

- [X] T016 [US1] Parameterize bundle name, workspace, catalog, schema, groups,
  and identities in `databricks.yml`
- [X] T017 [P] [US1] Document local setup and credential-free validation in
  `docs/development/quickstart.md`
- [X] T018 [P] [US1] Document supported CLI, Python, and runtime versions in
  `docs/development/compatibility.md`
- [X] T019 [P] [US1] Add a Blueprint upgrade and changelog process in
  `docs/development/upgrades.md`
- [X] T020 [US1] Add reuse guidance for replacing domain names and environment
  parameters in `docs/development/reuse.md`
- [X] T021 [US1] Verify the frontend remains locally executable without remote
  dependencies in `tests/test_frontend.py`

**Checkpoint**: US1 is independently reusable and validates in a clean checkout.

---

## Phase 4: User Story 2 — Acrescentar um resource sem ambiguidade (Priority: P1)

**Goal**: Developers can locate a resource type and add a declarative,
well-owned, least-privilege definition or a documented exception.

**Independent Test**: Add a fixture in each supported type and verify discovery,
metadata, dependency, permission, and orphan validation.

### Tests

- [X] T022 [P] [US2] Add recursive resource discovery and orphan rejection tests
  in `tests/test_foundation.py`
- [X] T023 [P] [US2] Add duplicate identifier and path validation tests in
  `tests/test_foundation.py`
- [X] T024 [P] [US2] Add least-privilege, metadata, and dangling dependency
  tests in `tests/test_foundation.py`

### Implementation

- [X] T025 [P] [US2] Retain the frontend App smoke resource with explicit
  purpose, owner, and permissions in `resources/apps/frontend.yml`
- [X] T026 [P] [US2] Retain the Job smoke resource with explicit purpose,
  owner, and least-privilege permissions in `resources/jobs/smoke.yml`
- [X] T027 [P] [US2] Add a catalog of supported resource types and Bundle
  coverage in `docs/development/resource-catalog.md`
- [X] T028 [P] [US2] Document required checks and exceptions for undeclarative
  resources in `docs/development/resource-exceptions.md`
- [X] T029 [US2] Implement Exception validation for `data-model.md` fields
  `Exception.subject`, `Exception.reason`, `Exception.owner`,
  `Exception.created_at`, `Exception.review_by`, and `Exception.resolution` in
  `tests/test_foundation.py`
- [X] T030 [US2] Document declarative CDC, quality, idempotency, reprocessing,
  and optimization requirements in `docs/development/data-pipelines.md`
- [X] T031 [US2] Add minimal pipeline, alert, and dashboard examples only where
  the Bundle schema supports them under `resources/pipelines/`,
  `resources/alerts/`, and `resources/dashboards/`

**Checkpoint**: US2 resource addition is predictable, validated, and documented.

---

## Phase 5: User Story 3 — Promover sem drift (Priority: P1)

**Goal**: The same immutable artifact is validated, approved, promoted, and
recoverable across isolated targets.

**Independent Test**: Walk the promotion checklist with synthetic evidence and
verify that missing checks or approval block production and a rollback target is
identified.

### Tests

- [X] T032 [P] [US3] Add same-artifact promotion checks for all three targets
  in `tests/test_foundation.py`
- [X] T033 [P] [US3] Add production approval and rollback evidence checks in
  `tests/test_foundation.py`

### Implementation

- [X] T034 [US3] Implement Artifact validation for `data-model.md` fields
  `Artifact.version`, `Artifact.source_revision`,
  `Artifact.validation_result`, and `Artifact.validated_at` in
  `tests/test_foundation.py`
- [X] T035 [P] [US3] Create a target responsibility matrix for dev, staging,
  and production in `docs/development/targets.md`
- [X] T036 [P] [US3] Document immutable promotion, approval, and evidence flow
  in `docs/development/promotion.md`
- [X] T037 [P] [US3] Document a tested rollback procedure and known-good
  artifact reference in `docs/development/rollback.md`
- [X] T038 [US3] Add production environment approval gates to
  `.github/workflows/ci.yml`
- [X] T039 [US3] Add a workflow summary that records revision, artifact,
  target, checks, and rollback reference in `.github/workflows/ci.yml`
- [X] T040 [US3] Document observability tags and minimum correlation, failure,
  freshness, quality, and cost signals in `docs/development/observability.md`

**Checkpoint**: US3 promotion is auditable and rollback-ready without remote
deployment in this feature.

---

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T041 [P] Consolidate quickstart navigation in `README.md`
- [X] T042 [P] Add data naming, retention, reprocessing, and schema evolution
  conventions in `docs/development/data-governance.md`
- [X] T043 [P] Add security and identity guidance for deploy and execution
  principals in `docs/development/security.md`
- [X] T044 Add troubleshooting for bundle validation, resource discovery, and
  target parameter errors in `docs/development/troubleshooting.md`
- [X] T045 Execute every command in
  `specs/001-fundacao/quickstart.md` and resolve failures
- [X] T046 Reconcile implementation evidence against every FR and SC in
  `specs/001-fundacao/spec.md`
- [X] T047 Run `pytest`, Ruff, mypy, and credential-free Bundle schema validation;
  run authenticated `bundle validate -t` separately for available targets as
  defined in `specs/001-fundacao/quickstart.md`
- [X] T048 [US2] Implement the canonical Resource contract from
  `data-model.md` fields `Resource.id`, `Resource.type`, `Resource.path`,
  `Resource.purpose`, `Resource.owner`, `Resource.dependencies`,
  `Resource.permissions`, `Resource.tags`, and `Resource.targets` in
  `resources/` and `docs/development/resources.md`
- [X] T049 [US1] Implement the canonical Target contract from `data-model.md`
  fields `Target.name`, `Target.mode`, `Target.workspace`, `Target.catalog`,
  `Target.schema`, `Target.deployment_identity`, and
  `Target.execution_identity` in `databricks.yml` and
  `docs/development/targets.md`
- [X] T050 [US3] Implement the canonical Artifact contract from `data-model.md`
  fields `Artifact.version`, `Artifact.source_revision`,
  `Artifact.validation_result`, and `Artifact.validated_at` in
  `docs/development/promotion.md`
- [X] T051 [US2] Implement the canonical Exception lifecycle from
  `data-model.md` fields `Exception.subject`, `Exception.reason`,
  `Exception.owner`, `Exception.created_at`, `Exception.review_by`, and
  `Exception.resolution` in `docs/development/resource-exceptions.md`
- [X] T052 [US3] Separate and validate deployment and execution identities in
  `databricks.yml`, `docs/development/security.md`, and
  `tests/test_foundation.py`
- [X] T053 [US2] Define supported-example, exception, or unsupported-schema
  outcomes for Agent and Page resources in
  `docs/development/resource-catalog.md`
- [X] T054 [US3] Separate local schema checks from authenticated target
  validation and clarify `prod` versus GitHub `production` in
  `specs/001-fundacao/quickstart.md`, `docs/development/promotion.md`, and
  `.github/workflows/ci.yml`

---

## Dependencies & Execution Order

### Phase Dependencies

- Setup (Phase 1): no dependencies.
- Foundational (Phase 2): depends on Phase 1 and blocks every user story.
- US1, US2, and US3: all depend on Phase 2.
- Polish: depends on all three user stories.

### User Story Dependencies

- **US1**: independent after Phase 2; establishes the reusable developer path.
- **US2**: independent after Phase 2; reuses shared resource policies.
- **US3**: independent after Phase 2; reuses the target model and CI.

### Parallel Opportunities

- Setup documentation and CI tasks can proceed in parallel.
- Policy tests and documentation can proceed in parallel after the model fields
  and manifest conventions are established.
- US1 documentation, US2 examples, and US3 promotion artifacts can proceed in
  parallel once Phase 2 is complete.
- Within US2, smoke resources and resource documentation are parallel.
- Within US3, target, promotion, rollback, and observability documentation are
  parallel.

## Parallel Examples

### User Story 1

```text
T017: docs/development/quickstart.md
T018: docs/development/compatibility.md
T019: docs/development/upgrades.md
```

### User Story 2

```text
T025: resources/apps/frontend.yml
T026: resources/jobs/smoke.yml
T027: docs/development/resource-catalog.md
T028: docs/development/resource-exceptions.md
```

### User Story 3

```text
T035: docs/development/targets.md
T036: docs/development/promotion.md
T037: docs/development/rollback.md
T040: docs/development/observability.md
```

## Implementation Strategy

### MVP First

1. Complete Phases 1 and 2.
2. Complete US1.
3. Validate a clean checkout and parameterized reuse.
4. Stop and confirm that the minimum blueprint is independently useful.

### Incremental Delivery

1. Add US2 to standardize every declarative resource.
2. Add US3 to establish safe promotion and rollback evidence.
3. Complete cross-cutting documentation and final validation.

## Notes

- `[P]` marks tasks affecting different files without incomplete dependencies.
- Story labels provide traceability to `spec.md`.
- Implementation must preserve the existing `core` import boundary.
- Do not perform remote deployment under this feature.
