# Contributing to Jarvis

Thanks for your interest in improving Jarvis! This project is popular with beginners, so small, focused contributions are very welcome.

## Before you start

- **Bugs:** open an issue using the *Bug report* template and include your OS, Python version and the full error message.
- **New features or big changes:** open an issue using the *Feature request* template first, so we can discuss it before you spend time coding.
- **Questions or help running the project:** check the [Troubleshooting](README.md#troubleshooting) section first.

Please don't open issues or PRs that are unrelated to this project (for example, your own college project or test PRs). They will be closed.

## Development setup

```bash
git clone https://github.com/<your-username>/Jarvis-Desktop-Voice-Assistant.git
cd Jarvis-Desktop-Voice-Assistant
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt pytest ruff
```

You can try your changes without a microphone:

```bash
python Jarvis/jarvis.py --text
```

## Adding a new command

All the code lives in [`Jarvis/jarvis.py`](Jarvis/jarvis.py).

1. Add an entry to the `COMMANDS` list with the trigger phrases for each language (`en` and `fr`).
   Commands are checked from top to bottom, so put more specific phrases above generic ones.
2. Add a `cmd_<name>(self, query, rest)` method to the `Jarvis` class. `rest` is the text spoken after the trigger phrase.
3. Put anything Jarvis says in the `STRINGS` dictionary (in both languages) instead of hard-coding it.
4. Add a test case to [`tests/test_jarvis.py`](tests/test_jarvis.py) and update the feature table in the [README](README.md).

## Before opening a pull request

```bash
ruff check .
pytest
```

- Keep pull requests focused on one change.
- Describe what you changed and how you tested it (the PR template will guide you).
- Never commit API keys, personal files or your virtual environment.
