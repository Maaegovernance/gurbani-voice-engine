"""eSpeak NG backend — local, offline, genuine Punjabi PHONETICS.

eSpeak NG ships a dedicated Punjabi voice (`pa`) that reads Gurmukhi
script directly, with Punjabi phonology (retroflex consonants, tippi/
bindi nasalisation). Verified locally 17 Dec 2026 — see survey.md §5
and tests/espeak-pa-phonemes.txt.

Its timbre is formant/robotic: phonetically Punjabi, not a natural
human voice, and not sung. It is the engine's offline fallback and
pronunciation-reference render — a temporary-sample voice, never a
final-version voice (Production Standard point 6).

Licence note: eSpeak NG is GPL-3.0. This engine does not link or
bundle it; it invokes the user's installed binary as a subprocess.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from ..pronunciation import Line
from .base import BackendUnavailableError, SpeechBackend


class EspeakBackend(SpeechBackend):
    name = "espeak"
    punjabi_authentic = True   # phonetics yes; timbre robotic — see docstring

    def __init__(self, voice: str = "pa", speed: int | None = None):
        self.voice = voice
        self.speed = speed
        if shutil.which("espeak-ng") is None:
            raise BackendUnavailableError(
                "espeak-ng binary not found. Install it (e.g. "
                "'sudo apt install espeak-ng') or choose another backend.")

    def synthesise_line(self, line: Line, out_path: Path) -> Path:
        out_path = Path(out_path)
        cmd = ["espeak-ng", "-v", self.voice, "-w", str(out_path)]
        if self.speed:
            cmd += ["-s", str(self.speed)]
        cmd.append(line.speech_text)
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or not out_path.exists():
            raise BackendUnavailableError(f"espeak-ng failed: {r.stderr.strip()}")
        return out_path
