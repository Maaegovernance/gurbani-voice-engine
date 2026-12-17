"""No-narration backend — a FIRST-CLASS output mode, not a failure.

Copilot's decision, adopted in the Production Standard (17 Dec 2026):

    "यदि Punjabi-compatible voice उपलब्ध नहीं है, तो गलत उच्चारण को
     अंतिम संस्करण में शामिल करने के बजाय authentic पाठ के साथ बिना
     narration वाला संस्करण बेहतर होगा।"
    If no Punjabi-compatible voice is available, a version WITHOUT
    narration, carrying the authentic text, is better than putting
    wrong pronunciation into the final version.

This backend therefore "synthesises" each line as silence of a fixed
reference duration. The renderer lays the captions on the standard
timing grid regardless of backend, so the no-narration video keeps
the exact 36-second structure, the corpus-exact golden Gurmukhi and
the English beneath it — the drishya complete, the paath honestly
absent until a worthy voice exists.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from ..pronunciation import Line
from .base import SpeechBackend

REFERENCE_LINE_SECONDS = 5.5   # <= smallest grid window; renderer pads to fit


class SilentBackend(SpeechBackend):
    name = "silent"
    punjabi_authentic = True   # silence never mispronounces

    def synthesise_line(self, line: Line, out_path: Path) -> Path:
        out_path = Path(out_path)
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
             "-i", "anullsrc=r=24000:cl=mono",
             "-t", str(REFERENCE_LINE_SECONDS), str(out_path)],
            check=True, capture_output=True)
        return out_path
