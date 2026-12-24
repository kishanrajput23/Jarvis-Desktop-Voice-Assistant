import datetime
import json
from unittest import mock

import pytest

import jarvis


@pytest.mark.parametrize("query, lang, expected", [
    ("what time is it", "en", ("time", "is it")),
    ("sometimes i wonder", "en", (None, "")),
    ("search google for how to shutdown linux", "en", ("google_search", "how to shutdown linux")),
    ("play music believer", "en", ("play_music", "believer")),
    ("open youtube", "en", ("open", "youtube")),
    ("open github dot com", "en", ("open", "github dot com")),
    ("do you remember anything", "en", ("recall", "anything")),
    ("remember that the meeting is at 10", "en", ("remember", "the meeting is at 10")),
    ("clear my notes", "en", ("clear_notes", "")),
    ("tell me a joke", "en", ("joke", "")),
    ("help me set a timer for 5 minutes", "en", ("timer", "5 minutes")),
    ("cancel the timer", "en", ("cancel_timers", "")),
    ("what is 25 times 4", "en", (None, "")),
    ("restart", "en", ("restart", "")),
    ("quelle heure est-il", "fr", ("time", "est-il")),
    ("quelle est la date", "fr", ("date", "")),
    ("prends une capture d'écran", "fr", ("screenshot", "")),
    ("दिल्ली का मौसम कैसा है", "hi", ("weather", "दिल्ली का कैसा है")),
    ("5 मिनट का टाइमर लगाओ", "hi", ("timer", "5 मिनट का लगाओ")),
    ("मेरे नोट्स मिटाओ", "hi", ("clear_notes", "मेरे")),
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
    assert jarvis.strip_fillers("दिल्ली का कैसा है", "hi") == "दिल्ली"


@pytest.mark.parametrize("text, lang, seconds, rest", [
    ("in 10 minutes to call mom", "en", 600, "in to call mom"),
    ("1 hour and 30 minutes", "en", 5400, "and"),
    ("five minutes", "en", 300, ""),
    ("half an hour", "en", 1800, ""),
    ("dans une heure", "fr", 3600, "dans"),
    ("5 मिनट का", "hi", 300, "का"),
    ("call mom", "en", 0, "call mom"),
])
def test_parse_duration(text, lang, seconds, rest):
    assert jarvis.parse_duration(text, lang) == (seconds, rest)


def test_format_duration():
    assert jarvis.format_duration(5400, jarvis.STRINGS["en"]) == "1 hour and 30 minutes"


NOW = datetime.datetime(2026, 1, 1, 9, 0)


@pytest.mark.parametrize("text, lang, expected", [
    ("set an alarm for 7:30 am", "en", datetime.datetime(2026, 1, 2, 7, 30)),  # "alarm" must not count as "am"
    ("set an alarm for 12:30am", "en", datetime.datetime(2026, 1, 2, 0, 30)),
    ("set an alarm for 10:15pm", "en", datetime.datetime(2026, 1, 1, 22, 15)),
    ("wake me up at 10p.m.", "en", datetime.datetime(2026, 1, 1, 22, 0)),
    ("set an alarm for 10:15pmish", "en", datetime.datetime(2026, 1, 1, 10, 15)),
    ("set an alarm for 7:30", "en", datetime.datetime(2026, 1, 1, 19, 30)),
    ("wake me up at 10", "en", datetime.datetime(2026, 1, 1, 10, 0)),
    ("réveille-moi à 6h15", "fr", datetime.datetime(2026, 1, 2, 6, 15)),
    ("शाम 6 बजे का अलार्म", "hi", datetime.datetime(2026, 1, 1, 18, 0)),
    ("set an alarm", "en", None),
])
def test_parse_clock(text, lang, expected):
    assert jarvis.parse_clock(text, lang, now=NOW) == expected


@pytest.mark.parametrize("text, lang, expected", [
    ("what is 25 times 4", "en", ("25 * 4", 100)),
    ("what's 10 divided by 4", "en", ("10 / 4", 2.5)),
    ("2 to the power of 10", "en", ("2 ^ 10", 1024)),
    ("square root of 81", "en", ("sqrt(81)", 9)),
    ("combien font 6 fois 7", "fr", ("6 * 7", 42)),
    ("5 गुणा 3 कितना होता है", "hi", ("5 * 3", 15)),
    ("tell me about covid-19", "en", None),
    ("10 divided by 0", "en", None),
    ("9 to the power of 999999", "en", None),
])
def test_calculate(text, lang, expected):
    assert jarvis.calculate(text, lang) == expected


def make_assistant(answers, lang="en", **config):
    settings = {**jarvis.DEFAULT_CONFIG, **config}
    assistant = jarvis.Jarvis(lang=lang, text_mode=True, engine=mock.MagicMock(), config=settings)
    assistant.listen = mock.MagicMock(side_effect=answers)
    return assistant


def spoken(assistant):
    return [call.args[0] for call in assistant.engine.say.call_args_list]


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


def test_remember_recall_and_clear_several_notes():
    assistant = make_assistant([])
    assistant.handle("do you remember")
    assistant.handle("remember that the meeting is at 10")
    assistant.handle("do you remember")
    assistant.handle("take a note buy milk")
    assistant.handle("read my notes")
    assistant.handle("forget everything")
    assistant.handle("do you remember")
    assert spoken(assistant) == [
        "You haven't asked me to remember anything yet.",
        "Okay, I'll remember: the meeting is at 10.",
        "You asked me to remember: the meeting is at 10.",
        "Okay, I'll remember: buy milk.",
        "You asked me to remember 2 things: the meeting is at 10; buy milk.",
        "Done, I've forgotten all your notes.",
        "You haven't asked me to remember anything yet.",
    ]


def test_unknown_command_is_spoken():
    assistant = make_assistant([])
    assistant.handle("sometimes i wonder")
    assert spoken(assistant) == [jarvis.STRINGS["en"]["not_understood"]]


def test_failing_command_does_not_crash():
    assistant = make_assistant([])
    with mock.patch.object(jarvis.pyjokes, "get_joke", side_effect=RuntimeError("boom")):
        assert assistant.handle("tell me a joke") is True
    assert spoken(assistant) == [jarvis.STRINGS["en"]["command_failed"]]


def test_spoken_maths_is_answered():
    assistant = make_assistant([])
    assistant.handle("what is 25 times 4")
    assert spoken(assistant) == ["25 * 4 equals 100."]


def test_help_is_built_from_registered_commands():
    assistant = make_assistant([], lang="fr")
    assistant.handle("aide")
    assert "donner la météo" in spoken(assistant)[0]


def test_user_name_is_saved_and_used_in_greeting(jarvis_home):
    assistant = make_assistant([])
    assistant.handle("call me tony")
    assert json.loads((jarvis_home / "config.json").read_text(encoding="utf-8"))["user_name"] == "Tony"
    assistant.wish_me()
    assert "Welcome back, Tony!" in spoken(assistant)


def test_load_config_migrates_old_files(jarvis_home, tmp_path, monkeypatch):
    monkeypatch.setattr(jarvis, "LEGACY_DIR", tmp_path)
    (tmp_path / "assistant_name.txt").write_text("Friday", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("old note", encoding="utf-8")
    config = jarvis.load_config()
    assert config["assistant_name"] == "Friday"
    assert jarvis.load_notes() == ["old note"]
    assert not (tmp_path / "notes.txt").exists()


@pytest.mark.parametrize("query, website", [
    ("open youtube", "https://www.youtube.com"),
    ("open my blog", "https://blog.example.com"),
    ("open github dot com", "https://github.com"),
    ("यूट्यूब खोलो", "https://www.youtube.com"),
])
def test_open_website(query, website):
    lang = "hi" if "खोलो" in query else "en"
    assistant = make_assistant([], lang=lang, websites={"blog": "https://blog.example.com"})
    with mock.patch.object(jarvis.webbrowser, "open") as browser:
        assistant.handle(query)
    browser.assert_called_once_with(website)


def test_open_app_uses_configured_command():
    assistant = make_assistant([], apps={"photo editor": "my-editor --start"})
    with mock.patch.object(jarvis.subprocess, "Popen") as popen:
        assistant.handle("open the photo editor app")
    popen.assert_called_once_with("my-editor --start", shell=True)


def test_timer_announces_when_done():
    assistant = make_assistant([])
    with mock.patch.object(jarvis.threading, "Timer") as timer:
        assistant.handle("set a timer for 2 minutes")
    seconds, callback = timer.call_args.args[0], timer.call_args.args[1]
    assert seconds == 120
    assert spoken(assistant) == ["Timer set for 2 minutes."]
    callback(*timer.call_args.kwargs["args"])
    assistant.speak_announcements()
    assert spoken(assistant)[-1] == "Time's up! Your 2 minutes timer is done."


def test_reminder_extracts_message():
    assistant = make_assistant([])
    with mock.patch.object(jarvis.threading, "Timer") as timer:
        assistant.handle("remind me to call mom in 10 minutes")
    assert timer.call_args.args[0] == 600
    assert spoken(assistant) == ["Okay, I'll remind you in 10 minutes to call mom."]


def fake_response(payload):
    response = mock.MagicMock()
    response.json.return_value = payload
    return response


def test_wikipedia_uses_rest_api():
    search = fake_response({"query": {"search": [{"title": "Alan Turing"}]}})
    summary = fake_response({"type": "standard", "extract": "Alan Turing was a mathematician. He was born in 1912. "
                                                            "He died in 1954."})
    assistant = make_assistant([])
    with mock.patch.object(jarvis.requests, "get", side_effect=[search, summary]) as get:
        assistant.handle("alan turing according to wikipedia")
    assert get.call_args_list[0].kwargs["params"]["srsearch"] == "alan turing"
    assert spoken(assistant)[-1] == "Alan Turing was a mathematician. He was born in 1912."


def test_wikipedia_retries_when_search_is_busy():
    busy = fake_response({"error": {"code": "cirrussearch-too-busy-error"}})
    summary = fake_response({"type": "standard", "extract": "Alan Turing was a mathematician."})
    assistant = make_assistant([])
    with mock.patch.object(jarvis.requests, "get", side_effect=[busy, busy, busy, summary]) as get, \
            mock.patch.object(jarvis.time, "sleep"):
        assistant.handle("wikipedia alan turing")
    assert get.call_args_list[-1].args[0].endswith("/page/summary/alan_turing")
    assert spoken(assistant)[-1] == "Alan Turing was a mathematician."


def test_wikipedia_disambiguation():
    search = fake_response({"query": {"search": [{"title": "Mercury"}, {"title": "Mercury (planet)"},
                                                 {"title": "Mercury (element)"}]}})
    assistant = make_assistant([])
    with mock.patch.object(jarvis.requests, "get", side_effect=[search, fake_response({"type": "disambiguation"})]):
        assistant.handle("wikipedia mercury")
    assert spoken(assistant)[-1] == ("That could mean several things, like Mercury (planet), Mercury (element). "
                                     "Please be more specific.")


def test_weather_uses_default_city():
    geo = fake_response({"results": [{"name": "Paris", "latitude": 48.85, "longitude": 2.35}]})
    forecast = fake_response({"current": {"temperature_2m": 12.4, "weather_code": 61, "wind_speed_10m": 9.2}})
    assistant = make_assistant([], city="Paris")
    with mock.patch.object(jarvis.requests, "get", side_effect=[geo, forecast]) as get:
        assistant.handle("what's the weather like today")
    assert get.call_args_list[0].kwargs["params"]["name"] == "Paris"
    assert spoken(assistant) == [
        "Right now in Paris it's 12 degrees Celsius with rain, and the wind is at 9 kilometres per hour."]


def test_ai_answers_unknown_questions(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    reply = fake_response({"choices": [{"message": {"content": "**Paris** is the capital of France."}}]})
    assistant = make_assistant([], ai={"enabled": True, "base_url": "https://api.example.com/v1/", "model": "m"})
    with mock.patch.object(jarvis.requests, "post", return_value=reply) as post:
        assistant.handle("which is the capital of france")
        assistant.handle("and of italy")
    assert post.call_args.args[0] == "https://api.example.com/v1/chat/completions"
    assert post.call_args.kwargs["headers"] == {"Authorization": "Bearer test-key"}
    messages = post.call_args.kwargs["json"]["messages"]
    assert [m["content"] for m in messages[1:]] == ["which is the capital of france",
                                                    "Paris is the capital of France.", "and of italy"]
    assert spoken(assistant)[0] == "Paris is the capital of France."


def test_ai_failure_is_reported():
    assistant = make_assistant([], ai={"enabled": True, "base_url": "http://localhost:1/v1", "model": "m"})
    with mock.patch.object(jarvis.requests, "post", side_effect=jarvis.requests.exceptions.ConnectionError):
        assistant.handle("which is the capital of france")
    assert spoken(assistant) == [jarvis.STRINGS["en"]["ai_failed"]]


def test_every_language_has_every_string():
    keys = set(jarvis.STRINGS["en"])
    for lang, strings in jarvis.STRINGS.items():
        assert set(strings) == keys, lang
