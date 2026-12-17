"""Corpus integrity tests. Run: PYTHONPATH=src python3 -m pytest tests/test_corpus.py
(These need the held corpus beside the project; they skip cleanly if absent.)"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from gurmukhi_engine.corpus import Corpus, pauri12  # noqa: E402

CORPUS_DIR = os.path.join(os.path.dirname(__file__), "..", "..",
                          "guru-granth-sahib-full-text")

EXPECTED = [
    "ਮੰਨੇ ਕੀ ਗਤਿ ਕਹੀ ਨ ਜਾਇ ॥",
    "ਜੇ ਕੋ ਕਹੈ ਪਿਛੈ ਪਛੁਤਾਇ ॥",
    "ਕਾਗਦਿ ਕਲਮ ਨ ਲਿਖਣਹਾਰੁ ॥",
    "ਮੰਨੇ ਕਾ ਬਹਿ ਕਰਨਿ ਵੀਚਾਰੁ ॥",
    "ਐਸਾ ਨਾਮੁ ਨਿਰੰਜਨੁ ਹੋਇ ॥",
    "ਜੇ ਕੋ ਮੰਨਿ ਜਾਣੈ ਮਨਿ ਕੋਇ ॥੧੨॥",
]


def _corpus():
    try:
        return Corpus(CORPUS_DIR)
    except Exception:
        import pytest
        pytest.skip("held corpus not present")


def test_pauri12_lines_exact():
    p = pauri12(_corpus())
    assert [l.text for l in p.lines] == EXPECTED
    assert [l.verse_id for l in p.lines] == [85, 86, 87, 88, 89, 90]
    assert p.ang == 3


def test_pauri12_sha256_stable():
    p = pauri12(_corpus())
    expect = hashlib.sha256("\n".join(EXPECTED).encode("utf-8")).hexdigest()
    assert p.sha256 == expect


def test_translations_present():
    p = pauri12(_corpus())
    assert all(l.translation_en for l in p.lines)
