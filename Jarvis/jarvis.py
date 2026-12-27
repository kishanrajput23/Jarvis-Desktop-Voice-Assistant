"""Jarvis - a simple multilingual (English / French / Hindi) desktop voice assistant.

Run with:
    python jarvis.py              # English, microphone input
    python jarvis.py --lang fr    # French (or --lang hi for Hindi)
    python jarvis.py --text       # type commands instead of speaking
    python jarvis.py --gui        # open the graphical window
"""

import argparse
import ast
import datetime
import json
import logging
import math
import operator
import os
import queue
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import webbrowser
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from decimal import Decimal, localcontext
from difflib import SequenceMatcher
from pathlib import Path
from collections.abc import Callable
from urllib.parse import quote, quote_plus

import psutil
import pyjokes
import pyperclip
import pyttsx3
import requests
import speech_recognition as sr
import ai_services
import google_services

from jarvis_strings import (
    AM_WORDS,
    DURATION_UNITS,
    FILLER_WORDS,
    HALF_HOUR,
    MATH_WORDS,
    MONTHS,
    NUMBER_WORDS,
    PM_WORDS,
    RECOGNIZER_LANG,
    REMINDER_FILLERS,
    STRINGS,
    TIME_FORMATS,
    VOICE_PATTERNS,
    WEATHER_DESCRIPTIONS,
    YES_WORDS,
)

LEGACY_DIR = Path(__file__).resolve().parent
DEFAULT_NAME = "Jarvis"
LOGGER = logging.getLogger("jarvis")
LOGGER.addHandler(logging.NullHandler())
LOGGER.setLevel(logging.WARNING)
LOGGER.propagate = False
HTTP_HEADERS = {"User-Agent": "JarvisDesktopAssistant/2.0 (https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant)"}
NEWS_FEED = "https://feeds.bbci.co.uk/news/rss.xml"
MAX_LOOKUP_BYTES = 512 * 1024
AUDIO_EXTENSIONS = {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma"}
# Languages where the verb usually comes last ("मौसम बताओ"), so the topic can be before the trigger phrase.
VERB_FINAL_LANGS = {"hi"}
# Letters that count as part of a word when matching phrases (\w misses Devanagari vowel signs).
WORD_CHAR = r"[\w\u0900-\u097F]"
ROUTINE_SAFE_COMMANDS = {"time", "date", "joke", "battery", "system_info"}


def configure_debug() -> None:
    LOGGER.setLevel(logging.DEBUG)
    LOGGER.propagate = False
    if not any(handler.name == "jarvis-debug" for handler in LOGGER.handlers):
        handler = logging.StreamHandler(sys.stderr)
        handler.name = "jarvis-debug"
        handler.setFormatter(logging.Formatter("[debug] %(message)s"))
        LOGGER.addHandler(handler)


DEFAULT_CONFIG = {
    "assistant_name": DEFAULT_NAME,
    "user_name": "",
    "language": "en",
    "city": "",
    "voice_rate": 170,
    "music_folder": "",
    "websites": {},
    "apps": {},
    "paths": {},
    "ai": {"enabled": False, "base_url": "http://localhost:11434/v1", "model": "llama3.2"},
    "routines": {},
}

DEFAULT_WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "stack overflow": "https://stackoverflow.com",
    "wikipedia": "https://www.wikipedia.org",
}
DEFAULT_APPS = {
    "win32": {"notepad": "notepad", "calculator": "calc", "paint": "mspaint", "command prompt": "start cmd",
              "file explorer": "explorer", "explorer": "explorer", "task manager": "taskmgr", "vs code": "code",
              "visual studio code": "code", "settings": "start ms-settings:"},
    "darwin": {"calculator": "open -a Calculator", "notes": "open -a Notes", "safari": "open -a Safari",
               "terminal": "open -a Terminal", "finder": "open -a Finder", "text edit": "open -a TextEdit",
               "vs code": "open -a 'Visual Studio Code'", "settings": "open -a 'System Settings'"},
    "linux": {"calculator": "gnome-calculator", "text editor": "gedit", "terminal": "x-terminal-emulator",
              "files": "xdg-open ~", "file explorer": "xdg-open ~", "vs code": "code", "firefox": "firefox"},
}
# Other ways people say an app or website name, mapped to the names above.
NAME_ALIASES = {"calc": "calculator", "calculatrice": "calculator", "कैलकुलेटर": "calculator",
                "bloc-notes": "notepad", "नोटपैड": "notepad", "explorateur": "file explorer",
                "visual studio": "vs code", "vscode": "vs code", "यूट्यूब": "youtube", "गूगल": "google",
                "जीमेल": "gmail", "stackoverflow": "stack overflow"}
# How to say names that str.title() gets wrong.
DISPLAY_NAMES = {"youtube": "YouTube", "github": "GitHub", "vs code": "VS Code", "visual studio code": "VS Code"}


# ---------------------------------------------------------------------------------------------------------------
# Command registry: decorate a Jarvis method with @command(...) to teach Jarvis a new trick.
# ---------------------------------------------------------------------------------------------------------------

@dataclass
class Command:
    name: str
    phrases: dict
    func: Callable


COMMANDS: list = []


def command(**phrases):
    """Register a `cmd_<name>(self, query, rest)` method, triggered by any of the given phrases per language."""
    def decorator(func):
        COMMANDS.append(Command(func.__name__.removeprefix("cmd_"), phrases, func))
        return func
    return decorator


def find_phrase(phrase: str, text: str):
    return re.search(rf"(?<!{WORD_CHAR}){re.escape(phrase)}(?!{WORD_CHAR})", text)


def find_command(query: str, lang: str) -> tuple:
    """Return (command name, rest of the sentence) for the best matching trigger phrase.

    The longest matching phrase wins ("search google for how to shutdown" searches, it doesn't shut down);
    on a tie, the phrase said first wins.
    """
    best = None
    for cmd in COMMANDS:
        for phrase in cmd.phrases.get(lang, []):
            match = find_phrase(phrase, query)
            if match and (best is None or (len(phrase), -match.start()) > (len(best[1]), -best[2].start())):
                best = (cmd, phrase, match)
    if best is None:
        return None, ""
    cmd, _, match = best
    after = query[match.end():].strip()
    if lang in VERB_FINAL_LANGS:
        after = f"{query[:match.start()].strip()} {after}".strip()
    return cmd.name, after


def suggest_command(query: str, lang: str) -> tuple[str, str] | None:
    """Suggest an unambiguous near-match without executing it."""
    if len(query) > 500:
        return None
    tokens = list(re.finditer(r"\S+", query))
    best = None
    ambiguous = False
    for cmd in COMMANDS:
        if cmd.name in {"shutdown", "restart", "exit", "clear_notes", "lock_screen",
                        "clipboard_read", "clipboard_clear", "clipboard_copy", "open_saved_path"}:
            continue
        for phrase in cmd.phrases.get(lang, []):
            if len(phrase) < 7:
                continue
            count = len(phrase.split())
            for start in range(len(tokens)):
                for size in range(max(1, count - 1), count + 2):
                    if start + size > len(tokens):
                        continue
                    begin, end = tokens[start].start(), tokens[start + size - 1].end()
                    candidate = query[begin:end]
                    score = SequenceMatcher(None, candidate, phrase, autojunk=False).ratio()
                    if score < 0.85:
                        continue
                    if best is None or score > best[0]:
                        best = (score, cmd.name, phrase, begin, end)
                        ambiguous = False
                    elif score == best[0] and cmd.name != best[1]:
                        ambiguous = True
    if best is None or ambiguous:
        return None
    _, _, phrase, begin, end = best
    return phrase, query[:begin] + phrase + query[end:]


def strip_fillers(text: str, lang: str, fillers: set | None = None) -> str:
    """Remove filler words from both ends of a spoken topic."""
    words = text.split()
    fillers = FILLER_WORDS[lang] if fillers is None else fillers
    while words and words[0] in fillers:
        words.pop(0)
    while words and words[-1] in fillers:
        words.pop()
    return " ".join(words)


def normalize_url(spoken: str) -> str | None:
    """Turn e.g. 'github dot com' into 'https://github.com'. Returns None if it doesn't look like a website."""
    site = re.sub(r"\s+(dot|point|डॉट)\s+", ".", spoken.strip().lower())
    site = re.sub(r"\s+", "", site)
    if not re.match(r"^(https?://)?[\w-]+(\.[\w-]+)+(/\S*)?$", site):
        return None
    return site if site.startswith("http") else "https://" + site


# ---------------------------------------------------------------------------------------------------------------
# Small helpers: durations, alarm times, maths
# ---------------------------------------------------------------------------------------------------------------

_EN_UNITS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
}
_EN_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60,
            "seventy": 70, "eighty": 80, "ninety": 90}
_EN_ONES_PATTERN = "|".join(sorted(_EN_UNITS, key=len, reverse=True))
_EN_SINGLE_PATTERN = "|".join(list(_EN_UNITS)[1:10])
_EN_TENS_PATTERN = "|".join(_EN_TENS)
_EN_BELOW_HUNDRED = rf"(?:{_EN_TENS_PATTERN})(?:[ -](?:{_EN_SINGLE_PATTERN}))?|(?:{_EN_ONES_PATTERN})"
_EN_NUMBER = (
    rf"(?:(?:{_EN_SINGLE_PATTERN})[ -]hundred(?:[ -](?:and[ -])?(?:{_EN_BELOW_HUNDRED}))?|{_EN_BELOW_HUNDRED})"
)


def _english_number(text: str) -> int:
    words = text.replace("-", " ").split()
    value = 0
    for word in words:
        if word == "hundred":
            value *= 100
        elif word != "and":
            value += _EN_UNITS[word] if word in _EN_UNITS else _EN_TENS[word]
    return value


def _replace_english_numbers(text: str) -> str:
    return re.sub(
        rf"(?<!{WORD_CHAR}){_EN_NUMBER}(?!{WORD_CHAR})",
        lambda match: str(_english_number(match.group())),
        text,
    )


_CONVERSION_UNITS = {
    "mm": ("length", 0.001), "millimeter": ("length", 0.001), "millimeters": ("length", 0.001),
    "cm": ("length", 0.01), "centimeter": ("length", 0.01), "centimeters": ("length", 0.01),
    "m": ("length", 1), "meter": ("length", 1), "meters": ("length", 1),
    "metre": ("length", 1), "metres": ("length", 1),
    "km": ("length", 1000), "kilometer": ("length", 1000), "kilometers": ("length", 1000),
    "kilometre": ("length", 1000), "kilometres": ("length", 1000),
    "inch": ("length", 0.0254), "inches": ("length", 0.0254),
    "foot": ("length", 0.3048), "feet": ("length", 0.3048),
    "yard": ("length", 0.9144), "yards": ("length", 0.9144),
    "mile": ("length", 1609.344), "miles": ("length", 1609.344),
    "g": ("mass", 0.001), "gram": ("mass", 0.001), "grams": ("mass", 0.001),
    "kg": ("mass", 1), "kilogram": ("mass", 1), "kilograms": ("mass", 1),
    "oz": ("mass", 0.028349523125), "ounce": ("mass", 0.028349523125), "ounces": ("mass", 0.028349523125),
    "lb": ("mass", 0.45359237), "lbs": ("mass", 0.45359237),
    "pound": ("mass", 0.45359237), "pounds": ("mass", 0.45359237),
    "celsius": ("temperature", 1), "fahrenheit": ("temperature", 1), "kelvin": ("temperature", 1),
}


def convert_units(text: str) -> tuple[str, str, str, str] | None:
    """Convert a number between supported English length, mass or temperature units."""
    text = _replace_english_numbers(text.lower()).strip()
    text = re.sub(r"^minus\s+", "-", text)
    match = re.fullmatch(r"(-?(?:\d+(?:\.\d+)?|\.\d+))\s+([a-z]+)\s+(?:to|into)\s+([a-z]+)(?:\s+please)?",
                         text)
    if not match:
        return None
    amount, source, target = match.groups()
    from_unit, to_unit = _CONVERSION_UNITS.get(source), _CONVERSION_UNITS.get(target)
    if not from_unit or not to_unit or from_unit[0] != to_unit[0]:
        return None
    value = float(amount)
    if from_unit[0] == "temperature":
        celsius = (value - 32) * 5 / 9 if source == "fahrenheit" else value - 273.15 if source == "kelvin" else value
        result = celsius * 9 / 5 + 32 if target == "fahrenheit" else celsius + 273.15 if target == "kelvin" else celsius
    else:
        result = value * from_unit[1] / to_unit[1]
    if not math.isfinite(value) or not math.isfinite(result):
        return None
    formatted = format(result if result else 0, ".8g")
    if "." in formatted and "e" not in formatted:
        formatted = formatted.rstrip("0").rstrip(".")
    return amount, source, formatted, target


def parse_currency(text: str) -> tuple[str, str, str] | None:
    text = _replace_english_numbers(text.lower()).strip()
    match = re.fullmatch(r"(\d{1,13}(?:\.\d{1,6})?)\s+([a-z]{3})\s+(?:to|into)\s+([a-z]{3})(?:\s+please)?",
                         text)
    if not match:
        return None
    amount, source, target = match.groups()
    if Decimal(amount) > Decimal("1000000000000") or source == target:
        return None
    return amount, source.upper(), target.upper()


def parse_duration(text: str, lang: str) -> tuple:
    """Find a spoken duration like '1 hour and 30 minutes'. Returns (seconds, text without the duration)."""
    seconds = 0.0
    half = HALF_HOUR[lang]
    if find_phrase(half, text):
        seconds += 1800
        text = text.replace(half, " ")
    numbers = "|".join(re.escape(w) for w in sorted(NUMBER_WORDS[lang], key=len, reverse=True))
    if lang == "en":
        numbers = rf"{_EN_NUMBER}|{numbers}"
    units = "|".join(re.escape(u) for u in sorted(DURATION_UNITS[lang], key=len, reverse=True))
    pattern = re.compile(rf"(?<!{WORD_CHAR})(\d+(?:[.,]\d+)?|{numbers})\s*({units})(?!{WORD_CHAR})")
    for amount, unit in pattern.findall(text):
        value = NUMBER_WORDS[lang].get(amount)
        if value is None and lang == "en" and not amount[0].isdigit():
            value = _english_number(amount)
        seconds += (value if value is not None else float(amount.replace(",", "."))) * DURATION_UNITS[lang][unit]
    rest = re.sub(r"\s+", " ", pattern.sub(" ", text)).strip()
    return int(seconds), rest


def format_duration(seconds: int, strings: dict) -> str:
    parts = []
    for unit, size in (("hour", 3600), ("minute", 60), ("second", 1)):
        amount, seconds = divmod(seconds, size)
        if amount:
            singular, plural = strings["units"][unit]
            parts.append(f"{amount} {singular if amount == 1 else plural}")
    return f" {strings['and']} ".join(parts)


def parse_clock(text: str, lang: str, now: datetime.datetime | None = None) -> datetime.datetime | None:
    """Turn '7:30 am', '19h45' or 'सुबह 7 बजे' into the next datetime that time happens."""
    now = now or datetime.datetime.now()
    if lang == "en":
        hours = "|".join(list(_EN_UNITS)[1:13])
        minutes = _EN_BELOW_HUNDRED
        spoken = re.search(
            rf"(?<!{WORD_CHAR})(?P<hour>{hours})(?:[ -](?P<minute>{minutes}))?(?!{WORD_CHAR})",
            text,
        )
        if spoken:
            hour = _EN_UNITS[spoken.group("hour")]
            minute = _english_number(spoken.group("minute")) if spoken.group("minute") else 0
            text = text[:spoken.start()] + f"{hour}:{minute:02d}" + text[spoken.end():]
    match = re.search(r"(?<!\d)(\d{1,2})(?:\s*[:.h]\s*(\d{2}))?(?!\d)", text)
    if not match:
        return None
    hour, minute = int(match.group(1)), int(match.group(2) or 0)
    if hour > 23 or minute > 59:
        return None
    # Give a suffix like "am" in "12:30am" the same word boundary as in "12:30 am".
    marker_text = f"{text[:match.end()]} {text[match.end():]}"
    is_pm = any(find_phrase(word, marker_text) for word in PM_WORDS[lang])
    is_am = any(find_phrase(word, marker_text) for word in AM_WORDS[lang])
    if is_pm and hour < 12:
        hour += 12
    elif is_am and hour == 12:
        hour = 0
    alarm = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    twelve_hour = "%I" in TIME_FORMATS[lang] and not (is_am or is_pm) and hour < 12
    if alarm <= now and twelve_hour and alarm + datetime.timedelta(hours=12) > now:
        alarm += datetime.timedelta(hours=12)  # "7:30" said at 9 am most likely means 7:30 pm
    if alarm <= now:
        alarm += datetime.timedelta(days=1)
    return alarm


_MATH_OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
                   ast.Pow: operator.pow, ast.Mod: operator.mod, ast.USub: operator.neg, ast.UAdd: operator.pos}


def _eval_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _MATH_OPERATORS:
        left, right = _eval_node(node.left), _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError("exponent too large")
        return _MATH_OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _MATH_OPERATORS:
        return _MATH_OPERATORS[type(node.op)](_eval_node(node.operand))
    is_sqrt = isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "sqrt"
    if is_sqrt and len(node.args) == 1:
        return math.sqrt(_eval_node(node.args[0]))
    raise ValueError("unsupported expression")


def calculate(text: str, lang: str) -> tuple | None:
    """Safely work out a spoken sum like 'what is 25 times 4'. Returns (expression, result) or None."""
    text = text.lower().replace(",", "")
    if lang == "en":
        text = _replace_english_numbers(text)
    for words, symbol in MATH_WORDS[lang]:
        text = re.sub(rf"(?<!{WORD_CHAR}){re.escape(words)}(?!{WORD_CHAR})", f" {symbol} ", text)
    text = re.sub(r"(?<=\d)\s*[x×]\s*(?=\d)", " * ", text).replace("÷", "/").replace("^", "**")
    tokens = re.findall(r"\d+(?:\.\d+)?|sqrt|\*\*|[-+*/()%]", text)
    expression = " ".join(tokens).replace("sqrt (", "sqrt(")
    expression = re.sub(r"sqrt\s+(\d+(?:\.\d+)?)", r"sqrt(\1)", expression)
    try:
        tree = ast.parse(expression, mode="eval").body
    except SyntaxError:
        return None
    if not isinstance(tree, (ast.BinOp, ast.Call)):
        return None  # a lone number such as "covid 19" isn't a sum
    try:
        result = _eval_node(tree)
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
    if isinstance(result, float):
        result = int(result) if result.is_integer() else round(result, 4)
    return expression.replace("**", "^"), result


def weather_group(code: int) -> str:
    if code == 0:
        return "clear"
    if code <= 3:
        return "cloudy"
    if code in (45, 48):
        return "fog"
    if 51 <= code <= 57:
        return "drizzle"
    if 61 <= code <= 67:
        return "rain"
    if 71 <= code <= 77 or code in (85, 86):
        return "snow"
    if 80 <= code <= 82:
        return "showers"
    return "storm"


def wikipedia_search(api: str, topic: str, attempts: int = 3) -> list | None:
    """Return the best matching page titles, or None if Wikipedia's search stays too busy to answer."""
    for attempt in range(attempts):
        response = requests.get(f"{api}/w/api.php", headers=HTTP_HEADERS, timeout=10, params={
            "action": "query", "list": "search", "srsearch": topic, "srlimit": 4, "format": "json"})
        response.raise_for_status()
        data = response.json()
        if "query" in data:
            return [hit["title"] for hit in data["query"]["search"]]
        time.sleep(0.5 * (attempt + 1))  # e.g. {"error": {"code": "cirrussearch-too-busy-error"}}
    return None


def wikipedia_summary(topic: str, lang: str, sentences: int = 2) -> tuple:
    """Look a topic up on Wikipedia. Returns ("summary", text), ("ambiguous", options) or ("none", None)."""
    api = f"https://{lang}.wikipedia.org"
    titles = wikipedia_search(api, topic)
    if titles is None:
        titles = [topic]  # search is busy: try the topic as a page title, which also follows redirects
    if not titles:
        return "none", None
    response = requests.get(f"{api}/api/rest_v1/page/summary/{quote(titles[0].replace(' ', '_'), safe='')}",
                            headers=HTTP_HEADERS, timeout=10)
    if response.status_code == 404:
        return "none", None
    response.raise_for_status()
    page = response.json()
    if page.get("type") == "disambiguation":
        return "ambiguous", titles[1:] or [titles[0]]
    parts = re.split(r"(?<=[.!?।])\s+", page.get("extract", "").strip())
    return "summary", " ".join(parts[:sentences])


def fetch_lookup(url: str) -> bytes | None:
    """Fetch a bounded response; a missing resource returns None."""
    with requests.get(url, headers=HTTP_HEADERS, timeout=10, stream=True) as response:
        if response.status_code == 404:
            return None
        response.raise_for_status()
        data = bytearray()
        for chunk in response.iter_content(chunk_size=16384):
            data.extend(chunk)
            if len(data) > MAX_LOOKUP_BYTES:
                raise ValueError("Lookup response is too large")
    return bytes(data)


def currency_conversion(amount: str, source: str, target: str) -> tuple[str, str] | None:
    data = fetch_lookup(f"https://api.frankfurter.dev/v2/rate/{source}/{target}")
    if data is None:
        return None
    response = json.loads(data, parse_float=Decimal, parse_int=Decimal)
    if not isinstance(response, dict) or response.get("base") != source or response.get("quote") != target:
        raise ValueError("Unexpected currency response")
    rate, date = response.get("rate"), response.get("date")
    if not isinstance(rate, Decimal) or not rate.is_finite() or not 0 < rate <= Decimal("1000000000000"):
        raise ValueError("Invalid exchange rate")
    if not isinstance(date, str):
        raise ValueError("Missing exchange rate date")
    datetime.date.fromisoformat(date)
    with localcontext() as context:
        context.prec = 50
        result = format(Decimal(amount) * rate, ".4f").rstrip("0").rstrip(".")
    return result, date


def dictionary_definition(word: str) -> str | None:
    data = fetch_lookup("https://api.dictionaryapi.dev/api/v2/entries/en/" + quote(word, safe=""))
    if data is None:
        return None
    entries = json.loads(data)
    if not isinstance(entries, list):
        raise ValueError("Invalid dictionary response")
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("meanings"), list):
            continue
        for meaning in entry["meanings"]:
            if not isinstance(meaning, dict) or not isinstance(meaning.get("definitions"), list):
                continue
            for definition in meaning["definitions"]:
                if isinstance(definition, dict) and isinstance(definition.get("definition"), str):
                    text = definition["definition"].strip()
                    if text:
                        return text[:500]
    raise ValueError("Dictionary response contains no definition")


def news_headlines() -> list[str]:
    data = fetch_lookup(NEWS_FEED)
    if data is None:
        raise ValueError("News feed not found")
    text = data.decode("utf-8-sig")
    if re.search(r"<!\s*(?:doctype|entity)\b", text, re.IGNORECASE):
        raise ValueError("News feed contains a document type or entity")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError("Invalid news feed") from exc
    if root.tag != "rss" or root.find("channel") is None:
        raise ValueError("Unexpected news feed format")
    titles = []
    for item in root.findall("./channel/item"):
        title = item.find("title")
        if title is not None:
            headline = " ".join("".join(title.itertext()).split())
            if headline:
                titles.append(headline[:200])
        if len(titles) == 3:
            break
    return titles


# ---------------------------------------------------------------------------------------------------------------
# Settings and personal data, stored in ~/.jarvis (or $JARVIS_HOME)
# ---------------------------------------------------------------------------------------------------------------

def data_dir() -> Path:
    path = Path(os.environ.get("JARVIS_HOME") or Path.home() / ".jarvis")
    path.mkdir(parents=True, exist_ok=True)
    return path


def notes_path() -> Path:
    return data_dir() / "notes.txt"


def config_path() -> Path:
    return data_dir() / "config.json"


def migrate_legacy_files() -> None:
    """Move notes and the assistant name saved next to the code by older versions into the data folder."""
    old_notes = LEGACY_DIR / "notes.txt"
    if old_notes.exists() and not notes_path().exists():
        shutil.move(str(old_notes), notes_path())
    old_name = LEGACY_DIR / "assistant_name.txt"
    if old_name.exists() and not config_path().exists():
        name = old_name.read_text(encoding="utf-8").strip()
        save_config({**DEFAULT_CONFIG, "assistant_name": name or DEFAULT_NAME})
        old_name.unlink()


def load_config() -> dict:
    """Read config.json, filling in defaults. Creates the file on first run so it's easy to find and edit."""
    migrate_legacy_files()
    path = config_path()
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        saved = {}
    except json.JSONDecodeError as exc:
        print(f"Ignoring invalid settings file {path}: {exc}")
        saved = {}
    config = {**DEFAULT_CONFIG, **saved, "ai": {**DEFAULT_CONFIG["ai"], **saved.get("ai", {})}}
    if not path.exists():
        save_config(config)
    return config


def save_config(config: dict) -> None:
    config_path().write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")


def load_notes() -> list:
    try:
        return [line for line in notes_path().read_text(encoding="utf-8").splitlines() if line.strip()]
    except FileNotFoundError:
        return []


# ---------------------------------------------------------------------------------------------------------------
# Operating system helpers
# ---------------------------------------------------------------------------------------------------------------

def platform_key() -> str:
    return sys.platform if sys.platform in ("win32", "darwin") else "linux"


def open_path(path: Path) -> None:
    """Open a file with the operating system's default application."""
    if sys.platform == "win32":
        os.startfile(str(path))
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])


def power_command(action: str) -> list:
    """Return the OS command for 'shutdown' or 'restart'."""
    if sys.platform == "win32":
        return ["shutdown", "/s" if action == "shutdown" else "/r", "/t", "5"]
    if sys.platform == "darwin":
        event = "shut down" if action == "shutdown" else "restart"
        return ["osascript", "-e", f'tell app "System Events" to {event}']
    return ["systemctl", "poweroff" if action == "shutdown" else "reboot"]


def lock_screen() -> None:
    if sys.platform == "win32":
        import ctypes

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        if not user32.LockWorkStation():
            raise ctypes.WinError(ctypes.get_last_error())
    elif sys.platform == "darwin":
        subprocess.run(["/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession", "-suspend"],
                       check=True)
    else:
        subprocess.run(["loginctl", "lock-session"], check=True)


def change_volume(action: str) -> None:
    """Turn the system volume 'up', 'down' or toggle 'mute'."""
    if sys.platform == "win32":
        import pyautogui  # imported lazily: it needs a display, which servers/CI don't have

        key = {"up": "volumeup", "down": "volumedown", "mute": "volumemute"}[action]
        pyautogui.press(key, presses=1 if action == "mute" else 5)
    elif sys.platform == "darwin":
        script = {"up": "set volume output volume ((output volume of (get volume settings)) + 10)",
                  "down": "set volume output volume ((output volume of (get volume settings)) - 10)",
                  "mute": "set volume output muted (not (output muted of (get volume settings)))"}[action]
        subprocess.run(["osascript", "-e", script], check=True)
    else:
        args = {"up": ["set-sink-volume", "@DEFAULT_SINK@", "+10%"],
                "down": ["set-sink-volume", "@DEFAULT_SINK@", "-10%"],
                "mute": ["set-sink-mute", "@DEFAULT_SINK@", "toggle"]}[action]
        subprocess.run(["pactl", *args], check=True)


def control_media(action: str) -> None:
    """Control the system media player (Music on macOS, playerctl on Linux)."""
    if sys.platform == "win32":
        import pyautogui

        pyautogui.press({"toggle": "playpause", "next": "nexttrack", "previous": "prevtrack"}[action])
    elif sys.platform == "darwin":
        command = {"toggle": "playpause", "next": "next track", "previous": "previous track"}[action]
        script = f'if application "Music" is running then\n' \
                 f'    tell application "Music" to {command}\n' \
                 'else\n    error "Music is not running"\nend if'
        subprocess.run(["osascript", "-e", script], check=True)
    else:
        command = {"toggle": "play-pause", "next": "next", "previous": "previous"}[action]
        subprocess.run(["playerctl", command], check=True)


def init_engine(lang: str, rate: int = 170):
    engine = pyttsx3.init()
    for voice in engine.getProperty("voices"):
        description = f"{voice.id} {voice.name} {voice.languages}".lower()
        if re.search(VOICE_PATTERNS[lang], description):
            engine.setProperty("voice", voice.id)
            break
    engine.setProperty("rate", rate)
    engine.setProperty("volume", 1)
    return engine


def _speech_chunks(text: str, max_chars: int = 180) -> list[str]:
    chunks = []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        words = sentence.split()
        current = ""
        for word in words:
            if current and len(current) + len(word) + 1 > max_chars:
                chunks.append(current)
                current = word
            else:
                current = f"{current} {word}".strip()
        if current:
            chunks.append(current)
    return chunks


# ---------------------------------------------------------------------------------------------------------------
# Optional extras: wake word ("Hey Jarvis") and offline speech recognition
# ---------------------------------------------------------------------------------------------------------------

class WakeWordDetector:
    """Waits for "Hey Jarvis" on the microphone, entirely offline (pip install openwakeword)."""

    CHUNK = 1280  # 80 ms of 16 kHz audio, the size openWakeWord expects

    def __init__(self, model_name: str = "hey_jarvis", threshold: float = 0.5):
        try:
            import numpy
            import openwakeword.utils
            from openwakeword.model import Model
        except ImportError as exc:
            raise RuntimeError("Wake word support needs extra packages: pip install openwakeword") from exc
        openwakeword.utils.download_models([model_name])
        self.np = numpy
        self.model = Model(wakeword_models=[model_name], inference_framework="onnx")
        self.threshold = threshold

    def wait(self, should_stop: Callable[[], bool]) -> bool:
        """Block until the wake word is heard (True) or should_stop() returns True (False)."""
        import pyaudio

        audio = pyaudio.PyAudio()
        stream = audio.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=self.CHUNK)
        try:
            while not should_stop():
                chunk = stream.read(self.CHUNK, exception_on_overflow=False)
                scores = self.model.predict(self.np.frombuffer(chunk, dtype=self.np.int16))
                if max(scores.values()) >= self.threshold:
                    self.model.reset()
                    return True
            return False
        finally:
            stream.close()
            audio.terminate()


class OfflineRecognizer:
    """Speech-to-text without the internet using Vosk (pip install vosk). Downloads a small model on first use."""

    MODELS = {"en": "en-us", "fr": "fr", "hi": "hi"}

    def __init__(self, lang: str):
        try:
            from vosk import KaldiRecognizer, Model, SetLogLevel
        except ImportError as exc:
            raise RuntimeError("Offline speech recognition needs an extra package: pip install vosk") from exc
        SetLogLevel(-1)
        self.recognizer_class = KaldiRecognizer
        self.model = Model(lang=self.MODELS[lang])

    def transcribe(self, audio: sr.AudioData) -> str:
        recognizer = self.recognizer_class(self.model, 16000)
        recognizer.AcceptWaveform(audio.get_raw_data(convert_rate=16000, convert_width=2))
        return json.loads(recognizer.FinalResult()).get("text", "")


class Scheduler:
    """Persist scheduled messages until they have been delivered."""

    def __init__(self, notify: Callable[[str, str], None]):
        self.notify = notify
        self.lock = threading.Lock()
        self.path = data_dir() / "scheduled.json"
        self.timers: dict = {}
        try:
            records = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            records = []
        if not isinstance(records, list) or any(
            not isinstance(item, dict)
            or not isinstance(item.get("id"), str)
            or not isinstance(item.get("message"), str)
            or not isinstance(item.get("due_at"), (int, float))
            or not math.isfinite(item["due_at"])
            for item in records
        ):
            raise ValueError(f"Invalid scheduled reminders in {self.path}")
        self.records = {item["id"]: item for item in records}
        if len(self.records) != len(records):
            raise ValueError(f"Duplicate scheduled reminder IDs in {self.path}")
        for item in records:
            self._start(item)

    def _save(self) -> None:
        temporary = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent, delete=False) as file:
                temporary = Path(file.name)
                json.dump(list(self.records.values()), file, ensure_ascii=False)
            os.replace(temporary, self.path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def _start(self, item: dict) -> None:
        timer = threading.Timer(max(0, item["due_at"] - time.time()), self._fire, args=(item["id"],))
        timer.daemon = True
        self.timers[item["id"]] = timer
        timer.start()

    def add(self, seconds: float, message: str) -> None:
        item = {"id": uuid.uuid4().hex, "due_at": time.time() + seconds, "message": message}
        with self.lock:
            self.records[item["id"]] = item
            try:
                self._save()
            except OSError:
                del self.records[item["id"]]
                raise
            self._start(item)

    def _fire(self, item_id: str) -> None:
        with self.lock:
            self.timers.pop(item_id, None)
            item = self.records.get(item_id)
            if item is not None:
                self.notify(item_id, item["message"])

    def contains(self, item_id: str) -> bool:
        with self.lock:
            return item_id in self.records

    def acknowledge(self, item_id: str) -> None:
        with self.lock:
            item = self.records.pop(item_id, None)
            if item is not None:
                try:
                    self._save()
                except OSError:
                    self.records[item_id] = item
                    raise

    def cancel_all(self) -> int:
        with self.lock:
            count = len(self.records)
            records = self.records
            self.records = {}
            try:
                self._save()
            except OSError:
                self.records = records
                raise
            for timer in self.timers.values():
                timer.cancel()
            self.timers.clear()
        return count


MIC = object()  # put this in Jarvis.input_queue to make it listen to the microphone once


# ---------------------------------------------------------------------------------------------------------------
# The assistant
# ---------------------------------------------------------------------------------------------------------------

class Jarvis:
    def __init__(self, lang: str | None = None, text_mode: bool = False, engine=None, config: dict | None = None,
                 offline: bool = False, wake_word: bool = False, ai: bool | None = None,
                 input_queue: queue.Queue | None = None, on_event: Callable[[str, str], None] | None = None):
        self.config = config if config is not None else load_config()
        self.lang = lang or self.config.get("language") or "en"
        self.text_mode = text_mode
        self.input_queue = input_queue
        self.on_event = on_event
        self._speech_stop_requested = threading.Event()
        self.ai_enabled = self.config["ai"]["enabled"] if ai is None else ai
        self.ai_history: list = []
        self.engine = engine if engine is not None else init_engine(self.lang, self.config["voice_rate"])
        self.name = self.config["assistant_name"] or DEFAULT_NAME
        self.announcements: queue.Queue = queue.Queue()
        self.scheduler = Scheduler(self.notify)
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 1
        self.offline = OfflineRecognizer(self.lang) if offline and not text_mode else None
        self.wake_detector = WakeWordDetector() if wake_word and not text_mode else None
        if not text_mode:
            # Calibrate once at startup instead of before every command.
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)

    @property
    def strings(self) -> dict:
        return STRINGS[self.lang]

    def t(self, key: str, *args) -> str:
        return self.strings[key].format(*args)

    def emit(self, kind: str, text: str = "") -> None:
        if self.on_event:
            self.on_event(kind, text)

    def say(self, text: str) -> None:
        self._speech_stop_requested.clear()
        print(f"{self.name}: {text}")
        self.emit("assistant", text)
        self.emit("state", "speaking")
        segments = _speech_chunks(text) if self.on_event else [text]
        try:
            for segment in segments:
                if self.on_event and self._speech_stop_requested.is_set():
                    break
                self.engine.say(segment)
                self.engine.runAndWait()
        finally:
            self.emit("state", "idle")

    def stop_speaking(self) -> None:
        self._speech_stop_requested.set()

    def notify(self, item_id: str, message: str) -> None:
        """Queue timer notifications for speech on the assistant thread."""
        self.announcements.put((item_id, message))

    def speak_announcements(self) -> None:
        while not self.announcements.empty():
            item_id, message = self.announcements.get()
            if self.scheduler.contains(item_id):
                self.say(message)
                self.scheduler.acknowledge(item_id)

    # ---- Input ----

    def listen(self) -> str | None:
        if self.input_queue is not None:
            return self._listen_queue()
        if self.text_mode:
            return self._listen_console()
        return self.listen_microphone()

    def _listen_console(self) -> str | None:
        result: queue.Queue = queue.Queue(maxsize=1)

        def read_input():
            try:
                result.put(input("You: "))
            except (EOFError, OSError) as exc:
                result.put(exc)

        threading.Thread(target=read_input, daemon=True).start()
        while True:
            self.speak_announcements()
            try:
                value = result.get(timeout=0.3)
            except queue.Empty:
                continue
            if isinstance(value, (EOFError, OSError)):
                raise value
            text = value.strip().lower()
            return text or None

    def _listen_queue(self) -> str | None:
        """Used by the GUI: wait for typed text (or MIC) while still speaking timer announcements."""
        while True:
            self.speak_announcements()
            if self.wake_detector and self.input_queue.empty() and self.announcements.empty():
                heard = self.wake_detector.wait(
                    lambda: not self.input_queue.empty() or not self.announcements.empty()
                )
                if heard and self.input_queue.empty() and self.announcements.empty():
                    self.say(self.t("wake"))
                    return self.listen_microphone()
                continue
            try:
                item = self.input_queue.get(timeout=0.3)
            except queue.Empty:
                continue
            if item is None:
                raise EOFError
            if item is MIC:
                return self.listen_microphone()
            text = item.strip().lower()
            if text:
                self.emit("user", text)
                return text

    def listen_microphone(self) -> str | None:
        with sr.Microphone() as source:
            print(self.t("listening"))
            self.emit("state", "listening")
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            except sr.WaitTimeoutError:
                self.emit("state", "idle")
                return None

        print(self.t("recognizing"))
        self.emit("state", "thinking")
        try:
            if self.offline:
                query = self.offline.transcribe(audio)
                if not query:
                    raise sr.UnknownValueError()
            else:
                query = self.recognizer.recognize_google(audio, language=RECOGNIZER_LANG[self.lang])
        except sr.UnknownValueError:
            self.say(self.t("didnt_catch"))
            return None
        except sr.RequestError:
            self.say(self.t("service_down"))
            return None
        print(f"You: {query}")
        self.emit("user", query)
        return query.lower()

    def ask(self, key: str, *args) -> str | None:
        self.say(self.t(key, *args))
        return self.listen()

    def confirm(self, key: str, *args) -> bool:
        answer = (self.ask(key, *args) or "").strip().lower().strip(" \t\r\n.,!?")
        polite = {"en": ("please",), "fr": ("s'il te plaît", "s'il vous plaît"), "hi": ("जी",)}
        return any(
            answer == word or any(answer == f"{word} {suffix}" for suffix in polite[self.lang])
            for word in YES_WORDS[self.lang]
        )

    # ---- Main loop ----

    def wish_me(self) -> None:
        user = self.config.get("user_name")
        self.say(self.t("welcome_user", user) if user else self.t("welcome"))
        hour = datetime.datetime.now().hour
        if 4 <= hour < 12:
            key = "morning"
        elif 12 <= hour < 18:
            key = "afternoon"
        elif 18 <= hour < 24:
            key = "evening"
        else:
            key = "night"
        self.say(self.t(key))
        self.say(self.t("service", self.name))

    def handle(self, query: str) -> bool:
        """Run the command in the query. Returns False when the assistant should stop."""
        self.emit("state", "thinking")
        name, rest = find_command(query, self.lang)
        LOGGER.debug("Command: %s", name or "fallback")
        try:
            if name is None:
                self.fallback(query)
                return True
            func = next(cmd.func for cmd in COMMANDS if cmd.name == name)
            return func(self, query, rest) is not False
        except Exception as exc:  # one broken command shouldn't crash the whole assistant
            LOGGER.debug("Command failed (%s)", type(exc).__name__)
            print(f"[error] {name or 'fallback'}: {exc!r}", file=sys.stderr)
            self.say(self.t("command_failed"))
            return True
        finally:
            self.emit("state", "idle")

    def fallback(self, query: str) -> None:
        """No command matched: try maths, then the AI model if enabled."""
        answer = calculate(query, self.lang)
        if answer:
            self.say(self.t("calc_result", *answer))
        elif suggestion := suggest_command(query, self.lang):
            phrase, corrected = suggestion
            if self.confirm("confirm_fuzzy", phrase):
                self.handle(corrected)
            else:
                self.say(self.t("cancelled"))
        elif self.ai_enabled:
            self.ask_ai(query)
        else:
            self.say(self.t("not_understood"))

    def run(self) -> None:
        while True:
            self.speak_announcements()
            if self.wake_detector and self.input_queue is None:
                self.emit("state", "idle")
                if not self.wake_detector.wait(lambda: not self.announcements.empty()):
                    continue
                self.say(self.t("wake"))
            query = self.listen()
            if query and not self.handle(query):
                break

    def ask_ai(self, question: str) -> None:
        """Answer a free-form question with any OpenAI-compatible chat API (Ollama, OpenAI, LM Studio...)."""
        language = {"en": "English", "fr": "French", "hi": "Hindi"}[self.lang]
        system = (f"You are {self.name}, a friendly desktop voice assistant. Answer in {language} in at most three "
                  "short sentences of plain text, without markdown, because your answer will be read aloud.")
        messages = [{"role": "system", "content": system}, *self.ai_history[-6:], {"role": "user", "content": question}]
        answer = self._ai_chat_completion(messages)
        if answer is None:
            self.say(self.t("ai_failed"))
            return
        answer = re.sub(r"[*#`_]+", "", answer)
        self.ai_history += [{"role": "user", "content": question}, {"role": "assistant", "content": answer}]
        self.say(answer)

    def _ai_chat_completion(self, messages, **options) -> str | None:
        return ai_services.chat_completion(self.config["ai"], messages, **options)

    # ---- Commands: each receives the full query and the rest of the sentence after the trigger phrase ----
    # When two phrases match, the longest one wins, so be as specific as you like.

    @command(en=["time"], fr=["heure"], hi=["समय", "टाइम", "कितने बजे"])
    def cmd_time(self, query, rest):
        self.say(self.t("time", datetime.datetime.now().strftime(TIME_FORMATS[self.lang]).lstrip("0")))

    @command(en=["date", "what day"], fr=["date", "quel jour"], hi=["तारीख", "दिनांक", "कौन सा दिन"])
    def cmd_date(self, query, rest):
        now = datetime.datetime.now()
        self.say(self.t("date", f"{now.day} {MONTHS[self.lang][now.month - 1]} {now.year}"))

    @command(en=["wikipedia"], fr=["wikipédia", "wikipedia"], hi=["विकिपीडिया", "wikipedia"])
    def cmd_wikipedia(self, query, rest):
        # Also handles "alan turing according to wikipedia", where the topic comes before the trigger.
        topic = strip_fillers(rest or re.sub(r"wikip[ée]dia|विकिपीडिया", "", query), self.lang)
        topic = topic or self.ask("ask_search")
        if not topic:
            return
        self.say(self.t("wiki_search", topic))
        try:
            kind, result = wikipedia_summary(topic, self.lang)
        except (requests.exceptions.RequestException, KeyError, ValueError):
            self.say(self.t("network_error"))
            return
        if kind == "summary" and result:
            self.say(result)
        elif kind == "ambiguous":
            self.say(self.t("wiki_ambiguous", ", ".join(result[:3])))
        else:
            self.say(self.t("no_result"))

    @command(en=["dictionary definition of", "dictionary meaning of", "dictionary define"], fr=[], hi=[])
    def cmd_dictionary(self, query, rest):
        word = rest.strip()
        if not re.fullmatch(r"[a-z]+(?:[-'][a-z]+)*", word) or len(word) > 64:
            self.say(self.t("dictionary_invalid"))
            return
        if not self.confirm("confirm_dictionary", word):
            self.say(self.t("cancelled"))
            return
        try:
            definition = dictionary_definition(word)
        except (requests.exceptions.RequestException, ValueError) as exc:
            LOGGER.debug("Dictionary lookup failed (%s)", type(exc).__name__)
            self.say(self.t("lookup_failed"))
            return
        self.say(self.t("dictionary_result", word, definition) if definition else self.t("no_result"))

    @command(en=["latest news headlines", "news headlines"], fr=[], hi=[])
    def cmd_news(self, query, rest):
        if not self.confirm("confirm_news"):
            self.say(self.t("cancelled"))
            return
        try:
            headlines = news_headlines()
        except (requests.exceptions.RequestException, ValueError) as exc:
            LOGGER.debug("News lookup failed (%s)", type(exc).__name__)
            self.say(self.t("lookup_failed"))
            return
        self.say(self.t("news_result", "; ".join(headlines)) if headlines else self.t("no_result"))

    @command(en=["search google for", "search google", "google search", "search for", "search"],
             fr=["cherche sur google", "recherche sur google", "cherche", "recherche"],
             hi=["गूगल पर खोजो", "गूगल पर सर्च करो", "गूगल करो", "खोजो", "सर्च करो", "ढूंढो"])
    def cmd_google_search(self, query, rest):
        topic = strip_fillers(rest, self.lang) or self.ask("ask_search")
        if not topic:
            return
        self.say(self.t("searching", topic))
        webbrowser.open("https://www.google.com/search?q=" + quote_plus(topic))

    @command(en=["calendar events", "upcoming events", "what's on my calendar"],
             fr=["événements du calendrier", "mon calendrier"], hi=["कैलेंडर के कार्यक्रम", "कैलेंडर"])
    def cmd_calendar_events(self, query, rest):
        if not self.confirm("confirm_calendar"):
            self.say(self.t("cancelled"))
            return
        try:
            events = google_services.calendar_events(data_dir())
        except google_services.GoogleIntegrationError as exc:
            LOGGER.debug("Google Calendar lookup failed (%s)", type(exc).__name__)
            self.say(self.t("google_failed"))
            return
        if not events:
            self.say(self.t("no_calendar_events"))
            return
        summary = "; ".join(f"{title} at {when}" for title, when in events)
        self.say(self.t("calendar_events", summary))

    @command(en=["unread email", "unread emails", "check my email"],
             fr=["courriels non lus", "e-mails non lus"], hi=["अपठित ईमेल"])
    def cmd_unread_email(self, query, rest):
        if not self.confirm("confirm_email"):
            self.say(self.t("cancelled"))
            return
        try:
            emails = google_services.unread_emails(data_dir())
        except google_services.GoogleIntegrationError as exc:
            LOGGER.debug("Google Gmail lookup failed (%s)", type(exc).__name__)
            self.say(self.t("google_failed"))
            return
        if not emails:
            self.say(self.t("no_unread_email"))
            return
        summary = "; ".join(f"{sender}: {subject}" for sender, subject in emails)
        self.say(self.t("unread_email", summary))

    @command(en=["send a WhatsApp message"], fr=["envoie un message WhatsApp"], hi=["व्हाट्सएप संदेश"])
    def cmd_whatsapp_message(self, query, rest):
        patterns = {
            "en": r"to\s+(?P<phone>\+\d[\d ().-]{6,20})\s+saying\s+(?P<message>.+)",
            "fr": r"à\s+(?P<phone>\+\d[\d ().-]{6,20})\s+en disant\s+(?P<message>.+)",
            "hi": r"(?P<phone>\+\d[\d ().-]{6,20})\s+को\s+(?P<message>.+?)\s+भेजो",
        }
        match = re.fullmatch(patterns[self.lang], rest.strip(), flags=re.IGNORECASE)
        if not match:
            self.say(self.t("whatsapp_invalid"))
            return
        phone = re.sub(r"\D", "", match["phone"])
        message = match["message"].strip()
        if not 8 <= len(phone) <= 15 or not 1 <= len(message) <= 500:
            self.say(self.t("whatsapp_invalid"))
            return
        if not self.confirm("confirm_whatsapp", phone, message):
            self.say(self.t("cancelled"))
            return
        url = f"https://wa.me/{phone}?text={quote_plus(message)}"
        self._open_message_draft(url)

    @command(en=["send a Telegram message"], fr=["envoie un message Telegram"], hi=["टेलीग्राम संदेश"])
    def cmd_telegram_message(self, query, rest):
        patterns = {
            "en": r"to\s+@?(?P<username>[a-zA-Z0-9_]{5,32})\s+saying\s+(?P<message>.+)",
            "fr": r"à\s+@?(?P<username>[a-zA-Z0-9_]{5,32})\s+en disant\s+(?P<message>.+)",
            "hi": r"@?(?P<username>[a-zA-Z0-9_]{5,32})\s+को\s+(?P<message>.+?)\s+भेजो",
        }
        match = re.fullmatch(patterns[self.lang], rest.strip(), flags=re.IGNORECASE)
        if not match:
            self.say(self.t("telegram_invalid"))
            return
        username = match["username"]
        message = match["message"].strip()
        if not 1 <= len(message) <= 500:
            self.say(self.t("telegram_invalid"))
            return
        if not self.confirm("confirm_telegram", username, message):
            self.say(self.t("cancelled"))
            return
        url = f"https://t.me/{username}?text={quote_plus(message)}"
        self._open_message_draft(url)

    def _open_message_draft(self, url):
        try:
            opened = webbrowser.open(url)
        except (OSError, webbrowser.Error):
            opened = False
        self.say(self.t("message_draft_ready") if opened else self.t("message_draft_failed"))

    def _routine_steps(self, routine_name: str) -> list[str] | None:
        routines = self.config.get("routines")
        if not isinstance(routines, dict) or not routine_name:
            return None
        matching_names = [
            name for name in routines
            if isinstance(name, str) and name.casefold() == routine_name.casefold()
        ]
        if len(matching_names) != 1:
            return None
        steps = routines[matching_names[0]]
        if not isinstance(steps, list) or not 1 <= len(steps) <= 5:
            return None

        normalized = []
        for step in steps:
            if not isinstance(step, str) or not step.strip() or len(step) > 100:
                return None
            step = step.strip().lower()
            command_name, _ = find_command(step, self.lang)
            if command_name not in ROUTINE_SAFE_COMMANDS:
                return None
            normalized.append(step)
        return normalized

    @command(en=["run routine"], fr=["lance la routine"], hi=["रूटीन"])
    def cmd_run_routine(self, query, rest):
        routine_name = strip_fillers(rest, self.lang).lower()
        steps = self._routine_steps(routine_name)
        if steps is None:
            self.say(self.t("routine_invalid"))
            return

        if not self.confirm("confirm_routine", routine_name, ", ".join(steps)):
            self.say(self.t("cancelled"))
            return
        for step in steps:
            self.handle(step)

    @command(en=["ask ai to run a routine", "find a routine for"],
             fr=["demande à l'ia de choisir une routine"], hi=["एआई से रूटीन चुनो"])
    def cmd_ai_run_routine(self, query, rest):
        if not self.ai_enabled:
            self.say(self.t("ai_actions_disabled"))
            return
        routines = self.config.get("routines")
        names = [
            name for name in routines
            if isinstance(name, str) and self._routine_steps(name.lower()) is not None
        ] if isinstance(routines, dict) else []
        if not names:
            self.say(self.t("no_safe_routines"))
            return

        system = ("Choose the one configured read-only routine that best fits the user's intent. "
                  "Return only its exact name from this JSON list, or NONE. Never return commands or code. "
                  f"Configured routines: {json.dumps(names, ensure_ascii=True)}")
        answer = self._ai_chat_completion([
            {"role": "system", "content": system},
            {"role": "user", "content": rest.strip()},
        ], temperature=0)
        if answer is None:
            self.say(self.t("ai_failed"))
            return
        routine_name = next((name for name in names if answer and answer.casefold() == name.casefold()), None)
        if routine_name is None:
            self.say(self.t("no_matching_routine"))
            return
        self.cmd_run_routine(query, routine_name)

    @command(en=["open", "launch", "start"], fr=["ouvre", "lance", "démarre"], hi=["खोलो", "चालू करो", "शुरू करो"])
    def cmd_open(self, query, rest):
        target = strip_fillers(rest, self.lang)
        target = NAME_ALIASES.get(target, target)
        websites = {**DEFAULT_WEBSITES, **self.config["websites"]}
        apps = {**DEFAULT_APPS[platform_key()], **self.config["apps"]}
        name = DISPLAY_NAMES.get(target, target.title())
        if target in websites:
            self.say(self.t("opening", name))
            webbrowser.open(websites[target])
        elif target in apps:
            self.say(self.t("opening", name))
            try:
                # Commands come from the built-in list or the user's own config file, never from speech.
                subprocess.Popen(apps[target], shell=True)
            except OSError:
                self.say(self.t("open_failed"))
        elif url := normalize_url(rest):
            self.say(self.t("opening", url))
            webbrowser.open(url)
        else:
            self.say(self.t("not_understood"))

    @command(en=["open saved file", "open saved folder"], fr=[], hi=[])
    def cmd_open_saved_path(self, query, rest):
        name = strip_fillers(rest, self.lang)
        paths = self.config.get("paths")
        raw_path = paths.get(name) if isinstance(paths, dict) else None
        if not isinstance(raw_path, str) or not raw_path.strip():
            self.say(self.t("saved_path_invalid"))
            return
        path = Path(raw_path).expanduser()
        if not path.is_absolute():
            self.say(self.t("saved_path_invalid"))
            return
        if not self.confirm("confirm_saved_path", name, str(path)):
            self.say(self.t("cancelled"))
            return
        is_file = bool(find_phrase("open saved file", query))
        if not (path.is_file() if is_file else path.is_dir()):
            self.say(self.t("saved_path_missing"))
            return
        self.say(self.t("opening", name))
        try:
            open_path(path)
        except OSError:
            self.say(self.t("open_failed"))

    @command(en=["play music", "play song", "play", "music"], fr=["joue de la musique", "joue", "musique"],
             hi=["गाना बजाओ", "संगीत बजाओ", "गाना", "बजाओ"])
    def cmd_play_music(self, query, rest):
        music_dir = Path(self.config["music_folder"] or Path.home() / "Music").expanduser()
        if not music_dir.is_dir():
            self.say(self.t("error_music"))
            return
        songs = [f for f in music_dir.rglob("*") if f.suffix.lower() in AUDIO_EXTENSIONS]
        song_name = strip_fillers(rest, self.lang)
        if song_name:
            songs = [s for s in songs if song_name in s.stem.lower()]
        if not songs:
            self.say(self.t("no_song"))
            return
        song = random.choice(songs)
        self.say(self.t("playing", song.stem))
        try:
            open_path(song)
        except OSError:
            self.say(self.t("open_failed"))

    @command(en=["pause music", "pause", "resume music"],
             fr=["mets la musique en pause", "reprends la musique", "pause musique"],
             hi=["गाना रोको", "संगीत रोकें", "गाना फिर चलाओ"])
    def cmd_media_toggle(self, query, rest):
        control_media("toggle")
        self.say(self.t("media_toggle"))

    @command(en=["next song", "next track"], fr=["chanson suivante", "morceau suivant"],
             hi=["अगला गाना", "अगला गीत"])
    def cmd_media_next(self, query, rest):
        control_media("next")
        self.say(self.t("media_next"))

    @command(en=["previous song", "previous track"], fr=["chanson précédente", "morceau précédent"],
             hi=["पिछला गाना", "पिछला गीत"])
    def cmd_media_previous(self, query, rest):
        control_media("previous")
        self.say(self.t("media_previous"))

    @command(en=["screenshot", "screen shot"], fr=["capture d'écran", "capture"], hi=["स्क्रीनशॉट"])
    def cmd_screenshot(self, query, rest):
        import pyautogui  # imported lazily: it needs a display, which servers/CI don't have

        folder = Path.home() / "Pictures"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "screenshot_{}.png".format(datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
        pyautogui.screenshot().save(str(path))
        self.say(self.t("screenshot", path))

    @command(en=["joke"], fr=["blague"], hi=["चुटकुला", "जोक"])
    def cmd_joke(self, query, rest):
        try:
            joke = pyjokes.get_joke(language=self.lang)
        except pyjokes.pyjokes.LanguageNotFoundError:
            joke = pyjokes.get_joke(language="en")
        self.say(joke)

    @command(en=["remember that", "remember", "take a note", "note that"],
             fr=["souviens-toi que", "souviens-toi", "retiens que", "prends note"],
             hi=["याद रखो कि", "याद रखना", "याद रखो", "नोट करो"])
    def cmd_remember(self, query, rest):
        note = rest or self.ask("ask_remember")
        if not note:
            self.say(self.t("didnt_catch"))
            return
        with notes_path().open("a", encoding="utf-8") as file:
            file.write(note.replace("\n", " ") + "\n")
        self.say(self.t("remembered", note))

    @command(en=["do you remember", "what did i tell you", "read my notes", "my notes"],
             fr=["tu te souviens", "te souviens-tu", "lis mes notes", "mes notes"],
             hi=["क्या तुम्हें याद है", "याद है", "मेरे नोट्स"])
    def cmd_recall(self, query, rest):
        notes = load_notes()
        if not notes:
            self.say(self.t("nothing_remembered"))
        elif len(notes) == 1:
            self.say(self.t("recall", notes[0]))
        else:
            self.say(self.t("recall_many", len(notes), "; ".join(notes)))

    @command(en=["forget everything", "clear my notes", "clear notes", "delete my notes"],
             fr=["oublie tout", "efface mes notes"], hi=["सब भूल जाओ", "नोट्स मिटाओ"])
    def cmd_clear_notes(self, query, rest):
        notes_path().unlink(missing_ok=True)
        self.say(self.t("notes_cleared"))

    @command(en=["weather", "temperature", "forecast"], fr=["météo", "température", "quel temps"],
             hi=["मौसम", "तापमान"])
    def cmd_weather(self, query, rest):
        city = strip_fillers(rest, self.lang) or self.config["city"] or self.ask("ask_city")
        if not city:
            return
        try:
            places = requests.get("https://geocoding-api.open-meteo.com/v1/search", headers=HTTP_HEADERS, timeout=10,
                                  params={"name": city, "count": 1, "language": self.lang}).json().get("results")
            if not places:
                self.say(self.t("city_not_found", city))
                return
            place = places[0]
            current = requests.get("https://api.open-meteo.com/v1/forecast", headers=HTTP_HEADERS, timeout=10, params={
                "latitude": place["latitude"], "longitude": place["longitude"],
                "current": "temperature_2m,weather_code,wind_speed_10m"}).json()["current"]
        except (requests.exceptions.RequestException, KeyError, ValueError):
            self.say(self.t("network_error"))
            return
        description = WEATHER_DESCRIPTIONS[self.lang][weather_group(current["weather_code"])]
        self.say(self.t("weather", place["name"], round(current["temperature_2m"]), description,
                        round(current["wind_speed_10m"])))

    def _ask_duration(self, text: str) -> tuple:
        seconds, rest = parse_duration(text, self.lang)
        if not seconds:
            seconds, _ = parse_duration(self.ask("ask_duration") or "", self.lang)
        return seconds, rest

    @command(en=["set a timer for", "set a timer", "start a timer", "timer", "countdown"],
             fr=["minuteur", "compte à rebours"], hi=["टाइमर"])
    def cmd_timer(self, query, rest):
        seconds, _ = self._ask_duration(query)
        if not seconds:
            self.say(self.t("didnt_catch"))
            return
        length = format_duration(seconds, self.strings)
        self.scheduler.add(seconds, self.t("timer_done", length))
        self.say(self.t("timer_set", length))

    @command(en=["remind me"], fr=["rappelle-moi"], hi=["याद दिलाना", "याद दिलाओ", "रिमाइंड करना"])
    def cmd_reminder(self, query, rest):
        seconds, message = self._ask_duration(rest)
        message = re.sub(r"^d'", "", strip_fillers(message, self.lang, REMINDER_FILLERS[self.lang]))
        if not seconds or not message:
            self.say(self.t("didnt_catch"))
            return
        self.scheduler.add(seconds, self.t("reminder_done", message))
        self.say(self.t("reminder_set", format_duration(seconds, self.strings), message))

    @command(en=["set an alarm for", "set an alarm", "alarm", "wake me up at"],
             fr=["réveille-moi à", "alarme", "réveil"], hi=["अलार्म"])
    def cmd_alarm(self, query, rest):
        alarm = parse_clock(query, self.lang) or parse_clock(self.ask("ask_alarm_time") or "", self.lang)
        if not alarm:
            self.say(self.t("didnt_catch"))
            return
        when = alarm.strftime(TIME_FORMATS[self.lang]).lstrip("0")
        self.scheduler.add((alarm - datetime.datetime.now()).total_seconds(), self.t("alarm_done", when))
        self.say(self.t("alarm_set", when))

    @command(en=["cancel all timers", "cancel timers", "cancel the timer", "cancel my reminders", "cancel the alarm",
                 "cancel alarms"],
             fr=["annule les minuteurs", "annule le minuteur", "annule les rappels", "annule l'alarme"],
             hi=["टाइमर रद्द करो", "टाइमर कैंसल करो", "अलार्म रद्द करो"])
    def cmd_cancel_timers(self, query, rest):
        count = self.scheduler.cancel_all()
        self.say(self.t("timers_cancelled", count) if count else self.t("no_timers"))

    @command(en=["volume up", "turn up the volume", "increase the volume", "louder"],
             fr=["monte le son", "plus fort", "augmente le volume"],
             hi=["आवाज़ बढ़ाओ", "आवाज बढ़ाओ", "वॉल्यूम बढ़ाओ"])
    def cmd_volume_up(self, query, rest):
        self.say(self.t("volume_up"))
        change_volume("up")

    @command(en=["volume down", "turn down the volume", "decrease the volume", "quieter"],
             fr=["baisse le son", "moins fort", "baisse le volume"],
             hi=["आवाज़ कम करो", "आवाज कम करो", "वॉल्यूम कम करो"])
    def cmd_volume_down(self, query, rest):
        self.say(self.t("volume_down"))
        change_volume("down")

    @command(en=["mute", "unmute"], fr=["coupe le son", "muet"], hi=["म्यूट"])
    def cmd_mute(self, query, rest):
        self.say(self.t("mute"))
        change_volume("mute")

    @command(en=["battery"], fr=["batterie"], hi=["बैटरी"])
    def cmd_battery(self, query, rest):
        battery = psutil.sensors_battery()
        if battery is None:
            self.say(self.t("no_battery"))
            return
        self.say(self.t("battery", round(battery.percent), self.t("charging") if battery.power_plugged else ""))

    @command(en=["system info", "system status", "cpu", "memory usage", "ram"],
             fr=["état du système", "processeur", "mémoire"], hi=["सिस्टम की जानकारी", "सिस्टम"])
    def cmd_system_info(self, query, rest):
        memory = psutil.virtual_memory()
        self.say(self.t("system_info", round(psutil.cpu_percent(interval=0.5)), round(memory.percent),
                        round(memory.available / 1024 ** 3, 1)))

    @command(en=["calculate", "compute"], fr=["calcule", "combien font"], hi=["कितना होता है", "हिसाब लगाओ"])
    def cmd_calculate(self, query, rest):
        answer = calculate(rest or query, self.lang)
        self.say(self.t("calc_result", *answer) if answer else self.t("calc_failed"))

    @command(en=["convert"], fr=[], hi=[])
    def cmd_convert(self, query, rest):
        answer = convert_units(rest)
        self.say(self.t("convert_result", *answer) if answer else self.t("convert_failed"))

    @command(en=["convert currency"], fr=[], hi=[])
    def cmd_currency(self, query, rest):
        parsed = parse_currency(rest)
        if not parsed:
            self.say(self.t("currency_invalid"))
            return
        amount, source, target = parsed
        if not self.confirm("confirm_currency", source, target):
            self.say(self.t("cancelled"))
            return
        try:
            result = currency_conversion(amount, source, target)
        except (requests.exceptions.RequestException, ValueError) as exc:
            LOGGER.debug("Currency lookup failed (%s)", type(exc).__name__)
            self.say(self.t("lookup_failed"))
            return
        self.say(self.t("currency_result", amount, source, result[0], target, result[1])
                 if result else self.t("no_result"))

    @command(en=["read clipboard", "read the clipboard"],
             fr=["lis le presse-papiers"], hi=["क्लिपबोर्ड पढ़ो"])
    def cmd_clipboard_read(self, query, rest):
        if not self.confirm("confirm_clipboard_read"):
            self.say(self.t("cancelled"))
            return
        text = pyperclip.paste()
        if not text:
            self.say(self.t("clipboard_empty"))
        elif len(text) > 500:
            self.say(self.t("clipboard_too_long"))
        else:
            self.say(self.t("clipboard_result", text))

    @command(en=["copy to clipboard", "copy"],
             fr=["copie dans le presse-papiers"], hi=["क्लिपबोर्ड पर कॉपी करो"])
    def cmd_clipboard_copy(self, query, rest):
        text = re.sub(r"^to clipboard(?:\s+|$)", "", rest)
        text = re.sub(r"\s+to clipboard\s*$", "", text).strip()
        if not text or len(text) > 5000:
            self.say(self.t("clipboard_copy_invalid"))
            return
        if not self.confirm("confirm_clipboard_copy"):
            self.say(self.t("cancelled"))
            return
        pyperclip.copy(text)
        self.say(self.t("clipboard_copied"))

    @command(en=["clear clipboard", "clear the clipboard"],
             fr=["efface le presse-papiers"], hi=["क्लिपबोर्ड साफ करो"])
    def cmd_clipboard_clear(self, query, rest):
        if not self.confirm("confirm_clipboard_clear"):
            self.say(self.t("cancelled"))
            return
        pyperclip.copy("")
        self.say(self.t("clipboard_cleared"))

    @command(en=["change your name"], fr=["change ton nom", "changer ton nom"], hi=["अपना नाम बदलो", "नाम बदलो"])
    def cmd_change_name(self, query, rest):
        new_name = self.ask("ask_name")
        if not new_name:
            self.say(self.t("didnt_catch"))
            return
        self.name = new_name.strip().title()
        self.config["assistant_name"] = self.name
        save_config(self.config)
        self.say(self.t("name_set", self.name))

    @command(en=["call me", "my name is"], fr=["appelle-moi", "je m'appelle"], hi=["मेरा नाम"])
    def cmd_set_user_name(self, query, rest):
        user = strip_fillers(rest, self.lang) or strip_fillers(self.ask("ask_user_name") or "", self.lang)
        if not user:
            self.say(self.t("didnt_catch"))
            return
        self.config["user_name"] = user.title()
        save_config(self.config)
        self.say(self.t("user_name_set", self.config["user_name"]))

    @command(en=["help", "what can you do"], fr=["aide", "que sais-tu faire"],
             hi=["मदद", "सहायता", "तुम क्या कर सकते हो"])
    def cmd_help(self, query, rest):
        abilities = [self.strings[f"help_{cmd.name}"] for cmd in COMMANDS if f"help_{cmd.name}" in self.strings]
        if self.ai_enabled:
            abilities.append(self.t("help_ai"))
        self.say(self.t("help_intro", ", ".join(abilities)))

    def _power(self, action):
        if not self.confirm("confirm_" + action):
            self.say(self.t("cancelled"))
            return True
        self.say(self.t(action))
        try:
            subprocess.run(power_command(action), check=True)
        except (OSError, subprocess.CalledProcessError):
            self.say(self.t("open_failed"))
            return True
        return False

    @command(en=["shutdown", "shut down", "power off"], fr=["éteins", "extinction"],
             hi=["कंप्यूटर बंद करो", "शटडाउन"])
    def cmd_shutdown(self, query, rest):
        return self._power("shutdown")

    @command(en=["restart", "reboot"], fr=["redémarre", "redémarrage"], hi=["रीस्टार्ट", "दोबारा चालू करो"])
    def cmd_restart(self, query, rest):
        return self._power("restart")

    @command(en=["lock screen", "lock the screen", "lock computer", "lock the computer"],
             fr=["verrouille l'écran", "verrouille l'ordinateur"],
             hi=["स्क्रीन लॉक करो", "कंप्यूटर लॉक करो"])
    def cmd_lock_screen(self, query, rest):
        if self.confirm("confirm_lock_screen"):
            lock_screen()
        else:
            self.say(self.t("cancelled"))

    @command(en=["exit", "go offline", "goodbye", "stop listening", "quit"],
             fr=["au revoir", "hors ligne", "repos", "quitte"], hi=["अलविदा", "बंद करो", "ऑफलाइन", "चुप हो जाओ"])
    def cmd_exit(self, query, rest):
        self.say(self.t("offline"))
        return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Jarvis desktop voice assistant")
    parser.add_argument("--lang", choices=sorted(STRINGS), default=os.environ.get("JARVIS_LANG"),
                        help="language to listen and speak in (default: $JARVIS_LANG, then config.json, then en)")
    parser.add_argument("--text", action="store_true", help="type commands instead of speaking (no microphone needed)")
    parser.add_argument("--gui", action="store_true", help="open the graphical window")
    parser.add_argument("--wake-word", action="store_true", help='wait for "Hey Jarvis" before each command')
    parser.add_argument("--offline", action="store_true", help="recognize speech without the internet (Vosk)")
    parser.add_argument("--debug", action="store_true", help="print debug diagnostics to stderr")
    parser.add_argument("--ai", action=argparse.BooleanOptionalAction, default=None,
                        help="answer unknown questions with an AI model (see docs/GUIDE.md)")
    args = parser.parse_args(argv)

    if args.debug:
        configure_debug()

    if args.gui:
        import jarvis_gui

        return jarvis_gui.run_gui(lang=args.lang, text_mode=args.text, offline=args.offline, ai=args.ai,
                                  wake_word=args.wake_word)

    try:
        jarvis = Jarvis(lang=args.lang, text_mode=args.text, offline=args.offline, wake_word=args.wake_word, ai=args.ai)
    except RuntimeError as exc:
        print(exc)
        return 1
    except AttributeError as exc:  # raised by SpeechRecognition when PyAudio is missing
        print(f"Microphone support is unavailable: {exc}\nInstall PyAudio (see docs/GUIDE.md) or run with --text.")
        return 1
    except OSError as exc:
        print(f"No microphone found: {exc}\nConnect a microphone or run with --text.")
        return 1

    jarvis.wish_me()
    try:
        jarvis.run()
    except (KeyboardInterrupt, EOFError):
        print()
        jarvis.say(jarvis.t("offline"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
