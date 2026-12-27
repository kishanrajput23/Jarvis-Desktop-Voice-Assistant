# 📌Introduction

<img src="images/Cover_pic.jpg" alt="">

- A virtual assistant, also called an AI assistant or digital assistant, is an application that understands natural language voice commands and completes tasks for the user. The whole idea is to make life easier by automating things with just your voice. When the project starts, it greets the user based on the time of day. After that it listens to your voice commands and carries them out.

- It is implemented in **Python**, which makes implementation easy: there is a module for almost every kind of task. The code is kept small and readable so that beginners can understand and extend it.

# 📌Modules/Libraries Used

### 🔸Pyttsx3
- A python library that will help us to convert text to speech. In short, it is a text-to-speech library.
- It works offline and uses the voices installed on your operating system.

### 🔸Datetime
- To provide current or live time to Assistant.
- Used for greeting user according to time.

### 🔸Speech Recognition
- Library for performing speech recognition, with support for several engines and APIs, online and offline.
- Used for taking input from microphone as a source to perform tasks.

### 🔸Requests
- A simple library for talking to web APIs.
- Used to fetch Wikipedia summaries, the weather from Open-Meteo and answers from AI models.

### 🔸Web Browser
- The web browser module provides a high-level interface to allow displaying Web-based documents to users
- Under most circumstances, simply calling the open() function from this module will do the right thing.

### 🔸OS
- The OS module in Python provides functions for interacting with the operating system.
- This module provides a portable way of using operating system-dependent functionality.

### 🔸Random
- We can generate random numbers in Python by using random module.
- These are pseudo-random number as the sequence of number generated depends on the seed.

### 🔸PyAutoGui
- Pyautogui is a library that allows you to control the mouse and keyboard to do various things.
- In this project we use this library for taking screenshots of the screen and for the volume keys on Windows.

### 🔸Psutil
- A library for reading information about the computer: CPU, memory, battery and more.
- Used when you ask Jarvis about the battery or the system status.

### 🔸Pyjokes
- A library of one-line programming jokes.
- Used when you ask Jarvis to tell you a joke.

### 🔸Google API client and Google Auth (optional)
- Used for read-only Calendar and Gmail access after OAuth setup and user confirmation.
- Gmail readout fetches unread message sender and subject metadata only.

### 🔸Tkinter
- Python's built-in library for making windows with buttons and text boxes.
- Used for the graphical window you get with `--gui`.

### 🔸openWakeWord and Vosk (optional)
- openWakeWord listens for "Hey Jarvis" entirely on your computer.
- Vosk turns speech into text without an internet connection.

# 📌Features 

The screenshots below show selected features in the Jarvis window (`python Jarvis/jarvis.py --gui`). The commands described also work by voice and in the terminal unless noted.

### 👉 1. Greet the user

Jarvis greets you by name, based on the time of day.

<img src="images/greet.png" alt="Jarvis greeting the user" width="420">

### 👉 2. Tell current time & date

<img src="images/time-date.png" alt="Jarvis telling the time and date" width="420">

### 👉 3. Search something on Wikipedia

<img src="images/wikipedia.png" alt="Jarvis reading a Wikipedia summary about Alan Turing" width="420">

### 👉 4. Tell the weather

<img src="images/weather.png" alt="Jarvis telling the weather in London" width="420">

### 👉 5. Open any website or app

<img src="images/open.png" alt="Jarvis opening YouTube, github.com and the Calculator" width="420">

### 👉 6. Play Music

Plays a random song from your Music folder, or one whose name matches what you said.

<img src="images/music.png" alt="Jarvis playing a song" width="420">

### 👉 7. Search anything on Google

<img src="images/google-search.png" alt="Jarvis searching Google" width="420">

### 👉 8. Remember important notes ("remember that..." / "read my notes" / "forget everything")

<img src="images/notes.png" alt="Jarvis remembering two notes and reading them back" width="420">

### 👉 9. Timers, reminders and alarms

Jarvis speaks up when they're due. Say "cancel all timers" to cancel them.

<img src="images/timers.png" alt="Jarvis setting a timer, a reminder and an alarm" width="420">

### 👉 10. Maths and system information

<img src="images/maths-system.png" alt="Jarvis doing maths and reporting battery, CPU and memory" width="420">

### 👉 11. Take screenshots (saved with a timestamped filename in your Pictures folder)

<img src="images/screenshot.png" alt="Jarvis taking a screenshot" width="420">

### 👉 12. Speak your language

Jarvis understands and speaks English, French (`--lang fr`) and Hindi (`--lang hi`).

<img src="images/hindi.png" alt="Jarvis answering weather, time and maths questions in Hindi" width="420">

### 👉 13. Finally make Assistant offline

<img src="images/offline.png" alt="Jarvis going offline" width="420">

### 👉 14. And much more

- **Volume:** "Volume up", "Volume down", "Mute"
- **Personal touch:** "Call me Tony", "Change your name"
- **AI answers:** with `--ai`, anything else is answered by an AI model
- **AI-selected routines:** AI can choose only a configured read-only routine; Jarvis validates it and asks before running it
- **Google Calendar and Gmail:** optional OAuth; after confirmation, reads the next five events or unread senders and subjects
- **WhatsApp and Telegram:** opens a message draft after confirmation; you review and send it yourself
- **Custom routines:** run up to five configured read-only steps after confirmation; shell commands and arbitrary plugins are not allowed
- **Hands-free:** with `--wake-word`, Jarvis waits for "Hey Jarvis" in the terminal or GUI; Ctrl+Space starts push-to-talk and Escape or Stop interrupts speech in the window
- **No internet needed for speech:** with `--offline`, speech is recognised on your computer
- **Jokes, shutdown and restart** (after asking for confirmation)

Say "help" to hear the full list.

# 📌WHY TO USE JARVIS?

1. It gives you your own personal desktop voice assistant.

2. It is easy to install and use.

3. It accepts input through voice, through the keyboard with `--text` mode, or through its window with `--gui`.

4. It is small and easy to extend, which makes it a great first Python project.

# 📌Advantages / Disadvantages 

|  **S.No.**  |  **Advantages**  | **Disadvantages**  |
|:-----------:|:----------------:|:------------------:|
|  **1.**  |  Free and open source |  Google speech recognition needs the internet (use `--offline` to avoid it)  |
|  **2.**  |  Easy to use |  Understands a fixed set of commands (unless AI answers are turned on)  |
|  **3.**  |  Easy to add custom commands  |  Supports three languages: English, French and Hindi  |
|  **4.**  |  Helpful for people with disabilities  |  Struggles in noisy environments  |
|  **5.**  |  Works on Windows, macOS and Linux  |  Designed for one user at a time  |

# 📌Conclusion

- Through this voice assistant, we have automated various everyday tasks such as searching the web, checking the weather, setting reminders, opening websites and apps, playing music, taking notes and taking screenshots, each with a single voice command.

- The wake word, offline speech recognition, AI answers and the graphical window that were once ideas for the future are now built in. Have an idea for what's next? [Open an issue](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/issues) — contributions are welcome!
