# NOTICE — what this licence does and does not cover

## The bani is not ours

The text of Shri Guru Granth Sahib Ji is sacred bani. It is **not**
covered by this project's MIT licence, and no contributor claims any
right over it. The engine treats the corpus text as inviolable:
letter-for-letter, verified by SHA-256, never respelled, abridged or
"improved". The governing principle of the project:

> गुरबाणी की शुद्धता तकनीकी सुविधा के लिए नहीं बदली जाएगी
> The purity of Gurbani will not be changed for technical convenience.

## Corpus sources

The reference corpus used in development is held separately from
this repository (it is not redistributed here): Unicode Gurmukhi text
via the BaniDB API (api.banidb.com), cross-checked against the
ShabadOS database. English caption translations for Pauri 12 are
BaniDB's published translation, used with attribution.

## Third-party components and their licences

| Component | Role | Licence |
|---|---|---|
| eSpeak NG | `espeak` backend (external binary, invoked, never linked) | GPL-3.0 |
| Indic Tiny TTS — Punjabi (sulabhkatiyar) | `indic` backend model (downloaded at runtime, not bundled) | weights CC-BY-4.0 (credit the model + AI4Bharat Rasa data); code MIT; vocoder (Vocos) MIT; romanised-input tables CC BY-SA 4.0 (opt-in, off by default) |
| MMS-TTS Punjabi (facebook/mms-tts-pan) | `mms` backend model (downloaded at runtime, never bundled) | CC-BY-NC-4.0 — non-commercial only |
| Azure Speech pa-IN voices | `azure` backend (external service) | Microsoft terms; proprietary |
| Noto Sans Gurmukhi / DejaVu Sans fonts | caption rendering | OFL / DejaVu licence |
| Whisper (faster-whisper) | optional ASR verification | MIT (code) / model weights per OpenAI |

No third-party weights are redistributed in this repository.
