"""The verification loop — no render is 'authentic' because we say so.

Two independent checks, both required before a voice may be called
authentic (and even then, Mister Dobby's ear is the final judge):

1. ASR round-trip: transcribe the produced audio with a Punjabi
   speech recogniser and compare word by word against the corpus
   speech text. A recogniser is an imperfect witness — its
   disagreements are flagged for listening, not treated as proof
   either way.

   WITNESS CHOICE (test evidence, survey.md section 7): Whisper
   (small) proved NOT competent for Punjabi in our tests — it
   transcribed genuine Azure Punjabi and our Punjabi renders into
   the wrong scripts and, in one case, pure gibberish. The engine's
   adopted witness is therefore the Gurbani-specific Conformer ASR
   (Gurbani-AI-sevadaar/sttm-asr-conformer-v5, Apache-2.0), run via
   tests/sttm_asr_test.py; it was trained on kirtan, sehaj path and
   nitnem and outputs Gurmukhi directly. The faster-whisper helper
   below is retained for rough cross-checks only.
2. The ear checklist: a per-line sheet for human verification —
   corpus text, the engine's phonetic reading, and the specific
   features to listen for (tippi/bindi nasalisation, addak doubling,
   retroflex consonants, final aunkar sounded).
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .pronunciation import Line

_PUNCT = re.compile(r"[॥।॥,.;:!?\"'’‘“”\-—()\[\]]")


def normalise(text: str) -> list[str]:
    return _PUNCT.sub(" ", text).split()


def word_match(expected: list[str], heard: list[str]) -> float:
    """Crude word-level agreement: fraction of expected words that the
    recogniser also produced (multiset intersection)."""
    from collections import Counter
    e, h = Counter(expected), Counter(heard)
    if not e:
        return 1.0
    return sum((e & h).values()) / sum(e.values())


@dataclass
class AsrResult:
    transcript: str
    match: float


def transcribe(audio_path, model_size: str = "small") -> str:
    """Whisper transcription in Punjabi. Requires the optional
    'verify' extra (faster-whisper). Raises RuntimeError if absent."""
    try:
        from faster_whisper import WhisperModel
    except Exception as e:
        raise RuntimeError(
            "ASR verification needs faster-whisper: "
            "pip install 'gurmukhi-engine[verify]'") from e
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _info = model.transcribe(str(audio_path), language="pa",
                                       beam_size=5)
    return "".join(s.text for s in segments).strip()


def verify_audio(audio_path, ir_lines: list[Line],
                 model_size: str = "small") -> AsrResult:
    heard = transcribe(audio_path, model_size=model_size)
    expected = normalise(" ".join(l.speech_text for l in ir_lines))
    return AsrResult(transcript=heard,
                     match=word_match(expected, normalise(heard)))


def ear_checklist(ir_lines: list[Line]) -> str:
    """The human checklist, one block per line."""
    out = ["# Ear checklist — listen line by line", ""]
    for i, l in enumerate(ir_lines, 1):
        feats = []
        for w in l.words:
            for s in w.syllables:
                if s.nasal:
                    feats.append(f"{w.gurmukhi}: nasalisation (tippi/bindi)")
                if s.geminate:
                    feats.append(f"{w.gurmukhi}: addak doubling")
                if s.tone:
                    feats.append(f"{w.gurmukhi}: {s.tone} tone")
        out.append(f"## Line {i}")
        out.append(f"- Corpus: {l.display_text}")
        out.append(f"- Engine reading: {l.phonetic}")
        out.append(f"- IPA: {l.ipa}")
        for f in dict.fromkeys(feats):
            out.append(f"- Listen for: {f}")
        out.append("- [ ] pronunciation accepted")
        out.append("")
    return "\n".join(out)
