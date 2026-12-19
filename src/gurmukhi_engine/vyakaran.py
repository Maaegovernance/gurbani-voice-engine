"""Gurbani Vyakaran pre-processor + the ear gate.

The joint-build plan (Grok/Muse, accepted by Mister Dobby,
17 December 2026) put a deterministic Gurbani-to-Paath layer in
front of every TTS backend, and an ear-first gate behind it:

    "if any line in a render does not have an ear-approved pass,
     the pipeline automatically outputs first-class silent mode
     rather than shipping flawed pronunciation."

This module is that layer. It consumes APPROVED rule data only
(data/pronunciation-rules.approved.json — Mister Dobby's ear
verdicts of 17 December 2026). Draft rule data (Grok's phoneme
table) never enters here: a draft cannot approve anything.

What it does to a corpus line, for TTS INPUT ONLY:

  * applies the approved word mappings (ਗਤਿ -> ਗਤ, ਬਹਿ -> ਬੈਹ, ...);
  * leaves the approved protected words (the glides ਪਛੁਤਾਇ, ਜਾਇ,
    ਹੋਇ, ਕੋਇ) exactly as written;
  * strips the verse marker ॥N॥ — display-only, never spoken;
  * records a pooran-vishraam pause (~600 ms, approved) at each ॥.

The displayed text (drishya) is NEVER altered: PreparedLine carries
the corpus line untouched alongside the TTS input derived from it.

THE EAR GATE. A prepared line is ear-approved only if it appears,
letter-for-letter, in the approved data's approved_lines AND the
TTS input computed here matches the approved TTS input recorded
there. Word mappings alone never approve a line — his ear approved
whole lines, not rules in the abstract. synthesise_prepared()
enforces the gate: an approved line goes to the chosen voice
backend; any other line is rendered by the silent backend (the
first-class no-narration mode) rather than guessed at.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from .pronunciation import Line as IrLine
from .pronunciation import Pause, pronounce_line
from .table import PronunciationTable

_MARKER_RE = re.compile(r"॥\s*([੦-੯]+)\s*॥")
_DIGITS = {chr(0x0A66 + i): str(i) for i in range(10)}
VISHRAAM = "॥"


def _gurmukhi_number(s: str) -> int:
    return int("".join(_DIGITS[ch] for ch in s))


# ---------------------------------------------------------------- rule data

class ApprovedRules:
    """Mister Dobby's ear-approved pronunciation rules, as data.

    Loaded from data/pronunciation-rules.approved.json. The loader
    refuses anything whose status is not APPROVED — draft data must
    never flow into the pre-processor or the gate.
    """

    def __init__(self, raw: dict):
        status = str(raw.get("_status", ""))
        if "APPROVED" not in status or "DRAFT" in status.upper().split("APPROVED")[0]:
            raise ValueError(
                "vyakaran accepts APPROVED rule data only; got status: "
                f"{status!r}")
        self.raw = raw
        self.status = status
        self.approved_date = raw.get("approved_date", "")
        self.word_mappings: dict[str, dict] = raw.get("word_mappings", {})
        self.protected_words: dict[str, dict] = raw.get("protected_words", {})
        self.pooran_vishraam_ms: int = int(
            raw.get("pauses", {}).get("pooran_vishraam_ms", 600))
        self.approved_lines: list[dict] = raw.get("approved_lines", [])
        self._approved_by_display = {a["display"]: a
                                     for a in self.approved_lines}

    @classmethod
    def load(cls, path: str | Path) -> "ApprovedRules":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(raw)

    def pronunciation_table(self) -> PronunciationTable:
        """The approved words as a handmade-table equivalent, so the
        IR's phonetic reading shows the approved sounds (nām, not
        nāmu; beh, not bahi; light man for ਮਨਿ/ਮੰਨਿ)."""
        entries = {}
        for word, spec in self.word_mappings.items():
            entries[word] = {
                "phonetic": spec.get("phonetic", word),
                "ipa": spec.get("ipa", ""),
                "tone": spec.get("tone"),
                "note": spec.get("sound", ""),
            }
        return PronunciationTable(entries)

    def approved_entry(self, display_text: str) -> dict | None:
        return self._approved_by_display.get(display_text)


# ---------------------------------------------------------------- prepared IR

@dataclass
class WordDecision:
    display: str          # the corpus word, untouched
    tts: str              # the word as handed to the backend
    status: str           # 'approved-mapping' | 'protected' | 'unchanged'
    note: str = ""


@dataclass
class PreparedLine:
    display_text: str                       # corpus-exact (drishya)
    tts_text: str                           # approved TTS input
    verse_marker: int | None = None         # from ॥N॥, display-only
    words: list[WordDecision] = field(default_factory=list)
    pauses: list[Pause] = field(default_factory=list)
    ear_approved: bool = False
    gate_reason: str = ""

    def to_ir(self, rules: ApprovedRules,
              table: PronunciationTable | None = None) -> IrLine:
        """The pronunciation IR for this line, carrying the approved
        TTS input as its speech text and the approved pause length."""
        ir = pronounce_line(self.display_text,
                            table=table or rules.pronunciation_table())
        ir.speech_text = self.tts_text
        ir.pauses = list(self.pauses)
        return ir


def prepare_line(text: str, rules: ApprovedRules,
                 phonetics: str = "traditional") -> PreparedLine:
    """Run the Vyakaran pre-processor over one corpus line.

    phonetics — the phonetics the render is read through. The default,
    "traditional", leaves every existing decision unchanged. For a
    sunai line (Japji Pauris 9-12), a Hindi-phonetics render fails the
    ear gate (DRAFT rule, Amardeep Singh, 19 December 2026), as does a
    TTS input that lengthens a short matra or is written in Devanagari.
    """
    verse_marker = None
    body = text
    m = _MARKER_RE.search(text)
    if m:
        verse_marker = _gurmukhi_number(m.group(1))
        body = (text[: m.start()] + text[m.end():]).strip()

    words: list[WordDecision] = []
    pauses: list[Pause] = []
    tts_words: list[str] = []
    for tok in body.split():
        if tok == VISHRAAM:
            pauses.append(Pause(after_word=len(words) - 1, kind="long",
                                ms=rules.pooran_vishraam_ms))
            continue
        if tok in rules.word_mappings:
            spec = rules.word_mappings[tok]
            words.append(WordDecision(tok, spec["tts_input"],
                                      "approved-mapping",
                                      spec.get("sound", "")))
            tts_words.append(spec["tts_input"])
        elif tok in rules.protected_words:
            words.append(WordDecision(tok, tok, "protected",
                                      rules.protected_words[tok].get(
                                          "sound", "")))
            tts_words.append(tok)
        else:
            words.append(WordDecision(tok, tok, "unchanged"))
            tts_words.append(tok)

    prepared = PreparedLine(
        display_text=text,
        tts_text=" ".join(tts_words),
        verse_marker=verse_marker,
        words=words,
        pauses=pauses,
    )

    # ---- the ear gate ------------------------------------------------
    entry = rules.approved_entry(text)
    if entry is None:
        prepared.ear_approved = False
        prepared.gate_reason = (
            "no ear-approved pass for this line — silent mode")
    elif entry["tts_input"] != prepared.tts_text:
        prepared.ear_approved = False
        prepared.gate_reason = (
            "computed TTS input differs from the approved TTS input "
            "recorded for this line — silent mode")
    else:
        prepared.ear_approved = True
        prepared.gate_reason = (
            f"ear-approved (Mister Dobby, {rules.approved_date})")

    # ---- Hindi-phonetics fail rule (DRAFT, 19 Dec 2026) --------------
    failed, why = hindi_phonetics_check(text, prepared.tts_text, phonetics)
    if failed:
        prepared.ear_approved = False
        prepared.gate_reason = why + " — silent mode"
    return prepared


def prepare_passage(texts: list[str], rules: ApprovedRules,
                    phonetics: str = "traditional") -> list[PreparedLine]:
    return [prepare_line(t, rules, phonetics=phonetics) for t in texts]


# ---------------------------------------------------------------- gated speech

def synthesise_prepared(prepared: list[PreparedLine], backend,
                        out_dir: str | Path,
                        rules: ApprovedRules,
                        table: PronunciationTable | None = None
                        ) -> list[dict]:
    """Synthesise prepared lines through the ear gate.

    Ear-approved lines go to `backend`; every other line is rendered
    by the silent backend — the first-class no-narration mode —
    rather than guessed at. Returns one record per line:
    {"line", "file", "mode", "ear_approved", "gate_reason"} where
    mode is "voice:<backend>" or "silent".
    """
    from .backends.silent import SilentBackend

    silent = SilentBackend()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for i, p in enumerate(prepared, 1):
        out = out_dir / f"line{i:02d}.wav"
        ir = p.to_ir(rules, table=table)
        if p.ear_approved:
            backend.synthesise_line(ir, out)
            mode = f"voice:{backend.name}"
        else:
            silent.synthesise_line(ir, out)
            mode = "silent"
        records.append({
            "line": i,
            "file": str(out),
            "mode": mode,
            "ear_approved": p.ear_approved,
            "gate_reason": p.gate_reason,
            "gurmukhi": p.display_text,
            "tts_input": p.tts_text,
        })
    return records


# ---------------------------------------------------------------- traditional DRAFT rules
#
# Amardeep Singh's traditional-recitation dictation of 19 December 2026,
# held as DRAFT data in
# data/pronunciation-traditional-amardeep-draft-2026-12-19.json.
# On 19 December 2026 he decided that these traditional rules are the
# authoritative DRAFT input for the pronunciation IR. They stay DRAFT:
# nothing here is APPROVED, and the displayed orthography is never
# altered. They change how a word is SOUNDED (the paath), never how it
# is written (the drishya).

TRADITIONAL_DRAFT_FILE = "data/pronunciation-traditional-amardeep-draft-2026-12-19.json"

# display word (corpus, untouched) -> traditional pronunciation (DRAFT)
TRADITIONAL_DRAFT_PRONUNCIATION = {
    "ਜਪੁ": {
        "pronounced": "ਜਪ",
        "devanagari": "जप",
        "not": "जपु",
        "where": "the Japji title (॥ ਜਪੁ ॥)",
        "rule": "pronounced ਜਪ / जप, never जपु; the written Gurmukhi ਜਪੁ is kept unchanged",
    },
    "ਆਦਿ": {
        "pronounced": "ਆਦਿ",
        "devanagari": "आदि",
        "not": "आदी",
        "where": "the opening salok (ਆਦਿ ਸਚੁ ਜੁਗਾਦਿ ਸਚੁ ॥)",
        "rule": "ਆਦਿ / आदि, the short form, never आदी",
    },
}

# Japji Sahib "sunai" pauris 9-12 and the ear-approved Pauri 12, by
# BaniDB verseId (Ang 2 verseIds 67-71, Ang 3 verseIds 72-90).
SUNAI_PAURIS_9_TO_12_VERSE_IDS = frozenset(range(67, 91))

# Hindi-phonetics defects named in the dictation: a short vowel read
# long (matra changed). Checked on TTS input against the corpus word.
_SHORT_TO_LONG = {"ਿ": "ੀ", "ੁ": "ੂ"}


class TraditionalDraftRules:
    """The 19 December 2026 traditional-recitation dictation, as DRAFT data.

    The loader refuses a file that claims APPROVED: this data is draft
    input for the IR, not ear-approved engine truth.
    """

    def __init__(self, raw: dict):
        status = str(raw.get("_status", ""))
        if not status.startswith("DRAFT") or "UNVERIFIED" not in status:
            raise ValueError(
                "traditional rules must be DRAFT / UNVERIFIED; got status: "
                f"{status!r}")
        self.raw = raw
        self.status = status

    @classmethod
    def load(cls, path: str | Path) -> "TraditionalDraftRules":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))


def traditional_pronunciation(word: str) -> dict | None:
    """The DRAFT traditional pronunciation of a corpus word, or None."""
    return TRADITIONAL_DRAFT_PRONUNCIATION.get(word)


def _matra_lengthened(corpus_word: str, tts_word: str) -> bool:
    """True if tts_word is corpus_word with a short matra made long."""
    if len(corpus_word) != len(tts_word):
        return False
    diffs = [(a, b) for a, b in zip(corpus_word, tts_word) if a != b]
    return bool(diffs) and all(_SHORT_TO_LONG.get(a) == b for a, b in diffs)


def hindi_phonetics_check(display_text: str, tts_input: str | None = None,
                          phonetics: str = "traditional") -> tuple[bool, str]:
    """The Hindi-phonetics fail rule (DRAFT, Amardeep Singh, 19 Dec 2026).

    For the sunai lines of Japji Sahib Pauris 9-12, a render read
    through Hindi phonetics FAILS the ear gate: "Hindi-phonetics
    reading changes matras and is the exact defect the engine exists
    to prevent." A line is Hindi-phonetics when
      * the render declares phonetics="hindi", or
      * its TTS input lengthens a short matra of a corpus word
        (e.g. ਗਿਆਨੁ -> ਗਿਆਨੂ, the dictated ਜ੍ਞਾਨੁ / ज्ञानु vs ज्ञानू), or
      * its TTS input is written in Devanagari.
    Returns (failed, reason). Lines outside the sunai pauris are not
    judged by this rule (failed is False).
    """
    if not is_sunai_line(display_text):
        return False, "not a sunai line (Pauris 9-12) — rule not applied"
    if phonetics.lower().startswith("hindi"):
        return True, ("Hindi-phonetics render of a sunai line (Pauris 9-12) "
                      "— FAIL (traditional paath required; DRAFT rule, "
                      "19 Dec 2026)")
    if tts_input is not None:
        if re.search(r"[\u0900-\u097F]", tts_input):
            return True, ("TTS input is in Devanagari (Hindi script) for a "
                          "sunai line — FAIL (DRAFT rule, 19 Dec 2026)")
        corpus_words = [w for w in _MARKER_RE.sub(" ", display_text).split()
                        if w != VISHRAAM]
        tts_words = tts_input.split()
        if len(corpus_words) == len(tts_words):
            for cw, tw in zip(corpus_words, tts_words):
                if _matra_lengthened(cw, tw):
                    return True, (
                        f"TTS input {tw} lengthens a short matra of {cw} "
                        "(Hindi-phonetics matra change) — FAIL (DRAFT rule, "
                        "19 Dec 2026)")
    return False, "no Hindi-phonetics reading detected"


def is_sunai_line(display_text: str) -> bool:
    return display_text in _SUNAI_LINES


# Corpus-exact sunai lines (Pauris 9-12), Ang 2 verseIds 67-71 and
# Ang 3 verseIds 72-90, as extracted by corpus.py from BaniDB.
_SUNAI_LINES = frozenset({
    "ਸੁਣਿਐ ਈਸਰੁ ਬਰਮਾ ਇੰਦੁ ॥",
    "ਸੁਣਿਐ ਮੁਖਿ ਸਾਲਾਹਣ ਮੰਦੁ ॥",
    "ਸੁਣਿਐ ਜੋਗ ਜੁਗਤਿ ਤਨਿ ਭੇਦ ॥",
    "ਸੁਣਿਐ ਸਾਸਤ ਸਿਮ੍ਰਿਤਿ ਵੇਦ ॥",
    "ਨਾਨਕ ਭਗਤਾ ਸਦਾ ਵਿਗਾਸੁ ॥",
    "ਸੁਣਿਐ ਦੂਖ ਪਾਪ ਕਾ ਨਾਸੁ ॥੯॥",
    "ਸੁਣਿਐ ਸਤੁ ਸੰਤੋਖੁ ਗਿਆਨੁ ॥",
    "ਸੁਣਿਐ ਅਠਸਠਿ ਕਾ ਇਸਨਾਨੁ ॥",
    "ਸੁਣਿਐ ਪੜਿ ਪੜਿ ਪਾਵਹਿ ਮਾਨੁ ॥",
    "ਸੁਣਿਐ ਲਾਗੈ ਸਹਜਿ ਧਿਆਨੁ ॥",
    "ਸੁਣਿਐ ਦੂਖ ਪਾਪ ਕਾ ਨਾਸੁ ॥੧੦॥",
    "ਸੁਣਿਐ ਸਰਾ ਗੁਣਾ ਕੇ ਗਾਹ ॥",
    "ਸੁਣਿਐ ਸੇਖ ਪੀਰ ਪਾਤਿਸਾਹ ॥",
    "ਸੁਣਿਐ ਅੰਧੇ ਪਾਵਹਿ ਰਾਹੁ ॥",
    "ਸੁਣਿਐ ਹਾਥ ਹੋਵੈ ਅਸਗਾਹੁ ॥",
    "ਸੁਣਿਐ ਦੂਖ ਪਾਪ ਕਾ ਨਾਸੁ ॥੧੧॥",
    "ਮੰਨੇ ਕੀ ਗਤਿ ਕਹੀ ਨ ਜਾਇ ॥",
    "ਜੇ ਕੋ ਕਹੈ ਪਿਛੈ ਪਛੁਤਾਇ ॥",
    "ਕਾਗਦਿ ਕਲਮ ਨ ਲਿਖਣਹਾਰੁ ॥",
    "ਮੰਨੇ ਕਾ ਬਹਿ ਕਰਨਿ ਵੀਚਾਰੁ ॥",
    "ਐਸਾ ਨਾਮੁ ਨਿਰੰਜਨੁ ਹੋਇ ॥",
    "ਜੇ ਕੋ ਮੰਨਿ ਜਾਣੈ ਮਨਿ ਕੋਇ ॥੧੨॥",
})
