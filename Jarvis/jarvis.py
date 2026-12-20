"""Jarvis - a simple bilingual (English / French) desktop voice assistant.

Run with:
    python jarvis.py              # English, microphone input
    python jarvis.py --lang fr    # French
    python jarvis.py --text       # type commands instead of speaking
"""

import argparse
import datetime
import os
import random
import re
import subprocess
import sys
import warnings
import webbrowser
from pathlib import Path
from typing import Optional, Tuple
from urllib.parse import quote_plus

import pyjokes
import pyttsx3
import requests
import speech_recognition as sr
import wikipedia

# The wikipedia package triggers a harmless BeautifulSoup "no parser specified" warning.
warnings.filterwarnings("ignore", category=UserWarning, module="wikipedia")

BASE_DIR = Path(__file__).resolve().parent
NAME_FILE = BASE_DIR / "assistant_name.txt"
NOTES_FILE = BASE_DIR / "notes.txt"
DEFAULT_NAME = "Jarvis"

AUDIO_EXTENSIONS = {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma"}
RECOGNIZER_LANG = {"en": "en-US", "fr": "fr-FR"}
YES_WORDS = {"en": ("yes", "yeah", "yep", "sure", "confirm"), "fr": ("oui", "ouais", "confirme", "d'accord")}
FRENCH_MONTHS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet",
                 "août", "septembre", "octobre", "novembre", "décembre")

STRINGS = {
    "en": {
        "welcome": "Welcome back, sir!",
        "morning": "Good morning!",
        "afternoon": "Good afternoon!",
        "evening": "Good evening!",
        "night": "Good night, see you tomorrow.",
        "service": "{} at your service. How may I assist you?",
        "time": "The current time is {}.",
        "date": "Today's date is {}.",
        "screenshot": "Screenshot saved as {}.",
        "listening": "Listening...",
        "recognizing": "Recognizing...",
        "not_understood": "Sorry, I can't do that yet. Try saying 'help'.",
        "service_down": "The speech recognition service is unavailable. Please check your internet connection.",
        "error_music": "Music directory not found.",
        "playing": "Playing {}.",
        "no_song": "No song found.",
        "ask_name": "What would you like to name me?",
        "name_set": "Alright, I will be called {} from now on.",
        "didnt_catch": "Sorry, I couldn't catch that.",
        "wiki_search": "Searching Wikipedia for {}...",
        "wiki_ambiguous": "That could mean several things, like {}. Please be more specific.",
        "no_result": "I couldn't find anything.",
        "network_error": "I couldn't reach the internet. Please check your connection.",
        "ask_search": "What should I search for?",
        "searching": "Searching Google for {}.",
        "opening": "Opening {}.",
        "open_failed": "Sorry, I couldn't open that.",
        "ask_remember": "What should I remember?",
        "remembered": "Okay, I'll remember that {}.",
        "recall": "You told me to remember that {}.",
        "nothing_remembered": "You haven't asked me to remember anything yet.",
        "confirm_shutdown": "Are you sure you want to shut down the computer?",
        "confirm_restart": "Are you sure you want to restart the computer?",
        "cancelled": "Okay, cancelled.",
        "shutdown": "Shutting down the system. Goodbye!",
        "restart": "Restarting the system!",
        "offline": "Going offline. Have a good day!",
        "help": ("You can ask me for the time or date, search Wikipedia or Google, open YouTube, Google or any "
                 "website, play music, take a screenshot, tell a joke, remember something, change my name, "
                 "shut down or restart the computer, or say exit."),
    },
    "fr": {
        "welcome": "Bon retour, monsieur !",
        "morning": "Bonjour !",
        "afternoon": "Bon après-midi !",
        "evening": "Bonsoir !",
        "night": "Bonne nuit, à demain.",
        "service": "{} à votre service. Comment puis-je vous aider ?",
        "time": "Il est {}.",
        "date": "Nous sommes le {}.",
        "screenshot": "Capture d'écran sauvegardée sous {}.",
        "listening": "À l'écoute...",
        "recognizing": "Reconnaissance...",
        "not_understood": "Désolé, je ne sais pas encore faire ça. Dites 'aide'.",
        "service_down": "Le service de reconnaissance vocale est indisponible. Vérifiez votre connexion internet.",
        "error_music": "Répertoire Musique introuvable.",
        "playing": "Lecture de {}.",
        "no_song": "Aucun morceau trouvé.",
        "ask_name": "Comment souhaitez-vous m'appeler ?",
        "name_set": "Très bien, je m'appellerai {} à partir de maintenant.",
        "didnt_catch": "Désolé, je n'ai pas compris.",
        "wiki_search": "Recherche de {} sur Wikipédia...",
        "wiki_ambiguous": "Cela peut désigner plusieurs choses, comme {}. Soyez plus précis.",
        "no_result": "Je n'ai rien trouvé.",
        "network_error": "Je n'arrive pas à accéder à internet. Vérifiez votre connexion.",
        "ask_search": "Que dois-je rechercher ?",
        "searching": "Recherche Google pour {}.",
        "opening": "J'ouvre {}.",
        "open_failed": "Désolé, je n'ai pas pu ouvrir cela.",
        "ask_remember": "De quoi dois-je me souvenir ?",
        "remembered": "D'accord, je me souviendrai que {}.",
        "recall": "Vous m'avez demandé de me souvenir que {}.",
        "nothing_remembered": "Vous ne m'avez encore rien demandé de retenir.",
        "confirm_shutdown": "Voulez-vous vraiment éteindre l'ordinateur ?",
        "confirm_restart": "Voulez-vous vraiment redémarrer l'ordinateur ?",
        "cancelled": "D'accord, annulé.",
        "shutdown": "Extinction du système. Au revoir !",
        "restart": "Redémarrage du système !",
        "offline": "Je passe en mode hors ligne. Bonne journée !",
        "help": ("Vous pouvez me demander l'heure ou la date, chercher sur Wikipédia ou Google, ouvrir YouTube, "
                 "Google ou un site web, jouer de la musique, faire une capture d'écran, raconter une blague, "
                 "retenir quelque chose, changer mon nom, éteindre ou redémarrer l'ordinateur, ou dire au revoir."),
    },
}

# Checked in order: the first matching phrase wins, so specific commands come before generic ones
# (e.g. "search google for how to shutdown" must search, and "open youtube" must beat "open <website>").
COMMANDS = [
    ("recall", {"en": ["do you remember", "what did i tell you"], "fr": ["tu te souviens", "te souviens-tu"]}),
    ("remember", {"en": ["remember that", "remember"], "fr": ["souviens-toi que", "souviens-toi", "retiens que"]}),
    ("wikipedia", {"en": ["wikipedia"], "fr": ["wikipédia", "wikipedia"]}),
    ("google_search", {"en": ["search google for", "search google", "google search", "search for", "search"],
                       "fr": ["cherche sur google", "recherche sur google", "cherche", "recherche"]}),
    ("help", {"en": ["help", "what can you do"], "fr": ["aide", "que sais-tu faire"]}),
    ("change_name", {"en": ["change your name"], "fr": ["change ton nom", "changer ton nom"]}),
    ("open_youtube", {"en": ["open youtube"], "fr": ["ouvre youtube"]}),
    ("open_google", {"en": ["open google"], "fr": ["ouvre google"]}),
    ("play_music", {"en": ["play music", "play song", "music"], "fr": ["joue de la musique", "musique"]}),
    ("screenshot", {"en": ["screenshot", "screen shot"], "fr": ["capture d'écran", "capture"]}),
    ("joke", {"en": ["joke"], "fr": ["blague"]}),
    ("time", {"en": ["time"], "fr": ["heure"]}),
    ("date", {"en": ["date", "what day"], "fr": ["date", "quel jour"]}),
    ("shutdown", {"en": ["shutdown", "shut down", "power off"], "fr": ["éteins", "extinction"]}),
    ("restart", {"en": ["restart", "reboot"], "fr": ["redémarre", "redémarrage"]}),
    ("exit", {"en": ["exit", "go offline", "goodbye", "stop listening", "quit"],
              "fr": ["au revoir", "hors ligne", "repos", "quitte"]}),
    ("open_website", {"en": ["open"], "fr": ["ouvre"]}),
]

FILLER_WORDS = {"en": {"on", "in", "for", "about", "the", "a", "search", "according", "to", "please", "what", "is",
                       "who", "tell", "me"},
                "fr": {"sur", "dans", "pour", "le", "la", "les", "un", "une", "de", "du", "cherche", "recherche",
                       "selon", "s'il", "te", "plaît", "qui", "est", "qu'est-ce", "que", "c'est"}}


def find_command(query: str, lang: str) -> Tuple[Optional[str], str]:
    """Return (command name, text after the trigger phrase) for the first matching command."""
    for name, phrases in COMMANDS:
        for phrase in phrases[lang]:
            match = re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", query)
            if match:
                return name, query[match.end():].strip()
    return None, ""


def strip_fillers(text: str, lang: str) -> str:
    """Remove filler words from both ends of a spoken search topic."""
    words = text.split()
    fillers = FILLER_WORDS[lang]
    while words and words[0] in fillers:
        words.pop(0)
    while words and words[-1] in fillers:
        words.pop()
    return " ".join(words)


def normalize_url(spoken: str) -> Optional[str]:
    """Turn e.g. 'github dot com' into 'https://github.com'. Returns None if it doesn't look like a website."""
    site = re.sub(r"\s+(dot|point)\s+", ".", spoken.strip().lower())
    site = re.sub(r"\s+", "", site)
    if not re.match(r"^(https?://)?[\w-]+(\.[\w-]+)+(/\S*)?$", site):
        return None
    return site if site.startswith("http") else "https://" + site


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


def load_name() -> str:
    try:
        return NAME_FILE.read_text(encoding="utf-8").strip() or DEFAULT_NAME
    except FileNotFoundError:
        return DEFAULT_NAME


def init_engine(lang: str):
    engine = pyttsx3.init()
    pattern = {"en": r"\ben[-_]|english", "fr": r"\bfr[-_]|french|fran[cç]ais"}[lang]
    for voice in engine.getProperty("voices"):
        description = f"{voice.id} {voice.name} {voice.languages}".lower()
        if re.search(pattern, description):
            engine.setProperty("voice", voice.id)
            break
    engine.setProperty("rate", 170)
    engine.setProperty("volume", 1)
    return engine


class Jarvis:
    def __init__(self, lang: str = "en", text_mode: bool = False, engine=None):
        self.lang = lang
        self.text_mode = text_mode
        self.engine = engine if engine is not None else init_engine(lang)
        self.name = load_name()
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 1
        if not text_mode:
            # Calibrate once at startup instead of before every command.
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)

    def t(self, key: str, *args) -> str:
        return STRINGS[self.lang][key].format(*args)

    def say(self, text: str) -> None:
        print(f"{self.name}: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

    def listen(self) -> Optional[str]:
        if self.text_mode:
            text = input("You: ").strip().lower()
            return text or None

        with sr.Microphone() as source:
            print(self.t("listening"))
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            except sr.WaitTimeoutError:
                return None

        print(self.t("recognizing"))
        try:
            query = self.recognizer.recognize_google(audio, language=RECOGNIZER_LANG[self.lang])
        except sr.UnknownValueError:
            return None
        except sr.RequestError:
            self.say(self.t("service_down"))
            return None
        print(f"You: {query}")
        return query.lower()

    def ask(self, key: str) -> Optional[str]:
        self.say(self.t(key))
        return self.listen()

    def confirm(self, key: str) -> bool:
        answer = self.ask(key) or ""
        return any(re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", answer) for word in YES_WORDS[self.lang])

    def wish_me(self) -> None:
        self.say(self.t("welcome"))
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
        name, rest = find_command(query, self.lang)
        if name is None:
            print(self.t("not_understood"))
            return True
        return getattr(self, "cmd_" + name)(query, rest) is not False

    def run(self) -> None:
        while True:
            query = self.listen()
            if query and not self.handle(query):
                break

    # ---- Commands: each receives the full query and the text after the trigger phrase ----

    def cmd_time(self, query, rest):
        fmt = "%H:%M" if self.lang == "fr" else "%I:%M %p"
        self.say(self.t("time", datetime.datetime.now().strftime(fmt)))

    def cmd_date(self, query, rest):
        now = datetime.datetime.now()
        month = FRENCH_MONTHS[now.month - 1] if self.lang == "fr" else now.strftime("%B")
        self.say(self.t("date", f"{now.day} {month} {now.year}"))

    def cmd_wikipedia(self, query, rest):
        topic = strip_fillers(rest or re.sub(r"wikip[ée]dia", "", query), self.lang)
        if not topic:
            topic = self.ask("ask_search")
            if not topic:
                return
        self.say(self.t("wiki_search", topic))
        wikipedia.set_lang(self.lang)
        try:
            try:
                summary = wikipedia.summary(topic, sentences=2, auto_suggest=False)
            except wikipedia.exceptions.PageError:
                # Exact titles are case-sensitive ("tour eiffel"), so fall back to the best search hit.
                results = wikipedia.search(topic, results=1)
                if not results:
                    raise
                summary = wikipedia.summary(results[0], sentences=2, auto_suggest=False)
            self.say(summary)
        except wikipedia.exceptions.DisambiguationError as exc:
            self.say(self.t("wiki_ambiguous", ", ".join(exc.options[:3])))
        except wikipedia.exceptions.PageError:
            self.say(self.t("no_result"))
        except requests.exceptions.RequestException:
            self.say(self.t("network_error"))

    def cmd_google_search(self, query, rest):
        topic = strip_fillers(rest, self.lang) or self.ask("ask_search")
        if not topic:
            return
        self.say(self.t("searching", topic))
        webbrowser.open("https://www.google.com/search?q=" + quote_plus(topic))

    def cmd_open_youtube(self, query, rest):
        self.say(self.t("opening", "YouTube"))
        webbrowser.open("https://www.youtube.com")

    def cmd_open_google(self, query, rest):
        self.say(self.t("opening", "Google"))
        webbrowser.open("https://www.google.com")

    def cmd_open_website(self, query, rest):
        url = normalize_url(rest)
        if not url:
            print(self.t("not_understood"))
            return
        self.say(self.t("opening", url))
        webbrowser.open(url)

    def cmd_play_music(self, query, rest):
        music_dir = Path.home() / "Music"
        if not music_dir.is_dir():
            self.say(self.t("error_music"))
            return
        songs = [f for f in music_dir.rglob("*") if f.suffix.lower() in AUDIO_EXTENSIONS]
        song_name = rest.strip()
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

    def cmd_screenshot(self, query, rest):
        import pyautogui  # imported lazily: it needs a display, which servers/CI don't have

        folder = Path.home() / "Pictures"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "screenshot_{}.png".format(datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
        pyautogui.screenshot().save(str(path))
        self.say(self.t("screenshot", path))

    def cmd_joke(self, query, rest):
        try:
            joke = pyjokes.get_joke(language=self.lang)
        except pyjokes.pyjokes.LanguageNotFoundError:
            joke = pyjokes.get_joke(language="en")
        self.say(joke)

    def cmd_remember(self, query, rest):
        note = rest or self.ask("ask_remember")
        if not note:
            self.say(self.t("didnt_catch"))
            return
        NOTES_FILE.write_text(note, encoding="utf-8")
        self.say(self.t("remembered", note))

    def cmd_recall(self, query, rest):
        try:
            note = NOTES_FILE.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            note = ""
        self.say(self.t("recall", note) if note else self.t("nothing_remembered"))

    def cmd_change_name(self, query, rest):
        new_name = self.ask("ask_name")
        if not new_name:
            self.say(self.t("didnt_catch"))
            return
        self.name = new_name.strip().title()
        NAME_FILE.write_text(self.name, encoding="utf-8")
        self.say(self.t("name_set", self.name))

    def cmd_help(self, query, rest):
        self.say(self.t("help"))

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

    def cmd_shutdown(self, query, rest):
        return self._power("shutdown")

    def cmd_restart(self, query, rest):
        return self._power("restart")

    def cmd_exit(self, query, rest):
        self.say(self.t("offline"))
        return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Jarvis desktop voice assistant")
    parser.add_argument("--lang", choices=sorted(STRINGS), default=os.environ.get("JARVIS_LANG", "en"),
                        help="language to listen and speak in (default: en, or $JARVIS_LANG)")
    parser.add_argument("--text", action="store_true",
                        help="type commands instead of speaking (no microphone needed)")
    args = parser.parse_args(argv)

    try:
        jarvis = Jarvis(lang=args.lang, text_mode=args.text)
    except AttributeError as exc:  # raised by SpeechRecognition when PyAudio is missing
        print(f"Microphone support is unavailable: {exc}\nInstall PyAudio (see README) or run with --text.")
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
