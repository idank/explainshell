import runpy
import shutil
from pathlib import Path
from unittest.mock import patch

import pytest

from explainshell import config


@pytest.mark.parametrize("db_path", [None, "", "custom.db"])
def test_runserver_loads_local_database(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, db_path: str | None
) -> None:
    root = Path(__file__).resolve().parents[1]
    filename = db_path or "explainshell.db"
    shutil.copyfile(root / "tests/e2e/e2e.db", tmp_path / filename)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(config, "DB_PATH", db_path)

    with patch("logging.basicConfig"), patch("flask.Flask.run"):
        app = runpy.run_path(str(root / "runserver.py"), run_name="__main__")["app"]

    assert app.test_client().get("/health").get_json()["distros"]
