# Gurbani Voice Engine — Speech-Engine Survey (17 December 2026)

Purpose: find a speech route that produces **authentic Punjabi pronunciation from
Gurmukhi script**, replacing the current video pipeline whose speech engine does
not support Punjabi/Gurmukhi at all and shapes the sound from Hindi.

Test line (corpus, Japji Pauri 12 line 1, Ang 3):
**ਮੰਨੇ ਕੀ ਗਤਿ ਕਹੀ ਨ ਜਾਇ ॥**

Method: for every engine reachable without sign-up or payment, render the test
line (and, where possible, all six Pauri 12 lines) and transcribe the output
back with a Punjabi speech recogniser (Whisper small, language=pa) for an
honest word-level comparison. Engines that need an account/key we do not hold
are marked UNTESTED-HERE with the exact missing input named — never guessed.

---

## 1. Microsoft Azure Speech — pa-IN voices — GENUINE PUNJABI (benchmark)

- Microsoft's own catalogue lists two Punjabi (India) neural voices:
  **pa-IN-VaaniNeural** (female) and **pa-IN-OjasNeural** (male), GA since
  Microsoft's September 2024 Indian-voices announcement. Both read **Gurmukhi
  script directly** (the launch blog shows Gurmukhi sample text for both).
- **Live synthesis test: NOT RUN — no Azure Speech key/region exists on this
  machine** (checked: no AZURE_SPEECH_KEY / SPEECH_KEY / related environment
  variables, no ~/.azure, no Azure connector). Creating an Azure account or
  Speech resource was out of scope (no sign-ups). **Exact missing input: an
  Azure Speech resource key + region (free F0 tier, 0.5M characters/month,
  is enough for this project).**
- Benchmark evidence held anyway: Microsoft's own published sample renders
  were downloaded from the official Azure-Samples GitHub repo
  (Blog-Samples/4247044): `tests/azure-ms-sample-punjabifemale.wav` (Vaani,
  16.4 s) and `tests/azure-ms-sample-punjabimale.wav` (Ojas, 22.9 s) —
  genuine pa-IN neural speech reading Gurmukhi Punjabi. Whisper
  back-transcriptions are in `tests/asr-whisper-small-results.json`.
- **Limitation that matters for this project (Microsoft's own footnote):**
  for Punjabi, **phonemes, custom lexicon and visemes are NOT supported**.
  So on the Azure route we cannot correct a single word's pronunciation with
  a custom lexicon or phoneme SSML. Control that SSML still gives:
  voice choice, speaking rate, pitch, volume, `<break>` pauses (this is how
  vishraam pauses would be realised), emphasis and style on supporting
  voices. Per-word fixes would have to come from our own text layer
  (respelling) — or from a different synthesis route.
- Status: **the yardstick for authentic Punjabi sound; usable the moment a
  free-tier key is provided.**

## 2. Microsoft Edge TTS (the free service our pipeline used) — NO PUNJABI, AND UNREACHABLE FROM THIS VM

- edge-tts 7.4.2 installed and its voice list requested twice. Both attempts
  failed at the network layer: `SSLCertVerificationError … self-signed
  certificate in certificate chain` connecting to
  speech.platform.bing.com:443 — this VM's egress proxy intercepts the
  connection, so Edge TTS cannot be used from here at all.
- Separately, the "no Punjabi" finding stands for the Edge/free voice list
  our video pipeline used: the pipeline's engine offered no Punjabi or
  Gurmukhi support, which is the defect this project exists to fix. The
  Azure catalogue (same company, paid service) is a different, larger list —
  Punjabi exists there (see §1). Edge-list pa-IN availability could not be
  re-verified live because of the connection failure above; it does not
  matter, because the service is unreachable from this machine either way.
- Status: **rejected — no route from this VM, and no Punjabi in the list
  the pipeline had.**

## 3. Google Cloud Text-to-Speech — GENUINE PUNJABI (docs-verified, untested here)

- Google's supported-voices documentation lists **pa-IN** with Standard,
  WaveNet and Chirp 3: HD voice types (Chirp 3 HD Punjabi support announced
  in the Cloud TTS release notes, 12 December 2025; one listing marks pa-IN
  "Preview"). Voices follow the `pa-IN-Standard-A/B`, `pa-IN-Wavenet-*`,
  `pa-IN-Chirp3-HD-*` naming pattern and accept Gurmukhi text.
- **Live test: NOT RUN** — the API requires a Google Cloud project + API
  key/credentials we do not hold, and creating one is a sign-up (out of
  scope). A free monthly allowance exists (4M Standard / 1M WaveNet
  characters) once an account exists. **Exact missing input: a Google Cloud
  API key (or service-account JSON) with Text-to-Speech enabled.**
- Status: **genuine Punjabi on paper; second cloud option behind Azure
  (Azure's voices are the ones already adopted as this project's benchmark,
  and SSML `<phoneme>`/custom pronunciation support would need re-checking
  per voice type).**

## 4. ElevenLabs — PUNJABI ON v3/v4 MODELS ONLY (docs-verified, untested here)

- ElevenLabs' own documentation: **Punjabi (`pa`) is supported by Eleven v3
  and Eleven v4** (70+/90+ language lists). It is **not** in the
  Multilingual v2 / Flash v2.5 language lists — a v2 voice will not give
  Punjabi. Community Punjabi voices exist in their voice library.
- **Live test: NOT RUN** — needs the user's ElevenLabs API key (the user
  has an account; no key is stored on this machine, and keys are never
  requested in chat). **Exact missing input: his ElevenLabs API key,
  provided through the secure credential route, plus a v3/v4 Punjabi
  voice ID.**
- Status: **genuine Punjabi per vendor docs; a candidate for later
  comparison against the Azure benchmark once a key is available.**

## 5. eSpeak NG (local, open source, GPL-3.0) — GENUINE PUNJABI PHONETICS, ROBOTIC VOICE — TESTED

- eSpeak NG 1.51 installed locally. It ships a dedicated **Punjabi voice
  (`pa`)** and accepts **Gurmukhi script directly**.
- Phoneme evidence (full table in `tests/espeak-pa-phonemes.txt`). Line 1:
  `m'Vnne k'i g'VtI k'VHi n'V J'aI` — the tippi in ਮੰਨੇ is realised as
  nasalisation, ਗਤਿ gets the retroflex ਟ (not Hindi's dental), ਕਹੀ/ਜਾਇ are
  read as Punjabi. This is Punjabi phonology, not Hindi-shaped reading.
- Renders held: `tests/espeak-pa-line1.wav` (2.1 s) and
  `tests/espeak-pa-pauri12-all6.wav` (all six lines, 14.0 s). Whisper
  back-transcription in `tests/asr-whisper-small-results.json`.
- Defect found by test: on line 6, the verse marker **॥੧੨॥** made eSpeak
  switch language mid-line and garble the ending — proof the engine needs
  a text-normalisation step that handles the ॥N॥ marker before synthesis
  (see design.md).
- Sound quality: formant synthesis — intelligible and phonetically Punjabi,
  but mechanical; not a natural human voice and not sung. Suitable as the
  offline fallback and as a pronunciation-reference render, not as the
  voice of the videos.
- Status: **tested; genuine Punjabi phonetics; quality-limited.**

## 6. Meta MMS-TTS Punjabi — facebook/mms-tts-pan (local, open weights) — TEST PENDING AT TIME OF WRITING

_(To be completed with render + ASR evidence when the local run finishes;
see tests/ for artifacts. MMS is Meta's Massively Multilingual Speech VITS
model with a dedicated Punjabi (pan_Guru) model trained on Gurmukhi-script
Punjabi — on paper the strongest fully-local candidate.)_

## 7. Piper (local, open source) — NO PUNJABI VOICE — VERIFIED

- The official Piper voice catalogue (voices.json, 193 voices, 61
  languages) was downloaded and checked: **no `pa` (Punjabi) voice exists**
  (Indian languages present: bn, gu, hi, kn, ml, mr, ne, ta, te, ur — no pa).
- Status: **rejected — nothing to test.**

## 8. AI4Bharat Indic Parler-TTS (open weights) — PUNJABI UNOFFICIAL + GATED

- AI4Bharat's Indic Parler-TTS lists Punjabi as **unofficial support only**
  ("not extensively validated"; Punjabi voices Divjot/Gurpreet appear in
  third-party front-ends). The Hugging Face repo is **gated** — downloading
  requires an HF account and accepting terms (a sign-up; out of scope).
  Ungated mirrors exist but were not used (provenance/licence hygiene for
  an engine we may open-source).
- Status: **not tested; possible future local candidate if access is
  granted through a normal account step.**

---

## Summary table

| Route | Genuine Punjabi? | Gurmukhi input? | Tested here? | Verdict |
|---|---|---|---|---|
| Azure Speech pa-IN (Vaani/Ojas) | Yes — neural, GA | Yes | No — no key held | **Benchmark**; first choice once a free-tier key exists |
| Edge TTS (free) | No (list the pipeline had) | No | Attempted — service unreachable from this VM (TLS) | Rejected |
| Google Cloud TTS pa-IN | Yes — Standard/WaveNet/Chirp 3 HD | Yes | No — no GCP key held | Second cloud option |
| ElevenLabs v3/v4 | Yes (v3/v4 only; not v2) | Yes | No — no API key held | Later comparison candidate |
| eSpeak NG `pa` | Yes — phonetics; robotic timbre | Yes | **Yes** — renders + phonemes + ASR | Offline fallback / reference render |
| MMS-TTS `pan` (local) | By design (pan_Guru VITS) | Yes | Pending | Strongest local candidate |
| Piper | No Punjabi voice exists | — | Catalogue verified | Rejected |
| Indic Parler-TTS | Unofficial only | Yes | No — HF-gated | Future candidate |

**Bottom line:** genuine Punjabi exists and is proven — Azure's pa-IN voices
are the benchmark, and Microsoft's own published renders of them are held in
tests/. No cloud route can be exercised from this machine today because no
API key for any of them is held; the single missing input is one free-tier
credential (Azure Speech F0 key + region preferred). Locally, eSpeak NG
already produces verifiably Punjabi phonetics from Gurmukhi today, and the
MMS-TTS Punjabi model is the local neural candidate under test.
