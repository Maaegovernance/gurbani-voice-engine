"""Azure Speech backend — pa-IN-OjasNeural / pa-IN-VaaniNeural.

These are genuine Punjabi neural voices that read Gurmukhi script
directly; they are this project's reference benchmark for authentic
Punjabi sound, and the v1 speech route in Copilot's specification.

Credentials are NEVER hard-coded and NEVER committed. They are read,
in order, from:
  1. environment: AZURE_SPEECH_KEY + AZURE_SPEECH_REGION
  2. config file [azure] key / region (see config.example.toml)

If neither is present, synthesise_line raises MissingCredentialError
stating exactly what is needed — the engine stops cleanly at the
Azure call, by design. The free F0 tier (0.5M characters/month) is
more than sufficient; no paid usage is required for this project.

Known platform limit (Microsoft's own footnote): for pa-IN, phoneme
SSML, custom lexicon and visemes are NOT supported — see ssml.py.
"""
from __future__ import annotations

import os
import urllib.request
from pathlib import Path

from ..pronunciation import Line
from ..ssml import line_to_ssml
from .base import MissingCredentialError, SpeechBackend

OUTPUT_FORMAT = "riff-24khz-16bit-mono-pcm"   # WAV out

MISSING_MSG = (
    "Azure Speech credentials not found — the voice run cannot start.\n"
    "Needed (exactly two values, from your own Azure account):\n"
    "  1. an Azure Speech resource KEY, and\n"
    "  2. its REGION (e.g. uksouth, eastus, centralindia).\n"
    "Provide them either as environment variables\n"
    "  AZURE_SPEECH_KEY / AZURE_SPEECH_REGION\n"
    "or in config.toml under [azure] (copy config.example.toml).\n"
    "The free F0 tier (0.5M characters/month) is enough. "
    "No account or subscription is created by this engine."
)


class AzureBackend(SpeechBackend):
    name = "azure"
    punjabi_authentic = True

    def __init__(self, key: str | None = None, region: str | None = None,
                 voice: str = "pa-IN-OjasNeural", config: dict | None = None):
        cfg = (config or {}).get("azure", {})
        self.key = key or os.environ.get("AZURE_SPEECH_KEY") or cfg.get("key") or ""
        self.region = (region or os.environ.get("AZURE_SPEECH_REGION")
                       or cfg.get("region") or "")
        self.voice = voice or cfg.get("voice") or "pa-IN-OjasNeural"

    def _require_credentials(self) -> None:
        if not self.key or not self.region:
            raise MissingCredentialError(MISSING_MSG)

    def synthesise_line(self, line: Line, out_path: Path) -> Path:
        self._require_credentials()
        ssml = line_to_ssml(line, voice=self.voice)
        url = f"https://{self.region}.tts.speech.microsoft.com/cognitiveservices/v1"
        req = urllib.request.Request(
            url,
            data=ssml.encode("utf-8"),
            method="POST",
            headers={
                "Ocp-Apim-Subscription-Key": self.key,
                "Content-Type": "application/ssml+xml",
                "X-Microsoft-OutputFormat": OUTPUT_FORMAT,
                "User-Agent": "gurmukhi-engine/0.1",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            audio = resp.read()
        out_path = Path(out_path)
        out_path.write_bytes(audio)
        return out_path
