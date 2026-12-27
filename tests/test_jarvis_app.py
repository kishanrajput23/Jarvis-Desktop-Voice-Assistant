import sys
from unittest import mock

import pytest

import jarvis_app


@pytest.mark.parametrize("argv, expected", [
    ([], ["--gui"]),
    (["--lang", "fr"], ["--gui", "--lang", "fr"]),
    (["--gui", "--text"], ["--gui", "--text"]),
])
def test_app_opens_the_window_by_default(argv, expected):
    with mock.patch.object(jarvis_app.jarvis, "main", return_value=0) as main:
        assert jarvis_app.main(argv) == 0
    main.assert_called_once_with(expected)


def test_app_gives_windowed_builds_somewhere_to_print(monkeypatch):
    monkeypatch.setattr(sys, "stdout", None)
    monkeypatch.setattr(sys, "stderr", None)
    with mock.patch.object(jarvis_app.jarvis, "main", return_value=0):
        jarvis_app.main([])
    print("no console attached")
    assert sys.stdout is not None and sys.stderr is not None
    sys.stdout.close()
    sys.stderr.close()
