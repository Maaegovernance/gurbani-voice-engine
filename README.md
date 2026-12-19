# Gurmukhi Engine

An open-source engine that turns corpus-exact Gurbani into vertical
video whose **sound** is as faithful as its **text**.

> **गुरबाणी की शुद्धता तकनीकी सुविधा के लिए नहीं बदली जाएगी**
> *The purity of Gurbani will not be changed for technical convenience.*

Two things are judged separately, always:

- **Drishya** — the on-screen Gurbani: taken from the corpus
  letter-for-letter, proved with SHA-256, never respelled.
- **Paath** — the recited sound: the engine's whole job. The voice
  must give priority to the original Gurmukhi pronunciation. A voice
  that reads Gurmukhi through another language's phonetics is a
  defect, not a shortcut.

If no Punjabi-compatible voice is available, the engine renders the
authentic-text version **without narration** rather than ship wrong
pronunciation (see the `silent` backend). That mode is a first-class
output, not an error.

Full design: [design.md](design.md). Engine survey and benchmark
evidence: [survey.md](survey.md).

## v1 scope

The v1 reference passage is Japji Sahib **Pauri 12 (Ang 3)** — six
lines — rendered to the binding Production Standard: exactly 36
seconds, 1080×1920 vertical, golden Gurmukhi + English captions
synchronised and embedded, six timed segments, SHA-256 text
integrity in every build record.

The Pauri 12 **pronunciation standard is ear-approved**: on
17 December 2026 Mister Dobby judged the corrected render line by
line (ਬਹਿ = "beh"; silenced grammatical finals; the light *man* as
the standing default; the glides uncorrected; ॥੧੨॥ never spoken)
and approved it. Those verdicts are engine truth, held as data in
`data/pronunciation-rules.approved.json` and enforced by the ear
gate in `vyakaran.py`: a line with no ear-approved pass is rendered
in silent mode, never guessed at. Every other pronunciation rule
in the project remains draft or built-in — see *Data status* below.

The next reference passage, Japji Sahib **Pauri 13 (Ang 3)** — six
lines, BaniDB verseIds 91–96 — was added on 19 December 2026 through
the same pipeline (`--passage pauri13`). Its text is corpus-exact
(`data/pauri13.json`, SHA-256 inside), but its **pronunciation is
DRAFT**: none of its rules is ear-approved yet. A passage-level ear
gate in `cli.py` therefore holds **every** Pauri 13 line in silent
mode, including line 5, which is letter-identical to the
ear-approved Pauri 12 line 5 — that approval is not extended to
Pauri 13 until Mister Dobby's ear says so. Pauri 12 behaviour is
unchanged.

## Layout

```
src/gurmukhi_engine/
  corpus.py         corpus loader + SHA-256 verification (the only door for bani)
  pronunciation.py  OUR core: Gurmukhi -> pronunciation IR
                    (lagaan/matra, tippi/bindi, addak, halant/pairin,
                     nukta, tone, vishraam; verse marker is display-only)
  table.py          the handmade pronunciation table (data; wins over rules)
  vyakaran.py       the Gurbani Vyakaran pre-processor + the ear gate:
                    applies the APPROVED TTS-input mappings before any
                    backend, and renders any line with no ear-approved
                    pass in silent mode rather than guessing
  ssml.py           Azure SSML builder (never emits <phoneme> for pa-IN —
                    Microsoft does not support it for Punjabi)
  backends/         azure (benchmark route) · indic (local, CC-BY-4.0)
                    · mms (local, CC-BY-NC weights) · espeak (fallback)
                    · silent (no-narration mode)
  captions.py       golden Gurmukhi + English caption frames
  render.py         the Production Standard as code (36.0 s, 1080×1920)
  verify.py         ASR round-trip + the human ear checklist
  cli.py            gurmukhi-engine command line
data/
  pauri12.json                    generated passage record (SHA-256 inside)
  pronunciation-rules.approved.json
                                  Mister Dobby's ear-approved Pauri 12
                                  rules (17 Dec 2026) — engine truth
  phoneme-rules.grok-draft.json   Grok's drafted phoneme table —
                                  **DRAFT / UNVERIFIED** (see below)
  pronunciation-table.example.json  empty template for the handmade table
  pauri13.json                    Pauri 13 passage record (SHA-256 inside)
  pronunciation-rules.pauri13.draft.json
                                  Pauri 13 pronunciation — **DRAFT**
  pronunciation-traditional-amardeep-draft-2026-12-19.json
                                  Amardeep's 19 Dec 2026 dictation —
                                  **DRAFT / UNVERIFIED**
examples/pauri12/   background frame, example builds + build records
examples/pauri13/   Pauri 13 (pronunciation DRAFT): background frame,
                    silent render held by the ear gate, espeak
                    temporary-sample render, pronunciation IR, ear
                    checklist
examples/listening-clips-2026-12-17/
                    Pauri 12 A/B listening clips + Mister Dobby's
                    ear verdicts
examples/listening-clips-pauri13/
                    Pauri 13 listening clips (full-line, phrase,
                    word; espeak + silent), manifest.json, empty
                    verdicts.md template — DRAFT
tests/              unit tests + survey test artifacts (audio, ASR results)
incoming/           landing zone for Council material (see incoming/README.md)
```

## Quick start

```bash
pip install -e .                      # core (Pillow only)
# system tools: ffmpeg, and a Gurmukhi font (Noto Sans Gurmukhi)

gurmukhi-engine --corpus-dir /path/to/guru-granth-sahib-full-text extract
gurmukhi-engine --corpus-dir ... pronounce

# Pauri 13 (pronunciation DRAFT — the ear gate holds every line silent):
gurmukhi-engine --corpus-dir ... --passage pauri13 extract
gurmukhi-engine --corpus-dir ... --passage pauri13 --approved-rules data/pronunciation-rules.approved.json prepare
gurmukhi-engine --corpus-dir ... --passage pauri13 --approved-rules data/pronunciation-rules.approved.json build --backend silent --background examples/pauri13/background-frame.jpg
gurmukhi-engine --corpus-dir ... build --backend silent \
    --background examples/pauri12/background-frame.jpg --out-dir build/silent

# with the ear-approved rules: the Vyakaran pre-processor rewrites
# the TTS input (ਗਤਿ -> ਗਤ, ਬਹਿ -> ਬੈਹ, ...) and the ear gate is
# enforced — check the gate's decision per line first:
gurmukhi-engine --corpus-dir ... \
    --approved-rules data/pronunciation-rules.approved.json prepare
gurmukhi-engine --corpus-dir ... \
    --approved-rules data/pronunciation-rules.approved.json \
    build --backend indic \
    --background examples/pauri12/background-frame.jpg --out-dir build/indic
```

Backends and what they need:

| Backend | Needs | Class |
|---|---|---|
| `silent` | nothing | authentic text, no narration — always available |
| `indic` | `pip install 'gurmukhi-engine[indic]'` (torch) + the model download (CC-BY-4.0) | local neural Punjabi, reads Gurmukhi directly |
| `espeak` | `espeak-ng` binary | genuine Punjabi phonetics, robotic timbre — temporary-sample class |
| `mms` | `pip install 'gurmukhi-engine[mms]'` | local neural; weights CC-BY-NC-4.0, never bundled |
| `azure` | `AZURE_SPEECH_KEY` + `AZURE_SPEECH_REGION` env vars (free F0 tier is enough) | the benchmark: pa-IN-OjasNeural / pa-IN-VaaniNeural |

Credentials are read from the environment or `config.toml`
(`config.example.toml`), never hard-coded, never written to output.
With no Azure credentials the engine stops cleanly and says exactly
what is needed.

## Data status — read this before trusting the rules

- `data/pronunciation-rules.approved.json` is **APPROVED — Mister
  Dobby's ear verdicts, 17 December 2026** (listening record:
  `examples/listening-clips-2026-12-17/verdicts.md`). It is engine
  truth for Pauri 12: the TTS-input word mappings (ਬਹਿ → ਬੈਹ;
  ਗਤਿ → ਗਤ; ਕਾਗਦਿ → ਕਾਗਦ; ਕਰਨਿ → ਕਰਨ; ਲਿਖਣਹਾਰੁ → ਲਿਖਣਹਾਰ;
  ਵੀਚਾਰੁ → ਵੀਚਾਰ; ਨਾਮੁ → ਨਾਮ; ਨਿਰੰਜਨੁ → ਨਿਰੰਜਨ; ਮਨਿ → ਮਨ;
  ਮੰਨਿ → ਮੰਨ), the protected glides (ਪਛੁਤਾਇ, ਜਾਇ, ਹੋਇ, ਕੋਇ —
  uncorrected), the light-*man* default, the ~600 ms
  pooran-vishraam, and the six ear-approved lines. The mappings
  rewrite **TTS input only**; the displayed corpus text is never
  altered. The pre-processor (`vyakaran.py`) refuses any rule file
  whose status is not APPROVED.
- The **built-in pronunciation rules** ship with the engine and are
  cross-checked (see design.md §4).
- `data/phoneme-rules.grok-draft.json` is **Grok's drafted phoneme
  rule table (17 December 2026), serialised exactly as drafted and
  marked DRAFT / UNVERIFIED**. It is NOT engine truth. It becomes
  engine truth only after Mister Dobby verifies it. Builds made
  with `--phoneme-table` record the rule set's status in their
  build record. Grok's framing, kept with the data: two output
  modes may be needed — *modern spoken* and *traditional
  paath/kirtan* — and the orthography is never altered either way.
- `data/pauri13.json` is the Pauri 13 passage record, extracted by
  `corpus.py` (Ang 3, verseIds 91–96) with its SHA-256. The held
  corpus is not redistributed here; the copy used for this
  extraction was rebuilt from the BaniDB API (all 1430 angs), so its
  `source_sha256` differs from the development corpus hash recorded
  for Pauri 12, while the Pauri 12 lines themselves re-extract
  identically. The six Pauri 13 lines agree with the ShabadOS
  database (4.8.7) once ShabadOS's vishraam punctuation is set aside.
- `data/pronunciation-rules.pauri13.draft.json` is **DRAFT —
  UNVERIFIED** (19 December 2026). It records the built-in readings
  of the six Pauri 13 lines and the points for Mister Dobby's ear
  (final sihari in ਸੁਰਤਿ ਬੁਧਿ ਸੁਧਿ ਮੁਹਿ ਸਾਥਿ; ਮੰਨੈ; ਭਵਣ; the glides;
  whether the Pauri 12 approval of the shared lines carries over).
  Nothing in it is approved, and `vyakaran.py` refuses to load it.
- `data/pronunciation-traditional-amardeep-draft-2026-12-19.json` is
  **DRAFT / UNVERIFIED** — Amardeep Singh's 19 December 2026
  dictation on traditional recitation of the sunai pauris (9–12) and
  the Japji opening / Mool Mantar; ear-approval pending. By his
  decision of the same day it is the authoritative **DRAFT** input
  for the pronunciation IR: ਜਪੁ (Japji title) is pronounced ਜਪ,
  never जपु, while the written ਜਪੁ stays unchanged; ਆਦਿ, never आदी.
  For the sunai lines of Pauris 9–12, `vyakaran.py` fails the ear
  gate on any render read through Hindi phonetics (`--phonetics
  hindi`, a lengthened short matra, or Devanagari TTS input); the
  ear-approved Pauri 12 render is unaffected.
- **Passage-scoped approval (19 December 2026):** Pauri 12 approval
  does not carry over to Pauri 13, even where a line's text matches.
  Every Pauri 13 line stays silent until Pauri 13 is ear-approved
  on its own.
- `data/pronunciation-table.example.json` ships empty on purpose:
  the handmade table is Mister Dobby's own work, and no
  pronunciation is invented for him.

## How Amardeep listens

The listening-clip folders, `examples/listening-clips-*/`, are the
primary ear-review surface. Each clip is a `.wav` file committed to
the repository, so Amardeep can open the folder on GitHub and play
every clip directly in his browser — no command line, download or
local setup required. `examples/listening-clips-pauri13/` holds the
Pauri 13 clips (full-line, phrase-level and word-level), with
`manifest.json` and an empty `verdicts.md` template awaiting his ear
review. All Pauri 13 pronunciation is DRAFT.

## Verification

No render is called authentic by the machine. Every voice route is
checked by (1) a recogniser round-trip against the corpus line and
(2) a per-line ear checklist (`gurmukhi-engine verify`). The final
judge is the listener's ear.

## Licence

Engine code: MIT — see [LICENSE](LICENSE). The bani text is not
ours to license — see [NOTICE.md](NOTICE.md). Third-party models
and voices keep their own licences (register in design.md §9 and
survey.md).
