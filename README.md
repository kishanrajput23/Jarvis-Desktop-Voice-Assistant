# Jarvis Desktop Voice Assistant🔥

<img src="https://giffiles.alphacoders.com/212/212508.gif" alt="">

[![CI](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=white)
![Platforms](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![Languages](https://img.shields.io/badge/speaks-English%20%7C%20Fran%C3%A7ais%20%7C%20%E0%A4%B9%E0%A4%BF%E0%A4%A8%E0%A5%8D%E0%A4%A6%E0%A5%80-orange)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/kishanrajput23/Jarvis-Desktop-Voice-Assistant?style=social)](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/stargazers)

**Have you ever wondered how cool it would be to have your own assistant? Imagine how easy it would be to check the weather, set a timer, search Wikipedia, play music or take screenshots with a single voice command.**

**Jarvis is a simple, beginner-friendly desktop voice assistant built with Python. It runs on Windows, macOS and Linux and understands English, French and Hindi.**

**🔸 Let's be honest, it's not as intelligent as in the movie, but it can do a lot of cool things and automate the daily tasks you do on your computer — and with the optional AI mode it can answer almost anything.**

## 📌Contents

- [Demo](#demo)
- [Features](#features)
- [How it works](#how-it-works)
- [Built with](#built-with)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Add your own command](#add-your-own-command)
- [Troubleshooting](#troubleshooting)
- [Running the tests](#running-the-tests)
- [Roadmap](#roadmap)
- [Contributing](#contributing)

## 📌Demo

<img src="Images/gui.png" alt="The Jarvis window: an animated orb above the conversation, with a text box and a Speak button" width="420">

The window above opens with `--gui`. The [detailed walkthrough](Jarvis/README.md) shows selected core features; this README lists the full command set and optional integrations. In the terminal (`--text` mode shown here, voice mode looks the same) a session looks like this:

```text
Jarvis: Welcome back, Tony!
Jarvis: Good evening!
Jarvis: Jarvis at your service. How may I assist you?
You: what's the weather in mumbai
Jarvis: Right now in Mumbai it's 25 degrees Celsius with some clouds, and the wind is at 8 kilometres per hour.
You: remind me in 10 minutes to stretch
Jarvis: Okay, I'll remind you in 10 minutes to stretch.
You: what is 25 times 4
Jarvis: 25 * 4 equals 100.
You: alan turing according to wikipedia
Jarvis: Searching Wikipedia for alan turing...
Jarvis: Alan Mathison Turing was an English mathematician and logician widely regarded as the father of theoretical computer science. ...
```

## 📌Features

| Say something like... | What Jarvis does |
|---|---|
| "What time is it?" / "What's the date?" | Tells the current time or date |
| "What's the weather in Paris?" | Tells the current weather ([Open-Meteo](https://open-meteo.com), no API key needed) |
| "Wikipedia Alan Turing" / "Alan Turing according to Wikipedia" | Reads a short Wikipedia summary |
| "Dictionary definition of hello" | Looks up an English word through Free Dictionary API after confirmation |
| "Latest news headlines" | Reads up to three BBC News RSS headlines after confirmation |
| "Search Google for Python tutorials" | Opens a Google search in your browser |
| "Calendar events" / "Unread email" | Reads upcoming Google Calendar events or unread Gmail sender/subject after confirmation (optional setup) |
| "Run routine morning" / "Ask AI to run a routine..." | Runs a configured read-only routine after confirmation; AI can only select an existing safe routine |
| "Send a WhatsApp/Telegram message..." | Opens a confirmed message draft for you to review and send |
| "Open YouTube" / "Open github dot com" / "Open calculator" | Opens a website or an app |
| "Open saved file report" / "Open saved folder documents" | Opens a configured file or folder after confirmation (English commands) |
| "Play music" / "Play Believer" | Plays a random (or matching) song from your `Music` folder |
| "Pause music" / "Next song" / "Previous song" | Controls media playback |
| "Set a timer for 5 minutes" / "Remind me in 10 minutes to call mom" / "Set an alarm for 7:30 am" | Timers, reminders and alarms, spoken when they're due. "Cancel all timers" cancels them |
| "What is 25 times 4?" / "Square root of 144" | Does maths |
| "Convert 5 kilometers to miles" / "Convert 32 fahrenheit to celsius" | Converts supported length, mass and temperature units offline (English commands) |
| "Convert currency 25 USD to EUR" | Fetches a dated Frankfurter reference rate after confirmation (English command) |
| "Read clipboard" / "Copy hello to clipboard" / "Clear clipboard" | Reads, copies or clears clipboard text, after confirmation |
| "Volume up" / "Volume down" / "Mute" | Changes the system volume |
| "Battery" / "System info" | Battery level, CPU and memory usage |
| "Take a screenshot" | Saves a timestamped screenshot to your `Pictures` folder |
| "Tell me a joke" | Tells a programming joke |
| "Remember that the meeting is at 10" / "Read my notes" / "Forget everything" | Saves notes, reads them all back, clears them |
| "Call me Tony" / "Change your name" | Learns your name for greetings / gives the assistant a new name |
| "Help" | Lists everything Jarvis can do |
| "Lock the screen" | Requests a screen lock **after asking for confirmation** |
| "Shutdown" / "Restart" | Shuts down or restarts the computer **after asking for confirmation** |
| "Exit" / "Go offline" | Stops the assistant |
| *Anything else* | With `--ai`, asks an AI model such as a local [Ollama](https://ollama.com) model or OpenAI |

Timers, reminders and alarms are saved in `~/.jarvis/scheduled.json` and restored when Jarvis starts.
Items that became due while Jarvis was closed are announced on the next launch. Run only one Jarvis instance
at a time: the scheduler is not designed to coordinate multiple processes. A reminder may be repeated after a
crash if Jarvis exits after announcing it but before saving the acknowledgment.
Media controls use system media keys on Windows, the Music app on macOS, and `playerctl` on Linux.
"Pause" and "resume music" both toggle playback; Linux users need to install `playerctl` separately.
Screen locking uses the operating system's lock facility; on Linux it requires `loginctl` and a desktop session
that handles lock requests. Verify your session's lock behavior before relying on it.
Unit conversion supports millimeters, centimeters, meters, kilometers, inches, feet, yards, miles, grams,
kilograms, ounces, pounds, Celsius, Fahrenheit and Kelvin. Currency conversion accepts three-letter currency
codes, nonnegative amounts up to one trillion, and up to six decimal places. Frankfurter rates are dated
reference rates, not live trading quotes; results are rounded to four decimal places.
Dictionary and news commands are currently in English. After confirmation, dictionary lookups send the word to
[Free Dictionary API](https://dictionaryapi.dev/); news requests contact BBC News and read its headlines. Those
providers receive the network request, including your IP address. Currency requests contact
[Frankfurter](https://frankfurter.dev/) with the currency pair; the amount stays local.
Reading the clipboard displays and speaks its text, so avoid doing so around others if it may contain sensitive
information. Text over 500 characters is not read. Copying accepts up to 5000 characters. Clearing the clipboard
replaces its contents, including non-text data. Linux clipboard support may require `xclip`, `xsel`, or a
supported Wayland clipboard tool.

Other highlights:

- **Three languages**: English, French (`--lang fr`) and Hindi (`--lang hi`).
- **Graphical window** (`--gui`) with an animated orb, conversation history, push-to-talk (Ctrl+Space), and a Stop button or Escape shortcut to interrupt speech.
- **"Hey Jarvis" wake word** (`--wake-word`), detected locally in the terminal or GUI. After the wake word,
  Google speech recognition sends the command audio over the internet unless `--offline` is also enabled.
- **Offline speech recognition** (`--offline`) with [Vosk](https://alphacephei.com/vosk/).
- **Text mode** (`--text`) to type commands instead of speaking. Handy if you don't have a microphone or PyAudio won't install.
- **Your own shortcuts**: add websites and apps in a [settings file](#configuration).
- **Robust**: if a command fails, Jarvis tells you and keeps running.

## 📌How it works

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
2. It looks for a known trigger phrase in the text. When several match, the longest one wins, so "search Google for how to shut down" searches instead of shutting down.
3. The matching command runs and Jarvis speaks the answer.

## 📌Built with

<code><img height="30" src="https://raw.githubusercontent.com/github/explore/80688e429a7d4ef2fca1e82350fe8e3517d3494d/topics/python/python.png"></code>

| Library | Used for |
|---|---|
| [SpeechRecognition](https://pypi.org/project/SpeechRecognition/) + [PyAudio](https://pypi.org/project/PyAudio/) | Listening on the microphone and speech-to-text |
| [pyttsx3](https://pypi.org/project/pyttsx3/) | Offline text-to-speech with your system's voices |
| [requests](https://pypi.org/project/requests/) | Wikipedia, weather and AI APIs |
| [PyAutoGUI](https://pypi.org/project/PyAutoGUI/) + [Pillow](https://pypi.org/project/pillow/) | Screenshots (and volume keys on Windows) |
| [psutil](https://pypi.org/project/psutil/) | Battery, CPU and memory information |
| [pyjokes](https://pypi.org/project/pyjokes/) | Programming jokes |
| [Google API client](https://pypi.org/project/google-api-python-client/) + [Google Auth](https://pypi.org/project/google-auth-oauthlib/) *(optional)* | Read-only Calendar and Gmail access |
| tkinter (built into Python) | The `--gui` window |
| [openWakeWord](https://github.com/dscripka/openWakeWord) *(optional)* | "Hey Jarvis" wake word |
| [Vosk](https://alphacephei.com/vosk/) *(optional)* | Offline speech recognition |

## 📌Installation

**Requirements:** Python **3.10 or newer**, a microphone (not needed in `--text` mode) and an internet connection (for Google speech recognition, Wikipedia and weather; not needed for speech with `--offline`).

1. **Clone the repository**
   ```bash
   git clone https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant.git
   cd Jarvis-Desktop-Voice-Assistant
   ```
   > Want to contribute? Fork the repository first and clone your fork instead.

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   ```
   - Windows: `.venv\Scripts\activate`
   - macOS / Linux: `source .venv/bin/activate`

   Your prompt should now start with `(.venv)`.

3. **Install system dependencies (macOS / Linux only)**

   PyAudio needs the PortAudio library, and screenshots and the window on Linux need a few extra packages:
   - **Ubuntu / Debian:**
     ```bash
     sudo apt-get install -y portaudio19-dev python3-dev python3-tk scrot espeak-ng pulseaudio-utils
     ```
   - **Fedora:**
     ```bash
     sudo dnf install -y portaudio-devel python3-devel python3-tkinter scrot espeak-ng pulseaudio-utils
     ```
   - **macOS** (with [Homebrew](https://brew.sh)):
     ```bash
     brew install portaudio
     ```

4. **Install Jarvis**
   ```bash
   pip install -r requirements.txt
   ```
   Or install it as a package, which also gives you a `jarvis` command you can run from anywhere:
   ```bash
   pip install .              # the basics
   pip install ".[wakeword]"  # + "Hey Jarvis" wake word
   pip install ".[offline]"   # + offline speech recognition
   pip install ".[google]"    # + Google Calendar/Gmail (requires OAuth setup)
   pip install ".[all]"       # all optional integrations
   ```
   Each [release](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/releases) also has a ready-made
   wheel: download the `.whl` file and run `pip install <file>.whl` (add extras with `"<file>.whl[google]"`).

5. **Run the assistant**
   ```bash
   python Jarvis/jarvis.py              # or just: jarvis
   ```
   Now enjoy your own assistant!

6. **Deactivate the virtual environment** when you're done:
   ```bash
   deactivate
   ```

## 📌Usage

| Command | What it does |
|---|---|
| `python Jarvis/jarvis.py` | Voice mode in English |
| `python Jarvis/jarvis.py --lang fr` | Speak French (`--lang hi` for Hindi). You can also set `JARVIS_LANG` or `language` in the settings file |
| `python Jarvis/jarvis.py --text` | Type commands instead of speaking |
| `python Jarvis/jarvis.py --gui` | Open the window. Type, press **🎤 Speak**, use Ctrl+Space to talk, or open **Settings** |
| `python Jarvis/jarvis.py --gui --wake-word` | Enable hands-free wake-word detection in the window; typing and push-to-talk remain available |
| `python Jarvis/jarvis.py --wake-word` | Wait for "Hey Jarvis" before each command (needs `pip install openwakeword`) |
| `python Jarvis/jarvis.py --offline` | Recognize speech without the internet (needs `pip install vosk`; downloads a ~40 MB model the first time) |
| `python Jarvis/jarvis.py --ai` | Answer questions Jarvis doesn't know with an AI model (see [AI answers](#ai-answers)) |
| `python Jarvis/jarvis.py --debug` | Print command and lookup-failure diagnostics to standard error; also works with `--gui` |

Options can be combined, for example `python Jarvis/jarvis.py --wake-word --offline --ai`.

English spoken numbers such as "twenty five times four", "forty-five minutes", and "seven thirty am" are
supported. For French and Hindi, durations continue to support the existing single-number words or digits;
use digits for maths and alarm times.
When an unknown command resembles a known one, Jarvis may suggest a correction and ask for confirmation.
Shutdown, restart, exit and note deletion are never selected by fuzzy matching.
Clipboard actions, screen locking and saved file/folder shortcuts are also excluded.
Debug messages contain command names and error types rather than command text. Normal console output still
includes conversation text, and existing error messages may include exception details; review output before sharing it.
To prepare a message, say “send a WhatsApp message to +15551234567 saying hello” or “send a Telegram message to @username saying hello”.
Jarvis asks for confirmation and places the text in a draft link for the selected service; it never sends the message.
Review the draft and send it yourself in the app.

## 📌Configuration

On its first run Jarvis creates a settings file at `~/.jarvis/config.json` (`C:\Users\<you>\.jarvis\config.json` on Windows). Your notes are saved next to it in `notes.txt`. Set the `JARVIS_HOME` environment variable to use a different folder.
The GUI's **Settings** button lets you edit the assistant name, your name, language, city, and speaking rate; restart Jarvis for saved changes to take effect.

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
| `paths` | Named absolute paths for "open saved file/folder" commands. Jarvis confirms before accessing or opening them |
| `ai` | Settings for [AI answers](#ai-answers) |
| `routines` | Named sequences of up to five supported read-only commands; Jarvis confirms before running them |

Replace the example paths with paths on your computer. Escape backslashes as `\\` in JSON. A configured
path can launch its associated application or run an executable; only add and confirm paths you trust.
Routines accept command phrases in the active language, but only time, date, joke, battery, and system info
commands are allowed. They cannot run shell commands or arbitrary plugins.
With `--ai`, ask Jarvis to choose a configured routine; the model can return only an existing routine name, and Jarvis
still validates its steps and asks for confirmation before running it. Model output is never executed as code or a shell command.

### Google Calendar and Gmail (optional)

Google access is opt-in and read-only. Install the extra, create a Google Cloud OAuth client for a desktop app,
enable the Calendar and Gmail APIs, and point Jarvis at the downloaded client file:

```bash
pip install -e ".[google]"
```

On Windows PowerShell, set the downloaded client file path with:

```powershell
$env:JARVIS_GOOGLE_CLIENT_SECRETS = "C:\path\to\client_secret.json"
```

On macOS or Linux:

```bash
export JARVIS_GOOGLE_CLIENT_SECRETS="/path/to/client_secret.json"
```

On first use, Jarvis opens Google's consent page. It stores separate tokens in `~/.jarvis` (or the folder set by
`JARVIS_HOME`). Calendar access uses an events-only read-only scope. Gmail API requests fetch unread message
sender and subject metadata only, not message bodies, but Google's `gmail.readonly` OAuth scope grants broader
read-only access to Gmail. Keep the OAuth client file and token files private, and never commit them. Jarvis asks
for confirmation before reading events or email.

### AI answers

With `--ai` (or `"enabled": true`), anything Jarvis doesn't recognise is sent to an AI model, and it remembers the last few questions so you can ask follow-ups. Any OpenAI-compatible API works:

- **Free and private, on your computer:** install [Ollama](https://ollama.com), run `ollama pull llama3.2`, and keep the default settings.
- **OpenAI:** set `"base_url": "https://api.openai.com/v1"` and `"model": "gpt-4o-mini"`, then put your key in the `OPENAI_API_KEY` (or `JARVIS_AI_API_KEY`) environment variable. Keys are never stored in `config.json`.

## 📌Add your own command

Teaching Jarvis something new takes a few lines. Add a method to the `Jarvis` class in [`Jarvis/jarvis.py`](Jarvis/jarvis.py) and decorate it with `@command`, listing the phrases that should trigger it in each language:

```python
    @command(en=["flip a coin", "toss a coin"], fr=["pile ou face"], hi=["सिक्का उछालो"])
    def cmd_coin(self, query, rest):
        self.say(random.choice(["Heads!", "Tails!"]))
```

- `query` is everything the user said and `rest` is the text after the trigger phrase (for "play music Believer", `rest` is `"believer"`).
- If two commands match, the one with the **longest** matching phrase wins, so specific phrases beat generic ones.
- For translated replies, add your text to `STRINGS` in [`Jarvis/jarvis_strings.py`](Jarvis/jarvis_strings.py) and use `self.say(self.t("my_key"))`. Add a `help_coin` entry there too and your command shows up when someone says "help".
- `self.ask("some_key")` asks a question and returns the answer, and `self.confirm("some_key")` asks a yes/no question.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full checklist.

## 📌Troubleshooting

| Problem | Fix |
|---|---|
| `Could not find PyAudio` / `No module named 'pyaudio'` | Run `pip install PyAudio`. On macOS/Linux, install PortAudio first (step 3). As a fallback, run with `--text`. |
| `error: Microsoft Visual C++ 14.0 is required` while installing PyAudio | Upgrade pip (`python -m pip install --upgrade pip`) so it can use the prebuilt wheel, or install the [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/). |
| `No module named 'distutils'`, `'aifc'` or `'audioop'` (Python 3.12+) | You're using an old copy of the requirements. Pull the latest version and reinstall with `pip install -r requirements.txt`. |
| Jarvis only speaks the first sentence, then goes silent | You have pyttsx3 2.99, which has this bug on Windows. Run `pip install -r requirements.txt` again to get a working version. |
| Jarvis never hears you | Check your default microphone in your OS sound settings, and speak after "Listening..." appears. |
| `The speech recognition service is unavailable` | Speech recognition needs an internet connection, or run with `--offline`. |
| Jarvis speaks with the wrong voice/language | Install an English, French or Hindi text-to-speech voice in your OS settings. On Linux, install `espeak-ng`. |
| "Hey Jarvis" isn't detected | Install the extra with `pip install openwakeword`, speak clearly, and make sure no other app is using the microphone. |
| Volume commands don't work on Linux | Install `pulseaudio-utils` (it provides `pactl`, which also works with PipeWire). |
| `Sorry, I couldn't reach the AI model` | Check that Ollama is running (`ollama serve`) or that your API key and `base_url` are correct. |

## 📌Running the tests

```bash
pip install pytest pytest-cov ruff
pytest --cov=jarvis --cov=jarvis_gui --cov=ai_services --cov=google_services --cov-report=term-missing
ruff check .
```

## 📌Roadmap

Done recently: graphical window, GUI settings, speech interruption, music playback controls, safe AI-selected routines,
read-only Google Calendar/Gmail, confirmed message drafts, wake word, offline speech recognition, AI answers, Hindi,
weather, timers and reminders.

Ideas for what's next (contributions welcome!):

- [x] Read upcoming Google Calendar events and unread Gmail sender/subject after confirmation (optional OAuth setup)
- [x] Control music playback (pause, next song)
- [x] Prepare WhatsApp and Telegram message drafts after confirmation (you send them yourself)
- [x] Run configured read-only routines after confirmation
- [x] Let AI select only configured safe routines, with confirmation before execution
- [ ] More languages (Spanish, German, ...)
- [ ] Packaged installers for Windows and macOS

## 📌Contributing

Pull requests are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first. For major changes, open an issue to discuss what you'd like to change. Want to learn the skills to extend Jarvis? See [RESOURCES.md](RESOURCES.md).

## 📌Author

👤 **Kishan Kumar Rai**

- Twitter: [@kishan_rajput23](https://twitter.com/kishan_rajput23)
- Github: [@kishanrajput23](https://github.com/kishanrajput23)
- LinkedIn: [@kishan-kumar-rai](https://linkedin.com/in/kishan-kumar-rai-23112000)

## 📌Show your support

Please ⭐️ this repository if this project helped you!

## 📌License

This project is [MIT](https://choosealicense.com/licenses/mit/) licensed.
