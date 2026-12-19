"""Pauri 13 (Japji Sahib, Ang 3, verseIds 91-96) — the next reference
passage, added 19 December 2026. Its pronunciation is DRAFT until
Amardeep Singh (Mister Dobby) ear-approves it.

Run: PYTHONPATH=src python3 -m pytest tests/test_pauri13.py
(The corpus tests skip cleanly if the held corpus is absent.)"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from gurmukhi_engine.corpus import PASSAGES, Corpus, pauri13  # noqa: E402
from gurmukhi_engine.pronunciation import pronounce_passage  # noqa: E402
from gurmukhi_engine.vyakaran import (  # noqa: E402
    ApprovedRules, prepare_passage)

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "data")
APPROVED = os.path.join(DATA, "pronunciation-rules.approved.json")
DRAFT13 = os.path.join(DATA, "pronunciation-rules.pauri13.draft.json")
RECORD13 = os.path.join(DATA, "pauri13.json")
CORPUS_DIR = os.path.join(ROOT, "..", "guru-granth-sahib-full-text")


def _record():
    return json.loads(Path(RECORD13).read_text(encoding="utf-8"))


def _lines():
    return [l["text"] for l in _record()["lines"]]


def _corpus():
    try:
        return Corpus(CORPUS_DIR)
    except Exception:
        import pytest
        pytest.skip("held corpus not present")


# ---------------------------------------------------------------- corpus

def test_pauri13_record_shape_and_sha256():
    rec = _record()
    assert rec["ang"] == 3
    assert [l["verse_id"] for l in rec["lines"]] == [91, 92, 93, 94, 95, 96]
    text = "\n".join(_lines())
    assert rec["sha256_lines"] == hashlib.sha256(
        text.encode("utf-8")).hexdigest()
    assert rec["lines"][-1]["text"].endswith("॥੧੩॥")


def test_pauri13_corpus_extraction_matches_record():
    p = pauri13(_corpus())
    assert [l.text for l in p.lines] == _lines()
    assert [l.verse_id for l in p.lines] == [91, 92, 93, 94, 95, 96]
    assert p.sha256 == _record()["sha256_lines"]
    assert all(l.translation_en for l in p.lines)


def test_passage_registry():
    assert PASSAGES["pauri12"]["ear_status"] == "APPROVED"
    assert PASSAGES["pauri13"]["ear_status"] == "DRAFT"


# ---------------------------------------------------------------- draft rules

def test_pauri13_rules_are_draft_and_never_approved():
    d = json.loads(Path(DRAFT13).read_text(encoding="utf-8"))
    assert d["_status"].startswith("DRAFT")
    assert "UNVERIFIED" in d["_status"]
    assert "APPROVED" not in d["_status"].split("nothing in this file is")[0]
    assert d["passage_pronunciation_status"] == "DRAFT"
    assert d["ear_approval_pending"] is True
    assert d["_passage_sha256"] == _record()["sha256_lines"]
    assert [l["display"] for l in d["lines"]] == _lines()
    assert all(l["status"] == "DRAFT" and l["ear_approved"] is False
               for l in d["lines"])


def test_pauri13_draft_rules_refused_by_preprocessor():
    import pytest
    with pytest.raises(ValueError):
        ApprovedRules.load(DRAFT13)


def test_pauri13_verse_marker_display_only():
    l6 = pronounce_passage(_lines())[5]
    assert l6.verse_marker == 13
    assert "੧੩" in l6.display_text and "੧੩" not in l6.speech_text


# ---------------------------------------------------------------- ear gate

def _run(*args):
    env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, "src"))
    return subprocess.run([sys.executable, "-m", "gurmukhi_engine", *args],
                          cwd=ROOT, env=env, capture_output=True, text=True)


def test_line_gate_alone_would_match_shared_pauri12_line():
    # documents WHY the passage-level gate exists: Pauri 13 line 5 is
    # letter-identical to the ear-approved Pauri 12 line 5
    prepared = prepare_passage(_lines(), ApprovedRules.load(APPROVED))
    assert prepared[4].ear_approved
    assert not any(p.ear_approved for p in prepared[:4] + prepared[5:])


def test_cli_pauri13_every_line_silent_under_the_gate():
    try:
        _corpus()
    except Exception:
        pass
    r = _run("--corpus-dir", CORPUS_DIR, "--passage", "pauri13",
             "--approved-rules", APPROVED, "prepare")
    if "corpus text not found" in r.stderr:
        import pytest
        pytest.skip("held corpus not present")
    assert r.returncode == 0, r.stderr
    gates = [ln for ln in r.stdout.splitlines() if "gate:" in ln]
    assert len(gates) == 6
    assert all("SILENT" in g and "APPROVED —" not in g for g in gates)
    assert "DRAFT" in r.stdout


def test_cli_pauri12_still_all_approved():
    r = _run("--corpus-dir", CORPUS_DIR, "--approved-rules", APPROVED,
             "prepare")
    if "corpus text not found" in r.stderr:
        import pytest
        pytest.skip("held corpus not present")
    assert r.returncode == 0, r.stderr
    gates = [ln for ln in r.stdout.splitlines() if "gate:" in ln]
    assert len(gates) == 6
    assert all("APPROVED — ear-approved" in g for g in gates)


def test_cli_pauri13_gated_build_is_silent_and_standard(tmp_path):
    if shutil.which("ffmpeg") is None:
        import pytest
        pytest.skip("ffmpeg needed")
    out = tmp_path / "p13"
    r = _run("--corpus-dir", CORPUS_DIR, "--passage", "pauri13",
             "--approved-rules", APPROVED, "build", "--backend", "espeak",
             "--background", "examples/pauri12/background-frame.jpg",
             "--out-dir", str(out))
    if "corpus text not found" in r.stderr:
        import pytest
        pytest.skip("held corpus not present")
    assert r.returncode == 0, r.stderr
    rec = json.loads((out / "build-record.json").read_text(encoding="utf-8"))
    assert rec["passage"] == "pauri13"
    assert rec["passage_pronunciation_status"] == "DRAFT"
    assert rec["passage_sha256"] == _record()["sha256_lines"]
    assert all(g["mode"] == "silent" and not g["ear_approved"]
               for g in rec["ear_gate"])
    assert all(rec["standard_met"].values())
    assert (out / "pauri13-vertical.mp4").exists()
    vol = subprocess.run(
        ["ffmpeg", "-i", str(out / "pauri13-vertical.mp4"), "-af",
         "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    assert "max_volume: -91.0 dB" in vol.stderr   # digital silence
