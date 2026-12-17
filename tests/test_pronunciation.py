"""Pronunciation-layer tests on the Pauri 12 lines + rule spot-checks.
Run: PYTHONPATH=src python3 -m pytest tests/test_pronunciation.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from gurmukhi_engine.pronunciation import (  # noqa: E402
    RuleSet, pronounce_line, pronounce_passage)
from gurmukhi_engine.table import PronunciationTable  # noqa: E402

LINES = [
    "ਮੰਨੇ ਕੀ ਗਤਿ ਕਹੀ ਨ ਜਾਇ ॥",
    "ਜੇ ਕੋ ਕਹੈ ਪਿਛੈ ਪਛੁਤਾਇ ॥",
    "ਕਾਗਦਿ ਕਲਮ ਨ ਲਿਖਣਹਾਰੁ ॥",
    "ਮੰਨੇ ਕਾ ਬਹਿ ਕਰਨਿ ਵੀਚਾਰੁ ॥",
    "ਐਸਾ ਨਾਮੁ ਨਿਰੰਜਨੁ ਹੋਇ ॥",
    "ਜੇ ਕੋ ਮੰਨਿ ਜਾਣੈ ਮਨਿ ਕੋਇ ॥੧੨॥",
]
EXPECTED_PHONETIC = [
    "manne kī gati kahī na jāi",
    "je ko kahai pichai pachutāi",
    "kāgadi kalam na likhaṇahāru",
    "manne kā bahi karani vīcāru",
    "aisā nāmu nirañjanu hoi",
    "je ko manni jāṇai mani koi",
]


def test_pauri12_phonetics():
    got = [l.phonetic for l in pronounce_passage(LINES)]
    assert got == EXPECTED_PHONETIC


def test_verse_marker_is_display_only():
    l6 = pronounce_line(LINES[5])
    assert l6.verse_marker == 12
    assert "੧੨" not in l6.speech_text
    assert "੧੨" in l6.display_text


def test_tippi_and_bindi():
    assert pronounce_line("ਮੰਨੇ").phonetic == "manne"          # tippi + nasal C
    assert pronounce_line("ਨਿਰੰਜਨੁ").phonetic == "nirañjanu"    # bindi homorganic


def test_addak_gemination():
    assert pronounce_line("ਪੱਤਾ").phonetic == "pattā"
    assert pronounce_line("ਪਤਾ").phonetic == "patā"


def test_final_mukta_modes():
    assert pronounce_line("ਨਾਮ").phonetic == "nām"                       # drop
    assert pronounce_line("ਨਾਮ", final_mukta="keep").phonetic == "nāma"  # keep
    assert pronounce_line("ਨਾਮੁ").phonetic == "nāmu"                     # explicit sign never drops


def test_initial_voiced_aspirate_tone():
    w = pronounce_line("ਘਰੁ").words[0]
    assert w.phonetic == "karu" and w.tone == "low"


def test_table_override_wins():
    t = PronunciationTable({"ਨਾਮੁ": {"phonetic": "OVERRIDE"}})
    w = pronounce_line("ਨਾਮੁ", table=t).words[0]
    assert w.phonetic == "OVERRIDE" and w.override


def test_vishraam_pause_recorded():
    l1 = pronounce_line(LINES[0])
    assert any(p.kind == "long" and p.ms == 700 for p in l1.pauses)


def test_grok_draft_loads_and_is_marked():
    path = os.path.join(os.path.dirname(__file__), "..", "data",
                        "phoneme-rules.grok-draft.json")
    if not os.path.exists(path):
        import pytest
        pytest.skip("grok draft data not present")
    rs = RuleSet.from_json(path)
    assert "DRAFT" in rs.status and "UNVERIFIED" in rs.status
    # draft changes only what it drafts: kanna quality a: -> ä:
    l1 = pronounce_line(LINES[0], rules=rs)
    assert "dʒäːɪ" in l1.ipa
