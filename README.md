# Jarvis Desktop Voice Assistant🔥

<img src="https://giffiles.alphacoders.com/212/212508.gif" alt="">

[![CI](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=white)
![Platforms](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![Languages](https://img.shields.io/badge/speaks-English%20%7C%20Fran%C3%A7ais%20%7C%20%E0%A4%B9%E0%A4%BF%E0%A4%A8%E0%A5%8D%E0%A4%A6%E0%A5%80-orange)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/kishanrajput23/Jarvis-Desktop-Voice-Assistant)](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/releases/latest)
[![GitHub stars](https://img.shields.io/github/stars/kishanrajput23/Jarvis-Desktop-Voice-Assistant?style=social)](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/stargazers)

**Have you ever wondered how cool it would be to have your own assistant? Imagine how easy it would be to check the weather, set a timer, search Wikipedia, play music or take screenshots with a single voice command.**

**Jarvis is a simple, beginner-friendly desktop voice assistant built with Python. It runs on Windows, macOS and Linux and understands English, French and Hindi.**

**🔸 Let's be honest, it's not as intelligent as in the movie, but it can do a lot of cool things and automate the daily tasks you do on your computer — and with the optional AI mode it can answer almost anything.**

## 📌Contents

- [Demo](#demo)
- [What Jarvis can do](#what-jarvis-can-do)
- [Get started](#get-started)
- [Documentation](#documentation)
- [Contributing](#contributing)

## 📌Demo

<img src="docs/images/gui.png" alt="The Jarvis window: an animated orb above the conversation, with a text box and a Speak button" width="420">

```text
Jarvis: Welcome back, Tony! Jarvis at your service. How may I assist you?
You: what's the weather in mumbai
Jarvis: Right now in Mumbai it's 25 degrees Celsius with some clouds, and the wind is at 8 kilometres per hour.
You: remind me in 10 minutes to stretch
Jarvis: Okay, I'll remind you in 10 minutes to stretch.
You: what is 25 times 4
Jarvis: 25 * 4 equals 100.
```

## 📌What Jarvis can do

- 🗣️ **Answer questions:** time, weather, Wikipedia, dictionary, news, maths, unit and currency conversion.
- 💻 **Control your computer:** open apps and websites, play music, change the volume, take screenshots, lock or shut down.
- ⏰ **Keep you organised:** timers, reminders, alarms, notes, and routines that run several commands at once.
- 📬 **Stay in touch:** read your Google Calendar and unread Gmail, and prepare WhatsApp or Telegram messages.
- 🤖 **Go beyond:** connect an AI model (such as a free, local [Ollama](https://ollama.com) model) to answer anything else.
- 🌍 **Your way:** speak English, French or Hindi; use your voice, a "Hey Jarvis" wake word, the keyboard or a window.
- 🔒 **Safe by default:** Jarvis asks before anything sensitive, and never sends messages for you.

See every command in the [User Guide](docs/GUIDE.md#commands).

## 📌Get started

**Easiest: download the installer** (no Python needed)

- **Windows:** `Jarvis-Setup-vX.Y.Z.exe` · **macOS (Apple silicon):** `Jarvis-vX.Y.Z-macOS.dmg`
- Get them from the [latest release](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/releases/latest),
  then follow the [installer notes](docs/GUIDE.md#option-1-desktop-installer-windows-and-macos).

**With Python 3.10+** (Windows, macOS and Linux)

```bash
git clone https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant.git
cd Jarvis-Desktop-Voice-Assistant
pip install .
jarvis --gui        # open the window (or just `jarvis` for voice mode in the terminal)
```

On macOS and Linux, install a few system packages first. See the [full installation steps](docs/GUIDE.md#option-2-install-with-python-windows-macos-and-linux).

## 📌Documentation

| Read this | To learn |
|---|---|
| 📘 [User Guide](docs/GUIDE.md) | Installation, all commands, settings, AI answers, Google setup and troubleshooting |
| 🖼️ [Feature walkthrough](docs/walkthrough.md) | Screenshots of Jarvis in action |
| 🤝 [Contributing](CONTRIBUTING.md) | Adding commands, running the tests and making a release |
| 🔐 [Security](SECURITY.md) | Reporting problems and keeping your data safe |

## 📌Contributing

Pull requests are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first. Have an idea or planning a big change? [Open an issue](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/issues) to discuss it. Want to learn the skills to extend Jarvis? See [RESOURCES.md](docs/RESOURCES.md).

## 📌Author

👤 **Kishan Kumar Rai**

- Twitter: [@kishan_rajput23](https://twitter.com/kishan_rajput23)
- Github: [@kishanrajput23](https://github.com/kishanrajput23)
- LinkedIn: [@kishan-kumar-rai](https://linkedin.com/in/kishan-kumar-rai-23112000)

## 📌Show your support

Please ⭐️ this repository if this project helped you!

## 📌License

This project is [MIT](https://choosealicense.com/licenses/mit/) licensed.