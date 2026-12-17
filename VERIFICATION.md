# Verification pass — 17 December 2026

Muse's final verification of the v1 engine against Copilot's v1
specification (`copilot-v1-spec-2026-12-17.md`) and the Production
Standard (`copilot-production-standard-2026-12-17.md`), run before
the first public commit. Findings are stated exactly as found,
including the gaps.

## Test suite

- Before this pass: **12 passed, 0 failed** (`tests/test_corpus.py`,
  `tests/test_pronunciation.py`). A bare `pytest tests/` run was
  interrupted by a collection error: `tests/sttm_asr_test.py` is a
  standalone survey script (it imports numpy/torch at module level),
  not a unit test. Fixed in this pass by setting
  `python_files = ["test_*.py"]` in `pyproject.toml`; the script
  itself is unchanged and is still run manually, as `verify.py`
  documents.
- After this pass (with the Step-2 ear-verdict work): **26 passed,
  0 failed** — the original 12 plus 14 new tests in
  `tests/test_vyakaran.py` covering the approved mappings and the
  ear gate.

## Rendered Pauri 12 videos (ffprobe, this pass)

| Build | Exists | Size | Duration | File |
|---|---|---|---|---|
| silent | 1080×1920, H.264 | 36.000 s | 1,581,338 B | `examples/pauri12/silent/pauri12-vertical.mp4` |
| espeak | 1080×1920, H.264 | 36.000 s | 1,691,425 B | `examples/pauri12/espeak/pauri12-vertical.mp4` |
| indic  | 1080×1920, H.264 | 36.000 s | 1,712,155 B | `examples/pauri12/indic/pauri12-vertical.mp4` |

All three build records report `standard_met` all-true, and their
passage SHA-256 (`9f818f16…`) and corpus source SHA-256
(`da43d8f2…`) match `data/pauri12.json`.

## Copilot v1 spec — point by point

| Spec point | State |
|---|---|
| Language Punjabi (pa-IN) | ✓ backends address pa-IN voices/models |
| Script: original Gurmukhi | ✓ corpus-exact; nothing transliterated for display |
| Scripture: six corpus-verified lines | ✓ `data/pauri12.json` + SHA-256; corpus tests pass |
| Video 1080×1920 vertical 9:16 | ✓ all three renders probed |
| Duration 36 seconds | ✓ 36.000 s exactly, all three |
| Captions: golden Gurmukhi + English | ✓ `captions.py`, embedded by `render.py` |
| Synchronisation: six timed segments | ✓ fixed grid in `render.py`; build records per segment |
| Text integrity: SHA-256 verification | ✓ lines + source file, in every build record |
| Voice: Punjabi neural speech (Azure Ojas/Vaani) | ⚠ backend implemented (`backends/azure.py`, `ssml.py`); **not run end-to-end** — no Azure Speech credentials exist yet (sign-up pending with Mister Dobby). The local Indic neural backend *has* run end-to-end (the indic render above). The spec's own caveat — "audio and video generation has not yet been tested end-to-end" for the Azure route — still stands for Azure only. |
| Copilot's code files | ✗ never received (the download link in Copilot's message came through as `****`). This codebase is our own implementation of the specification, as the spec file itself records. |

## Production Standard — point by point

1. **Text** — Ang 3, Pauri 12, all six lines, letter-for-letter
   from the corpus, in order, nothing added or repeated. ✓
2. **Duration** — exactly 36 seconds. ✓
3. **Video** — vertical 9:16, 1080×1920. ✓
4. **Captions** — golden Gurmukhi, English beneath, synchronised,
   permanently embedded. ✓
5. **Visual** — morning light, banyan at a mustard field's edge,
   plain turbans, no symbol. ⚠ The engine takes the background as
   an input image (`examples/pauri12/background-frame.jpg`); the
   imagery itself is a property of that supplied frame, not
   something this code generates or checks.
6. **Voice** — original Gurmukhi pronunciation has priority;
   a Hindi-engine voice counts only as a temporary sample. ✓ by
   construction: the engine has **no Hindi backend at all**, and
   silent mode is a first-class output. The ear-approved
   pronunciation layer was added in this pass — see below.

## Gap found and closed in this pass

Before this pass, the engine's pronunciation IR still produced the
**uncorrected** readings (`gati`, `bahi`, `nāmu`, `manni/mani`
with the final -i sounded) and the backends received the raw
corpus text as TTS input. Mister Dobby's ear verdicts of
17 December 2026 existed only as a listening record
(`examples/listening-clips-2026-12-17/verdicts.md`). They are now
encoded as APPROVED data (`data/pronunciation-rules.approved.json`)
and applied by the Vyakaran pre-processor (`vyakaran.py`) with the
ear gate enforced in code; a gated end-to-end build was run and
meets the standard (36.00 s, 1080×1920, all segments fit, gate
record in the build record).

## Known open items (stated, not hidden)

- **Azure route untested end-to-end** — awaits an Azure Speech
  resource (free F0 tier) in Mister Dobby's own account.
- **Built-in vishraam constant**: `pronunciation.py` records
  ॥ = 700 ms in the general IR; the ear-approved layer uses the
  approved ~600 ms pooran-vishraam. The approved value governs
  gated builds; the built-in constant is unchanged.
- **Grok's phoneme table** remains DRAFT — UNVERIFIED, except the
  specific Pauri 12 points promoted by his ear into the approved
  file. The optional micro-pauses in Grok's audit (after ਕਹੈ,
  ਕਲਮ, ਕਾ) were **not** separately ear-approved and are **not**
  encoded anywhere.
- Nothing in this project has been published as a video anywhere;
  the renders in `examples/` are local example builds.
