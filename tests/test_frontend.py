from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "src" / "frontend" / "app.py"


def test_frontend_renders_without_databricks() -> None:
    app = AppTest.from_file(str(APP)).run()
    assert not app.exception
    assert app.title[0].value == "Databricks Blueprint"
    assert "ainda não implementadas" in app.info[0].value
