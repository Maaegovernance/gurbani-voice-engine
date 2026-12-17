"""Speech backends. The engine's text and pronunciation are ours;
a backend is only a voice, and it is pluggable."""
from .base import (BackendUnavailableError, MissingCredentialError,
                   SpeechBackend)

__all__ = ["SpeechBackend", "MissingCredentialError", "BackendUnavailableError"]


def get_backend(name: str, config: dict | None = None) -> SpeechBackend:
    if name == "azure":
        from .azure import AzureBackend
        return AzureBackend(config=config)
    if name == "indic":
        from .indic import IndicBackend
        return IndicBackend(config=config)
    if name == "espeak":
        from .espeak import EspeakBackend
        return EspeakBackend()
    if name == "silent":
        from .silent import SilentBackend
        return SilentBackend()
    if name == "mms":
        from .mms import MmsBackend
        return MmsBackend()
    raise ValueError(f"unknown backend: {name!r} (azure | indic | espeak | silent | mms)")
