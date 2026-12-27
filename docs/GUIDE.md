# 📘 Jarvis User Guide

Everything you need to install, use and customise Jarvis. For a quick overview, see the [README](../README.md).

## Contents

- [Installation](#installation)
- [Using Jarvis](#using-jarvis)
- [Commands](#commands)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [How it works](#how-it-works)
- [Add your own command](#add-your-own-command)

---

## Installation

### Option 1: Desktop installer (Windows and macOS)

No Python needed. Download the latest installer from the
[Releases page](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/releases/latest):

| System | File | How to install |
|---|---|---|
| Windows 10/11 (64-bit) | `Jarvis-Setup-vX.Y.Z.exe` | Run it and follow the steps. Jarvis appears in the Start menu |
| macOS (Apple silicon: M1 or newer) | `Jarvis-vX.Y.Z-macOS.dmg` | Open it and drag **Jarvis** into **Applications** |

The installed app opens the Jarvis window. Use **Settings** in the window to change the language, your name and more.

> [!NOTE]
> The installers aren't code-signed yet, so your system will warn you the first time:
> - **Windows:** on "Windows protected your PC", click **More info → Run anyway**.
> - **macOS:** right-click **Jarvis** in Applications and choose **Open**, or go to
>   **System Settings → Privacy & Security** and click **Open Anyway**. Allow microphone access when asked.

The installers include every built-in command and [AI answers](#ai-answers). The optional wake word, offline speech
and Google Calendar/Gmail features need the Python install below.

### Option 2: Install with Python (Windows, macOS and Linux)

**Requirements:** Python **3.10 or newer**, a microphone (not needed in `--text` mode) and an internet connection
(for speech recognition, Wikipedia and weather; speech works without it when you use `--offline`).

1. **Clone the repository**
   ```bash
   git clone https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant.git
   cd Jarvis-Desktop-Voice-Assistant
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   ```
   - Windows: `.venv\Scripts\activate`
   - macOS / Linux: `source .venv/bin/activate`

3. **Install system packages (macOS / Linux only)**
   - **Ubuntu / Debian:** `sudo apt-get install -y portaudio19-dev python3-dev python3-tk scrot espeak-ng pulseaudio-utils`
   - **Fedora:** `sudo dnf install -y portaudio-devel python3-devel python3-tkinter scrot espeak-ng pulseaudio-utils`
   - **macOS** (with [Homebrew](https://brew.sh)): `brew install portaudio`

4. **Install Jarvis**
   ```bash
   pip install .              # the basics, plus `jarvis` and `jarvis-gui` commands
   pip install ".[wakeword]"  # + "Hey Jarvis" wake word
   pip install ".[offline]"   # + offline speech recognition
   pip install ".[google]"    # + Google Calendar and Gmail
   pip install ".[all]"       # all optional features
   ```
   Prefer not to install it as a package? `pip install -r requirements.txt` works too. Each release also includes a
   ready-made wheel (`.whl`) you can install with `pip install <file>.whl`.

5. **Run it**
   ```bash
   jarvis                 # or: python Jarvis/jarvis.py
   jarvis-gui             # opens the window
   ```

---

## Using Jarvis

| Command | What it does |
|---|---|
| `jarvis` | Voice mode in English |
| `jarvis --lang fr` | Speak French (`--lang hi` for Hindi). You can also set `JARVIS_LANG` or `language` in the settings |
| `jarvis --text` | Type commands instead of speaking |
| `jarvis --gui` | Open the window. Type, press **🎤 Speak** or Ctrl+Space to talk, Escape to stop speech |
| `jarvis --wake-word` | Wait for "Hey Jarvis" before each command (also works with `--gui`) |
| `jarvis --offline` | Recognise speech without the internet (downloads a ~40 MB model the first time) |
| `jarvis --ai` | Let an AI model answer questions Jarvis doesn't know (see [AI answers](#ai-answers)) |
| `jarvis --debug` | Print diagnostics; useful when reporting a bug |

Options can be combined, for example `jarvis --wake-word --offline --ai`. If you didn't install the package, use
`python Jarvis/jarvis.py` instead of `jarvis`.

**Tips**

- **Numbers:** in English you can say numbers as words ("twenty five times four", "seven thirty am"). In French and Hindi, use digits for maths and alarm times.
- **Typos:** if a command is close to a known one, Jarvis asks "Did you mean...?". It never guesses risky commands such as shutdown, restart, exit or deleting notes.
- **Messages:** say "send a WhatsApp message to +15551234567 saying hello" or "send a Telegram message to @username saying hello". Jarvis opens a draft; it never sends it for you.
- **Debugging:** `--debug` output shows command names and error types, not what you said. Check terminal output before sharing it.

---

## Commands

Commands marked 🔒 ask for confirmation first. Commands marked 🇬🇧 currently work in English only.
Say **"help"** at any time to hear the full list.

### 🗣️ Ask and learn

| Say something like... | What Jarvis does |
|---|---|
| "What time is it?" / "What's the date?" | Tells the time or date |
| "What's the weather in Paris?" | Tells the current weather |
| "Wikipedia Alan Turing" | Reads a short Wikipedia summary |
| "Search Google for Python tutorials" | Opens a Google search |
| "Dictionary definition of hello" | Reads a word's meaning 🔒 🇬🇧 |
| "Latest news headlines" | Reads the top BBC News headlines 🔒 🇬🇧 |
| "What is 25 times 4?" / "Square root of 144" | Does maths |
| "Convert 5 kilometers to miles" | Converts length, weight and temperature 🇬🇧 |
| "Convert currency 25 USD to EUR" | Converts currency 🔒 🇬🇧 |
| "Tell me a joke" | Tells a programming joke |

### 💻 Control your computer

| Say something like... | What Jarvis does |
|---|---|
| "Open YouTube" / "Open calculator" | Opens a website or an app |
| "Open saved file report" | Opens a file or folder from your settings 🔒 🇬🇧 |
| "Play music" / "Play Believer" | Plays a song from your `Music` folder |
| "Pause music" / "Next song" | Controls playback |
| "Volume up" / "Mute" | Changes the volume |
| "Take a screenshot" | Saves a screenshot to your `Pictures` folder |
| "Battery" / "System info" | Reports battery, CPU and memory |
| "Read clipboard" / "Copy hello to clipboard" | Reads, copies or clears clipboard text 🔒 |
| "Lock the screen" | Locks the screen 🔒 |
| "Shutdown" / "Restart" | Shuts down or restarts the computer 🔒 |

### ⏰ Stay organised

| Say something like... | What Jarvis does |
|---|---|
| "Set a timer for 5 minutes" | Starts a timer |
| "Remind me in 10 minutes to call mom" | Sets a reminder |
| "Set an alarm for 7:30 am" | Sets an alarm. Say "cancel all timers" to clear them |
| "Remember that the meeting is at 10" / "Read my notes" | Saves and reads notes. "Forget everything" clears them |
| "Calendar events" / "Unread email" | Reads your Google Calendar or Gmail inbox 🔒 ([setup](#google-calendar-and-gmail-optional)) |
| "Send a WhatsApp message to +15551234567 saying hello" | Opens a WhatsApp or Telegram draft — you press Send 🔒 |
| "Run routine morning" | Runs a group of commands you set up 🔒 ([routines](#routines)) |

### 🤖 About the assistant

| Say something like... | What Jarvis does |
|---|---|
| "Call me Tony" / "Change your name" | Learns your name or changes its own |
| "Help" | Lists everything Jarvis can do |
| "Exit" / "Go offline" | Stops the assistant |
| *Anything else* | With AI answers turned on, an AI model answers ([AI answers](#ai-answers)) |

### 📝 Good to know

**Timers and reminders**
- Saved in `~/.jarvis/scheduled.json`; ones that came due while Jarvis was closed are announced at the next start.
- Run one Jarvis at a time. After a crash, a reminder may be announced twice.

**Platform notes**
- Music controls use media keys on Windows, the Music app on macOS, and `playerctl` on Linux (install it separately). "Pause" and "resume" both toggle playback.
- Screen locking on Linux needs `loginctl` and a desktop that supports lock requests.
- Clipboard support on Linux may need `xclip`, `xsel` or a Wayland clipboard tool.

**Online services and privacy**
- Weather uses [Open-Meteo](https://open-meteo.com) (no API key needed).
- Dictionary uses [Free Dictionary API](https://dictionaryapi.dev/), news uses BBC News, and currency uses [Frankfurter](https://frankfurter.dev/). These services see your IP address; for currency, only the currency pair is sent.
- Currency rates are daily reference rates, not live trading prices.
- Speech is recognised by Google over the internet unless you use `--offline`.

**Limits**
- Units: mm, cm, m, km, inches, feet, yards, miles, grams, kg, ounces, pounds, Celsius, Fahrenheit and Kelvin.
- Currency: three-letter codes (e.g. `USD`), amounts up to one trillion.
- Clipboard: reads up to 500 characters and copies up to 5,000. Avoid reading it aloud near others if it may contain private information.

---

## Configuration

On its first run Jarvis creates a settings file at `~/.jarvis/config.json` (`C:\Users\<you>\.jarvis\config.json`
on Windows). Your notes are saved next to it. Set the `JARVIS_HOME` environment variable to use a different folder.

The window's **Settings** button edits the assistant name, your name, language, city and speaking rate; restart
Jarvis for changes to take effect. For everything else, edit `config.json`:

```json
{
  "assistant_name": "Jarvis",
  "user_name": "Tony",
  "language": "en",
  "city": "Mumbai",
  "voice_rate": 170,
  "music_folder": "D:/Songs",
  "websites": { "my blog": "https://example.com" },
  "apps": { "spotify": "start spotify:", "notes app": "notepad C:/notes.txt" },
  "paths": { "report": "C:\\Users\\Tony\\Documents\\report.pdf", "documents": "C:\\Users\\Tony\\Documents" },
  "ai": { "enabled": false, "base_url": "http://localhost:11434/v1", "model": "llama3.2" },
  "routines": { "morning": ["time", "tell me a joke"] }
}
```

| Setting | Meaning |
|---|---|
| `assistant_name` / `user_name` | What the assistant is called / what it calls you. You can also change these by voice |
| `language` | `en`, `fr` or `hi` |
| `city` | Used when you just say "what's the weather" |
| `voice_rate` | Speaking speed in words per minute |
| `music_folder` | Where to look for songs (default: your `Music` folder) |
| `websites` | Extra "open ..." shortcuts. YouTube, Google, Gmail, GitHub, Stack Overflow and Wikipedia are built in |
| `apps` | Extra apps to open: the name you say, then the command to run. Notepad, Calculator, VS Code and a few more are built in |
| `paths` | Files and folders for "open saved file/folder" commands |
| `ai` | Settings for [AI answers](#ai-answers) |
| `routines` | Groups of commands to run together (see [Routines](#routines)) |

Replace the example paths with your own, and write backslashes as `\\` in JSON. Only add paths you trust:
opening one may launch its app or run a program.

### Routines

A routine runs several commands in a row, for example `"morning": ["time", "tell me a joke"]`. Say
"run routine morning" and Jarvis lists the steps and asks before running them.

- Up to five steps, written in your current language.
- Only safe, read-only commands are allowed: time, date, joke, battery and system info.
- With AI answers on, you can say "ask AI to run a routine to start my day". The AI can only pick one of your
  routines; Jarvis still checks it and asks before running it.

### Google Calendar and Gmail (optional)

Jarvis can read your next five calendar events and the sender and subject of unread emails. Access is read-only
and turned off until you set it up (this needs the [Python install](#option-2-install-with-python-windows-macos-and-linux)):

1. Install the extra: `pip install ".[google]"`
2. In [Google Cloud Console](https://console.cloud.google.com/), enable the Calendar and Gmail APIs and create an
   OAuth client of type **Desktop app**. Download its JSON file.
3. Tell Jarvis where the file is:
   - Windows (PowerShell): `$env:JARVIS_GOOGLE_CLIENT_SECRETS = "C:\path\to\client_secret.json"`
   - macOS / Linux: `export JARVIS_GOOGLE_CLIENT_SECRETS="/path/to/client_secret.json"`
4. Say "calendar events" or "unread email". The first time, Google asks you to allow access.

> [!NOTE]
> Jarvis only reads the sender and subject of each email, but Google's consent screen shows read-only access
> to your whole inbox. Your sign-in tokens are saved in `~/.jarvis`. Keep them and the JSON file private.

### AI answers

Start Jarvis with `--ai`, or set `"enabled": true` under `ai` in `config.json` (this is how to turn it on in the
desktop app). Anything Jarvis doesn't recognise is then sent to an AI model, and it remembers the last few
questions so you can ask follow-ups. Any OpenAI-compatible API works:

- **Free and private, on your computer:** install [Ollama](https://ollama.com), run `ollama pull llama3.2`, and keep the default settings.
- **OpenAI:** set `"base_url": "https://api.openai.com/v1"` and `"model": "gpt-4o-mini"`, then put your key in the `OPENAI_API_KEY` (or `JARVIS_AI_API_KEY`) environment variable. Keys are never stored in `config.json`.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Windows says "Windows protected your PC" | The installer isn't code-signed yet. Click **More info → Run anyway** |
| macOS says Jarvis "can't be opened" | Right-click Jarvis in Applications and choose **Open**, or allow it in **System Settings → Privacy & Security** |
| Jarvis never hears you | Check your default microphone in your system sound settings, allow microphone access for Jarvis (macOS: **Privacy & Security → Microphone**), and speak after "Listening..." appears |
| `The speech recognition service is unavailable` | Speech recognition needs an internet connection, or run with `--offline` |
| `Could not find PyAudio` / `No module named 'pyaudio'` | Run `pip install PyAudio`. On macOS/Linux, install PortAudio first (step 3 of the Python install). As a fallback, run with `--text` |
| `error: Microsoft Visual C++ 14.0 is required` while installing PyAudio | Upgrade pip (`python -m pip install --upgrade pip`) so it can use the prebuilt wheel, or install the [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) |
| `No module named 'distutils'`, `'aifc'` or `'audioop'` (Python 3.12+) | You have an old copy of the requirements. Pull the latest version and reinstall |
| Jarvis only speaks the first sentence, then goes silent | You have pyttsx3 2.99, which has this bug on Windows. Reinstall with `pip install -r requirements.txt` |
| Jarvis speaks with the wrong voice or language | Install an English, French or Hindi text-to-speech voice in your system settings. On Linux, install `espeak-ng` |
| "Hey Jarvis" isn't detected | Install the extra with `pip install ".[wakeword]"`, speak clearly, and make sure no other app is using the microphone |
| Volume commands don't work on Linux | Install `pulseaudio-utils` (it provides `pactl`, which also works with PipeWire) |
| `Sorry, I couldn't reach the AI model` | Check that Ollama is running (`ollama serve`) or that your API key and `base_url` are correct |
| "Google read-only access isn't ready" | Follow the [Google setup](#google-calendar-and-gmail-optional) steps |

Still stuck? [Open an issue](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/issues/new/choose).

---

## How it works

```mermaid
flowchart LR
    A["🎙️ Microphone"] --> W{"Wake word?<br/>(optional)"}
    W --> B["Speech to text<br/>Google or Vosk"]
    T["⌨️ Keyboard / window"] --> C
    B --> C["Find the command<br/>(longest matching phrase)"]
    C -->|matched| D["Run the command<br/>weather, timer, notes..."]
    C -->|no match| E["Maths, then the AI model<br/>(if enabled)"]
    D --> F["🔊 Text to speech<br/>pyttsx3"]
    E --> F
```

1. Jarvis listens on your microphone (optionally waiting for "Hey Jarvis" first) and turns your speech into text.
2. It looks for a known trigger phrase. When several match, the longest one wins, so "search Google for how to
   shut down" searches instead of shutting down.
3. The matching command runs and Jarvis speaks the answer.

### Built with

| Library | Used for |
|---|---|
| [SpeechRecognition](https://pypi.org/project/SpeechRecognition/) + [PyAudio](https://pypi.org/project/PyAudio/) | Listening on the microphone and speech-to-text |
| [pyttsx3](https://pypi.org/project/pyttsx3/) | Offline text-to-speech with your system's voices |
| [requests](https://pypi.org/project/requests/) | Wikipedia, weather and AI APIs |
| [PyAutoGUI](https://pypi.org/project/PyAutoGUI/) + [Pillow](https://pypi.org/project/pillow/) | Screenshots (and volume keys on Windows) |
| [psutil](https://pypi.org/project/psutil/) | Battery, CPU and memory information |
| [pyjokes](https://pypi.org/project/pyjokes/) | Programming jokes |
| tkinter (built into Python) | The Jarvis window |
| [openWakeWord](https://github.com/dscripka/openWakeWord) *(optional)* | "Hey Jarvis" wake word |
| [Vosk](https://alphacephei.com/vosk/) *(optional)* | Offline speech recognition |
| [Google API client](https://pypi.org/project/google-api-python-client/) *(optional)* | Read-only Calendar and Gmail access |
| [PyInstaller](https://pyinstaller.org/) + [Inno Setup](https://jrsoftware.org/isinfo.php) | Building the desktop installers |

---

## Add your own command

Teaching Jarvis something new takes a few lines. Add a method to the `Jarvis` class in
[`Jarvis/jarvis.py`](../Jarvis/jarvis.py) and decorate it with `@command`, listing the phrases that trigger it in each
language:

```python
    @command(en=["flip a coin", "toss a coin"], fr=["pile ou face"], hi=["सिक्का उछालो"])
    def cmd_coin(self, query, rest):
        self.say(random.choice(["Heads!", "Tails!"]))
```

- `query` is everything the user said and `rest` is the text after the trigger phrase (for "play music Believer", `rest` is `"believer"`).
- If two commands match, the one with the **longest** matching phrase wins.
- For translated replies, add your text to `STRINGS` in [`Jarvis/jarvis_strings.py`](../Jarvis/jarvis_strings.py) and use `self.say(self.t("my_key"))`. Add a `help_coin` entry there too so your command shows up in "help".
- `self.ask("some_key")` asks a question and returns the answer; `self.confirm("some_key")` asks a yes/no question.

See [CONTRIBUTING.md](../CONTRIBUTING.md) for the full checklist, tests and release steps.
