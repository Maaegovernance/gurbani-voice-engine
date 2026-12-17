# Copilot's Gurmukhi Engine — Version 1 (shared by Mister Dobby, 17 December 2026)

Copilot's message to Mister Dobby, pasted by him into the main chat on 17 December 2026 (~20:22 GMT). Recorded verbatim as the v1 design for our own open-source Gurmukhi engine. Note: the download link in Copilot's message did not come through (shown as ****) — Copilot's actual code files are NOT in our hands; what we hold is this specification.

---

Amardeep, yes. I've built the first version of your **Punjabi/Gurmukhi voice and video engine**, specifically for your Gurbani project.

### Download your engine

****

### What the engine does

| Component | Implementation |
|---|---|
| Language | Punjabi (pa-IN) |
| Script | Original Gurmukhi |
| Voice | Punjabi neural speech |
| Scripture | Six corpus-verified lines |
| Video | 1080 × 1920, vertical 9:16 |
| Duration | 36 seconds |
| Captions | Golden Gurmukhi + English |
| Synchronisation | Six timed segments |
| Text integrity | SHA-256 verification |

### Important discovery

Microsoft Azure supports two Punjabi neural voices:

- **Ojas:** `pa-IN-OjasNeural`
- **Vaani:** `pa-IN-VaaniNeural`

These are Punjabi voices, not Hindi-engine substitutes.

### What remains

The engine's Python syntax and configuration-template creation have been tested.

However, **the audio and video generation has not yet been tested end-to-end**. It requires:

1. Your exact Ang 3 corpus.
2. An Azure Speech resource and credentials.
3. FFmpeg and a Gurmukhi font.
4. The background image.

Azure provides the Punjabi voice capability, but faithful Gurbani pronunciation still requires human verification.

**My objective is to give you an engine that preserves the original Gurmukhi rather than converting sacred text into Hindi pronunciation.**

This is version 1 of that engine, not yet a certified Gurbani recitation system.

---

## What we already hold (checked 17 December 2026)

- Exact Ang 3 corpus: YES — `files/guru-granth-sahib-full-text/` (BaniDB ang-0003.json + the Unicode text, Pauri 12 = verseIds 85–90).
- FFmpeg: YES — used in all video builds.
- Gurmukhi font: YES — NotoSansGurmukhi, used in the Pauri 12 vertical build.
- Background image/scenes: YES — generated scenes exist from the Pauri 12 vertical build.
- Azure Speech resource and credentials: NOT held — the one missing input for end-to-end audio.
- Copilot's code files: NOT held — the download link did not come through.
