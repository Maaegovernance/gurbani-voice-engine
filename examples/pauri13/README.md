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
