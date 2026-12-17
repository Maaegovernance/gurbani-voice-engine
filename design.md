# Gurmukhi Engine — Design (v1)

An open-source engine that turns corpus-exact Gurbani into video whose
**sound** is as faithful as its **text**.

> **Governing principle** (Copilot's Production Standard, 17 December 2026):
>
> **गुरबाणी की शुद्धता तकनीकी सुविधा के लिए नहीं बदली जाएगी**
> *The purity of Gurbani will not be changed for technical convenience.*

## 1. The separation: drishya and paath

Two things are judged separately, always (principle relayed by
Mister Dobby from Copilot, 17 December 2026):

- **Drishya — the on-screen text.** Taken from the held corpus,
  letter-for-letter, never respelled, never transliterated, never
  "helpfully" normalised. This side is already solved: the corpus
  loader cross-checks two held copies and proves the text with
  SHA-256 (§3).
- **Paath — the recited sound.** The engine's whole job. The voice
  must give priority to the original Gurmukhi pronunciation. A
  backend that reads Gurmukhi through another language's phonetics
  (the old pipeline read it through Hindi) is a defect, not a
  shortcut — such output may exist only as a clearly-labelled
  temporary sample, never as a final version.

If the two ever conflict — if making sound would require bending the
text, or the only available voice would mispronounce — the text wins
and the sound waits. §6 (no-narration mode) exists precisely for that.

## 2. Architecture

```
held corpus ──► corpus.py ──► pronunciation.py ──► backends/ ──► render.py ──► video
 (drishya,      SHA-256         (OUR core: the        (voices:      (Production
  untouched)    verified)       Gurmukhi-first         pluggable)    Standard
                                pronunciation IR)                     layout)
                                     │                                  │
              handmade table ────────┤ (data, wins over rules)          │
              phoneme rule data ─────┘ (data, draft until verified)     │
                                     └──► verify.py (ASR round-trip + ear checklist)
```

### corpus.py — the only door for bani
Reads the held corpus (Unicode Gurmukhi text + BaniDB per-ang JSON).
Extracts a passage by ang + verseId range, cross-checks every line
against the second held copy, and computes SHA-256 over the lines and
the source file. Any build record carries both hashes, so any video
can be traced to the exact text it used.

### pronunciation.py — our core
Parses Gurmukhi into an intermediate representation (IR) of how the
line is to be SOUNDED:

- **Lagaan/matra**: kanna, sihari (written before, sounded after),
  bihari, aunkar, dulainkar, lanv, dulanv, hora, kanaura, and the
  inherent mukta vowel.
- **Tippi (ੰ) / bindi (ਂ)**: one nasal feature, distributed by vowel
  length; nasalisation of the vowel, homorganic nasal before a
  following consonant (ਮੰਨੇ → *manne*, ਨਿਰੰਜਨੁ → *nirañjanu*).
- **Addak (ੱ)**: gemination of the FOLLOWING consonant (ਪੱਤਾ ≠ ਪਤਾ).
- **Halant (੍) / pairin**: tight clusters, no inserted vowel (ਪ੍ਰ).
- **Nukta (਼)**: ਸ਼ ਖ਼ ਗ਼ ਜ਼ ਫ਼ ਲ਼.
- **Tone**: Punjabi is tonal. Word-initial ਘ ਝ ਢ ਧ ਭ surface as
  voiceless unaspirated + LOW tone; ਹ behaviours are annotated
  (HIGH tone carrier). Tone is carried in the IR even where a given
  backend cannot yet express it.
- **Vishraam**: ॥ → long pause (700 ms), । → medium pause (350 ms);
  pauses also reset breath/pitch in recitation, not just silence.
- **The verse marker ॥N॥ is display-only**: kept in the drishya,
  stripped from the speech text. (Test evidence: eSpeak NG's Punjabi
  voice garbles it mid-line — a synthesiser must never be asked to
  read it.)

Register: **traditional paath is the default mode** — measured
recitation sounds its syllables, so v1 drops only the word-final
inherent vowel (configurable) and keeps medial ones. Grok's draft
(§4) frames the second mode, *modern spoken* (Majhi), where final
mukta reduces further and final ਹ often becomes tone alone. The two
modes are data/configuration, never an orthography change: **the
written form is never altered to match either mode.**

### The data layers (all are data, never code)
- **Handmade pronunciation table** (`data/pronunciation-table.json`,
  format in `data/pronunciation-table.example.json`): Mister Dobby's
  own hand-built word table from his Gurbani Pattern Engine work.
  Consulted BEFORE the rules; a settled word always wins.
- **Phoneme rule data** (`data/phoneme-rules.*.json`): the letter→
  sound maps the parser runs on. Grok's drafted table is integrated
  at `data/phoneme-rules.grok-draft.json`, serialised exactly as
  drafted and marked **DRAFT — UNVERIFIED**. Draft data becomes
  engine truth only when Mister Dobby verifies it; every build
  record states which rule set (and status) it used.
- **Ear-approved rules** (`data/pronunciation-rules.approved.json`):
  the first verified promotion. Mister Dobby's listening verdicts
  of 17 December 2026 (record:
  `examples/listening-clips-2026-12-17/verdicts.md`) — TTS-input
  word mappings, protected glides, the light-*man* default, the
  ~600 ms pooran-vishraam and the six ear-approved Pauri 12 lines.
  Consumed by the **Vyakaran pre-processor** (`vyakaran.py`), which
  sits in front of every backend and applies the mappings to the
  TTS input only — the drishya is never altered. The same module
  enforces the **ear gate**: a line with no ear-approved pass is
  rendered by the silent backend rather than guessed at. The
  pre-processor's loader refuses any file whose status is not
  APPROVED, so draft data cannot approve anything.

### backends/ — voices are pluggable; the engine is ours
| Backend | What it is | Status |
|---|---|---|
| `azure` | Azure Speech pa-IN-OjasNeural / pa-IN-VaaniNeural — genuine Punjabi neural voices, read Gurmukhi directly | Copilot spec's route; **benchmark** for authentic sound; needs a free-tier key (§7) |
| `indic` | Indic Tiny TTS — Punjabi (sulabhkatiyar), local Matcha-TTS, reads Gurmukhi directly, female + male voices | **v1's working local voice** — full Production-Standard build passes today; weights CC-BY-4.0, code MIT, downloaded at runtime, never bundled |
| `mms` | Meta MMS-TTS Punjabi (facebook/mms-tts-pan), local neural VITS | local benchmark candidate; weights CC-BY-NC-4.0 — never bundled |
| `espeak` | eSpeak NG `pa` voice, local formant synthesis | phonetically Punjabi, robotic timbre; offline fallback / reference render; temporary-sample class |
| `silent` | no-narration mode | first-class output (§6) |

**SSML control reality (Azure pa-IN)** — Microsoft's own footnote:
for Punjabi, `<phoneme>`, custom lexicon and visemes are NOT
supported. SSML still gives: voice choice, `<break>` (how vishraam
is realised), prosody rate/pitch/volume, emphasis. Consequence, by
design: per-word pronunciation correction can never be delegated to
the backend — it lives in our pronunciation layer and data, which
decide the reading before any voice is involved. `ssml.py` refuses
to emit `<phoneme>` for pa-IN.

### render.py — the Production Standard as code
Binding output spec (Copilot's Production Standard, 17 Dec 2026):
corpus-exact six lines, in order, nothing added or repeated;
**exactly 36.0 s**; **1080×1920** vertical; golden Gurmukhi +
English captions beneath, synchronised and permanently embedded
(full-frame PNG overlays, Noto Sans Gurmukhi + DejaVu Sans, the
proven Pauri 12 method); visual per the standard (morning light,
banyan at a mustard field's edge, plain turbans, no symbol); timing
grid intro 1.0 s, six segment windows, outro to 36.0. A line whose
audio does not fit its window fails the build record's checks —
surfaced, never hidden.

### verify.py — the loop that keeps us honest
1. **ASR round-trip**: transcribe produced audio with a Punjabi
   recogniser; word-level comparison against the corpus speech
   text. An imperfect witness — disagreements are flagged for
   listening, not treated as proof either way. Witness choice is
   evidence-based (survey §7): Whisper-small failed our Punjabi
   tests (wrong scripts, gibberish); the adopted witness is the
   Gurbani-specific Conformer ASR (sttm-asr-conformer-v5,
   Apache-2.0), which outputs Gurmukhi directly.
2. **Ear checklist**: per line — corpus text, engine reading, IPA,
   and the features to listen for (nasalisation, addak, retroflex,
   final aunkar). Mister Dobby's ear is the final judge; no render
   is called authentic by the machine.

## 3. Text integrity
- SHA-256 over extracted lines + over the source corpus file, in
  every build record (`build-record.json`).
- Pauri 12 reference values (17 Dec 2026): lines
  `9f818f16070aec96bc75ed097def46d68d0ec5fadf3a8a7e11b6d937d0b5d03f`,
  source file `da43d8f276aadd65f0f013e7b44ab475f6af9a80990a6431ff9b160c60bd057e`.

## 4. Rule-data provenance
- Built-in rules: written for this engine from standard Gurmukhi
  phonology; cross-checked against eSpeak NG's Punjabi phoneme
  output and Grok's draft (the two agree on Pauri 12 except the
  kanna vowel quality, aː vs äː — Grok's drafted value).
- Grok draft: `grok-phoneme-table-draft-2026-12-17.md` (source) →
  `data/phoneme-rules.grok-draft.json` (serialisation). DRAFT —
  except the specific Pauri 12 points Mister Dobby's ear settled on
  17 December 2026, which were promoted, in his words, to
  `data/pronunciation-rules.approved.json` (APPROVED). The rest of
  the draft stays draft.

## 5. Benchmark
Azure pa-IN is the yardstick for what authentic Punjabi sounds like.
Microsoft's own published renders of Vaani and Ojas reading Gurmukhi
are held in `tests/` as listening references, with Whisper
back-transcriptions — see `survey.md` (the survey is this project's
benchmark appendix).

## 6. No-narration mode (first-class)
Per Copilot's decision in the Production Standard: if no
Punjabi-compatible voice is available, the engine renders the
authentic-text version **without narration** rather than ship wrong
pronunciation. The `silent` backend produces the identical 36-second
structure — same grid, same captions, same drishya — with the paath
honestly absent. It is a deliverable in its own right, not an error.

## 7. The one missing input (Azure route only)
v1 is complete WITHOUT it: the `indic` local backend renders the
full Production Standard today (survey §7). The Azure route —
Copilot's spec's route, and the benchmark — still needs exactly two
values from Mister Dobby's own Azure account: an **Azure Speech
resource key + region** (free F0 tier, 0.5M characters/month —
enough for this project many times over). The engine reads them from
`AZURE_SPEECH_KEY` / `AZURE_SPEECH_REGION` or `config.toml`, never
hard-codes them, and stops cleanly with instructions when they are
absent (demonstrated: exit code 2, no partial output). No account or
subscription is created by the engine. First full run once the key
lands: Pauri 12 through **both** Ojas and Vaani, checked line by
line against the corpus (SHA-256) and the Production Standard,
ready for his ear — and compared against the local route.

## 8. Incoming material
`incoming/` is the landing zone for further Council material for
this engine (e.g. Copilot's code files, if the download link is
re-shared). Material lands there first, is reviewed against this
design and the Production Standard, and only then is integrated —
with its provenance recorded.

## 9. Licences
Engine code: MIT (LICENSE). The bani text is not ours to license —
see NOTICE.md. Third-party components keep their own licences
(eSpeak NG GPL-3.0, invoked as an external binary, never linked;
MMS weights CC-BY-NC-4.0, never bundled; Azure/Google/ElevenLabs
are external services under their own terms).
