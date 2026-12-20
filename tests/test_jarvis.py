from unittest import mock

import pytest

import jarvis


@pytest.mark.parametrize("query, lang, expected", [
    ("what time is it", "en", ("time", "is it")),
    ("sometimes i wonder", "en", (None, "")),
    ("search google for how to shutdown linux", "en", ("google_search", "how to shutdown linux")),
    ("play music believer", "en", ("play_music", "believer")),
    ("open youtube", "en", ("open_youtube", "")),
    ("open github dot com", "en", ("open_website", "github dot com")),
    ("do you remember anything", "en", ("recall", "anything")),
    ("remember that the meeting is at 10", "en", ("remember", "the meeting is at 10")),
    ("tell me a joke", "en", ("joke", "")),
    ("quelle heure est-il", "fr", ("time", "est-il")),
    ("quelle est la date", "fr", ("date", "")),
    ("prends une capture d'écran", "fr", ("screenshot", "")),
])
def test_find_command(query, lang, expected):
    assert jarvis.find_command(query, lang) == expected


@pytest.mark.parametrize("spoken, url", [
    ("github dot com", "https://github.com"),
    ("stackoverflow.com", "https://stackoverflow.com"),
    ("https://example.org/page", "https://example.org/page"),
    ("calculator", None),
    ("", None),
])
def test_normalize_url(spoken, url):
    assert jarvis.normalize_url(spoken) == url


def test_strip_fillers():
    assert jarvis.strip_fillers("who is alan turing", "en") == "alan turing"


def make_assistant(answers):
    assistant = jarvis.Jarvis(text_mode=True, engine=mock.MagicMock())
    assistant.listen = mock.MagicMock(side_effect=answers)
    return assistant


def test_shutdown_requires_confirmation():
    assistant = make_assistant(["no"])
    with mock.patch.object(jarvis.subprocess, "run") as run:
        assert assistant.handle("shutdown") is True
    run.assert_not_called()


def test_shutdown_runs_after_confirmation():
    assistant = make_assistant(["yes please"])
    with mock.patch.object(jarvis.subprocess, "run") as run:
        assert assistant.handle("shut down the computer") is False
    run.assert_called_once_with(jarvis.power_command("shutdown"), check=True)


def test_remember_and_recall(tmp_path, monkeypatch):
    monkeypatch.setattr(jarvis, "NOTES_FILE", tmp_path / "notes.txt")
    assistant = make_assistant([])
    assistant.handle("remember that the meeting is at 10")
    assistant.handle("do you remember")
    assistant.engine.say.assert_called_with("You told me to remember that the meeting is at 10.")
