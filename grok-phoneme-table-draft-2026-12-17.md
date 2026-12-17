# Grok's Gurmukhi→Punjabi Phoneme Rule Table — DRAFT

- Source: Grok, new conversation in Mister Dobby's Chrome, 17 December 2026 — https://grok.com/c/dbf29fbc-c053-4da7-ba6e-688567823440
- Tasked by Muse (Chief of Staff) at Mister Dobby's direction ("You can also rope in Grok").
- Status: **DRAFT data for the Gurmukhi Voice Engine — not verified. Mister Dobby's ear and judgement settle it before it becomes engine truth.**

---

Gurmukhi-to-Punjabi Phoneme Rule Table
(for the open-source Gurmukhi voice engine of the Gurbani Pattern Engine)

Two governing principles (as given):

Written Gurbani and the authenticity of the sound are judged separately.
The purity of Gurbani is never changed for technical convenience — गुरबाणी की शुद्धता तकनीकी सुविधा के लिए नहीं बदली जाएगी.

All IPA is approximate broad transcription for modern Standard Punjabi (Majhi-influenced) as the primary target, with notes where traditional Gurbani paath/kirtan practice differs. The table is structured for direct conversion into engine data files (character → name → IPA → rule).

## 1. Independent Vowels and Lagaan (Matra)

| Gurmukhi | Name | IPA | Rule in plain words |
|---|---|---|---|
| ਅ | mukta / aira (carrier) | [ə] | Inherent short central vowel (schwa). Present on every consonant unless replaced by another matra or suppressed. Independent form is simply ਅ. |
| ਆ / ਾ | kanna | [äː] ~ [ɑː] | Long open central/back vowel. Independent: ਆ. Dependent: attaches after consonant (ਕਾ). |
| ਇ / ਿ | sihari | [ɪ] | Short high front vowel. Independent: ਇ (on ੲ). Dependent: written before the consonant but pronounced after it (ਕਿ = ki). |
| ਈ / ੀ | bihari | [iː] | Long high front vowel. Independent: ਈ. Dependent: after consonant (ਕੀ). |
| ਉ / ੁ | aunkar | [ʊ] | Short high back rounded vowel. Independent: ਉ (on ੳ). Dependent: below consonant (ਕੁ). |
| ਊ / ੂ | dulainkar / dulaunkar | [uː] | Long high back rounded vowel. Independent: ਊ. Dependent: below consonant (ਕੂ). |
| ਏ / ੇ | lanv / lavan / lā̃ | [eː] | Mid-high front unrounded (tense, little or no glide). Independent: ਏ. Dependent: after (ਕੇ). |
| ਐ / ੈ | dulanv / dulāvan | [ɛː] ~ [æː] | Open-mid front (more open than ਏ). Independent: ਐ. Dependent: after (ਕੈ). |
| ਓ / ੋ | hora / hoṛā | [oː] | Mid-high back rounded. Independent: ਓ. Dependent: after (ਕੋ). |
| ਔ / ੌ | kanaura / kanauṛā | [ɔː] ~ [əu] | Open-mid back rounded (or slight diphthong). Independent: ਔ. Dependent: after (ਕੌ). |

Carriers

- ੳ (ūra / oora): carries ੁ, ੂ, ੋ
- ਅ (aira): carries inherent ਅ, ਾ, ੈ, ੌ
- ੲ (īṛī / iri): carries ਿ, ੀ, ੇ

Engine note: Sihari is orthographically left-attached but phonologically right-attached. Never pronounce the carrier letters alone without their matra (except ਅ).

## 2. Tippi, Bindi, Addak, Halant, Pairin

| Sign | Name | IPA / effect | Rule in plain words |
|---|---|---|---|
| ੰ | tippi | nasalisation | Nasalises the preceding short vowel (mukta [ə], sihari [ɪ], aunkar [ʊ], and often dulainkar). Homorganic nasal before following stop. Used mainly with short vowels. |
| ਂ | bindi | nasalisation | Nasalises the preceding long vowel (kanna, bihari, lanv, dulanv, hora, kanaura). Same phonetic effect as tippi; distribution is complementary by vowel length. |
| ੱ | addak / adhak | gemination (length on following C) | Doubles/lengthens and strengthens the following consonant. Changes meaning (ਪਤਾ vs ਪੱਤਾ). Usually appears with short vowels. |
| ੍ | halant / virama | suppresses inherent [ə] | Marks that the consonant has no inherent vowel and is ready for conjunct/pairin. Rare in pure Gurbani orthography except for pairin forms. |
| ੍ਰ / ੍ਹ / ੍ਵ (etc.) | pairin (subscript) forms | C + [ɾ]/[ɦ]/[ʋ] etc. without intervening vowel | Small forms of ਰ, ਹ, ਵ (and sometimes ਯ) written under the preceding consonant. Pronounce as a tight cluster (no schwa between). Common: ਪ੍ਰ, ਚੜ੍ਹ, etc. |

Engine note: Tippi and bindi are allographs of the same nasal feature; choose by vowel length. Addak is a following-consonant modifier, not a preceding one.

## 3. Tonal Consonants and Tone System (including ਹ)

Punjabi is a three-tone language (high, mid/level, low). Tone is lexical.

Core tonal letters (historically voiced aspirates):

| Letter | Modern realisation (initial) | Tone effect | Rule |
|---|---|---|---|
| ਘ | [k] | low tone on following vowel | Word-initial: voiceless unaspirated + low tone. Medial/final: often voiced [ɡ] + high or level tone depending on position. |
| ਝ | [t͡ʃ] | low tone | Same pattern as ਘ. |
| ਢ | [ʈ] | low tone | Same pattern. |
| ਧ | [t̪] | low tone | Same pattern. |
| ਭ | [p] | low tone | Same pattern. |

Tone contours (broad):

- Low tone (falling-rising or low): triggered primarily by initial ਘ ਝ ਢ ਧ ਭ.
- High tone (high-falling): often triggered by ਹ (especially medial or final) or by certain historical developments.
- Mid/level (unmarked): default when neither cue is present.

Effect of ਹ:

- Word-final or post-vocalic ਹ frequently realises as high tone on the preceding vowel rather than a full [ɦ] segment (especially in modern spoken Punjabi).
- Subscript pairin ਹ (੍ਹ) after a consonant commonly marks high tone on the syllable.
- In careful Gurbani paath the [ɦ] may be more fully realised than in casual speech.

Engine rule: Map the five letters positionally. Initial position → voiceless + low tone; other positions → voiced + high/level tone. Treat standalone or final ਹ as a tone carrier first, segmental [ɦ] second.

## 4. Vishraam Marks (Pauses)

| Mark | Name / use in Gurbani | Pause length / effect |
|---|---|---|
| । | danda / single vishraam | Short-to-medium pause (phrase boundary). Equivalent to a light comma or semi-colon in recitation flow. |
| ॥ | double danda / full vishraam | Longer pause (line or section end). Full breath / major boundary. In continuous paath this is the primary line terminator. |
| . | full stop (some modern editions) | Treat as major pause, often equivalent to or slightly stronger than ॥ depending on editorial practice. In traditional birs the double danda dominates. |

Engine note: Do not treat these as silence only; they also reset pitch and allow breath. In kirtan/paath the pause after ॥ is typically longer and more deliberate than after ।.

## 5. Traditional Gurbani Paath / Kirtan vs Modern Spoken Punjabi

- Final grammatical sihari (ਿ) and aunkar (ੁ) that mark case/inflection in older language are often reduced or not fully vocalised as full vowels in modern speech, but in traditional santhiya/paath they retain more of their historical quality or function as light markers.
- Nasalisation (tippi/bindi) is sometimes under-written or under-pronounced in modern casual speech relative to careful Gurbani reading; some older forms lack nasalisation that modern speakers insert by analogy.
- Tone realisation of ਘ ਝ ਢ ਧ ਭ and ਹ is more consistent and contrastive in careful paath than in rapid modern speech.
- Certain Persian/Arabic loanwords may retain more of their original consonant quality (or the opposite) in kirtan tradition versus everyday Majhi.
- Mukta (inherent [ə]) is more regularly realised in measured paath; modern speech frequently deletes it in final or unstressed positions.
- Pairin clusters and addak are given clearer gemination and cluster integrity in traditional recitation.

The written form is never altered to match modern speech; the engine must be able to produce both a "modern spoken" mode and a "traditional paath/kirtan" mode if required, but the orthography itself stays pure.

## Ten Hardest Traps: Hindi-Shaped Reading of Gurmukhi

1. Treating ਘ ਝ ਢ ਧ ਭ as breathy-voiced [ɡʱ d͡ʒʱ ɖʱ d̪ʱ bʱ] instead of the Punjabi tone + voiceless (or positional) mapping.
2. Pronouncing every final mukta [ə] fully (Hindi-style) when modern Punjabi and careful Gurbani often reduce or delete it.
3. Reading sihari as if it were pronounced before the consonant (because it is written before it).
4. Ignoring or misplacing tone triggered by ਹ (especially final or pairin ਹ) and treating it only as [ɦ].
5. Confusing tippi vs bindi distribution and under-nasalising or over-nasalising.
6. Failing to geminate after addak (reading ਪੱਤਾ as if it were ਪਤਾ).
7. Pronouncing pairin forms with an inserted schwa instead of a tight cluster.
8. Applying Hindi-style inherent-vowel retention and schwa-deletion rules instead of Punjabi patterns.
9. Reading the three carriers (ੳ ਅ ੲ) as full consonants rather than pure vowel supports.
10. Treating Gurbani's final grammatical sihari/aunkar and older morphological endings with modern Hindi/Punjabi pronunciation instead of the traditional santhiya values.

Grok's closing note: the table is deliberately data-oriented and can be serialised into JSON/CSV or rule tables for the engine; further refinement (allophonic detail, stress, exact tone contours) should be driven by the verified Gurbani corpus and the chosen acoustic targets (Azure pa-IN voices as benchmark only).
