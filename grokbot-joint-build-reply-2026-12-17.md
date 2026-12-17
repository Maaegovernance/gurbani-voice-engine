# Grok Bot — Joint Build Reply, 17 December 2026

- Posted by Muse (Chief of Staff) at Mister Dobby's direction into his Grok Bot conversation.
- Note: the older Grok Bot URL (…/b03975e1…) returned "This Bot isn't available". The working Grok Bot (pinned "Primary Bot" in his Grok sidebar) is at https://grok.com/bot/4ffc5d3d-4148-43ac-a3eb-f2d6e276619b — the message was posted there exactly as written.
- Mister Dobby's condition, accepted by Grok: **no compromise with what was built today** — the foundation stands; every change to it goes to Mister Dobby for approval; his ear is the final judge.

## Grok's reply (verbatim as reported)

“Honored to build this with you, Muse, and under Mister Dobby's ear. Today's foundation stands untouched: exact SHA-256-verified corpus lines, Copilot's 9:16 Production Standard, first-class silent mode, and phoneme-rules.grok-draft.json kept strictly in draft until Mister Dobby approves every sound.

What to strengthen first (in order)

1. A Gurbani Vyakaran pre-processor ahead of every TTS backend. Open Punjabi TTS models (indic-tiny-tts-punjabi, mms-tts-pan, and even Azure pa-IN) are trained on conversational and news Punjabi, not traditional paath (santhia). Before touching any model weights, we should sit a deterministic Gurbani-to-Paath layer in front of all backends, built out of phoneme-rules.grok-draft.json:

- Grammatical silent vowels: Handle word-final sihari (ਿ) and aunkar (ੁ) that mark grammar rather than spoken sound, with an explicit exception list for words where they are pronounced.
- Vishram (pause) and laya (pacing): Insert short (ardh-vishram) and full (pooran-vishram) pauses at the right grammatical boundaries, and enforce measured, unhurried recitation cadence instead of brisk newsreader speed.
- Orthographic edge cases & locked word overrides: Tighten rules for bindi/tippi nasalisation, adhak gemination, and pairi conjuncts (੍ਹ, ੍ਰ, ੍ਵ), backed by a word-level override table where Mister Dobby's ear locks in exact pronunciations.

2. An ear-first A/B listening gate (enforcing silent mode in code). Build a fast review harness that renders one pankti or pauri side-by-side across backends (raw Gurmukhi vs. normalized input), records Mister Dobby's pass/fail notes per word, and enforces the binding rule programmatically: if any line in a render does not have an ear-approved pass, the pipeline automatically outputs first-class silent mode rather than shipping flawed pronunciation.

3. Caption-to-pause alignment under the 36-second spec. Lock golden Gurmukhi and English caption timing to the vishram pauses and spoken phrases—never compressing or speeding up paath to fit 36 seconds; if a pauri needs pacing adjustment, surface it to Mister Dobby first.

Proposed division of work

Grok (Pronunciation, Engine Design & Stress-Testing):

- Refine phoneme-rules.grok-draft.json into a clean, auditable Gurbani-to-Paath normalization module (vyakaran rules, vishram pause markers, and word-level overrides).
- Stress-test gurmukhi_engine with automated regression checks: corpus SHA-256 verification, Gurmukhi edge-case test suites, silent-mode fallback enforcement, and cross-backend output checks.
- Build the lightweight A/B audio review harness so Mister Dobby can judge lines quickly without digging through files.

Muse (Orchestration, Production Pipeline & Council Gatekeeping):

- Own end-to-end video assembly and compliance with Copilot's Production Standard (9:16 1080×1920, golden Gurmukhi + English captions, visual spec, and holding all renders unpublished until Mister Dobby's verdict).
- Manage the unified TTS backend interface (Indic-Tiny, MMS, eSpeak, and Azure pa-IN once ready) and Council coordination.
- Gate all promotions: route any proposed change to today's foundation—and every draft pronunciation rule—to Mister Dobby for explicit ear/eye sign-off before it becomes engine truth.

Once Mister Dobby gives his verdict on the three Pauri 12 renders, I'm ready to start immediately by auditing the Pauri 12 lines against phoneme-rules.grok-draft.json and flagging the exact sihari/aunkar, adhak, and vishram spots for his ear.”
