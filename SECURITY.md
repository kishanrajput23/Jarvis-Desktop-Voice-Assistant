# Security Policy

## Supported versions

Only the latest version on the `main` branch receives fixes.

## Reporting a vulnerability

Please **do not** open a public issue for security problems.

Instead, report them privately using GitHub's [private vulnerability reporting](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/security/advisories/new). Include a description of the issue, the steps to reproduce it and its possible impact.

You can expect an initial response within a week.

## Keeping your data safe

- Jarvis stores your settings and notes in `~/.jarvis` (or the folder in `$JARVIS_HOME`) on your own computer.
- AI API keys are read from the `JARVIS_AI_API_KEY` or `OPENAI_API_KEY` environment variable and are never saved to
  `config.json`. Don't paste keys into issues, pull requests or screenshots.
- The optional Google integration stores OAuth access and refresh tokens in `~/.jarvis` (or `$JARVIS_HOME`). Gmail
  consent uses Google's broad read-only `gmail.readonly` scope, although Jarvis requests sender and subject
  metadata only. Treat the token files and downloaded OAuth client file as secrets; never commit or share them.
- App commands in `config.json` are run by your system shell, so only add commands you trust there.
- Download the Windows and macOS installers only from this repository's
  [Releases page](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/releases). They are built by the
  public [release workflow](.github/workflows/release.yml) but are not code-signed yet, so your system will warn you
  before the first launch.
