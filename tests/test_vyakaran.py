"""Vyakaran pre-processor + ear-gate tests.

The rules under test are Mister Dobby's ear verdicts of 17 December
2026 (data/pronunciation-rules.approved.json; the listening record is
examples/listening-clips-2026-12-17/verdicts.md):

  Item 1  ਬਹਿ is "beh" (one syllable) — TTS input ਬਹਿ -> ਬੈਹ
  Item 2  the light man is the standing default, everywhere
  Item 3  silenced finals: ਗਤਿ ਕਾਗਦਿ ਕਰਨਿ ਲਿਖਣਹਾਰੁ ਵੀਚਾਰੁ ਨਾਮੁ ਨਿਰੰਜਨੁ
  Item 4  the glides ਪਛੁਤਾਇ ਜਾਇ ਹੋਇ ਕੋਇ stand uncorrected
  Item 5  the fully corrected Pauri 12 render is approved; pauses at
          each ॥ (~600 ms); ॥੧੨॥ is never spoken

Run: PYTHONPATH=src python3 -m pytest tests/test_vyakaran.py
"""
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from gurmukhi_engine.backends.base import SpeechBackend  # noqa: E402
from gurmukhi_engine.vyakaran import (  # noqa: E402
    ApprovedRules, prepare_line, prepare_passage, synthesise_prepared)

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
APPROVED = os.path.join(DATA, "pronunciation-rules.approved.json")
DRAFT = os.path.join(DATA, "phoneme-rules.grok-draft.json")

LINES = [
    "ਮੰਨੇ ਕੀ ਗਤਿ ਕਹੀ ਨ ਜਾਇ ॥",
    "ਜੇ ਕੋ ਕਹੈ ਪਿਛੈ ਪਛੁਤਾਇ ॥",
    "ਕਾਗਦਿ ਕਲਮ ਨ ਲਿਖਣਹਾਰੁ ॥",
    "ਮੰਨੇ ਕਾ ਬਹਿ ਕਰਨਿ ਵੀਚਾਰੁ ॥",
    "ਐਸਾ ਨਾਮੁ ਨਿਰੰਜਨੁ ਹੋਇ ॥",
    "ਜੇ ਕੋ ਮੰਨਿ ਜਾਣੈ ਮਨਿ ਕੋਇ ॥੧੨॥",
]
EXPECTED_TTS = [
    "ਮੰਨੇ ਕੀ ਗਤ ਕਹੀ ਨ ਜਾਇ",
    "ਜੇ ਕੋ ਕਹੈ ਪਿਛੈ ਪਛੁਤਾਇ",
    "ਕਾਗਦ ਕਲਮ ਨ ਲਿਖਣਹਾਰ",
    "ਮੰਨੇ ਕਾ ਬੈਹ ਕਰਨ ਵੀਚਾਰ",
    "ਐਸਾ ਨਾਮ ਨਿਰੰਜਨ ਹੋਇ",
    "ਜੇ ਕੋ ਮੰਨ ਜਾਣੈ ਮਨ ਕੋਇ",
]


def _rules():
    return ApprovedRules.load(APPROVED)


# ---------------------------------------------------------------- data status

def test_approved_data_is_approved_and_dated():
    r = _rules()
    assert "APPROVED" in r.status
    assert r.approved_date == "2026-12-17"
    assert "Mister Dobby" in r.status


def test_draft_data_is_refused_by_the_preprocessor():
    import pytest
    with pytest.raises(ValueError):
        ApprovedRules.load(DRAFT)


# ---------------------------------------------------------------- mappings

def test_silenced_finals_applied():
    prepared = prepare_passage(LINES, _rules())
    assert [p.tts_text for p in prepared] == EXPECTED_TTS
    # the seven words of Item 3, checked word by word
    l1 = {w.display: w.tts for w in prepared[0].words}
    l3 = {w.display: w.tts for w in prepared[2].words}
    l5 = {w.display: w.tts for w in prepared[4].words}
    assert l1["ਗਤਿ"] == "ਗਤ"
    assert l3["ਕਾਗਦਿ"] == "ਕਾਗਦ" and l3["ਲਿਖਣਹਾਰੁ"] == "ਲਿਖਣਹਾਰ"
    assert l5["ਨਾਮੁ"] == "ਨਾਮ" and l5["ਨਿਰੰਜਨੁ"] == "ਨਿਰੰਜਨ"
    l4 = {w.display: w.tts for w in prepared[3].words}
    assert l4["ਕਰਨਿ"] == "ਕਰਨ" and l4["ਵੀਚਾਰੁ"] == "ਵੀਚਾਰ"


def test_beh_mapping():
    l4 = prepare_line(LINES[3], _rules())
    w = {d.display: d for d in l4.words}["ਬਹਿ"]
    assert w.tts == "ਬੈਹ" and w.status == "approved-mapping"
    # his sound, in the approved phonetic reading
    phon = {w.gurmukhi: w.phonetic for w in l4.to_ir(_rules()).words}
    assert phon["ਬਹਿ"] == "beh"


def test_light_man_is_the_default():
    rules = _rules()
    l6 = prepare_line(LINES[5], rules)
    by_word = {w.display: w.tts for w in l6.words}
    assert by_word["ਮਨਿ"] == "ਮਨ"          # sihari silenced
    assert by_word["ਮੰਨਿ"] == "ਮੰਨ"          # sihari silenced, tippi kept in input
    phon = {w.gurmukhi: w.phonetic
            for w in l6.to_ir(rules).words}
    assert phon["ਮਨਿ"] == "man" and phon["ਮੰਨਿ"] == "man"   # light, both


def test_approved_phonetics_for_silenced_words():
    rules = _rules()
    phon = {}
    for p in prepare_passage(LINES, rules):
        for w in p.to_ir(rules).words:
            phon[w.gurmukhi] = w.phonetic
    assert phon["ਨਾਮੁ"] == "nām"          # Naam, not Namu
    assert phon["ਲਿਖਣਹਾਰੁ"] == "likhaṇahār"  # Likhanhar, not Likhanharu
    assert phon["ਵੀਚਾਰੁ"] == "vīcār"       # Vichar, not Vicharu
    assert phon["ਨਿਰੰਜਨੁ"] == "nirañjan"    # Niranjan, not Niranjanu


def test_glides_stand_uncorrected():
    prepared = prepare_passage(LINES, _rules())
    seen = {}
    for p in prepared:
        for w in p.words:
            seen[w.display] = w
    for glide in ("ਪਛੁਤਾਇ", "ਜਾਇ", "ਹੋਇ", "ਕੋਇ"):
        assert seen[glide].tts == glide
        assert seen[glide].status == "protected"


# ---------------------------------------------------------------- structure

def test_display_text_never_altered():
    for line, p in zip(LINES, prepare_passage(LINES, _rules())):
        assert p.display_text == line


def test_verse_marker_display_only_never_spoken():
    l6 = prepare_line(LINES[5], _rules())
    assert l6.verse_marker == 12
    assert "੧੨" in l6.display_text
    assert "੧੨" not in l6.tts_text


def test_pooran_vishraam_600ms():
    prepared = prepare_passage(LINES, _rules())
    for p in prepared[:5]:   # lines 1-5 end with a spoken-line ॥ token
        assert len(p.pauses) == 1
        assert p.pauses[0].ms == 600 and p.pauses[0].kind == "long"


# ---------------------------------------------------------------- the gate

def test_all_six_pauri12_lines_are_ear_approved():
    prepared = prepare_passage(LINES, _rules())
    assert all(p.ear_approved for p in prepared)


def test_unapproved_line_fails_the_gate():
    # a real bani line his ear has NOT passed in this data set
    p = prepare_line("ਸਤਿ ਨਾਮੁ ਵਾਹਿਗੁਰੂ ॥", _rules())
    assert not p.ear_approved
    assert "silent" in p.gate_reason


def test_mappings_alone_do_not_approve_a_line():
    # ਨਾਮੁ -> ਨਾਮ is an approved mapping, but this line as a whole has
    # no ear-approved pass, so the gate must still refuse it
    p = prepare_line("ਨਾਮੁ ॥", _rules())
    assert p.tts_text == "ਨਾਮ"
    assert not p.ear_approved


class _FakeBackend(SpeechBackend):
    name = "fake"
    punjabi_authentic = True

    def __init__(self):
        self.seen = []

    def synthesise_line(self, line, out_path):
        self.seen.append(line.speech_text)
        Path(out_path).write_bytes(b"FAKE-AUDIO")
        return Path(out_path)


def test_gate_synthesis_voices_approved_and_silences_the_rest(tmp_path):
    if shutil.which("ffmpeg") is None:
        import pytest
        pytest.skip("ffmpeg needed for the silent backend")
    rules = _rules()
    fake = _FakeBackend()
    prepared = prepare_passage(
        [LINES[0], "ਸਤਿ ਨਾਮੁ ਵਾਹਿਗੁਰੂ ॥"], rules)
    records = synthesise_prepared(prepared, fake, tmp_path, rules)
    assert records[0]["mode"] == "voice:fake"
    assert records[0]["ear_approved"]
    assert records[1]["mode"] == "silent"
    assert not records[1]["ear_approved"]
    # the voice backend only ever received the approved TTS input
    assert fake.seen == [EXPECTED_TTS[0]]
    assert Path(records[0]["file"]).read_bytes() == b"FAKE-AUDIO"
    # the gated line was rendered by the silent backend (a real WAV)
    assert Path(records[1]["file"]).read_bytes()[:4] == b"RIFF"
