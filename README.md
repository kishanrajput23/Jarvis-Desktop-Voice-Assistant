# Jarvis Desktop Voice Assistant🔥

<img src="https://giffiles.alphacoders.com/212/212508.gif" alt="">

**Have you ever wondered how cool it would be to have your own assistant? Imagine how easy it would be to search Wikipedia without opening a browser, play music, open websites or take screenshots with a single voice command.**

**Jarvis is a simple, beginner-friendly desktop voice assistant built with Python. It runs on Windows, macOS and Linux and understands both English and French.**

**🔸 Let's be honest, it's not as intelligent as in the movie, but it can do a lot of cool things and automate the daily tasks you do on your computer.**

## 📌Built with

<code><img height="30" src="https://raw.githubusercontent.com/github/explore/80688e429a7d4ef2fca1e82350fe8e3517d3494d/topics/python/python.png"></code>

## 📌 Features

| Say something like... | What Jarvis does |
|---|---|
| "What time is it?" / "What's the date?" | Tells the current time or date |
| "Wikipedia Alan Turing" | Reads a short Wikipedia summary |
| "Search Google for Python tutorials" | Opens a Google search in your browser |
| "Open YouTube" / "Open Google" / "Open github dot com" | Opens the website |
| "Play music" / "Play music Believer" | Plays a random (or matching) song from your `Music` folder |
| "Take a screenshot" | Saves a timestamped screenshot to your `Pictures` folder |
| "Tell me a joke" | Tells a programming joke |
| "Remember that the meeting is at 10" / "Do you remember?" | Saves a note and reads it back later |
| "Change your name" | Lets you give the assistant a new name |
| "Help" | Lists everything Jarvis can do |
| "Shutdown" / "Restart" | Shuts down or restarts the computer **after asking for confirmation** |
| "Exit" / "Go offline" | Stops the assistant |

Other highlights:

- **Bilingual (English / French)**: run with `--lang fr` to talk to Jarvis in French.
- **Text mode**: run with `--text` to type commands instead of speaking. Handy if you don't have a microphone or PyAudio won't install.
- **Greets you** based on the time of day.

## 📌Requirements

- Python **3.8 or newer**
- A microphone (not needed in `--text` mode)
- An internet connection (speech recognition uses Google's free Web Speech API, plus Wikipedia)

## 📌Installation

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

   PyAudio needs the PortAudio library, and screenshots on Linux need a few extra packages:
   - **Ubuntu / Debian:**
     ```bash
     sudo apt-get install -y portaudio19-dev python3-dev python3-tk scrot espeak-ng
     ```
   - **Fedora:**
     ```bash
     sudo dnf install -y portaudio-devel python3-devel python3-tkinter scrot espeak-ng
     ```
   - **macOS** (with [Homebrew](https://brew.sh)):
     ```bash
     brew install portaudio
     ```

4. **Install the Python requirements**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the assistant**
   ```bash
   python Jarvis/jarvis.py              # English, voice input
   python Jarvis/jarvis.py --lang fr    # French
   python Jarvis/jarvis.py --text       # type commands instead of speaking
   ```
   Now enjoy your own assistant!

6. **Deactivate the virtual environment** when you're done:
   ```bash
   deactivate
   ```

## 📌Troubleshooting

| Problem | Fix |
|---|---|
| `Could not find PyAudio` / `No module named 'pyaudio'` | Run `pip install PyAudio`. On macOS/Linux, install PortAudio first (step 3). As a fallback, run with `--text`. |
| `error: Microsoft Visual C++ 14.0 is required` while installing PyAudio | Upgrade pip (`python -m pip install --upgrade pip`) so it can use the prebuilt wheel, or install the [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/). |
| `No module named 'distutils'`, `'aifc'` or `'audioop'` (Python 3.12+) | You're using an old copy of the requirements. Pull the latest version and reinstall with `pip install -r requirements.txt`. |
| Jarvis never hears you | Check your default microphone in your OS sound settings, and speak after "Listening..." appears. |
| `The speech recognition service is unavailable` | Speech recognition needs an internet connection. |
| Jarvis speaks with the wrong voice/language | Install an English or French text-to-speech voice in your OS settings. On Linux, install `espeak-ng`. |

## 📌Running the tests

```bash
pip install pytest ruff
pytest
ruff check .
```

## 📌Project Presentation

The original project presentation (PowerPoint) is available as a download on the [Releases page](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/releases/latest/download/Jarvis-Project-Presentation.pptx).

## 📌Contributing

Pull requests are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first. For major changes, open an issue to discuss what you'd like to change.
## 📌Author

👤 **Kishan Kumar Rai**

- Twitter: [@kishan_rajput23](https://twitter.com/kishan_rajput23)
- Github: [@kishanrajput23](https://github.com/kishanrajput23)
- LinkedIn: [@kishan-kumar-rai](https://linkedin.com/in/kishan-kumar-rai-23112000)

## 📌Show your support

Please ⭐️ this repository if this project helped you!

## 📌License

This project is [MIT](https://choosealicense.com/licenses/mit/) licensed.

## 📌Learning Resources to Extend This Project

To build this project further and enhance its capabilities, a strong understanding of the following areas is recommended:

### 🐍 Python Fundamentals
Python is the core language behind this project. A solid grasp of syntax, control flow, functions, and error handling will help you modify and extend the assistant’s functionality.  
👉 [Python Programming Course](https://www.mygreatlearning.com/academy/premium/master-python-programming)

### 🎙️ Voice Processing & NLP
Voice commands are processed using speech and text-based techniques. Understanding Natural Language Processing (NLP) concepts such as tokenization and text analysis can help improve voice interaction.  
👉 [Introduction to NLP](https://www.mygreatlearning.com/academy/learn-for-free/courses/introduction-to-natural-language-processing)

### 🤖 Intelligence & Generative AI
Currently, the assistant follows predefined logic. By integrating Generative AI concepts, it can be enhanced into a conversational assistant capable of generating intelligent responses and performing web-based tasks.  
👉 [Introduction to Generative AI](https://www.mygreatlearning.com/academy/premium/master-generative-ai)

### 👁️ Computer Vision
To make the assistant more advanced, computer vision can be introduced for features like face detection and gesture control. Learning image and video processing fundamentals is a good starting point.  
👉 [Computer Vision Essentials](https://www.mygreatlearning.com/academy/learn-for-free/courses/computer-vision-essentials)

### 📄 Related Reading
For a conceptual overview of building voice assistants in Python, you can refer to this article: [CLICK HERE](https://www.mygreatlearning.com/blog/jarvis-desktop-assistant-python-project/)

---

> *Some learning resources mentioned above are shared as part of an educational collaboration.*
