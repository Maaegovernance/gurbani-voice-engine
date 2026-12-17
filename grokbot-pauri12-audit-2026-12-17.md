# Grok Bot — Pauri 12 Line-by-Line Audit, 17 December 2026

- Source: Grok Bot conversation https://grok.com/bot/4ffc5d3d-4148-43ac-a3eb-f2d6e276619b
- Tasked by Muse at Mister Dobby's direction ("Go ahead" to the joint plan). All proposed normalisations are **DRAFT only** — nothing becomes engine truth until Mister Dobby's ear settles it. Corpus lines stay letter-for-letter untouched in display and captions; any mapping applies to TTS input only.

## Grok's audit (verbatim as reported)

Here is the line-by-line audit of Pauri 12 (Japji Sahib, Ang 3) against the draft rules. All proposed normalizations below are DRAFT data only—nothing promotes to engine truth until Mister Dobby's ear settles it, and the corpus lines stay letter-for-letter untouched in display and captions.

(Orthographic note across all 6 lines: Pauri 12 contains no pairin forms (੍ਹ, ੍ਰ, ੍ਵ), no explicit written addak (ੱ), and no voiced aspirate tonal letters (ਘ, ਝ, ਢ, ਧ, ਭ). Tonal/phonological care concentrates on non-initial ਹ (ਕਹੀ, ਕਹੈ, ਲਿਖਣਹਾਰੁ, and especially ਬਹਿ), tippi gemination (ਮੰਨੇ, ਮੰਨਿ), word-final grammatical sihari/aunkar, retroflex ਣ, vowel-glide ਇ, and muting ॥੧੨॥.)

Line 1: ਮੰਨੇ ਕੀ ਗਤਿ ਕਹੀ ਨ ਜਾਇ ॥
ਮੰਨੇ (tippi ੰ before ਨ):
Traditional paath vs. plain TTS: Tippi before ਨ creates a weighted geminate nasal (mannē / mʌnːeː). Plain Punjabi TTS often lightens it to mãne or rushes the double n.
DRAFT handling: Preserve geminate nn weight (mʌnːeː), kept identical to Line 4.
ਗਤਿ (word-final grammatical sihari ਿ):
Traditional paath vs. plain TTS: Final sihari is silent (gat / ɡʌt, at most an ultra-light release). Plain TTS reads ਿ literally as two syllables (gati).
DRAFT handling: Map TTS input ਗਤਿ → ਗਤ (ɡʌt).
ਕਹੀ (non-initial tonal ਹ + bihari ੀ):
Traditional paath vs. plain TTS: Smooth two syllables with a gentle h (ka-hee). Conversational TTS often collapses it into a clipped high-tone kai.
DRAFT handling: Keep both syllables distinct and unhurried (kʌ.hiː).
ਨ (short particle):
Traditional paath vs. plain TTS: Crisp short na (nʌ), not stretched to naa.
DRAFT handling: Keep short nʌ, cleanly separated from ਜਾਇ.
ਜਾਇ (final independent vowel ਇ — NOT a silent sihari):
Traditional paath vs. plain TTS: Smooth glide jaa-ay (dʒɑː.eː). Plain TTS can snap it to a hard ja-ee or clip the ending.
DRAFT handling: Protect vowel + ਇ from any final-sihari stripping rule; target soft dʒɑː.eː.
Vishraam (॥): Full pooran-vishraam (~600 ms) at ॥.

Line 2: ਜੇ ਕੋ ਕਹੈ ਪਿਛੈ ਪਛੁਤਾਇ ॥
ਕਹੈ (non-initial tonal ਹ + dulaavaan ੈ):
Traditional paath vs. plain TTS: Measured two-syllable ka-hai (kʌ.hɛː), with an optional light ardh-vishram breath after it (ਜੇ ਕੋ ਕਹੈ , ਪਿਛੈ ਪਛੁਤਾਇ ॥). Conversational TTS often collapses ਕਹੈ into one-syllable keh and runs the line flat.
DRAFT handling: Preserve kʌ.hɛː and test a ~250 ms ardh-vishram after ਕਹੈ for Mister Dobby's ear.
ਪਿਛੈ (aspirated ਛ + dulaavaan ੈ):
Traditional paath vs. plain TTS: Crisp pi-chhai (pɪ.tʃʰɛː) with open ai (ɛː). Modern Punjabi TTS often shifts it toward colloquial ਪਿੱਛੇ (pichhe / eː).
DRAFT handling: Lock open ɛː ending; prevent modern-Punjabi ੇ drift.
ਪਛੁਤਾਇ (medial aunkar ੁ + final ਇ):
Traditional paath vs. plain TTS: Because ਛੁ is medial (not word-final), the short u is pronounced lightly (pachhu-taa-ay / pʌ.tʃʰʊ.tɑː.eː), followed by the smooth ਇ glide. Plain TTS either drops the u (reading modern pachhtaaye) or over-stresses it as pachoo-taai.
DRAFT handling: Protect medial aunkar from stripping; target light ʊ and soft -tɑː.eː ending.
Vishraam (॥): Full pooran-vishraam (~600 ms) at ॥.

Line 3: ਕਾਗਦਿ ਕਲਮ ਨ ਲਿਖਣਹਾਰੁ ॥
ਕਾਗਦਿ (word-final grammatical sihari ਿ):
Traditional paath vs. plain TTS: Final sihari is silent (kaagad / kɑː.ɡʌd̪, plain d, not modern kaagaz). Plain TTS reads kaagadi.
DRAFT handling: Map TTS input ਕਾਗਦਿ → ਕਾਗਦ (kɑː.ɡʌd̪).
ਕਲਮ (phrasing boundary before ਨ):
Traditional paath vs. plain TTS: Clean kalam, optionally with a light phrasing lift before ਨ ਲਿਖਣਹਾਰੁ. Plain TTS can blur ਕਲਮ ਨ.
DRAFT handling: Crisp separation before short ਨ; test optional ~180 ms micro-pause after ਕਲਮ.
ਲਿਖਣਹਾਰੁ (retroflex ਣ + medial ਹ + word-final grammatical aunkar ੁ):
Traditional paath vs. plain TTS: Three bites in one word: curled-back retroflex ਣ (ɳ), audible ਹ (-haar), and silent final aunkar → likhanhaar (lɪ.kʰʌɳ.hɑːr). Plain TTS almost always reads likhanhaaru and may flatten ਣ to dental n.
DRAFT handling: Map TTS input ਲਿਖਣਹਾਰੁ → ਲਿਖਣਹਾਰ (lɪ.kʰʌɳ.hɑːr); enforce retroflex ɳ.
Vishraam (॥): Full pooran-vishraam (~600 ms) at ॥.

Line 4: ਮੰਨੇ ਕਾ ਬਹਿ ਕਰਨਿ ਵੀਚਾਰੁ ॥
ਮੰਨੇ (tippi ੰ before ਨ):
DRAFT handling: Identical geminate nasal (mʌnːeː) as Line 1; optional light phrasing lift (~180 ms) after ਕਾ.
ਬਹਿ (HIGHEST-RISK TRAP — ਹ + word-final sihari ਿ):
Traditional paath vs. plain TTS: In Gurmukhi/Punjabi phonology, -ਹਿ in ਬਹਿ shifts the preceding vowel to ɛː with high tone: baih (bɛ́h, one syllable). Plain TTS either reads two syllables (ba-hi), or if a naive rule strips ਿ, reads bah — both are wrong.
DRAFT handling: Add an explicit -ਹਿ exception class (ਬਹਿ, ਕਹਿ, ਰਹਿ, ਸਹਿ, ਲਹਿ) ahead of generic final-sihari stripping; map TTS input ਬਹਿ → ਬੈਹ (bɛ́h).
ਕਰਨਿ (word-final grammatical sihari ਿ):
Traditional paath vs. plain TTS: Final sihari is silent (karan / kʌ.rʌn). Plain TTS reads karani.
DRAFT handling: Map TTS input ਕਰਨਿ → ਕਰਨ (kʌ.rʌn).
ਵੀਚਾਰੁ (long bihari ੀ + word-final grammatical aunkar ੁ):
Traditional paath vs. plain TTS: Honor the Gurbani long ੀ (vee-chaar / ʋiː.tʃɑːr, not modern short vi-chaar) and silence the final aunkar (not vee-chaaru).
DRAFT handling: Map TTS input ਵੀਚਾਰੁ → ਵੀਚਾਰ (ʋiː.tʃɑːr), keeping ਵੀ long.
Vishraam (॥): Full pooran-vishraam (~600 ms) at ॥.

Line 5: ਐਸਾ ਨਾਮੁ ਨਿਰੰਜਨੁ ਹੋਇ ॥
ਐਸਾ (ਐ):
Traditional paath vs. plain TTS: Open, steady ai-saa (ɛː.sɑː).
DRAFT handling: Keep as written, unhurried.
ਨਾਮੁ (word-final grammatical aunkar ੁ):
Traditional paath vs. plain TTS: Final aunkar is silent (naam / nɑːm). Plain TTS reads naamu.
DRAFT handling: Map TTS input ਨਾਮੁ → ਨਾਮ (nɑːm).
ਨਿਰੰਜਨੁ (tippi ੰ before ਜ + word-final grammatical aunkar ੁ):
Traditional paath vs. plain TTS: Tippi before ਜ gives a clear palatal nasal (niranjan), and the final aunkar is silent (niranjan, not niranjanu).
DRAFT handling: Map TTS input ਨਿਰੰਜਨੁ → ਨਿਰੰਜਨ (nɪ.rʌn.dʒʌn).
ਹੋਇ (initial non-tonal ਹ + final ਇ):
Traditional paath vs. plain TTS: Clear initial h with smooth glide ho-ay (hoː.eː), not clipped ho and not sharp ho-ee.
DRAFT handling: Protect ੋ + ਇ from sihari stripping; target smooth hoː.eː.
Vishraam (॥): Full pooran-vishraam (~600 ms) at ॥.

Line 6: ਜੇ ਕੋ ਮੰਨਿ ਜਾਣੈ ਮਨਿ ਕੋਇ ॥੧੨॥
ਮੰਨਿ vs. ਮਨਿ (TOP-PRIORITY MINIMAL PAIR — tippi ੰ contrast + silent final sihari ਿ):
Traditional paath vs. plain TTS: Both drop the final sihari, so the only audible difference is the tippi on ਮੰਨਿ:
ਮੰਨਿ ("having accepted/believed") = weighted geminate mann (mʌnː)
ਮਨਿ ("in the mind") = light single-n man (mʌn)
Plain TTS either pronounces both -ni endings (manni / mani) or blurs the nn/n contrast, collapsing the meaning of the closing line.
DRAFT handling: Map TTS input ਮੰਨਿ → ਮੰਨ (mʌnː) and ਮਨਿ → ਮਨ (mʌn), explicitly checking that the backend produces an audible contrast between the two.
ਜਾਣੈ (retroflex ਣ + dulaavaan ੈ):
Traditional paath vs. plain TTS: Retroflex ɳ + open ɛː (jaa-nai / dʒɑː.ɳɛː). Plain TTS often shifts it to modern ਜਾਣੇ (jaa-nay) or flattens ਣ.
DRAFT handling: Preserve retroflex ɳ and open ɛː.
ਕੋਇ (final ਇ):
Traditional paath vs. plain TTS: Smooth ko-ay (koː.eː), not colloquial ko-ee (ਕੋਈ).
DRAFT handling: Protect ੋ + ਇ; target smooth koː.eː.
॥੧੨॥ (Pauri numeral + closing vishraam):
Traditional paath vs. plain TTS: ॥੧੨॥ is NEVER spoken aloud. Plain TTS will literally read ੧੨ as "baaraan" (twelve).
DRAFT handling: Strip ॥[੦-੯]+॥ from TTS input only (keeping ॥੧੨॥ intact in the burned-in golden Gurmukhi caption) and close with a deep pooran-vishraam (~1,000 ms tail silence).

## Priority listening clips for Muse to put to Mister Dobby's ear (Grok's list)

1. ਬਹਿ (Line 4): Raw ਬਹਿ vs. ਬੈਹ (baih).
2. ਮੰਨਿ vs. ਮਨਿ (Line 6): Confirming both silent sihari and clear mann vs. man contrast.
3. Final silent sihari & aunkar set: ਗਤਿ, ਕਾਗਦਿ, ਕਰਨਿ, ਲਿਖਣਹਾਰੁ, ਵੀਚਾਰੁ, ਨਾਮੁ, ਨਿਰੰਜਨੁ (raw vs. stripped).
4. Medial ੁ & final ਇ glides: ਪਛੁਤਾਇ, ਜਾਇ, ਹੋਇ, ਕੋਇ.
5. Pacing & silence: Confirming ॥੧੨॥ is muted and choosing whether to keep the light ardh-vishram after ਕਹੈ (Line 2), ਕਲਮ (Line 3), and ਕਾ (Line 4).
