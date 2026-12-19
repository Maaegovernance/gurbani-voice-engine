# examples/pauri13 — Japji Sahib Pauri 13 (Ang 3) — pronunciation DRAFT

Built 19 December 2026 with the same pipeline as `examples/pauri12/`
(`--passage pauri13`). The text is corpus-exact (`data/pauri13.json`,
SHA-256 `9a375f21…`). **No Pauri 13 pronunciation is ear-approved.**

- `background-frame.jpg` — the same standard background as Pauri 12.
- `silent/` — the reference render: built with `--approved-rules`,
  so the ear gate ran; the passage-level gate held all six lines
  silent (see `ear_gate` in `silent/build-record.json`). 36.000 s,
  1080×1920, golden Gurmukhi + English captions.
- `espeak/` — ungated eSpeak NG temporary-sample render of the
  built-in readings, with the six `audio/lineNN.wav` lines, mirroring
  `examples/pauri12/espeak`. DRAFT pronunciation, for ear review only.
- `pronunciation-ir.pauri13.json` — pronunciation IR from
  `pronunciation.py` + `vyakaran.py` (built-in rules).
- `ear-checklist.md` — line-by-line checklist for Mister Dobby's ear
  (`verify.py`).

Not run on this box: `indic` (torch / model not installed), `azure`
(no credentials), `mms`. Nothing was faked in their place.

## Decisions of 19 December 2026 (Amardeep Singh)

- **Passage-scoped ear approval.** Pauri 12 approval does NOT carry
  over to Pauri 13, including line 5 (letter-identical to Pauri 12
  line 5) and line 6 (same words, different verse marker). Each
  passage needs its own ear approval. Every Pauri 13 line stays
  silent and unapproved until Amardeep ear-approves Pauri 13 itself.
- **Traditional register (DRAFT).** His traditional rules of
  19 December 2026
  (`data/pronunciation-traditional-amardeep-draft-2026-12-19.json`)
  are the authoritative DRAFT input for the pronunciation IR.

## corpus-rebuild note (source hash discrepancy)

The build records here carry `source_sha256`
`d8b070a049c2b01cd05410900b9d6149e6c0676b6186bebab9a90a8d8fa6a8b9`,
while the Pauri 12 records carry
`da43d8f276aadd65f0f013e7b44ab475f6af9a80990a6431ff9b160c60bd057e`.
The original held corpus folder was not on the build machine, so the
corpus was rebuilt from the BaniDB API (all 1430 angs). The Pauri 12
lines re-extract identically, and the six Pauri 13 lines agree with
ShabadOS 4.8.7 (ignoring its vishraam punctuation). The passage
SHA-256 is over the extracted lines. See `corpus_note` in each
build record. Flagged for transparency.
