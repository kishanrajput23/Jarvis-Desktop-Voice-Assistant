import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Jarvis"))


@pytest.fixture(autouse=True)
def jarvis_home(tmp_path, monkeypatch):
    """Keep settings and notes written by tests out of the real ~/.jarvis folder."""
    monkeypatch.setenv("JARVIS_HOME", str(tmp_path / "jarvis-home"))
    return tmp_path / "jarvis-home"
