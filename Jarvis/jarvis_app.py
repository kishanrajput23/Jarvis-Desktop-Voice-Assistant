"""Entry point for the desktop app and installers: opens the Jarvis window unless told otherwise.

Run with:  python jarvis_app.py   (any jarvis.py option works too, e.g. --lang fr or --text)
"""

import os
import sys

import jarvis


def main(argv=None) -> int:
    # Windowed apps (the installers, or pythonw) have no console, so printing would fail without somewhere to go.
    for stream in ("stdout", "stderr"):
        if getattr(sys, stream) is None:
            setattr(sys, stream, open(os.devnull, "w", encoding="utf-8"))
    args = list(sys.argv[1:] if argv is None else argv)
    if "--gui" not in args:
        args.insert(0, "--gui")
    return jarvis.main(args)


if __name__ == "__main__":
    sys.exit(main())
