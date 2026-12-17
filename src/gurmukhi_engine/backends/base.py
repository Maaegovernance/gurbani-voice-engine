"""Speech backend interface.

A backend turns one IR line (pronunciation.py) into one audio file.
Backends are interchangeable ON PURPOSE: the engine's text and
pronunciation work is ours; a backend is only a voice. If a backend
cannot pronounce Gurmukhi as the IR requires, the correct behaviour
is to refuse — the renderer then falls back to the no-narration mode
rather than ship wrong pronunciation (Production Standard, 17 Dec 2026).
"""
from __future__ import annotations

from pathlib import Path

from ..pronunciation import Line


class MissingCredentialError(RuntimeError):
    """Raised when a backend's credential input is absent. The message
    must state exactly what is needed and where to put it."""


class BackendUnavailableError(RuntimeError):
    """Raised when a backend cannot run here (missing binary/model)."""


class SpeechBackend:
    name = "base"
    #: True if this backend produces genuine Punjabi pronunciation
    #: from Gurmukhi. The Hindi-engine pipeline of the old videos would
    #: be False — such a backend may only ever make TEMPORARY samples.
    punjabi_authentic: bool = False

    def synthesise_line(self, line: Line, out_path: Path) -> Path:
        raise NotImplementedError
