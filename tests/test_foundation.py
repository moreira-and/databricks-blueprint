from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATABRICKS_MANIFEST = ROOT / "databricks.yml"
RESOURCE_ROOT = ROOT / "resources"
TARGETS = {"dev", "staging", "prod"}
SENSITIVE_PATTERNS = (
    re.compile(r"\bdapi[0-9a-z_-]{20,}\b", re.IGNORECASE),
    re.compile(r"(?m)^\s*(?:token|password)\s*[:=]"),
)


def load_yaml(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), path
    return data


def resource_definitions() -> dict[str, dict[str, Any]]:
    definitions: dict[str, dict[str, Any]] = {}
    for path in RESOURCE_ROOT.rglob("*.yml"):
        document = load_yaml(path)
        resources = document.get("resources")
        assert isinstance(resources, dict), f"{path}: missing resources"
        for resource_type, entries in resources.items():
            assert isinstance(entries, dict), f"{path}: invalid {resource_type}"
            for resource_id, definition in entries.items():
                assert resource_id not in definitions, f"duplicate: {resource_id}"
                assert isinstance(definition, dict), f"{path}: invalid definition"
                definitions[resource_id] = {
                    "type": resource_type,
                    "path": path,
                    **definition,
                }
    return definitions


def test_manifest_discovers_resources_recursively() -> None:
    manifest = load_yaml(DATABRICKS_MANIFEST)
    assert "resources/**/*.yml" in manifest["include"]
    assert {path for path in RESOURCE_ROOT.rglob("*.yml")} == {
        definition["path"] for definition in resource_definitions().values()
    }


def test_resources_have_cohesive_identity_and_permissions() -> None:
    definitions = resource_definitions()
    assert definitions
    for resource_id, definition in definitions.items():
        assert definition["name"], resource_id
        assert definition.get("description") or definition["type"] == "jobs"
        permissions = definition.get("permissions", [])
        assert permissions, resource_id
        assert all(item.get("group_name") == "${var.admin_group}" for item in permissions)
        assert all(item.get("level") == "CAN_MANAGE" for item in permissions)


def test_manifest_has_isolated_parameterized_targets() -> None:
    manifest = load_yaml(DATABRICKS_MANIFEST)
    assert set(manifest["targets"]) == TARGETS
    variables = manifest["variables"]
    for target in manifest["targets"].values():
        workspace = target["workspace"]
        assert workspace["profile"] == "DEFAULT"
        assert workspace["host"] == variables["workspace_host"]["default"]
    assert variables["workspace_host"]["default"].startswith("https://")
    for field in (
        "catalog",
        "schema",
        "admin_group",
        "deployment_identity",
        "execution_identity",
    ):
        assert variables[field]["default"]
    assert variables["deployment_identity"]["default"] != variables[
        "execution_identity"
    ]["default"]
    assert manifest["run_as"]["user_name"]


def test_repository_contains_no_secrets_or_sensitive_identifiers() -> None:
    tracked_text = list(ROOT.glob("*.yml")) + list(RESOURCE_ROOT.rglob("*.yml"))
    for path in tracked_text:
        content = path.read_text(encoding="utf-8")
        assert not any(pattern.search(content) for pattern in SENSITIVE_PATTERNS), path


def test_public_documentation_covers_reuse_and_promotion_contracts() -> None:
    required = {
        "quickstart.md",
        "compatibility.md",
        "upgrades.md",
        "reuse.md",
        "resources.md",
        "resource-catalog.md",
        "resource-exceptions.md",
        "data-pipelines.md",
        "targets.md",
        "promotion.md",
        "rollback.md",
        "observability.md",
        "data-governance.md",
        "security.md",
        "troubleshooting.md",
    }
    available = {path.name for path in (ROOT / "docs" / "development").glob("*.md")}
    assert required <= available


def test_exception_and_artifact_evidence_are_documented() -> None:
    exceptions = (ROOT / "docs" / "development" / "resource-exceptions.md").read_text(
        encoding="utf-8"
    )
    promotion = (ROOT / "docs" / "development" / "promotion.md").read_text(
        encoding="utf-8"
    )
    for field in ("reason", "owner", "review_by", "resolution"):
        assert field in exceptions
    for field in ("version", "source_revision", "validation_result", "validated_at"):
        assert field in promotion


def test_clean_checkout_commands_are_credential_free_before_remote_validation() -> None:
    quickstart = (ROOT / "docs" / "development" / "quickstart.md").read_text(
        encoding="utf-8"
    )
    local_section, authenticated_section = quickstart.split(
        "Workspace validation requires"
    )
    assert "uv sync --locked" in local_section
    assert "bundle schema" in local_section
    assert "auth describe" in authenticated_section


def test_production_workflow_requires_gated_evidence() -> None:
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(
        encoding="utf-8"
    )
    assert "environment: production" in workflow
    assert "needs: checks" in workflow
    for field in (
        "source_revision",
        "artifact=commit-",
        "validation_result",
        "validated_at",
        "rollback_version",
    ):
        assert field in workflow
    assert "promotion-readiness" in workflow
    assert "bundle deploy" not in workflow


def test_resources_cover_supported_types_or_document_exceptions() -> None:
    catalog = (
        ROOT / "docs" / "development" / "resource-catalog.md"
    ).read_text(encoding="utf-8")
    for resource_type in ("Agent", "Page"):
        assert resource_type in catalog
        assert "supported example" in catalog
        assert "exception" in catalog
