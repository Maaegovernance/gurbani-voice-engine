"""Indic Tiny TTS — Punjabi (sulabhkatiyar/indic-tiny-tts-punjabi).

OUR local neural voice: a tiny (22.5M parameter) Matcha-TTS model
that reads Gurmukhi script directly, with a female and a male voice
(the AI4Bharat Rasa speakers). CPU-only is fine; it is fast.

Licences (recorded in survey.md §7): model weights CC-BY-4.0 (credit
the model and the Rasa dataset), package code MIT, vocoder (Vocos)
MIT. The weights are downloaded at runtime from Hugging Face and are
NOT bundled with this engine.

Measured by its author with an independent recogniser (IndicConformer):
2.13% character error on FLORES-200 Punjabi sentences — the best of
the open Punjabi models tested there, ahead of MMS-TTS. Our own
recogniser comparison is in tests/ and survey.md §7.

The model reads characters, not phonemes, so the engine feeds it the
corpus speech text (verse marker stripped by the pronunciation
layer). Its own author notes some sounds can be held a little long;
the ear checklist still applies.
"""
from __future__ import annotations

import sys
from pathlib import Path

from ..pronunciation import Line
from .base import BackendUnavailableError, SpeechBackend

REPO = "sulabhkatiyar/indic-tiny-tts-punjabi"


class IndicBackend(SpeechBackend):
    name = "indic"
    punjabi_authentic = True   # genuine Punjabi model, reads Gurmukhi

    def __init__(self, config: dict | None = None):
        cfg = (config or {}).get("indic", {}) or {}
        self.voice = cfg.get("voice", "female")
        if self.voice not in ("female", "male"):
            raise BackendUnavailableError(
                f"indic voice must be 'female' or 'male', got {self.voice!r}")
        self._tts = None

    def _load(self):
        if self._tts is not None:
            return self._tts
        try:
            from huggingface_hub import snapshot_download
        except Exception as e:
            raise BackendUnavailableError(
                "The indic backend needs torch + huggingface_hub: "
                "pip install 'gurmukhi-engine[indic]'") from e
        path = snapshot_download(REPO, ignore_patterns=["onnx/*"])
        if path not in sys.path:
            sys.path.insert(0, path)
        try:
            from indic_tiny_tts import TinyTTS
        except Exception as e:
            raise BackendUnavailableError(
                f"indic_tiny_tts package failed to load: {e}") from e
        self._tts = TinyTTS.from_pretrained(REPO, device="cpu")
        return self._tts

    def synthesise_line(self, line: Line, out_path: Path) -> Path:
        import numpy as np
        import soundfile as sf

        tts = self._load()
        wav = tts.synthesize(line.speech_text, voice=self.voice, seed=0)
        sf.write(str(out_path), np.asarray(wav, dtype=np.float32), 24000)
        return out_path
