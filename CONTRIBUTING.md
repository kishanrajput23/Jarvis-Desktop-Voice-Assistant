# Contributing to Jarvis

Thanks for your interest in improving Jarvis! This project is popular with beginners, so small, focused contributions are very welcome.

## Before you start

- **Bugs:** open an issue using the *Bug report* template and include your OS, Python version and the full error message.
- **New features or big changes:** open an issue using the *Feature request* template first, so we can discuss it before you spend time coding.
- **Questions or help running the project:** check the [Troubleshooting](docs/GUIDE.md#troubleshooting) section of the User Guide first.

Please don't open issues or PRs that are unrelated to this project (for example, your own college project or test PRs). They will be closed.

## Development setup

```bash
git clone https://github.com/<your-username>/Jarvis-Desktop-Voice-Assistant.git
cd Jarvis-Desktop-Voice-Assistant
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt pytest pytest-cov ruff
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
| [`Jarvis/jarvis_app.py`](Jarvis/jarvis_app.py) | Desktop app entry point: opens the window by default |
| [`Jarvis/ai_services.py`](Jarvis/ai_services.py) | OpenAI-compatible AI API requests |
| [`Jarvis/google_services.py`](Jarvis/google_services.py) | Optional read-only Google Calendar and Gmail access |
| [`packaging/`](packaging) | PyInstaller and Inno Setup recipes for the Windows and macOS installers |
| [`tests/`](tests) | Assistant and service tests (mocks avoid microphone, network, and Google credentials) |

## Adding a new command

1. Add a `cmd_<name>(self, query, rest)` method to the `Jarvis` class in `Jarvis/jarvis.py` and decorate it with
   `@command(en=[...], fr=[...], hi=[...])`, listing the trigger phrases for each language. `rest` is the text spoken
   after the trigger phrase. When several phrases match, the longest one wins.
2. Put anything Jarvis says in `STRINGS` in `Jarvis/jarvis_strings.py` (in all three languages) instead of
   hard-coding it, and add a `help_<name>` entry so the command is listed by "help".
3. Add a test case to [`tests/test_jarvis.py`](tests/test_jarvis.py) and add the command to the [User Guide](docs/GUIDE.md#commands).

The [User Guide](docs/GUIDE.md#add-your-own-command) has a complete example.

## Before opening a pull request

```bash
ruff check .
pytest --cov=jarvis --cov=jarvis_gui --cov=jarvis_app --cov=ai_services --cov=google_services --cov-report=term-missing
```

- Keep pull requests focused on one change.
- Describe what you changed and how you tested it (the PR template will guide you).
- Never commit API keys, OAuth client/token files, personal files or your virtual environment.
- CI runs the lint and test suite for pull requests on Windows, macOS and Linux with Python 3.10 and 3.13.

## Releasing (maintainers)

1. Bump `version` in `pyproject.toml` and commit it to `main`.
2. Push a tag `vX.Y.Z` and publish a GitHub release from it, titled `Jarvis vX.Y.Z`.
3. The [release workflow](.github/workflows/release.yml) checks that the tag matches `pyproject.toml`, then attaches
   the wheel (`.whl`), the source archive (`.tar.gz`), the Windows installer (`Jarvis-Setup-vX.Y.Z.exe`) and the
   macOS disk image (`Jarvis-vX.Y.Z-macOS.dmg`) to the release.

To test-build the installers without releasing, open **Actions → Release package → Run workflow**; the files are
saved as workflow artifacts. To build the app on your own computer:

```bash
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm packaging/jarvis.spec   # creates dist/Jarvis (Windows) or dist/Jarvis.app (macOS)
```

On Windows, [Inno Setup](https://jrsoftware.org/isinfo.php) then turns it into an installer:
`ISCC /DAppVersion=X.Y.Z packaging\windows\jarvis.iss`.
