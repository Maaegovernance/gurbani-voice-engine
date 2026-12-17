# Pauri 12 — A/B Listening Clips for Mister Dobby's Ear (17 December 2026)

Built from Grok Bot's line-by-line audit of Pauri 12 (Japji Sahib, Ang 3):
`../../grokbot-pauri12-audit-2026-12-17.md`.

**Backend:** Indic Tiny TTS Punjabi (`sulabhkatiyar/indic-tiny-tts-punjabi`,
reads Gurmukhi directly), seed 0, 24 kHz mono WAV. Female voice is primary;
male voice added on items 1–2 where the contrast matters most.

**A / B definition**
- **A-raw** — the corpus form fed to the TTS exactly as written.
- **B-draft** — Grok's **DRAFT** normalised form fed to the TTS
  (e.g. ਬਹਿ→ਬੈਹ, ਗਤਿ→ਗਤ). The mapping applies to **TTS input only** —
  corpus text, display text and captions are never altered. Nothing here
  is engine truth until Mister Dobby's ear settles it.

**Notes on inputs**
- Item 2 uses line 6 *without* the closing ॥੧੨॥ marker, to isolate the
  ਮੰਨਿ/ਮਨਿ contrast. The marker itself is tested in item 5.
- Item 5 A-raw feeds each line exactly as in the corpus (॥ and ॥੧੨॥
  included), concatenated with no added pauses.
- Item 5 B-draft feeds the fully draft-normalised lines, with ॥੧੨॥
  stripped from the line-6 TTS input, ~600 ms of silence after each of
  lines 1–5 (at each ॥), and a ~1000 ms tail silence after line 6.

Full machine-readable details (exact inputs, durations, peak/RMS per
clip) are in `manifest.json` in this folder.

---

## Item 1 — ਬਹਿ: the -ਹਿ trap (Line 4)

Tests whether raw ਬਹਿ comes out as two syllables (ba-hi) or wrongly
stripped (bah), against the DRAFT mapping ਬਹਿ→ਬੈਹ (baih, one syllable).

| File | Voice | Exact TTS input | Duration |
|---|---|---|---|
| item1-phrase-A-raw-female.wav | female | ਮੰਨੇ ਕਾ ਬਹਿ | 1.90 s |
| item1-phrase-B-draft-female.wav | female | ਮੰਨੇ ਕਾ ਬੈਹ | 1.47 s |
| item1-phrase-A-raw-male.wav | male | ਮੰਨੇ ਕਾ ਬਹਿ | 1.42 s |
| item1-phrase-B-draft-male.wav | male | ਮੰਨੇ ਕਾ ਬੈਹ | 1.38 s |
| item1-word-A-raw-female.wav | female | ਬਹਿ | 1.01 s |
| item1-word-B-draft-female.wav | female | ਬੈਹ | 1.00 s |
| item1-word-A-raw-male.wav | male | ਬਹਿ | 0.90 s |
| item1-word-B-draft-male.wav | male | ਬੈਹ | 1.08 s |

## Item 2 — ਮੰਨਿ vs ਮਨਿ: the minimal pair (Line 6)

Tests (a) silent final sihari on both words, and (b) that the tippi
geminate **mann** (ਮੰਨਿ→ਮੰਨ) stays audibly heavier than single-n
**man** (ਮਨਿ→ਮਨ).

| File | Voice | Exact TTS input | Duration |
|---|---|---|---|
| item2-line6-A-raw-female.wav | female | ਜੇ ਕੋ ਮੰਨਿ ਜਾਣੈ ਮਨਿ ਕੋਇ ॥ | 2.11 s |
| item2-line6-B-draft-female.wav | female | ਜੇ ਕੋ ਮੰਨ ਜਾਣੈ ਮਨ ਕੋਇ ॥ | 1.98 s |
| item2-line6-A-raw-male.wav | male | ਜੇ ਕੋ ਮੰਨਿ ਜਾਣੈ ਮਨਿ ਕੋਇ ॥ | 2.18 s |
| item2-line6-B-draft-male.wav | male | ਜੇ ਕੋ ਮੰਨ ਜਾਣੈ ਮਨ ਕੋਇ ॥ | 2.05 s |
| item2-word-manni-A-raw-female.wav | female | ਮੰਨਿ | 1.14 s |
| item2-word-manni-B-draft-female.wav | female | ਮੰਨ | 1.03 s |
| item2-word-manni-A-raw-male.wav | male | ਮੰਨਿ | 0.99 s |
| item2-word-manni-B-draft-male.wav | male | ਮੰਨ | 1.02 s |
| item2-word-mani-A-raw-female.wav | female | ਮਨਿ | 1.09 s |
| item2-word-mani-B-draft-female.wav | female | ਮਨ | 0.92 s |
| item2-word-mani-A-raw-male.wav | male | ਮਨਿ | 0.96 s |
| item2-word-mani-B-draft-male.wav | male | ਮਨ | 0.83 s |

## Item 3 — Silent final sihari / aunkar set (female, word pairs)

Each pair tests whether the raw form gets an unwanted extra syllable
(gati, kaagadi, karani, likhanhaaru, veechaaru, naamu, niranjanu) that
the DRAFT stripped form removes.

| File | Exact TTS input | Duration |
|---|---|---|
| item3-gati-A-raw-female.wav | ਗਤਿ | 1.00 s |
| item3-gati-B-draft-female.wav | ਗਤ | 1.09 s |
| item3-kagadi-A-raw-female.wav | ਕਾਗਦਿ | 1.35 s |
| item3-kagadi-B-draft-female.wav | ਕਾਗਦ | 1.53 s |
| item3-karani-A-raw-female.wav | ਕਰਨਿ | 1.27 s |
| item3-karani-B-draft-female.wav | ਕਰਨ | 1.10 s |
| item3-likhanhaaru-A-raw-female.wav | ਲਿਖਣਹਾਰੁ | 1.63 s |
| item3-likhanhaaru-B-draft-female.wav | ਲਿਖਣਹਾਰ | 1.54 s |
| item3-veechaaru-A-raw-female.wav | ਵੀਚਾਰੁ | 1.58 s |
| item3-veechaaru-B-draft-female.wav | ਵੀਚਾਰ | 1.19 s |
| item3-naamu-A-raw-female.wav | ਨਾਮੁ | 1.35 s |
| item3-naamu-B-draft-female.wav | ਨਾਮ | 1.22 s |
| item3-niranjanu-A-raw-female.wav | ਨਿਰੰਜਨੁ | 1.39 s |
| item3-niranjanu-B-draft-female.wav | ਨਿਰੰਜਨ | 1.28 s |

## Item 4 — Glides: PROTECT cases (female, raw only)

No mapping is proposed for these — the medial aunkar and final ਇ
glides must be *kept*. One raw clip each, to hear the glide is smooth
(pachhu-taa-ay, jaa-ay, ho-ay, ko-ay — not clipped, not sharpened).

| File | Exact TTS input | Duration |
|---|---|---|
| item4-pachhutai-raw-female.wav | ਪਛੁਤਾਇ | 1.71 s |
| item4-jaai-raw-female.wav | ਜਾਇ | 1.29 s |
| item4-hoi-raw-female.wav | ਹੋਇ | 1.29 s |
| item4-koi-raw-female.wav | ਕੋਇ | 1.40 s |

## Item 5 — Full Pauri 12, pacing and the muted numeral (female)

| File | What it is | Duration |
|---|---|---|
| item5-pauri12-A-raw-female.wav | All 6 lines fed exactly as corpus (॥੧੨॥ included), concatenated, no added pauses | 13.21 s |
| item5-pauri12-B-draft-female.wav | All 6 lines draft-normalised; ॥੧੨॥ stripped from TTS input; 600 ms silence at each ॥, 1000 ms tail | 16.43 s |

Per-line durations (synthesised segments, before assembly):

| Line | A-raw input | A s | B-draft input | B s |
|---|---|---|---|---|
| 1 | ਮੰਨੇ ਕੀ ਗਤਿ ਕਹੀ ਨ ਜਾਇ ॥ | 2.09 | ਮੰਨੇ ਕੀ ਗਤ ਕਹੀ ਨ ਜਾਇ ॥ | 2.04 |
| 2 | ਜੇ ਕੋ ਕਹੈ ਪਿਛੈ ਪਛੁਤਾਇ ॥ | 2.30 | ਜੇ ਕੋ ਕਹੈ ਪਿਛੈ ਪਛੁਤਾਇ ॥ | 2.30 |
| 3 | ਕਾਗਦਿ ਕਲਮ ਨ ਲਿਖਣਹਾਰੁ ॥ | 2.10 | ਕਾਗਦ ਕਲਮ ਨ ਲਿਖਣਹਾਰ ॥ | 1.97 |
| 4 | ਮੰਨੇ ਕਾ ਬਹਿ ਕਰਨਿ ਵੀਚਾਰੁ ॥ | 2.21 | ਮੰਨੇ ਕਾ ਬੈਹ ਕਰਨ ਵੀਚਾਰ ॥ | 2.08 |
| 5 | ਐਸਾ ਨਾਮੁ ਨਿਰੰਜਨੁ ਹੋਇ ॥ | 1.88 | ਐਸਾ ਨਾਮ ਨਿਰੰਜਨ ਹੋਇ ॥ | 1.82 |
| 6 | ਜੇ ਕੋ ਮੰਨਿ ਜਾਣੈ ਮਨਿ ਕੋਇ ॥੧੨॥ | 2.62 | ਜੇ ਕੋ ਮੰਨ ਜਾਣੈ ਮਨ ਕੋਇ | 2.21 |

---

## Mechanical checks (what a machine can and cannot say)

- All 40 WAV files verified with ffprobe: PCM 24 kHz mono, decodable,
  non-silent (peak > 0 in every clip). No synthesis failures.
- The model emitted **no warnings or skip messages** for any input —
  this backend drops out-of-vocabulary characters (such as ॥) silently,
  so there is no warning channel; duration comparison is the only
  mechanical signal.
- **Line 6 evidence:** the raw line 6 (with ॥੧੨॥) runs 2.62 s against
  2.21 s for the stripped draft line — an extra ~0.42 s, while every
  other line's raw-vs-draft difference is ≤0.13 s. That is consistent
  with the Gurmukhi digits ੧੨ being voiced aloud in the raw render —
  exactly the trap Grok flagged. Only the ear can confirm it.
- Stripping does not mechanically guarantee a shorter clip
  (ਕਾਗਦ B is longer than ਕਾਗਦਿ A: 1.53 s vs 1.35 s) — this model's
  pacing varies, so whether the final sihari is truly silent in the
  A clips is a judgement for the ear, not the stopwatch.
- Three clips are noticeably quieter than the rest (peak ≈ 0.04–0.08
  vs a typical 0.15–0.33): item2-word-mani-B-draft-female (ਮਨ),
  item4-hoi-raw-female (ਹੋਇ), item1-word-A-raw-female (ਬਹਿ). All carry
  audible signal; the volume dip is a model trait, not a failure.
