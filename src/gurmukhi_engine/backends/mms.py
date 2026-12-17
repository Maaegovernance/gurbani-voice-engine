"""Meta MMS-TTS Punjabi backend — local neural candidate (optional).

facebook/mms-tts-pan is a VITS model for Punjabi in Gurmukhi script
(pan_Guru), trained on Punjabi speech — on paper the strongest fully
local neural route. Optional dependency set: `pip install
gurmukhi-engine[mms]`.

LICENCE WARNING: MMS model weights are released under CC-BY-NC-4.0
(non-commercial). They are therefore NOT bundled with this MIT-licensed
engine and must never be redistributed with it; a user who downloads
them does so under Meta's licence. This is recorded in NOTICE.md.

Status: see survey.md §6 for the local test evidence.
"""
from __future__ import annotations

from pathlib import Path

from ..pronunciation import Line
from .base import BackendUnavailableError, SpeechBackend

MODEL_ID = "facebook/mms-tts-pan"


class MmsBackend(SpeechBackend):
    name = "mms"
    punjabi_authentic = True

    def __init__(self):
        try:
            import torch  # noqa: F401
            from transformers import AutoTokenizer, VitsModel  # noqa: F401
        except Exception as e:  # pragma: no cover
            raise BackendUnavailableError(
                "MMS backend needs the optional dependencies: "
                "pip install 'gurmukhi-engine[mms]' "
                f"(import failed: {e})")
        self._model = None
        self._tokenizer = None

    def _load(self):
        if self._model is None:
            from transformers import AutoTokenizer, VitsModel
            self._tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
            self._model = VitsModel.from_pretrained(MODEL_ID)
            self._model.eval()

    def synthesise_line(self, line: Line, out_path: Path) -> Path:
        import soundfile as sf
        import torch

        self._load()
        inputs = self._tokenizer(line.speech_text, return_tensors="pt")
        with torch.no_grad():
            out = self._model(**inputs).waveform
        out_path = Path(out_path)
        sf.write(str(out_path), out.numpy().squeeze(),
                 samplerate=self._model.config.sampling_rate)
        return out_path
