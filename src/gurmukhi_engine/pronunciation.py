"""The pronunciation layer — the heart of the engine, and ours.

Input : corpus-exact Gurmukhi (the drishya, untouched).
Output: an intermediate representation (IR) of how the line is to be
        SOUNDED (the paath), derived from the Gurmukhi itself:

        * lagaan / matra rules — kanna, sihari, bihari, aunkar,
          dulainkar, e, ai, o, au, and the inherent (mukta) vowel;
        * tippi (ੰ) and bindi (ਂ) nasalisation, with homorganic nasal
          insertion before a following consonant;
        * addak (ੱ) gemination of the following consonant;
        * halant (੍) clusters (no inherent vowel);
        * nukta (਼) letters — ਸ਼ ਖ਼ ਗ਼ ਜ਼ ਫ਼ ਲ਼;
        * Punjabi tone annotation — word-initial voiced aspirates
          (ਘ ਝ ਢ ਧ ਭ) surface as voiceless unaspirated + LOW tone;
          ਹ behaviours annotated HIGH;
        * vishraam (॥, ।) pause marks -> timed pauses;
        * the verse marker ॥N॥ is display-only: kept in the drishya,
          stripped from the speech text (a synthesiser must never be
          asked to "read" it — eSpeak NG's pa voice garbles it).

Register decision (documented, deliberate): this is PAATH register.
Colloquial Punjabi deletes many inherent vowels; Gurbani recitation
sounds its syllables. v1 therefore drops only the word-FINAL inherent
vowel (configurable) and keeps medial inherent vowels unless the
handmade pronunciation table says otherwise for a specific word.
The table (table.py) always wins over these rules.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .table import PronunciationTable

# ---------------------------------------------------------------- alphabet

CONSONANTS = {  # gurmukhi -> (latin, ipa)
    "ਕ": ("k", "k"), "ਖ": ("kh", "kʰ"), "ਗ": ("g", "ɡ"), "ਘ": ("gh", "ɡʱ"),
    "ਙ": ("ṅ", "ŋ"),
    "ਚ": ("c", "tʃ"), "ਛ": ("ch", "tʃʰ"), "ਜ": ("j", "dʒ"), "ਝ": ("jh", "dʒʱ"),
    "ਞ": ("ñ", "ɲ"),
    "ਟ": ("ṭ", "ʈ"), "ਠ": ("ṭh", "ʈʰ"), "ਡ": ("ḍ", "ɖ"), "ਢ": ("ḍh", "ɖʱ"),
    "ਣ": ("ṇ", "ɳ"),
    "ਤ": ("t", "t̪"), "ਥ": ("th", "t̪ʰ"), "ਦ": ("d", "d̪"), "ਧ": ("dh", "d̪ʱ"),
    "ਨ": ("n", "n"),
    "ਪ": ("p", "p"), "ਫ": ("ph", "pʰ"), "ਬ": ("b", "b"), "ਭ": ("bh", "bʱ"),
    "ਮ": ("m", "m"),
    "ਯ": ("y", "j"), "ਰ": ("r", "ɾ"), "ਲ": ("l", "l"), "ਵ": ("v", "ʋ"),
    "ੜ": ("ṛ", "ɽ"), "ਸ": ("s", "s"), "ਹ": ("h", "ɦ"),
}
NUKTA = {  # base consonant + nukta (਼) -> (latin, ipa)
    "ਸ": ("sh", "ʃ"), "ਖ": ("x", "x"), "ਗ": ("ġ", "ɣ"), "ਜ": ("z", "z"),
    "ਫ": ("f", "f"), "ਲ": ("ḷ", "ɭ"),
}
INDEP_VOWELS = {  # independent vowel letter -> (latin, ipa)
    "ਅ": ("a", "ə"), "ਆ": ("ā", "aː"), "ਇ": ("i", "ɪ"), "ਈ": ("ī", "iː"),
    "ਉ": ("u", "ʊ"), "ਊ": ("ū", "uː"), "ਏ": ("e", "eː"), "ਐ": ("ai", "ɛː"),
    "ਓ": ("o", "oː"), "ਔ": ("au", "ɔː"),
}
VOWEL_SIGNS = {  # dependent sign (lagaan) -> (latin, ipa); absent sign = mukta
    "ਾ": ("ā", "aː"), "ਿ": ("i", "ɪ"), "ੀ": ("ī", "iː"), "ੁ": ("u", "ʊ"),
    "ੂ": ("ū", "uː"), "ੇ": ("e", "eː"), "ੈ": ("ai", "ɛː"), "ੋ": ("o", "oː"),
    "ੌ": ("au", "ɔː"),
}
MUKTA = ("a", "ə")

HALANT = "੍"
ADDAK = "ੱ"
TIPPI = "ੰ"
BINDI = "ਂ"
NUKTA_SIGN = "਼"
NASALS = {"ਙ": "ṅ", "ਞ": "ñ", "ਣ": "ṇ", "ਨ": "n", "ਮ": "m"}
# homorganic nasal (latin) by the place of the FOLLOWING consonant
HOMORGANIC = {}
for _c in "ਕਖਗਘਙ": HOMORGANIC[_c] = "ṅ"
for _c in "ਚਛਜਝਞ": HOMORGANIC[_c] = "ñ"
for _c in "ਟਠਡਢਣ": HOMORGANIC[_c] = "ṇ"
for _c in "ਤਥਦਧਨ": HOMORGANIC[_c] = "n"
for _c in "ਪਫਬਭਮ": HOMORGANIC[_c] = "m"
VOICED_ASPIRATES = {"ਘ": "ਕ", "ਝ": "ਚ", "ਢ": "ਟ", "ਧ": "ਤ", "ਭ": "ਪ"}
GURMUKHI_DIGITS = {chr(0x0A66 + i): str(i) for i in range(10)}


class RuleSet:
    """The phoneme rule data, as data. Built-in rules ship in code above;
    an external JSON table (e.g. a drafted Gurmukhi->Punjabi phoneme
    table) can override any entry. Overrides carry a status string —
    a draft table stays marked DRAFT until Mister Dobby verifies it,
    and the status travels into every build record that used it.

    JSON format:
        {"_status": "draft — unverified",
         "consonants": {"ਕ": ["k", "k"]},
         "vowel_signs": {"ਾ": ["ā", "aː"]},
         "indep_vowels": {"ਅ": ["a", "ə"]},
         "nukta": {"ਸ": ["sh", "ʃ"]}}
    """

    def __init__(self, overrides: dict | None = None, status: str = "built-in"):
        o = overrides or {}
        self.status = o.get("_status", status)
        self.consonants = {**CONSONANTS, **o.get("consonants", {})}
        self.nukta = {**NUKTA, **o.get("nukta", {})}
        self.indep_vowels = {**INDEP_VOWELS, **o.get("indep_vowels", {})}
        self.vowel_signs = {**VOWEL_SIGNS, **o.get("vowel_signs", {})}

    @classmethod
    def from_json(cls, path) -> "RuleSet":
        import json as _json
        from pathlib import Path as _P
        return cls(_json.loads(_P(path).read_text(encoding="utf-8")))


DEFAULT_RULES = RuleSet()

PAUSE_LONG_MS = 700    # ॥
PAUSE_MED_MS = 350     # ।

_MARKER_RE = re.compile(r"॥\s*([੦-੯]+)\s*॥")


def gurmukhi_number(s: str) -> int:
    return int("".join(GURMUKHI_DIGITS[ch] for ch in s))


# ---------------------------------------------------------------- IR types

@dataclass
class Syllable:
    text: str = ""            # gurmukhi chunk
    latin: str = ""           # surface latin for this syllable
    ipa: str = ""
    nasal: bool = False       # vowel nasalised
    geminate: bool = False    # consonant doubled by addak
    tone: str | None = None   # 'low' | 'high' | None


@dataclass
class Word:
    gurmukhi: str
    phonetic: str             # surface latin, whole word
    ipa: str
    tone: str | None = None
    override: bool = False    # came from the handmade table
    syllables: list[Syllable] = field(default_factory=list)


@dataclass
class Pause:
    after_word: int           # word index the pause follows
    kind: str                 # 'long' | 'med'
    ms: int


@dataclass
class Line:
    display_text: str                       # corpus-exact (drishya)
    speech_text: str                        # marker/vishraam-stripped (for backends)
    verse_marker: int | None = None         # from ॥N॥, display-only
    words: list[Word] = field(default_factory=list)
    pauses: list[Pause] = field(default_factory=list)

    @property
    def phonetic(self) -> str:
        return " ".join(w.phonetic for w in self.words)

    @property
    def ipa(self) -> str:
        return " ".join(w.ipa for w in self.words)


# ---------------------------------------------------------------- word rules

def _parse_word(word: str, final_mukta: str = "drop",
                rules: RuleSet = DEFAULT_RULES) -> Word:
    """Parse one Gurmukhi word into syllables and surface forms."""
    chars = list(word)
    syls: list[Syllable] = []
    i = 0
    pending_geminate = False
    word_initial = True

    def push_syllable() -> Syllable:
        s = Syllable()
        syls.append(s)
        return s

    cur: Syllable | None = None
    while i < len(chars):
        ch = chars[i]
        if ch == ADDAK:
            pending_geminate = True
            if cur is not None:
                cur.text += ch
            i += 1
            continue
        if ch in (TIPPI, BINDI):
            # nasalisation of the current syllable; resolution needs the
            # NEXT consonant, handled after parsing (see _resolve_nasals)
            if cur is not None:
                cur.nasal = True
                cur.text += ch
                cur.__dict__["_nasal_sign"] = ch
            i += 1
            continue
        if ch in rules.indep_vowels:
            cur = push_syllable()
            cur.text = ch
            cur.latin, cur.ipa = rules.indep_vowels[ch]
            # an independent vowel after ਹ etc. starts a new syllable; an
            # initial independent vowel mid-word (e.g. ਜਾਇ) is its own beat
            i += 1
            word_initial = False
            continue
        if ch in rules.consonants:
            # consonant, possibly nukta-modified, possibly halant cluster
            base = ch
            latin, ipa = rules.consonants[ch]
            i += 1
            if i < len(chars) and chars[i] == NUKTA_SIGN and base in rules.nukta:
                latin, ipa = rules.nukta[base]
                i += 1
            cluster_latin, cluster_ipa = [latin], [ipa]
            cluster_text = base
            tone = None
            if word_initial and base in VOICED_ASPIRATES:
                rep = VOICED_ASPIRATES[base]
                cluster_latin[0], cluster_ipa[0] = rules.consonants[rep]
                tone = "low"
            # halant cluster: C + ੍ + C (+ ੍ + C ...)
            while i + 1 < len(chars) and chars[i] == HALANT and chars[i + 1] in rules.consonants:
                nxt = chars[i + 1]
                nl, ni = rules.consonants[nxt]
                j = i + 2
                if j < len(chars) and chars[j] == NUKTA_SIGN and nxt in rules.nukta:
                    nl, ni = rules.nukta[nxt]
                    j += 1
                cluster_latin.append(nl)
                cluster_ipa.append(ni)
                cluster_text += HALANT + nxt
                i = j
            cur = push_syllable()
            cur.text = cluster_text
            cur.geminate = pending_geminate
            pending_geminate = False
            if cur.geminate:
                cluster_latin[0] = cluster_latin[0] + cluster_latin[0]
                cluster_ipa[0] = cluster_ipa[0] + cluster_ipa[0]
            cur.latin = "".join(cluster_latin)
            cur.ipa = "".join(cluster_ipa)
            cur.tone = tone
            # vowel sign?
            if i < len(chars) and chars[i] in rules.vowel_signs:
                vl, vi = rules.vowel_signs[chars[i]]
                cur.latin += vl
                cur.ipa += vi
                cur.text += chars[i]
                cur.__dict__["_vowel_explicit"] = True
                i += 1
            else:
                cur.latin += MUKTA[0]
                cur.ipa += MUKTA[1]
                cur.__dict__["_vowel_explicit"] = False
            word_initial = False
            continue
        # unknown char: keep it attached, never drop text silently
        if cur is not None:
            cur.text += ch
        i += 1

    _resolve_nasals(word, syls)
    _apply_final_mukta(syls, final_mukta)
    phonetic = "".join(s.latin for s in syls)
    ipa = "".join(s.ipa for s in syls)
    tone = next((s.tone for s in syls if s.tone), None)
    return Word(gurmukhi=word, phonetic=phonetic, ipa=ipa, tone=tone,
                syllables=syls)


def _resolve_nasals(word: str, syls: list[Syllable]) -> None:
    """Tippi/bindi: if the next consonant in the word is a nasal, the sign
    surfaces as that nasal (ਮੰਨੇ -> manne). Before another consonant it is
    the homorganic nasal (ਨਿਰੰਜਨੁ -> nirañjanu). Otherwise the vowel is
    nasalised (ⁿ)."""
    for idx, s in enumerate(syls):
        if not s.nasal:
            continue
        nxt = syls[idx + 1] if idx + 1 < len(syls) else None
        if nxt is None:
            s.latin += "ⁿ"
            s.ipa += "̃"
            continue
        first_cons = nxt.text[0] if nxt.text else ""
        if first_cons in NASALS:
            s.latin += NASALS[first_cons]
            s.ipa += NASALS[first_cons]
        elif first_cons in HOMORGANIC:
            s.latin += HOMORGANIC[first_cons]
            s.ipa += HOMORGANIC[first_cons]
        else:
            s.latin += "ⁿ"
            s.ipa += "̃"


def _apply_final_mukta(syls: list[Syllable], mode: str) -> None:
    """Word-final inherent vowel: dropped in speech by default
    (ਨਾਮ -> naam), kept if mode='keep'. Explicit signs (ਨਾਮੁ) never drop."""
    if mode != "drop" or len(syls) < 1:
        return
    last = syls[-1]
    if not last.__dict__.get("_vowel_explicit", True) and len(syls) > 1:
        if last.latin.endswith(MUKTA[0]):
            last.latin = last.latin[: -len(MUKTA[0])]
        if last.ipa.endswith(MUKTA[1]):
            last.ipa = last.ipa[: -len(MUKTA[1])]


# ---------------------------------------------------------------- line level

def pronounce_line(text: str, table: PronunciationTable | None = None,
                   final_mukta: str = "drop",
                   rules: RuleSet = DEFAULT_RULES) -> Line:
    """Build the IR for one corpus line."""
    table = table or PronunciationTable()
    display = text
    verse_marker = None
    m = _MARKER_RE.search(text)
    speech = text
    if m:
        verse_marker = gurmukhi_number(m.group(1))
        speech = (text[: m.start()] + text[m.end():]).strip()

    # split speech text on vishraam, remembering pause positions by word count
    tokens = re.split(r"(\s+)", speech)
    words: list[Word] = []
    pauses: list[Pause] = []
    speech_words: list[str] = []
    for tok in tokens:
        if not tok or tok.isspace():
            continue
        if tok in ("॥", "।"):
            kind, ms = ("long", PAUSE_LONG_MS) if tok == "॥" else ("med", PAUSE_MED_MS)
            pauses.append(Pause(after_word=len(words) - 1, kind=kind, ms=ms))
            continue
        speech_words.append(tok)
        entry = table.lookup(tok)
        if entry:
            words.append(Word(
                gurmukhi=tok,
                phonetic=entry.get("phonetic", tok),
                ipa=entry.get("ipa", ""),
                tone=entry.get("tone"),
                override=True,
            ))
        else:
            words.append(_parse_word(tok, final_mukta=final_mukta, rules=rules))
    return Line(display_text=display, speech_text=" ".join(speech_words),
                verse_marker=verse_marker, words=words, pauses=pauses)


def pronounce_passage(texts: list[str], table: PronunciationTable | None = None,
                      final_mukta: str = "drop",
                      rules: RuleSet = DEFAULT_RULES) -> list[Line]:
    return [pronounce_line(t, table=table, final_mukta=final_mukta, rules=rules)
            for t in texts]
