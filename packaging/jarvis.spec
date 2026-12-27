# PyInstaller recipe for the Windows and macOS desktop apps. Build from the repository root with:
#     pyinstaller --noconfirm packaging/jarvis.spec
# It produces dist/Jarvis/ (Windows) or dist/Jarvis.app (macOS). See CONTRIBUTING.md for the installers.
import sys
import tomllib
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files

ROOT = Path(SPECPATH).parent  # noqa: F821 - SPECPATH is provided by PyInstaller
SOURCE = ROOT / "Jarvis"
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]

if sys.platform == "win32":
    speech_driver = "pyttsx3.drivers.sapi5"
elif sys.platform == "darwin":
    speech_driver = "pyttsx3.drivers.nsss"
else:
    speech_driver = "pyttsx3.drivers.espeak"

a = Analysis(  # noqa: F821 - Analysis, PYZ, EXE, COLLECT and BUNDLE are provided by PyInstaller
    [str(SOURCE / "jarvis_app.py")],
    pathex=[str(SOURCE)],
    # pyttsx3 picks its voice driver by name at runtime, so PyInstaller can't see it.
    hiddenimports=["jarvis_gui", "pyttsx3.drivers", speech_driver],
    # SpeechRecognition ships the FLAC encoder it needs to send audio to Google.
    datas=collect_data_files("speech_recognition"),
    excludes=["pytest", "ruff"],
)
pyz = PYZ(a.pure)  # noqa: F821
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="Jarvis", console=False)  # noqa: F821
coll = COLLECT(exe, a.binaries, a.datas, name="Jarvis")  # noqa: F821

if sys.platform == "darwin":
    app = BUNDLE(  # noqa: F821
        coll,
        name="Jarvis.app",
        bundle_identifier="io.github.kishanrajput23.jarvis",
        version=VERSION,
        info_plist={
            "CFBundleShortVersionString": VERSION,
            "NSHighResolutionCapable": True,
            "NSMicrophoneUsageDescription": "Jarvis listens to your voice commands.",
            "NSAppleEventsUsageDescription": "Jarvis controls music playback and the volume when you ask it to.",
        },
    )
