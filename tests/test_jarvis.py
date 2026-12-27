import datetime
import json
from unittest import mock

import pytest

import jarvis
import pyperclip


@pytest.mark.parametrize("query, lang, expected", [
    ("what time is it", "en", ("time", "is it")),
    ("sometimes i wonder", "en", (None, "")),
    ("search google for how to shutdown linux", "en", ("google_search", "how to shutdown linux")),
    ("send a WhatsApp message to +15551234567 saying hello", "en",
     ("whatsapp_message", "to +15551234567 saying hello")),
    ("envoie un message WhatsApp à +33612345678 en disant bonjour", "fr",
     ("whatsapp_message", "à +33612345678 en disant bonjour")),
    ("व्हाट्सएप संदेश +919876543210 को नमस्ते भेजो", "hi",
     ("whatsapp_message", "+919876543210 को नमस्ते भेजो")),
    ("send a Telegram message to @jarvis_user saying hello", "en",
     ("telegram_message", "to @jarvis_user saying hello")),
    ("envoie un message Telegram à @jarvis_user en disant bonjour", "fr",
     ("telegram_message", "à @jarvis_user en disant bonjour")),
    ("टेलीग्राम संदेश @jarvis_user को नमस्ते भेजो", "hi",
     ("telegram_message", "@jarvis_user को नमस्ते भेजो")),
    ("run routine morning", "en", ("run_routine", "morning")),
    ("lance la routine matin", "fr", ("run_routine", "matin")),
    ("रूटीन सुबह", "hi", ("run_routine", "सुबह")),
    ("ask ai to run a routine to start my day", "en", ("ai_run_routine", "to start my day")),
    ("demande à l'ia de choisir une routine pour ma matinée", "fr",
     ("ai_run_routine", "pour ma matinée")),
    ("एआई से रूटीन चुनो सुबह की शुरुआत", "hi", ("ai_run_routine", "सुबह की शुरुआत")),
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
    ("in twenty five minutes to call mom", "en", 1500, "in to call mom"),
    ("in forty-five seconds", "en", 45, "in"),
    ("one hundred and five seconds", "en", 105, ""),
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
    ("set an alarm for seven thirty am", "en", datetime.datetime(2026, 1, 2, 7, 30)),
    ("set an alarm for seven pm", "en", datetime.datetime(2026, 1, 1, 19, 0)),
    ("réveille-moi à 6h15", "fr", datetime.datetime(2026, 1, 2, 6, 15)),
    ("शाम 6 बजे का अलार्म", "hi", datetime.datetime(2026, 1, 1, 18, 0)),
    ("set an alarm", "en", None),
])
def test_parse_clock(text, lang, expected):
    assert jarvis.parse_clock(text, lang, now=NOW) == expected


@pytest.mark.parametrize("text, lang, expected", [
    ("what is 25 times 4", "en", ("25 * 4", 100)),
    ("what is twenty five times four", "en", ("25 * 4", 100)),
    ("one hundred and five plus two", "en", ("105 + 2", 107)),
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


def test_system_processes_are_blocked_by_default():
    with pytest.raises(AssertionError, match="explicitly mock"):
        jarvis.subprocess.run(["shutdown"])
    with pytest.raises(AssertionError, match="explicitly mock"):
        jarvis.subprocess.Popen(["shutdown"])
    with pytest.raises(AssertionError, match="explicitly mock"):
        pyperclip.paste()
    with pytest.raises(AssertionError, match="explicitly mock"):
        pyperclip.copy("")
    if hasattr(jarvis.os, "startfile"):
        with pytest.raises(AssertionError, match="explicitly mock"):
            jarvis.os.startfile("file.txt")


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


@pytest.mark.parametrize("answer", ["no, yes", "yes but no", "not sure", "yes please don't"])
def test_shutdown_rejects_ambiguous_confirmation(answer):
    assistant = make_assistant([answer])
    with mock.patch.object(jarvis.subprocess, "run") as run:
        assert assistant.handle("shutdown") is True
    run.assert_not_called()


@pytest.mark.parametrize("lang, query, answer", [
    ("en", "lock the screen", "yes"),
    ("fr", "verrouille l'écran", "oui"),
    ("hi", "स्क्रीन लॉक करो", "हाँ"),
])
def test_lock_screen_requires_and_accepts_explicit_confirmation(lang, query, answer):
    assistant = make_assistant([answer], lang=lang)
    with mock.patch.object(jarvis, "lock_screen") as lock:
        assert assistant.handle(query)
    lock.assert_called_once_with()
    assert spoken(assistant) == [jarvis.STRINGS[lang]["confirm_lock_screen"]]


@pytest.mark.parametrize("answer", ["no", "yes but no", ""])
def test_lock_screen_is_not_run_without_confirmation(answer):
    assistant = make_assistant([answer])
    with mock.patch.object(jarvis, "lock_screen") as lock:
        assert assistant.handle("lock the screen")
    lock.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["cancelled"]


def test_lock_screen_failures_are_reported():
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis, "lock_screen", side_effect=OSError("lock failed")):
        assert assistant.handle("lock the screen")
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["command_failed"]


@pytest.mark.parametrize("platform, expected", [
    ("linux", ["loginctl", "lock-session"]),
    ("darwin", ["/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession", "-suspend"]),
])
def test_lock_screen_uses_platform_command(platform, expected):
    with mock.patch.object(jarvis.sys, "platform", platform), mock.patch.object(jarvis.subprocess, "run") as run:
        jarvis.lock_screen()
    run.assert_called_once_with(expected, check=True)


@pytest.mark.parametrize("succeeds", [True, False])
def test_windows_lock_screen_checks_api_result(succeeds):
    user32 = mock.MagicMock()
    user32.LockWorkStation.return_value = succeeds
    with mock.patch.object(jarvis.sys, "platform", "win32"), \
            mock.patch("ctypes.WinDLL", return_value=user32, create=True), \
            mock.patch("ctypes.get_last_error", return_value=5, create=True), \
            mock.patch("ctypes.WinError", return_value=OSError("lock failed"), create=True):
        if succeeds:
            jarvis.lock_screen()
        else:
            with pytest.raises(OSError, match="lock failed"):
                jarvis.lock_screen()
    user32.LockWorkStation.assert_called_once_with()


def test_fuzzy_matching_does_not_suggest_screen_lock():
    assert jarvis.suggest_command("lock the screan", "en") is None


@pytest.mark.parametrize("query, expected", [
    ("convert 5 kilometers to miles", "5 kilometers equals 3.106856 miles."),
    ("convert twenty five kilograms to pounds", "25 kilograms equals 55.115566 pounds."),
    ("convert -40 celsius to fahrenheit", "-40 celsius equals -40 fahrenheit."),
    ("convert 32 fahrenheit to celsius", "32 fahrenheit equals 0 celsius."),
    ("convert 0 celsius to kelvin", "0 celsius equals 273.15 kelvin."),
])
def test_offline_unit_conversion(query, expected):
    assistant = make_assistant([])
    assistant.handle(query)
    assert spoken(assistant) == [expected]


@pytest.mark.parametrize("query", [
    "convert 1 miles to kilograms",
    "convert 10 dollars to euros",
    "convert bananas to miles",
    "convert 1e999 miles to kilometers",
])
def test_invalid_or_unsupported_unit_conversion_is_explained(query):
    assistant = make_assistant([])
    assistant.handle(query)
    assert spoken(assistant) == [jarvis.STRINGS["en"]["convert_failed"]]


def test_currency_conversion_confirms_and_reports_reference_date():
    response = streamed_response(
        b'{"date":"2026-12-22","base":"USD","quote":"EUR","rate":0.934}'
    )
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis.requests, "get", return_value=response) as get:
        assistant.handle("convert currency twenty five usd to eur")
    assert get.call_args.args[0] == "https://api.frankfurter.dev/v2/rate/USD/EUR"
    assert spoken(assistant) == [
        jarvis.STRINGS["en"]["confirm_currency"].format("USD", "EUR"),
        jarvis.STRINGS["en"]["currency_result"].format("25", "USD", "23.35", "EUR", "2026-12-22"),
    ]


def test_currency_conversion_decline_does_not_send_request():
    assistant = make_assistant(["no"])
    with mock.patch.object(jarvis.requests, "get") as get:
        assistant.handle("convert currency 10 usd to eur")
    get.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["cancelled"]


@pytest.mark.parametrize("query", [
    "convert currency 10 usd to usd", "convert currency -1 usd to eur",
    "convert currency 10 dollars to euro", "convert currency 1e999 usd to eur",
    "convert currency 1000000000001 usd to eur",
])
def test_invalid_currency_request_does_not_contact_provider(query):
    assistant = make_assistant([])
    with mock.patch.object(jarvis.requests, "get") as get:
        assistant.handle(query)
    get.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["currency_invalid"]


@pytest.mark.parametrize("data", [
    b"{}", b'{"date":"bad","base":"USD","quote":"EUR","rate":1}',
    b'{"date":"2026-12-22","base":"USD","quote":"GBP","rate":1}',
    b'{"date":"2026-12-22","base":"USD","quote":"EUR","rate":-1}',
    b'{"date":"2026-12-22","base":"USD","quote":"EUR","rate":true}',
    b'{"date":"2026-12-22","base":"USD","quote":"EUR","rate":1e9999}',
])
def test_currency_invalid_response_is_reported(data):
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis.requests, "get", return_value=streamed_response(data)):
        assistant.handle("convert currency 1 usd to eur")
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["lookup_failed"]


def test_currency_unknown_pair_and_network_failures_are_reported():
    assistant = make_assistant(["yes", "yes"])
    with mock.patch.object(jarvis.requests, "get", side_effect=[
        streamed_response(b"", status=404), jarvis.requests.exceptions.ConnectionError
    ]):
        assistant.handle("convert currency 1 aaa to bbb")
        assistant.handle("convert currency 1 usd to eur")
    assert jarvis.STRINGS["en"]["no_result"] in spoken(assistant)
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["lookup_failed"]


@pytest.mark.parametrize("answer", ["no", "yes but no", ""])
def test_clipboard_read_requires_confirmation(answer):
    assistant = make_assistant([answer])
    with mock.patch.object(pyperclip, "paste") as paste:
        assistant.handle("read clipboard")
    paste.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["cancelled"]


def test_clipboard_read_announces_only_after_confirmation():
    assistant = make_assistant(["yes"])
    with mock.patch.object(pyperclip, "paste", return_value="Sample Content") as paste:
        assistant.handle("read clipboard")
    paste.assert_called_once_with()
    assert spoken(assistant) == [jarvis.STRINGS["en"]["confirm_clipboard_read"],
                                 jarvis.STRINGS["en"]["clipboard_result"].format("Sample Content")]


def test_clipboard_long_content_is_not_spoken():
    assistant = make_assistant(["yes"])
    with mock.patch.object(pyperclip, "paste", return_value="x" * 501):
        assistant.handle("read clipboard")
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["clipboard_too_long"]


@pytest.mark.parametrize("text, expected", [
    ("", "clipboard_empty"),
    ("x" * 500, "clipboard_result"),
])
def test_clipboard_read_empty_and_length_boundary(text, expected):
    assistant = make_assistant(["yes"])
    with mock.patch.object(pyperclip, "paste", return_value=text):
        assistant.handle("read clipboard")
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"][expected].format(text)


@pytest.mark.parametrize("answer", ["no", "yes but no", ""])
def test_clipboard_clear_requires_confirmation(answer):
    assistant = make_assistant([answer])
    with mock.patch.object(pyperclip, "copy") as copy:
        assistant.handle("clear clipboard")
    copy.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["cancelled"]


def test_clipboard_copy_requires_confirmation():
    assistant = make_assistant(["no"])
    with mock.patch.object(pyperclip, "copy") as copy:
        assistant.handle("copy hello to clipboard")
    copy.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["cancelled"]


def test_clipboard_copy_happens_only_after_confirmation():
    assistant = make_assistant(["yes"])
    with mock.patch.object(pyperclip, "copy") as copy:
        assistant.handle("copy hello to clipboard")
    copy.assert_called_once_with("hello")
    assert spoken(assistant) == [jarvis.STRINGS["en"]["confirm_clipboard_copy"],
                                 jarvis.STRINGS["en"]["clipboard_copied"]]


@pytest.mark.parametrize("query", ["copy to clipboard", "copy    to clipboard", "copy " + "x" * 5001])
def test_clipboard_copy_rejects_empty_or_oversized_text(query):
    assistant = make_assistant([])
    with mock.patch.object(pyperclip, "copy") as copy:
        assistant.handle(query)
    copy.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["clipboard_copy_invalid"]


def test_clipboard_copy_supports_text_after_trigger_phrase():
    assistant = make_assistant(["yes"])
    with mock.patch.object(pyperclip, "copy") as copy:
        assistant.handle("copy to clipboard hello")
    copy.assert_called_once_with("hello")


def test_clipboard_copy_backend_error_is_reported():
    assistant = make_assistant(["yes"])
    with mock.patch.object(pyperclip, "copy", side_effect=pyperclip.PyperclipException("unavailable")):
        assistant.handle("copy hello to clipboard")
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["command_failed"]


def test_clipboard_clear_only_after_confirmation():
    assistant = make_assistant(["yes"])
    with mock.patch.object(pyperclip, "copy") as copy:
        assistant.handle("clear clipboard")
    copy.assert_called_once_with("")
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["clipboard_cleared"]


@pytest.mark.parametrize("query, method", [("read clipboard", "paste"), ("clear clipboard", "copy")])
def test_clipboard_backend_error_is_reported(query, method):
    assistant = make_assistant(["yes"])
    with mock.patch.object(pyperclip, method, side_effect=pyperclip.PyperclipException("unavailable")):
        assistant.handle(query)
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["command_failed"]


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


def test_fuzzy_command_requires_confirmation_before_running():
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis, "wikipedia_summary", return_value=("summary", "A result.")) as lookup:
        assistant.handle("wikipeedia alan turing")
    lookup.assert_called_once_with("alan turing", "en")
    assert "wikipedia" in spoken(assistant)[0]
    assert spoken(assistant)[-1] == "A result."


def test_fuzzy_command_is_not_run_if_declined():
    assistant = make_assistant(["no"])
    with mock.patch.object(jarvis, "wikipedia_summary") as lookup:
        assistant.handle("wikipeedia alan turing")
    lookup.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["cancelled"]


def test_fuzzy_screenshot_suggestion():
    assert jarvis.suggest_command("take a screen shoot", "en") == ("screen shot", "take a screen shot")


def test_fuzzy_matching_does_not_trigger_shutdown():
    assistant = make_assistant([])
    with mock.patch.object(jarvis.subprocess, "run") as run:
        assistant.handle("shutdwon")
    run.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["not_understood"]


def test_failing_command_does_not_crash():
    assistant = make_assistant([])
    with mock.patch.object(jarvis.pyjokes, "get_joke", side_effect=RuntimeError("boom")):
        assert assistant.handle("tell me a joke") is True
    assert spoken(assistant) == [jarvis.STRINGS["en"]["command_failed"]]


def test_debug_logging_is_opt_in_and_does_not_record_command_text(capsys, monkeypatch):
    import logging

    logger = logging.getLogger("test.jarvis.debug")
    logger.setLevel(logging.WARNING)
    logger.handlers.clear()
    monkeypatch.setattr(jarvis, "LOGGER", logger)
    assistant = make_assistant([])
    assistant.handle("unrecognized private phrase")
    assert "[debug]" not in capsys.readouterr().err
    jarvis.configure_debug()
    jarvis.configure_debug()
    assistant.handle("unrecognized private phrase")
    debug_output = capsys.readouterr().err
    assert debug_output.count("[debug] Command: fallback") == 1
    assert "unrecognized private phrase" not in debug_output


def test_debug_logs_caught_lookup_failures_without_exception_details(capsys, monkeypatch):
    import logging

    monkeypatch.setattr(jarvis, "LOGGER", logging.Logger("test.jarvis.lookup", level=logging.WARNING))
    jarvis.configure_debug()
    assistant = make_assistant(["yes"])
    error = jarvis.requests.exceptions.ConnectionError("sensitive exception detail")
    with mock.patch.object(jarvis.requests, "get", side_effect=error):
        assistant.handle("dictionary definition of hello")
    debug_output = capsys.readouterr().err
    assert "Dictionary lookup failed (ConnectionError)" in debug_output
    assert "sensitive exception detail" not in debug_output
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["lookup_failed"]


def test_debug_flag_configures_logging_for_gui():
    pytest.importorskip("tkinter")
    import jarvis_gui

    with mock.patch.object(jarvis, "configure_debug") as configure, \
            mock.patch.object(jarvis_gui, "run_gui", return_value=0):
        assert jarvis.main(["--gui", "--debug"]) == 0
    configure.assert_called_once_with()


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


@pytest.mark.parametrize("lang, query, phone, message", [
    ("en", "send a WhatsApp message to +1 (555) 123-4567 saying Hello, Jarvis!",
     "15551234567", "Hello, Jarvis!"),
    ("fr", "envoie un message WhatsApp à +33 6 12 34 56 78 en disant Bonjour",
     "33612345678", "Bonjour"),
    ("hi", "व्हाट्सएप संदेश +91 98765 43210 को नमस्ते भेजो",
     "919876543210", "नमस्ते"),
])
def test_whatsapp_opens_confirmed_draft_in_supported_languages(lang, query, phone, message):
    assistant = make_assistant([jarvis.YES_WORDS[lang][0]], lang=lang)
    with mock.patch.object(jarvis.webbrowser, "open", return_value=True) as browser:
        assistant.handle(query)

    browser.assert_called_once_with(f"https://wa.me/{phone}?text={jarvis.quote_plus(message)}")
    assert spoken(assistant)[0] == jarvis.STRINGS[lang]["confirm_whatsapp"].format(phone, message)
    assert spoken(assistant)[-1] == jarvis.STRINGS[lang]["message_draft_ready"]


def test_whatsapp_refusal_does_not_open_draft():
    assistant = make_assistant(["no"])
    with mock.patch.object(jarvis.webbrowser, "open") as browser:
        assistant.handle("send a WhatsApp message to +15551234567 saying hello")

    browser.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["cancelled"]


def test_whatsapp_rejects_invalid_phone_before_confirmation():
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis.webbrowser, "open") as browser:
        assistant.handle("send a WhatsApp message to +123 saying hello")

    browser.assert_not_called()
    assert spoken(assistant) == [jarvis.STRINGS["en"]["whatsapp_invalid"]]


@pytest.mark.parametrize("lang, query, username, message", [
    ("en", "send a Telegram message to @jarvis_user saying hello", "jarvis_user", "hello"),
    ("fr", "envoie un message Telegram à @jarvis_user en disant bonjour", "jarvis_user", "bonjour"),
    ("hi", "टेलीग्राम संदेश @jarvis_user को नमस्ते भेजो", "jarvis_user", "नमस्ते"),
])
def test_telegram_opens_confirmed_draft_in_supported_languages(lang, query, username, message):
    assistant = make_assistant([jarvis.YES_WORDS[lang][0]], lang=lang)
    with mock.patch.object(jarvis.webbrowser, "open", return_value=True) as browser:
        assistant.handle(query)

    browser.assert_called_once_with(f"https://t.me/{username}?text={jarvis.quote_plus(message)}")
    assert spoken(assistant)[0] == jarvis.STRINGS[lang]["confirm_telegram"].format(username, message)
    assert spoken(assistant)[-1] == jarvis.STRINGS[lang]["message_draft_ready"]


def test_routine_runs_only_supported_steps_after_confirmation():
    assistant = make_assistant(["yes"], routines={"morning": ["time", "tell me a joke"]})
    with mock.patch.object(jarvis.pyjokes, "get_joke", return_value="A safe joke."):
        assistant.handle("run routine morning")

    assert spoken(assistant)[0] == jarvis.STRINGS["en"]["confirm_routine"].format(
        "morning", "time, tell me a joke"
    )
    assert "The current time is" in spoken(assistant)[1]
    assert spoken(assistant)[2] == "A safe joke."


def test_routine_name_matching_is_case_insensitive():
    assistant = make_assistant(["yes"], routines={"Morning": ["time"]})
    assistant.handle("run routine morning")

    assert "The current time is" in spoken(assistant)[1]


def test_routine_refusal_does_not_run_steps():
    assistant = make_assistant(["no"], routines={"morning": ["time"]})
    assistant.handle("run routine morning")

    assert spoken(assistant) == [
        jarvis.STRINGS["en"]["confirm_routine"].format("morning", "time"),
        jarvis.STRINGS["en"]["cancelled"],
    ]


def test_routine_rejects_unapproved_steps_before_confirmation():
    assistant = make_assistant(["yes"], routines={"unsafe": ["shutdown"]})
    assistant.handle("run routine unsafe")

    assert spoken(assistant) == [jarvis.STRINGS["en"]["routine_invalid"]]
    assistant.listen.assert_not_called()


def test_ai_can_only_select_a_configured_safe_routine_and_still_requires_confirmation():
    assistant = make_assistant(
        ["yes"],
        ai={"enabled": True, "base_url": "https://api.example.com/v1", "model": "m"},
        routines={"morning": ["time"]},
    )
    with mock.patch.object(assistant, "_ai_chat_completion", return_value="morning") as select_routine:
        assistant.handle("ask ai to run a routine to start my day")

    assert select_routine.call_args.kwargs == {"temperature": 0}
    assert select_routine.call_args.args[0][1]["content"] == "to start my day"
    assert spoken(assistant)[0] == jarvis.STRINGS["en"]["confirm_routine"].format("morning", "time")
    assert "The current time is" in spoken(assistant)[1]


def test_ai_routine_selection_rejects_unlisted_output():
    assistant = make_assistant(
        [],
        ai={"enabled": True, "base_url": "https://api.example.com/v1", "model": "m"},
        routines={"morning": ["time"]},
    )
    with mock.patch.object(assistant, "_ai_chat_completion", return_value="shutdown"):
        assistant.handle("ask ai to run a routine to start my day")

    assert spoken(assistant) == [jarvis.STRINGS["en"]["no_matching_routine"]]
    assistant.listen.assert_not_called()


def test_ai_routine_selection_requires_ai_to_be_enabled():
    assistant = make_assistant([], routines={"morning": ["time"]})
    with mock.patch.object(assistant, "_ai_chat_completion") as select_routine:
        assistant.handle("ask ai to run a routine to start my day")

    select_routine.assert_not_called()
    assert spoken(assistant) == [jarvis.STRINGS["en"]["ai_actions_disabled"]]


@pytest.mark.parametrize("query, service_name, confirm_key", [
    ("calendar events", "calendar_events", "confirm_calendar"),
    ("unread email", "unread_emails", "confirm_email"),
])
def test_google_reads_require_confirmation(query, service_name, confirm_key):
    assistant = make_assistant(["no"])
    with mock.patch.object(jarvis.google_services, service_name) as service:
        assistant.handle(query)

    service.assert_not_called()
    assert spoken(assistant) == [
        jarvis.STRINGS["en"][confirm_key],
        jarvis.STRINGS["en"]["cancelled"],
    ]


def test_calendar_events_are_read_after_confirmation():
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis.google_services, "calendar_events", return_value=[
        ("Planning", "Friday, 10:00 AM")
    ]) as calendar_events:
        assistant.handle("upcoming events")

    calendar_events.assert_called_once()
    assert spoken(assistant) == [
        jarvis.STRINGS["en"]["confirm_calendar"],
        jarvis.STRINGS["en"]["calendar_events"].format("Planning at Friday, 10:00 AM"),
    ]


def test_open_app_uses_configured_command():
    assistant = make_assistant([], apps={"photo editor": "my-editor --start"})
    with mock.patch.object(jarvis.subprocess, "Popen") as popen:
        assistant.handle("open the photo editor app")
    popen.assert_called_once_with("my-editor --start", shell=True)


@pytest.mark.parametrize("kind", ["file", "folder"])
def test_open_saved_path_only_after_confirmation(tmp_path, kind):
    target = tmp_path / "My Documents"
    if kind == "file":
        target.write_text("test data", encoding="utf-8")
    else:
        target.mkdir()
    assistant = make_assistant(["yes"], paths={"reports": str(target)})
    with mock.patch.object(jarvis, "open_path") as opener:
        assistant.handle(f"open saved {kind} reports")
    opener.assert_called_once_with(target)
    assert spoken(assistant) == [
        jarvis.STRINGS["en"]["confirm_saved_path"].format("reports", str(target)),
        jarvis.STRINGS["en"]["opening"].format("reports"),
    ]


@pytest.mark.parametrize("answer", ["no", "yes but no", ""])
def test_open_saved_path_does_not_touch_path_before_confirmation(tmp_path, answer):
    target = tmp_path / "private"
    assistant = make_assistant([answer], paths={"work": str(target)})
    with mock.patch.object(jarvis, "open_path") as opener, \
            mock.patch.object(jarvis.Path, "is_file") as check:
        assistant.handle("open saved file work")
    check.assert_not_called()
    opener.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["cancelled"]


@pytest.mark.parametrize("paths", [{}, {"work": ""}, {"work": "relative/path"}, {"work": 42}, None])
def test_open_saved_path_rejects_unconfigured_or_invalid_targets(paths):
    assistant = make_assistant([], paths=paths)
    with mock.patch.object(jarvis, "open_path") as opener:
        assistant.handle("open saved file work")
    opener.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["saved_path_invalid"]


def test_open_saved_path_rejects_wrong_type_or_missing_path(tmp_path):
    target = tmp_path / "folder"
    target.mkdir()
    assistant = make_assistant(["yes", "yes"], paths={"folder": str(target), "missing": str(tmp_path / "missing")})
    with mock.patch.object(jarvis, "open_path") as opener:
        assistant.handle("open saved file folder")
        assistant.handle("open saved folder missing")
    opener.assert_not_called()
    assert spoken(assistant).count(jarvis.STRINGS["en"]["saved_path_missing"]) == 2


def test_open_saved_path_surfaces_open_failure(tmp_path):
    target = tmp_path / "document.txt"
    target.write_text("test", encoding="utf-8")
    assistant = make_assistant(["yes"], paths={"report": str(target)})
    with mock.patch.object(jarvis, "open_path", side_effect=OSError("cannot open")):
        assistant.handle("open saved file report")
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["open_failed"]


def test_open_saved_path_does_not_intercept_file_explorer():
    assert jarvis.find_command("open file explorer", "en") == ("open", "file explorer")
    assert jarvis.find_command("open saved file restart", "en") == ("open_saved_path", "restart")


def test_saved_paths_default_for_existing_configuration(jarvis_home):
    jarvis_home.mkdir()
    (jarvis_home / "config.json").write_text('{"assistant_name": "Friday"}', encoding="utf-8")
    assert jarvis.load_config()["paths"] == {}


def test_fuzzy_matching_does_not_suggest_saved_paths():
    assert jarvis.suggest_command("open saved fiel report", "en") is None


@pytest.mark.parametrize("query, action", [
    ("pause music", "toggle"),
    ("next song", "next"),
    ("previous song", "previous"),
])
def test_media_commands(query, action):
    assistant = make_assistant([])
    with mock.patch.object(jarvis, "control_media") as control:
        assistant.handle(query)
    control.assert_called_once_with(action)


@pytest.mark.parametrize("platform, action, expected", [
    ("linux", "toggle", ["playerctl", "play-pause"]),
    ("linux", "next", ["playerctl", "next"]),
    ("linux", "previous", ["playerctl", "previous"]),
])
def test_linux_media_control(platform, action, expected):
    with mock.patch.object(jarvis.sys, "platform", platform), mock.patch.object(jarvis.subprocess, "run") as run:
        jarvis.control_media(action)
    run.assert_called_once_with(expected, check=True)


def test_windows_media_control_uses_system_media_key():
    pyautogui = mock.MagicMock()
    with mock.patch.object(jarvis.sys, "platform", "win32"), \
            mock.patch.dict(jarvis.sys.modules, {"pyautogui": pyautogui}):
        jarvis.control_media("next")
    pyautogui.press.assert_called_once_with("nexttrack")


def test_mac_media_control_checks_music_is_running():
    with mock.patch.object(jarvis.sys, "platform", "darwin"), mock.patch.object(jarvis.subprocess, "run") as run:
        jarvis.control_media("previous")
    args = run.call_args.args[0]
    assert args[:2] == ["osascript", "-e"]
    assert 'if application "Music" is running' in args[2]
    assert 'tell application "Music" to previous track' in args[2]
    assert run.call_args.kwargs == {"check": True}


def test_timer_announces_when_done():
    assistant = make_assistant([])
    with mock.patch.object(jarvis.threading, "Timer") as timer, \
            mock.patch.object(jarvis.time, "time", return_value=1000):
        assistant.handle("set a timer for 2 minutes")
    seconds, callback = timer.call_args.args[0], timer.call_args.args[1]
    assert seconds == 120
    assert spoken(assistant) == ["Timer set for 2 minutes."]
    callback(*timer.call_args.kwargs["args"])
    assistant.speak_announcements()
    assert spoken(assistant)[-1] == "Time's up! Your 2 minutes timer is done."


def test_reminder_extracts_message():
    assistant = make_assistant([])
    with mock.patch.object(jarvis.threading, "Timer") as timer, \
            mock.patch.object(jarvis.time, "time", return_value=1000):
        assistant.handle("remind me to call mom in 10 minutes")
    assert timer.call_args.args[0] == 600
    assert spoken(assistant) == ["Okay, I'll remind you in 10 minutes to call mom."]


def test_scheduled_reminder_survives_restart_and_is_removed_after_delivery(jarvis_home):
    with mock.patch.object(jarvis.threading, "Timer") as timer, \
            mock.patch.object(jarvis.time, "time", return_value=1000):
        first = make_assistant([])
        first.handle("remind me in 10 minutes to call mom")
        scheduled = json.loads((jarvis_home / "scheduled.json").read_text(encoding="utf-8"))
        assert len(scheduled) == 1
        assert scheduled[0]["due_at"] == 1600

    with mock.patch.object(jarvis.threading, "Timer") as timer, \
            mock.patch.object(jarvis.time, "time", return_value=1700):
        second = make_assistant([])
        assert timer.call_args.args[0] == 0
        callback = timer.call_args.args[1]
        callback(*timer.call_args.kwargs["args"])
        second.speak_announcements()
        assert spoken(second) == ["Reminder: call mom."]
        assert json.loads((jarvis_home / "scheduled.json").read_text(encoding="utf-8")) == []


def test_real_timer_delivers_and_acknowledges_message(jarvis_home):
    received = jarvis.threading.Event()
    messages = []

    def notify(item_id, message):
        messages.append((item_id, message))
        received.set()

    scheduler = jarvis.Scheduler(notify)
    scheduler.add(0.05, "Test reminder")
    assert received.wait(3)
    item_id, message = messages[0]
    assert message == "Test reminder"
    scheduler.acknowledge(item_id)
    assert json.loads((jarvis_home / "scheduled.json").read_text(encoding="utf-8")) == []


def test_terminal_delivers_reminder_while_waiting_for_input(jarvis_home, capsys):
    assistant = make_assistant([])
    waiting = jarvis.threading.Event()
    release = jarvis.threading.Event()
    delivered = jarvis.threading.Event()
    result = []

    def blocked_input(_prompt):
        waiting.set()
        assert release.wait(5)
        return "  HELLO  "

    assistant.engine.runAndWait.side_effect = delivered.set
    with mock.patch("builtins.input", side_effect=blocked_input):
        listener = jarvis.threading.Thread(target=lambda: result.append(jarvis.Jarvis.listen(assistant)), daemon=True)
        listener.start()
        try:
            assert waiting.wait(3)
            assistant.scheduler.add(0.05, "Test reminder")
            assert delivered.wait(3)
            listener.join(0.1)
            assert listener.is_alive()
        finally:
            release.set()
            listener.join(3)
    assert result == ["hello"]
    assert spoken(assistant) == ["Test reminder"]
    assert capsys.readouterr().out.count("Test reminder") == 1
    assert json.loads((jarvis_home / "scheduled.json").read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("error", [EOFError, OSError])
def test_terminal_input_errors_are_propagated(error):
    assistant = make_assistant([])
    with mock.patch("builtins.input", side_effect=error), pytest.raises(error):
        jarvis.Jarvis.listen(assistant)


def test_cancelled_reminders_do_not_return_after_restart(jarvis_home):
    with mock.patch.object(jarvis.threading, "Timer"):
        assistant = make_assistant([])
        assistant.handle("set a timer for 2 minutes")
        assistant.handle("cancel all timers")
        assert json.loads((jarvis_home / "scheduled.json").read_text(encoding="utf-8")) == []
        with mock.patch.object(jarvis.threading, "Timer") as timer:
            make_assistant([])
        timer.assert_not_called()


def test_cancelled_due_reminder_is_not_announced():
    with mock.patch.object(jarvis.threading, "Timer") as timer:
        assistant = make_assistant([])
        assistant.handle("set a timer for 2 minutes")
        timer.call_args.args[1](*timer.call_args.kwargs["args"])
        assistant.handle("cancel all timers")
        assistant.speak_announcements()
    assert "Time's up! Your 2 minutes timer is done." not in spoken(assistant)


def test_invalid_saved_reminders_are_not_silently_discarded(jarvis_home):
    jarvis_home.mkdir()
    path = jarvis_home / "scheduled.json"
    path.write_text('{"invalid": true}', encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid scheduled reminders"):
        make_assistant([])
    assert path.read_text(encoding="utf-8") == '{"invalid": true}'


def test_gui_reports_reminder_loading_failure():
    pytest.importorskip("tkinter")
    import jarvis_gui

    window = jarvis_gui.JarvisWindow.__new__(jarvis_gui.JarvisWindow)
    window.events = jarvis.queue.Queue()
    window.commands = jarvis.queue.Queue()
    window.options = {}
    with mock.patch.object(jarvis_gui.sys, "platform", "linux"), \
            mock.patch.object(jarvis, "Jarvis", side_effect=ValueError("Invalid scheduled reminders")):
        window.worker()
    assert window.events.get_nowait() == ("startup_failed", "Invalid scheduled reminders")


def test_gui_reports_wake_microphone_failure():
    pytest.importorskip("tkinter")
    import jarvis_gui

    window = jarvis_gui.JarvisWindow.__new__(jarvis_gui.JarvisWindow)
    window.events = jarvis.queue.Queue()
    window.commands = jarvis.queue.Queue()
    window.options = {"wake_word": True}
    assistant = mock.MagicMock()
    assistant.name = "Jarvis"
    assistant.run.side_effect = OSError("Microphone disconnected")
    with mock.patch.object(jarvis_gui.sys, "platform", "linux"), \
            mock.patch.object(jarvis, "Jarvis", return_value=assistant):
        window.worker()
    assert window.events.get_nowait() == ("ready", "Jarvis")
    assert window.events.get_nowait() == ("startup_failed", "Assistant stopped: Microphone disconnected")


def test_gui_wake_word_option_reaches_assistant():
    pytest.importorskip("tkinter")
    import jarvis_gui

    with mock.patch.object(jarvis_gui, "JarvisWindow") as window:
        assert jarvis_gui.run_gui(text_mode=False, wake_word=True) == 0
    assert window.call_args.kwargs["wake_word"] is True


def test_cli_passes_wake_word_to_gui():
    pytest.importorskip("tkinter")
    import jarvis_gui

    with mock.patch.object(jarvis_gui, "run_gui", return_value=0) as run_gui:
        assert jarvis.main(["--gui", "--wake-word"]) == 0
    assert run_gui.call_args.kwargs["wake_word"] is True


def test_gui_wake_word_listens_without_blocking_queued_input():
    assistant = make_assistant([])
    assistant.input_queue = jarvis.queue.Queue()
    assistant.wake_detector = mock.MagicMock()
    assistant.wake_detector.wait.return_value = True
    assistant.listen_microphone = mock.MagicMock(return_value="what time is it")
    assert assistant._listen_queue() == "what time is it"
    assert spoken(assistant) == [jarvis.STRINGS["en"]["wake"]]

    assistant.input_queue.put("  HELLO  ")
    assert assistant._listen_queue() == "hello"
    assert assistant.wake_detector.wait.call_count == 1


def test_gui_initializes_wake_detector_and_runs_without_terminal_wake_loop():
    with mock.patch.object(jarvis, "WakeWordDetector") as detector, \
            mock.patch.object(jarvis.sr, "Microphone"), \
            mock.patch.object(jarvis.sr.Recognizer, "adjust_for_ambient_noise"):
        assistant = jarvis.Jarvis(text_mode=False, wake_word=True, input_queue=jarvis.queue.Queue(),
                                  engine=mock.MagicMock(), config=jarvis.DEFAULT_CONFIG)
    assistant.input_queue.put("exit")
    assistant.run()
    detector.assert_called_once_with()
    detector.return_value.wait.assert_not_called()
    assert spoken(assistant) == [jarvis.STRINGS["en"]["offline"]]


@pytest.mark.parametrize("item", ["typed command", jarvis.MIC, None])
def test_gui_wake_word_wait_stops_for_queued_input(item):
    assistant = make_assistant([])
    assistant.input_queue = jarvis.queue.Queue()
    assistant.wake_detector = mock.MagicMock()
    assistant.listen_microphone = mock.MagicMock(return_value="spoken command")

    def interrupt(should_stop):
        assert not should_stop()
        assistant.input_queue.put(item)
        assert should_stop()
        return False

    assistant.wake_detector.wait.side_effect = interrupt
    if item is None:
        with pytest.raises(EOFError):
            assistant._listen_queue()
    else:
        assert assistant._listen_queue() == ("spoken command" if item is jarvis.MIC else item)
    assistant.wake_detector.wait.assert_called_once()


def test_gui_wake_word_wait_yields_to_reminders():
    assistant = make_assistant([])
    assistant.input_queue = jarvis.queue.Queue()
    assistant.wake_detector = mock.MagicMock()
    assistant.scheduler.contains = mock.MagicMock(return_value=True)
    assistant.scheduler.acknowledge = mock.MagicMock()

    def interrupt(should_stop):
        assistant.notify("test", "Reminder")
        assert should_stop()
        assistant.input_queue.put("exit")
        return False

    assistant.wake_detector.wait.side_effect = interrupt
    assert assistant._listen_queue() == "exit"
    assert spoken(assistant) == ["Reminder"]
    assistant.scheduler.acknowledge.assert_called_once_with("test")


def test_gui_microphone_shortcut_respects_text_mode():
    pytest.importorskip("tkinter")
    import jarvis_gui

    window = jarvis_gui.JarvisWindow.__new__(jarvis_gui.JarvisWindow)
    window.commands = jarvis.queue.Queue()
    window.microphone_available = False
    window.push_to_talk()
    assert window.commands.empty()
    window.microphone_available = True
    window.push_to_talk()
    assert window.commands.get_nowait() is jarvis.MIC


def test_gui_speech_can_be_stopped_between_segments():
    events = []
    engine = mock.MagicMock()
    assistant = jarvis.Jarvis(text_mode=True, engine=engine, config=jarvis.DEFAULT_CONFIG,
                              on_event=lambda kind, text: events.append((kind, text)))
    engine.runAndWait.side_effect = assistant.stop_speaking

    assistant.say("First sentence. Second sentence.")

    assert spoken(assistant) == ["First sentence."]
    assert events[-2:] == [("state", "speaking"), ("state", "idle")]


def test_gui_stop_shortcut_requests_speech_interruption():
    pytest.importorskip("tkinter")
    import jarvis_gui

    window = jarvis_gui.JarvisWindow.__new__(jarvis_gui.JarvisWindow)
    window.assistant = mock.Mock()

    assert window.stop_speaking() == "break"
    window.assistant.stop_speaking.assert_called_once_with()


def test_gui_settings_save_preserves_other_configuration(jarvis_home):
    import jarvis_gui

    config = {**jarvis.DEFAULT_CONFIG, "websites": {"blog": "https://example.com"}}
    updated = jarvis_gui.save_settings(config, " Friday ", " Tony ", "fr", " Paris ", "190")

    assert updated["assistant_name"] == "Friday"
    assert updated["user_name"] == "Tony"
    assert updated["language"] == "fr"
    assert updated["city"] == "Paris"
    assert updated["voice_rate"] == 190
    saved = json.loads((jarvis_home / "config.json").read_text(encoding="utf-8"))
    assert saved["websites"] == {"blog": "https://example.com"}
    assert saved["ai"] == jarvis.DEFAULT_CONFIG["ai"]


@pytest.mark.parametrize("values", [
    (" ", "Tony", "en", "Paris", "170"),
    ("Jarvis", "Tony", "es", "Paris", "170"),
    ("Jarvis", "Tony", "en", "Paris", "fast"),
    ("Jarvis", "Tony", "en", "Paris", "79"),
    ("Jarvis", "Tony", "en", "Paris", "301"),
])
def test_gui_settings_reject_invalid_values(values):
    import jarvis_gui

    with mock.patch.object(jarvis, "save_config") as save_config:
        with pytest.raises(ValueError):
            jarvis_gui.save_settings(jarvis.DEFAULT_CONFIG, *values)
    save_config.assert_not_called()


def fake_response(payload):
    response = mock.MagicMock()
    response.json.return_value = payload
    return response


def streamed_response(content, status=200):
    response = mock.MagicMock()
    response.status_code = status
    response.__enter__.return_value = response
    response.iter_content.return_value = [content]
    return response


def test_dictionary_asks_before_sending_word():
    response = streamed_response(json.dumps([{"meanings": [{"definitions": [
        {"definition": "A test meaning."}]}]}]).encode())
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis.requests, "get", return_value=response) as get:
        assistant.handle("dictionary definition of restart")
    assert get.call_args.args[0] == "https://api.dictionaryapi.dev/api/v2/entries/en/restart"
    assert spoken(assistant) == [
        jarvis.STRINGS["en"]["confirm_dictionary"].format("restart"),
        jarvis.STRINGS["en"]["dictionary_result"].format("restart", "A test meaning."),
    ]


def test_dictionary_decline_never_sends_word():
    assistant = make_assistant(["no"])
    with mock.patch.object(jarvis.requests, "get") as get:
        assistant.handle("dictionary definition of hello")
    get.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["cancelled"]


@pytest.mark.parametrize("word", ["", "../secrets", "two words", "a" * 65])
def test_dictionary_rejects_invalid_words_before_network(word):
    assistant = make_assistant([])
    with mock.patch.object(jarvis.requests, "get") as get:
        assistant.handle("dictionary definition of " + word)
    get.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["dictionary_invalid"]


@pytest.mark.parametrize("content", [b"{}", b"[]", b"not-json", b"x" * (512 * 1024 + 1)])
def test_dictionary_reports_invalid_provider_data(content):
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis.requests, "get", return_value=streamed_response(content)):
        assistant.handle("dictionary definition of hello")
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["lookup_failed"]


def test_dictionary_missing_word_is_reported():
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis.requests, "get", return_value=streamed_response(b"", status=404)):
        assistant.handle("dictionary definition of asdfword")
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["no_result"]


@pytest.mark.parametrize("query", ["dictionary definition of hello", "news headlines"])
def test_external_lookup_network_error_is_reported(query):
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis.requests, "get", side_effect=jarvis.requests.exceptions.ConnectionError):
        assistant.handle(query)
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["lookup_failed"]


def test_news_reads_only_feed_item_headlines():
    feed = (b"<rss><channel><title>Channel name</title><item><title>First headline</title></item>"
            b"<item><title>Second &amp; third</title></item></channel></rss>")
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis.requests, "get", return_value=streamed_response(feed)) as get:
        assistant.handle("latest news headlines")
    assert get.call_args.args[0] == "https://feeds.bbci.co.uk/news/rss.xml"
    assert spoken(assistant) == [
        jarvis.STRINGS["en"]["confirm_news"],
        jarvis.STRINGS["en"]["news_result"].format("First headline; Second & third"),
    ]


def test_news_decline_does_not_contact_provider():
    assistant = make_assistant(["no"])
    with mock.patch.object(jarvis.requests, "get") as get:
        assistant.handle("latest news headlines")
    get.assert_not_called()
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["cancelled"]


@pytest.mark.parametrize("content", [
    b"not xml", b'<!DOCTYPE rss [<!ENTITY x "test">]><rss><channel/></rss>', b"x" * (512 * 1024 + 1),
])
def test_news_rejects_malformed_unsafe_or_oversized_feeds(content):
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis.requests, "get", return_value=streamed_response(content)):
        assistant.handle("latest news headlines")
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["lookup_failed"]


def test_news_empty_feed_reports_no_result():
    assistant = make_assistant(["yes"])
    with mock.patch.object(jarvis.requests, "get", return_value=streamed_response(b"<rss><channel/></rss>")):
        assistant.handle("latest news headlines")
    assert spoken(assistant)[-1] == jarvis.STRINGS["en"]["no_result"]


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
    with mock.patch.object(jarvis.ai_services.requests, "post", return_value=reply) as post:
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
    with mock.patch.object(
        jarvis.ai_services.requests,
        "post",
        side_effect=jarvis.ai_services.requests.exceptions.ConnectionError,
    ):
        assistant.handle("which is the capital of france")
    assert spoken(assistant) == [jarvis.STRINGS["en"]["ai_failed"]]


def test_every_language_has_every_string():
    keys = set(jarvis.STRINGS["en"])
    for lang, strings in jarvis.STRINGS.items():
        assert set(strings) == keys, lang
