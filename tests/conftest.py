import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Jarvis"))


@pytest.fixture(autouse=True)
def jarvis_home(tmp_path, monkeypatch):
    """Keep settings and notes written by tests out of the real ~/.jarvis folder."""
    monkeypatch.setenv("JARVIS_HOME", str(tmp_path / "jarvis-home"))
    return tmp_path / "jarvis-home"


@pytest.fixture(autouse=True)
def prevent_system_actions(monkeypatch):
    """Block system launches, Windows locking and clipboard access unless explicitly mocked."""
    import ctypes
    import os
    import subprocess

    import pyperclip

    def blocked(*args, **kwargs):
        raise AssertionError("Tests must explicitly mock operating system actions")

    monkeypatch.setattr(subprocess, "run", blocked)
    monkeypatch.setattr(subprocess, "Popen", blocked)
    monkeypatch.setattr(pyperclip, "copy", blocked)
    monkeypatch.setattr(pyperclip, "paste", blocked)
    if hasattr(ctypes, "WinDLL"):
        monkeypatch.setattr(ctypes, "WinDLL", blocked)
    if hasattr(os, "startfile"):
        monkeypatch.setattr(os, "startfile", blocked)
