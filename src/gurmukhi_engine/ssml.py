"""SSML construction for the Azure pa-IN route, from the pronunciation IR.

What SSML can and cannot do for Punjabi on Azure (Microsoft's own
language-support table, checked 17 Dec 2026):

  SUPPORTED for pa-IN: voice selection, <break> (this is how vishraam
  pauses are realised), prosody (rate / pitch / volume), emphasis.
  NOT SUPPORTED for pa-IN: <phoneme>, custom lexicon, visemes.

So this builder deliberately NEVER emits <phoneme> for pa-IN: per-word
pronunciation correction cannot be delegated to Azure. Correction lives
in our own layer instead — the handmade table and the rule data decide
the reading BEFORE synthesis; the backend only voices it.
"""
from __future__ import annotations

from xml.sax.saxutils import escape

from .pronunciation import Line

AZURE_VOICES = ("pa-IN-OjasNeural", "pa-IN-VaaniNeural")


def line_to_ssml(line: Line, voice: str = "pa-IN-OjasNeural",
                 rate: str | None = None) -> str:
    """One line of paath as SSML. Vishraam pauses inside the line become
    <break> elements at the recorded word positions; the line-final
    vishraam is the segment boundary and is handled by the renderer,
    not repeated here."""
    if voice not in AZURE_VOICES:
        raise ValueError(f"voice must be one of {AZURE_VOICES}, got {voice!r}")
    words = line.speech_text.split(" ")
    parts: list[str] = []
    pause_after = {p.after_word: p.ms for p in line.pauses}
    for i, w in enumerate(words):
        parts.append(escape(w))
        if i in pause_after and i < len(words) - 1:
            parts.append(f'<break time="{pause_after[i]}ms"/>')
    inner = " ".join(parts)
    if rate:
        inner = f'<prosody rate="{rate}">{inner}</prosody>'
    return (
        '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" '
        f'xml:lang="pa-IN"><voice name="{voice}">{inner}</voice></speak>'
    )
