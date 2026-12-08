import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY_POINTS = {"frontend", "api", "mcp", "jobs"}
FORBIDDEN_CORE = ENTRY_POINTS | {"streamlit", "fastapi", "mcp", "databricks"}


def imported_roots(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            root = node.module.split(".")[0]
            imports.add(root)
            if root == "src":
                imports.update(alias.name.split(".")[0] for alias in node.names)
                if "." in node.module:
                    imports.add(node.module.split(".")[1])
    return imports


def test_layer_import_boundaries() -> None:
    for path in (ROOT / "src" / "core").rglob("*.py"):
        assert not imported_roots(path) & FORBIDDEN_CORE, path
    for layer in ENTRY_POINTS:
        directory = ROOT / layer if layer == "jobs" else ROOT / "src" / layer
        for path in directory.rglob("*.py"):
            assert not imported_roots(path) & (ENTRY_POINTS - {layer}), path
