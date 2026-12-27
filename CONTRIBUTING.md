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
pip install -r requirements.txt pytest pytest-cov ruff
```

Optionally install the pre-commit hook to run Ruff before each commit:

```bash
pip install "pre-commit>=3,<5"
pre-commit install
```

Jarvis needs Python 3.10 or newer. You can try your changes without a microphone, in the terminal or in the window:

```bash
python Jarvis/jarvis.py --text
python Jarvis/jarvis.py --gui --text
```

Your settings and notes live in `~/.jarvis`. Set `JARVIS_HOME` to another folder to experiment without touching them.

## Project layout

| File | What's inside |
|---|---|
| [`Jarvis/jarvis.py`](Jarvis/jarvis.py) | The assistant: listening, command matching and every command |
| [`Jarvis/jarvis_strings.py`](Jarvis/jarvis_strings.py) | Everything Jarvis says, in English, French and Hindi |
| [`Jarvis/jarvis_gui.py`](Jarvis/jarvis_gui.py) | The `--gui` window |
| [`Jarvis/ai_services.py`](Jarvis/ai_services.py) | OpenAI-compatible AI API requests |
| [`Jarvis/google_services.py`](Jarvis/google_services.py) | Optional read-only Google Calendar and Gmail access |
| [`tests/`](tests) | Assistant and service tests (mocks avoid microphone, network, and Google credentials) |

## Adding a new command

1. Add a `cmd_<name>(self, query, rest)` method to the `Jarvis` class in `Jarvis/jarvis.py` and decorate it with
   `@command(en=[...], fr=[...], hi=[...])`, listing the trigger phrases for each language. `rest` is the text spoken
   after the trigger phrase. When several phrases match, the longest one wins.
2. Put anything Jarvis says in `STRINGS` in `Jarvis/jarvis_strings.py` (in all three languages) instead of
   hard-coding it, and add a `help_<name>` entry so the command is listed by "help".
3. Add a test case to [`tests/test_jarvis.py`](tests/test_jarvis.py) and update the feature table in the [README](README.md).

The [README](README.md#add-your-own-command) has a complete example.

## Before opening a pull request

```bash
ruff check .
pytest --cov=jarvis --cov=jarvis_gui --cov=ai_services --cov=google_services --cov-report=term-missing
```

- Keep pull requests focused on one change.
- Describe what you changed and how you tested it (the PR template will guide you).
- Never commit API keys, OAuth client/token files, personal files or your virtual environment.
- CI runs the lint and test suite for pull requests on Windows, macOS and Linux with Python 3.10 and 3.13.

## Releasing (maintainers)

1. Bump `version` in `pyproject.toml` and commit it to `main`.
2. Push a tag `vX.Y.Z` and publish a GitHub release from it, titled `Jarvis vX.Y.Z`.
3. The [release workflow](.github/workflows/release.yml) checks that the tag matches `pyproject.toml`, then attaches
   the wheel (`.whl`) and source archive (`.tar.gz`) to the release.
